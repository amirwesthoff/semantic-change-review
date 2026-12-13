"""Streamlit web interface for Semantic Change Review - Milestone 4.

Provides interactive dashboard for:
- Scenario exploration and selection
- Semantic change analysis visualization
- Evidence inspection and drill-down
- Report generation and export
"""

import streamlit as st
import json
import sys
from pathlib import Path
from io import StringIO
import pandas as pd
from dotenv import load_dotenv

# Load .env file for environment variables (e.g., LLM configuration)
load_dotenv()

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from semantic_review.comparison.detector import SemanticChangeDetector
from semantic_review.validation.validator import RDFValidator, SHACLValidator, ComparisonValidator
from semantic_review.validation.competency import CompetencyValidator, create_default_competency_questions
from semantic_review.classification.classifier import ChangeClassifier
from semantic_review.impact.dependency_analyzer import DependencyAnalyzer
from semantic_review.reporting.report import ReportBuilder
from semantic_review.explanation.llm_provider import LLMExplainer, LLMConfig, create_provider
from semantic_review.utils.rdf_utils import load_graphs_from_directory, load_graph
from semantic_review.utils.git_utils import compare_git_revisions

# Configure Streamlit
st.set_page_config(
    page_title="Semantic Change Review",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
<style>
    .change-added { color: #28a745; }
    .change-removed { color: #dc3545; }
    .change-modified { color: #ffc107; }
    .risk-high { background-color: #f8d7da; }
    .risk-medium { background-color: #fff3cd; }
    .risk-low { background-color: #d4edda; }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# Session State & Caching
# ============================================================================

@st.cache_resource
def get_detector():
    """Cached instance of SemanticChangeDetector."""
    return SemanticChangeDetector()

@st.cache_resource
def get_validator():
    """Cached instance of RDFValidator."""
    return RDFValidator()

@st.cache_resource
def get_shacl_validator():
    """Cached instance of SHACLValidator."""
    return SHACLValidator()

@st.cache_resource
def get_classifier():
    """Cached instance of ChangeClassifier."""
    return ChangeClassifier()

@st.cache_resource
def get_dependency_analyzer():
    """Cached instance of DependencyAnalyzer."""
    return DependencyAnalyzer()

# ============================================================================
# Sidebar - Configuration & Input Selection
# ============================================================================

def render_sidebar():
    """Render sidebar with input options."""
    st.sidebar.title("⚙️ Configuration")
    
    input_mode = st.sidebar.radio(
        "Select Input Mode",
        ["Demo Scenarios", "Local Directories", "Git Revisions", "File Upload"]
    )
    
    return input_mode

# ============================================================================
# Demo Scenarios
# ============================================================================

def get_demo_scenarios():
    """Load available demo scenarios."""
    examples_dir = Path(__file__).parent.parent / "examples" / "risk-management" / "scenarios"
    if not examples_dir.exists():
        return {}
    
    scenarios = {}
    for scenario_dir in examples_dir.iterdir():
        if scenario_dir.is_dir():
            scenarios[scenario_dir.name] = scenario_dir
    
    return scenarios

def render_demo_scenarios():
    """Render demo scenario selection."""
    st.subheader("📚 Demo Scenarios")
    
    scenarios = get_demo_scenarios()
    if not scenarios:
        st.warning("No demo scenarios found in examples/risk-management/scenarios/")
        return None
    
    scenario_names = list(scenarios.keys())
    selected = st.selectbox("Select a scenario", scenario_names)
    
    return scenarios.get(selected)

# ============================================================================
# Local Directory Input
# ============================================================================

def render_local_input():
    """Render local directory input."""
    st.subheader("📁 Local Directories")
    
    col1, col2 = st.columns(2)
    
    with col1:
        before_path = st.text_input(
            "Before (baseline) directory",
            value="./examples/risk-management/current",
            help="Path to baseline ontology directory"
        )
    
    with col2:
        after_path = st.text_input(
            "After (proposed) directory",
            value="./examples/risk-management/scenarios/scenario-1",
            help="Path to proposed ontology directory"
        )
    
    return Path(before_path), Path(after_path)

# ============================================================================
# Git Revision Input
# ============================================================================

def render_git_input():
    """Render Git revision input."""
    st.subheader("🌿 Git Revisions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        repo_path = st.text_input(
            "Repository path",
            value=".",
            help="Path to Git repository"
        )
    
    with col2:
        file_glob = st.text_input(
            "File glob pattern",
            value="*.ttl",
            help="Pattern to match ontology files (e.g., *.ttl, *.owl)"
        )
    
    col3, col4 = st.columns(2)
    
    with col3:
        revision1 = st.text_input(
            "Revision 1 (baseline)",
            value="HEAD~1",
            help="Commit, branch, or tag"
        )
    
    with col4:
        revision2 = st.text_input(
            "Revision 2 (proposed)",
            value="HEAD",
            help="Commit, branch, or tag"
        )
    
    return Path(repo_path), file_glob, revision1, revision2

# ============================================================================
# File Upload Input
# ============================================================================

def render_file_upload():
    """Render file upload interface."""
    st.subheader("📤 File Upload")
    
    col1, col2 = st.columns(2)
    
    with col1:
        before_files = st.file_uploader(
            "Upload before (baseline) files",
            type=["ttl", "owl", "rdf", "xml"],
            accept_multiple_files=True,
            key="before_files"
        )
    
    with col2:
        after_files = st.file_uploader(
            "Upload after (proposed) files",
            type=["ttl", "owl", "rdf", "xml"],
            accept_multiple_files=True,
            key="after_files"
        )
    
    return before_files, after_files

# ============================================================================
# Analysis Results Display
# ============================================================================

def render_changes_summary(changes):
    """Render summary statistics for changes."""
    if not changes:
        st.info("No semantic changes detected.")
        return
    
    # Calculate statistics - handle both enum and string types
    def get_type_value(change_type):
        if hasattr(change_type, 'value'):
            return change_type.value
        return str(change_type).lower()
    
    added = sum(1 for c in changes if get_type_value(c.change_type) == "added")
    removed = sum(1 for c in changes if get_type_value(c.change_type) == "removed")
    modified = sum(1 for c in changes if get_type_value(c.change_type) == "modified")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Changes", len(changes))
    with col2:
        st.metric("Added", added, delta=added, delta_color="off")
    with col3:
        st.metric("Removed", removed, delta=-removed, delta_color="off")
    with col4:
        st.metric("Modified", modified, delta=modified, delta_color="off")

def render_changes_table(changes):
    """Render changes in an interactive table."""
    if not changes:
        return
    
    # Prepare data for display
    data = []
    for i, change in enumerate(changes):
        data.append({
            "ID": i,
            "Type": change.change_type.value.upper() if hasattr(change.change_type, 'value') else str(change.change_type).upper(),
            "Category": change.category.value if hasattr(change.category, 'value') else str(change.category),
            "Resource": str(change.affected_resource)[:50] if change.affected_resource else "N/A",
            "Predicate": str(change.predicate).split("#")[-1] if change.predicate else "N/A",
        })
    
    df = pd.DataFrame(data)
    
    # Filtering options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        type_filter = st.multiselect(
            "Filter by type",
            df["Type"].unique(),
            default=df["Type"].unique()
        )
    
    with col2:
        category_filter = st.multiselect(
            "Filter by category",
            df["Category"].unique(),
            default=df["Category"].unique()
        )
    
    with col3:
        sort_by = st.selectbox(
            "Sort by",
            ["Type", "Category", "Resource"]
        )
    
    # Apply filters
    df_filtered = df[
        (df["Type"].isin(type_filter)) &
        (df["Category"].isin(category_filter))
    ]
    
    # Apply sorting
    if sort_by in df_filtered.columns:
        df_filtered = df_filtered.sort_values(by=sort_by)
    
    st.dataframe(df_filtered, use_container_width=True, height=400)
    
    return df_filtered

def render_change_details(change):
    """Render detailed view of a single change."""
    type_str = change.change_type.value if hasattr(change.change_type, 'value') else str(change.change_type)
    with st.expander(f"📋 {type_str.upper()}: {str(change.affected_resource)[:60] if change.affected_resource else 'N/A'}"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Type:**", type_str)
            category_str = change.category.value if hasattr(change.category, 'value') else str(change.category)
            st.write("**Category:**", category_str)
            st.write("**Resource:**")
            st.code(str(change.affected_resource) if change.affected_resource else "N/A")
        
        with col2:
            st.write("**Predicate:**")
            st.code(str(change.predicate) if change.predicate else "N/A")
            st.write("**Previous Value:**")
            st.code(str(change.previous_value) if change.previous_value else "N/A")
            st.write("**Proposed Value:**")
            st.code(str(change.proposed_value) if change.proposed_value else "N/A")

# ============================================================================
# Validation Results Display
# ============================================================================

def render_validation_results(before_result, after_result):
    """Render validation results comparison."""
    st.subheader("✓ Validation Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Before (Baseline)**")
        is_valid = before_result.status == "passed"
        if is_valid:
            st.success(f"✓ Valid")
        else:
            st.error(f"✗ {before_result.status.capitalize()}")
        
        with st.expander("Details"):
            st.json({
                "test_name": before_result.test_name,
                "status": before_result.status,
                "description": before_result.description,
                "details": before_result.details
            })
    
    with col2:
        st.write("**After (Proposed)**")
        is_valid = after_result.status == "passed"
        if is_valid:
            st.success(f"✓ Valid")
        else:
            st.error(f"✗ {after_result.status.capitalize()}")
        
        with st.expander("Details"):
            st.json({
                "test_name": after_result.test_name,
                "status": after_result.status,
                "description": after_result.description,
                "details": after_result.details
            })

# ============================================================================
# Classification Display
# ============================================================================

def render_classification_results(classifications):
    """Render change classification results."""
    st.subheader("🏷️ Change Classification")
    
    if not classifications:
        st.info("No classifications available.")
        return
    
    # Group by risk level
    risk_levels = {}
    for change, classification in classifications.items():
        risk = classification.get("risk_level", "unknown")
        if risk not in risk_levels:
            risk_levels[risk] = []
        risk_levels[risk].append(change)
    
    # Display by risk level
    col1, col2, col3 = st.columns(3)
    
    risk_counts = {
        "🔴 High": len(risk_levels.get("high", [])),
        "🟡 Medium": len(risk_levels.get("medium", [])),
        "🟢 Low": len(risk_levels.get("low", []))
    }
    
    with col1:
        st.metric("High Risk", risk_counts["🔴 High"])
    with col2:
        st.metric("Medium Risk", risk_counts["🟡 Medium"])
    with col3:
        st.metric("Low Risk", risk_counts["🟢 Low"])

# ============================================================================
# Dependency Analysis Display
# ============================================================================

def render_dependency_analysis(analyzer, graph):
    """Render dependency analysis."""
    st.subheader("🔗 Dependency Analysis")
    
    with st.spinner("Analyzing dependencies..."):
        try:
            dependencies = analyzer.analyze_dependencies(graph)
            
            if dependencies:
                st.success(f"Found {len(dependencies)} dependency relationships")
                
                with st.expander("View dependency graph"):
                    # Display as JSON for now
                    dep_data = {
                        str(k): [str(v) for v in vs]
                        for k, vs in dependencies.items()
                    }
                    st.json(dep_data)
            else:
                st.info("No dependencies found.")
        except Exception as e:
            st.error(f"Error analyzing dependencies: {e}")

# ============================================================================
# Report Export
# ============================================================================

def render_export_options(report_data):
    """Render report export options."""
    
    col1, col2, col3 = st.columns(3)
    
    # JSON Export - includes everything
    with col1:
        if st.button("📄 Export as JSON"):
            json_str = json.dumps(report_data, indent=2, default=str)
            st.download_button(
                label="Download JSON",
                data=json_str,
                file_name="semantic_change_report.json",
                mime="application/json"
            )
    
    # Markdown Export - human-readable with all details
    with col2:
        if st.button("📝 Export as Markdown"):
            # Build comprehensive markdown report
            md_lines = [
                "# Semantic Change Review Report\n\n",
                "## Summary\n",
                f"- **Total Changes:** {len(report_data.get('changes', []))}\n",
                f"- **Analysis Timestamp:** {report_data.get('summary', {}).get('analysis_timestamp', 'N/A')}\n\n",
            ]
            
            # Add validation results if available
            if "validation" in report_data:
                md_lines.append("## Validation Results\n")
                val = report_data["validation"]
                md_lines.append(f"- **Before Status:** {val.get('before_status', 'N/A')}\n")
                md_lines.append(f"- **After Status:** {val.get('after_status', 'N/A')}\n\n")
            
            # Add explanation if available
            if "explanation" in report_data:
                md_lines.append("## LLM-Generated Explanation\n\n")
                md_lines.append(report_data["explanation"])
                md_lines.append("\n\n")
            
            # Add changes
            if "changes" in report_data:
                md_lines.append("## Changes Detail\n\n")
                for idx, change in enumerate(report_data["changes"][:20], 1):  # First 20
                    md_lines.append(f"### Change {idx}\n")
                    md_lines.append(f"- **Type:** {change.get('type', 'unknown')}\n")
                    md_lines.append(f"- **Category:** {change.get('category', 'unknown')}\n")
                    md_lines.append(f"- **Resource:** {change.get('resource', 'N/A')}\n")
                    md_lines.append(f"- **Predicate:** {change.get('predicate', 'N/A')}\n")
                    md_lines.append(f"- **Previous Value:** {change.get('previous_value', 'N/A')}\n")
                    md_lines.append(f"- **Proposed Value:** {change.get('proposed_value', 'N/A')}\n\n")
                
                if len(report_data["changes"]) > 20:
                    md_lines.append(f"*And {len(report_data['changes']) - 20} more changes...*\n")
            
            md_str = "".join(md_lines)
            st.download_button(
                label="Download Markdown",
                data=md_str,
                file_name="semantic_change_report.md",
                mime="text/markdown"
            )
    
    # CSV Export (changes only)
    with col3:
        if st.button("📊 Export as CSV"):
            csv_lines = ["Type,Category,Resource,Predicate,PreviousValue,ProposedValue\n"]
            for change in report_data.get('changes', [])[:100]:
                # Escape quotes in values
                resource = str(change.get('resource', '')).replace('"', '""')
                predicate = str(change.get('predicate', '')).replace('"', '""')
                prev_val = str(change.get('previous_value', '')).replace('"', '""')
                prop_val = str(change.get('proposed_value', '')).replace('"', '""')
                
                csv_lines.append(
                    f"{change.get('type', '')},{change.get('category', '')},"
                    f'"{resource}","{predicate}","{prev_val}","{prop_val}"\n'
                )
            csv_str = "".join(csv_lines)
            st.download_button(
                label="Download CSV",
                data=csv_str,
                file_name="semantic_change_report.csv",
                mime="text/csv"
            )

# ============================================================================
# Main App
# ============================================================================

def main():
    """Main Streamlit app."""
    st.title("🔍 Semantic Change Review")
    st.markdown("Interactive analysis and reporting for RDF/OWL semantic changes")
    
    # Sidebar
    input_mode = render_sidebar()
    
    # Create tabs for different views
    tab_input, tab_results, tab_evidence, tab_export = st.tabs(
        ["Input", "Results", "Evidence", "Export"]
    )
    
    # ========================================================================
    # INPUT TAB
    # ========================================================================
    with tab_input:
        st.header("🔄 Input Selection")
        
        before_path = None
        after_path = None
        before_files = None
        after_files = None
        
        if input_mode == "Demo Scenarios":
            scenario_path = render_demo_scenarios()
            if scenario_path:
                before_path = Path(__file__).parent.parent / "examples" / "risk-management" / "current"
                after_path = scenario_path
        
        elif input_mode == "Local Directories":
            before_path, after_path = render_local_input()
        
        elif input_mode == "Git Revisions":
            repo_path, file_glob, rev1, rev2 = render_git_input()
            if st.button("Load from Git"):
                st.info("Git revision loading not yet implemented")
        
        elif input_mode == "File Upload":
            before_files, after_files = render_file_upload()
        
        # Analyze button
        if st.button("▶️ Run Analysis", key="analyze_btn", type="primary"):
            if (before_path and after_path) or (before_files and after_files):
                st.session_state.analysis_requested = True
                st.session_state.before_path = before_path
                st.session_state.after_path = after_path
                st.session_state.before_files = before_files
                st.session_state.after_files = after_files
                st.session_state.analysis_started = True
                # Show immediate feedback on this tab
                st.success("✓ Analysis started! Check the Results tab for details.")
                st.rerun()
            else:
                st.error("Please provide input data")
    
    # ========================================================================
    # RESULTS TAB
    # ========================================================================
    with tab_results:
        st.header("📊 Analysis Results")
        
        if "analysis_requested" not in st.session_state or not st.session_state.analysis_requested:
            st.info("👈 Use the Input tab to select files and run analysis")
        else:
            # Show confirmation if analysis just started
            if st.session_state.get("analysis_started"):
                st.success("✓ Analysis started! Processing your data...")
                st.session_state.analysis_started = False
            
            with st.spinner("Running analysis..."):
                try:
                    # Load graphs
                    before_path = st.session_state.get("before_path")
                    after_path = st.session_state.get("after_path")
                    
                    before_graph = load_graphs_from_directory(before_path)
                    after_graph = load_graphs_from_directory(after_path)
                    
                    # Detect changes
                    detector = get_detector()
                    changes = detector.compare(before_graph, after_graph)
                    
                    # Validate
                    validator = get_validator()
                    before_validation = validator.validate_syntax(before_graph)
                    after_validation = validator.validate_syntax(after_graph)
                    
                    # Validate competency questions on proposed version
                    comp_validator = CompetencyValidator()
                    questions = create_default_competency_questions("http://example.org/")
                    comp_validator.add_questions(questions)
                    competency_results = comp_validator.validate(after_graph)
                    comp_summary = comp_validator.get_summary(competency_results)
                    
                    # Store in session
                    st.session_state.changes = changes
                    st.session_state.before_validation = before_validation
                    st.session_state.after_validation = after_validation
                    st.session_state.before_graph = before_graph
                    st.session_state.after_graph = after_graph
                    st.session_state.competency_results = competency_results
                    st.session_state.comp_validator = comp_validator
                    
                    # Display results
                    render_changes_summary(changes)
                    
                    # Display competency validation results
                    if competency_results:
                        passed = sum(1 for r in competency_results if r.passed)
                        total = len(competency_results)
                        st.info(f"✓ Competency validation: {passed}/{total} passed")
                    
                    st.divider()
                    render_changes_table(changes)
                    
                    st.divider()
                    st.subheader("🔍 Change Details")
                    for change in changes[:10]:  # Show first 10
                        render_change_details(change)
                    
                    if len(changes) > 10:
                        st.info(f"Showing 10 of {len(changes)} changes")
                    
                except Exception as e:
                    st.error(f"Analysis failed: {e}")
                    import traceback
                    st.error(traceback.format_exc())
    
    # ========================================================================
    # EVIDENCE TAB
    # ========================================================================
    with tab_evidence:
        st.header("🔎 Evidence Inspection")
        
        if "changes" not in st.session_state:
            st.info("👈 Run analysis first in the Results tab")
        else:
            # Validation Evidence
            if st.session_state.get("before_validation"):
                render_validation_results(
                    st.session_state.before_validation,
                    st.session_state.after_validation
                )
            
            # Classification
            if st.button("🏷️ Classify Changes"):
                with st.spinner("Classifying changes..."):
                    try:
                        classifier = get_classifier()
                        if not st.session_state.changes:
                            st.info("No changes to classify.")
                        else:
                            # Classify all changes together (classifier expects a list)
                            classification_result = classifier.classify(st.session_state.changes)
                            
                            # Store result
                            st.session_state.classification_result = classification_result
                            
                            # Display result
                            st.success("Classification complete!")
                            st.subheader("🏷️ Overall Classification")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Classification", classification_result.classification.value)
                            with col2:
                                st.metric("Priority", classification_result.priority)
                            with col3:
                                st.metric("Requires Approval", "Yes" if classification_result.requires_approval else "No")
                            
                            with st.expander("View Details"):
                                st.write(f"**Rationale:** {classification_result.rationale}")
                                if classification_result.affected_areas:
                                    st.write(f"**Affected Areas:** {', '.join(classification_result.affected_areas)}")
                                if classification_result.recommendations:
                                    st.write("**Recommendations:**")
                                    for rec in classification_result.recommendations:
                                        st.write(f"- {rec}")
                    except Exception as e:
                        st.error(f"Classification failed: {e}")
                        import traceback
                        st.write(traceback.format_exc())
            
            # Dependency Analysis
            if st.button("🔗 Analyze Dependencies"):
                with st.spinner("Analyzing dependencies..."):
                    try:
                        analyzer = get_dependency_analyzer()
                        before_graph = st.session_state.get("before_graph")
                        if before_graph is None:
                            st.warning("No graph available. Run analysis in the Input tab first.")
                        else:
                            # Analyze dependencies
                            dep_graph = analyzer.analyze_dependencies(before_graph)
                            
                            st.success("Dependency analysis complete!")
                            st.subheader("🔗 Dependency Analysis Results")
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Total Concepts", len(dep_graph.concepts))
                            with col2:
                                st.metric("Dependencies Found", len(dep_graph.dependencies))
                            with col3:
                                st.metric("Dependency Types", len(set(d.dependency_type for d in dep_graph.dependencies)))
                            
                            with st.expander("View Dependency Details"):
                                # Show summary by type
                                by_type = {}
                                for dep in dep_graph.dependencies:
                                    if dep.dependency_type not in by_type:
                                        by_type[dep.dependency_type] = []
                                    by_type[dep.dependency_type].append(dep)
                                
                                for dep_type, deps in sorted(by_type.items()):
                                    st.write(f"**{dep_type.upper()}** ({len(deps)} relationships)")
                                    dep_data = [d.to_dict() for d in deps[:10]]  # Show first 10
                                    st.json(dep_data)
                                    if len(deps) > 10:
                                        st.info(f"Showing 10 of {len(deps)} {dep_type} dependencies")
                    except Exception as e:
                        st.error(f"Dependency analysis failed: {e}")
                        import traceback
                        st.write(traceback.format_exc())
    
    # ========================================================================
    # EXPORT TAB
    # ========================================================================
    with tab_export:
        st.header("📥 Generate & Export Report")
        
        if "changes" not in st.session_state:
            st.info("👈 Run analysis first in the Results tab")
        else:
            # Build report data
            report_data = {
                "summary": {
                    "total_changes": len(st.session_state.changes),
                    "analysis_timestamp": str(pd.Timestamp.now()),
                },
                "changes": [
                    {
                        "type": c.change_type.value if hasattr(c.change_type, 'value') else str(c.change_type),
                        "category": c.category.value if hasattr(c.category, 'value') else str(c.category),
                        "resource": str(c.affected_resource) if c.affected_resource else None,
                        "predicate": str(c.predicate) if c.predicate else None,
                        "previous_value": c.previous_value,
                        "proposed_value": c.proposed_value,
                    }
                    for c in st.session_state.changes
                ],
                "validation": {
                    "before_status": st.session_state.before_validation.status if st.session_state.get("before_validation") else None,
                    "before_description": st.session_state.before_validation.description if st.session_state.get("before_validation") else None,
                    "after_status": st.session_state.after_validation.status if st.session_state.get("after_validation") else None,
                    "after_description": st.session_state.after_validation.description if st.session_state.get("after_validation") else None,
                }
            }
            
            # Add competency results if available
            if st.session_state.get("competency_results"):
                competency_results = st.session_state.get("competency_results")
                comp_validator = st.session_state.get("comp_validator")
                report_data["competency_results"] = {
                    "summary": comp_validator.get_summary(competency_results),
                    "details": [r.to_dict() for r in competency_results]
                }
            
            st.info(f"📄 Report contains {len(report_data['changes'])} detected changes")
            
            # ============================================================
            # LLM Explanation - BEFORE export buttons
            # ============================================================
            st.divider()
            st.subheader("💡 Generate LLM Explanation")
            
            if st.checkbox("Generate explanation using LLM"):
                with st.spinner("Generating explanation..."):
                    try:
                        config = LLMConfig.from_env()
                        if config and config.provider:
                            provider = create_provider(config)
                            explainer = LLMExplainer(provider=provider)
                            
                            # Generate explanation from report data
                            explanation = explainer.explain(
                                report_data=report_data,
                                use_llm=True,
                                include_validation=True,
                                include_dependencies=False,
                                include_competency=bool(st.session_state.get("competency_results"))
                            )
                            
                            if explanation:
                                st.success("Explanation generated:")
                                st.markdown(explanation)
                                
                                # Add to report for export
                                report_data["explanation"] = explanation
                        else:
                            st.warning("LLM not configured. Set LLM_PROVIDER and LLM_MODEL in .env to enable.")
                    except Exception as e:
                        st.warning(f"Could not generate LLM explanation: {e}")
                        st.info("Continuing with standard report export...")
            
            # ============================================================
            # Export buttons - AFTER LLM explanation
            # ============================================================
            st.divider()
            st.subheader("📥 Export Report")
            render_export_options(report_data)

if __name__ == "__main__":
    main()

