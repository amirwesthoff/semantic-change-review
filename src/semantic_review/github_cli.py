"""GitHub integration CLI commands for Milestone 5."""

import click
import json
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any, List
from enum import Enum

from semantic_review.comparison import SemanticChangeDetector
from semantic_review.validation import RDFValidator
from semantic_review.classification.classifier import ChangeClassifier
from semantic_review.impact.dependency_analyzer import DependencyAnalyzer
from semantic_review.utils import load_graphs_from_directory, load_graph


class ChangeType(str, Enum):
    """GitHub PR change types."""
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    RENAMED = "renamed"


def get_git_diff(before_ref: str, after_ref: str, pattern: str = "**.ttl") -> Dict[str, str]:
    """Get list of changed files between git references."""
    try:
        # Get added files
        added = subprocess.check_output(
            ["git", "diff", "--name-only", "--diff-filter=A", f"{before_ref}...{after_ref}"],
            cwd=Path.cwd(),
            text=True
        ).strip().split("\n") if subprocess.check_output(
            ["git", "diff", "--name-only", "--diff-filter=A", f"{before_ref}...{after_ref}"],
            cwd=Path.cwd(),
            text=True
        ).strip() else []

        # Get modified files
        modified = subprocess.check_output(
            ["git", "diff", "--name-only", "--diff-filter=M", f"{before_ref}...{after_ref}"],
            cwd=Path.cwd(),
            text=True
        ).strip().split("\n") if subprocess.check_output(
            ["git", "diff", "--name-only", "--diff-filter=M", f"{before_ref}...{after_ref}"],
            cwd=Path.cwd(),
            text=True
        ).strip() else []

        # Get deleted files
        deleted = subprocess.check_output(
            ["git", "diff", "--name-only", "--diff-filter=D", f"{before_ref}...{after_ref}"],
            cwd=Path.cwd(),
            text=True
        ).strip().split("\n") if subprocess.check_output(
            ["git", "diff", "--name-only", "--diff-filter=D", f"{before_ref}...{after_ref}"],
            cwd=Path.cwd(),
            text=True
        ).strip() else []

        changes = {}
        for file in added:
            if file and (file.endswith(".ttl") or file.endswith(".rdf") or file.endswith(".owl")):
                changes[file] = ChangeType.ADDED.value

        for file in modified:
            if file and (file.endswith(".ttl") or file.endswith(".rdf") or file.endswith(".owl")):
                changes[file] = ChangeType.MODIFIED.value

        for file in deleted:
            if file and (file.endswith(".ttl") or file.endswith(".rdf") or file.endswith(".owl")):
                changes[file] = ChangeType.REMOVED.value

        return changes
    except Exception as e:
        click.echo(f"Warning: Failed to get git diff: {e}", err=True)
        return {}


def analyze_pr_changes(
    before_ref: str,
    after_ref: str,
    explain: bool = False
) -> Dict[str, Any]:
    """Analyze semantic changes in a PR."""
    try:
        # Get changed files
        changed_files = get_git_diff(before_ref, after_ref)
        
        if not changed_files:
            return {
                "summary": {
                    "total_changes": 0,
                    "max_severity": "none",
                    "risk_level": "none",
                    "files_changed": 0
                },
                "changes": [],
                "files": changed_files
            }

        # For modified files, do semantic analysis
        all_changes = []
        all_validations = {"before": [], "after": []}
        
        for file_path, change_type in changed_files.items():
            if change_type == ChangeType.MODIFIED.value:
                try:
                    # Get file from both versions
                    before_content = subprocess.check_output(
                        ["git", "show", f"{before_ref}:{file_path}"],
                        cwd=Path.cwd(),
                        stderr=subprocess.DEVNULL,
                        text=True
                    )
                    
                    after_content = subprocess.check_output(
                        ["git", "show", f"{after_ref}:{file_path}"],
                        cwd=Path.cwd(),
                        stderr=subprocess.DEVNULL,
                        text=True
                    )
                    
                    # Create temporary graphs
                    from rdflib import Graph
                    before_graph = Graph()
                    after_graph = Graph()
                    
                    before_graph.parse(data=before_content, format="turtle")
                    after_graph.parse(data=after_content, format="turtle")
                    
                    # Detect changes
                    detector = SemanticChangeDetector()
                    changes = detector.compare(before_graph, after_graph)
                    
                    for change in changes:
                        all_changes.append({
                            "file": file_path,
                            "type": change.change_type.value if hasattr(change.change_type, 'value') else str(change.change_type),
                            "category": change.category.value if hasattr(change.category, 'value') else str(change.category),
                            "resource": str(change.affected_resource) if change.affected_resource else None,
                            "description": str(change)
                        })
                    
                    # Validate both versions
                    validator = RDFValidator()
                    before_valid = validator.validate_syntax(before_graph)
                    after_valid = validator.validate_syntax(after_graph)
                    
                    all_validations["before"].append({
                        "file": file_path,
                        "status": before_valid.status,
                        "test": before_valid.test_name
                    })
                    
                    all_validations["after"].append({
                        "file": file_path,
                        "status": after_valid.status,
                        "test": after_valid.test_name
                    })
                    
                except Exception as e:
                    click.echo(f"Warning: Could not analyze {file_path}: {e}", err=True)

        # Classify changes
        risk_levels = []
        severities = []
        
        try:
            classifier = ChangeClassifier()
            for change_data in all_changes:
                try:
                    # Create a mock change object for classification
                    class MockChange:
                        def __init__(self, data):
                            self.change_type = data["type"]
                            self.category = data["category"]
                            self.affected_resource = data["resource"]
                    
                    mock_change = MockChange(change_data)
                    classification = classifier.classify(mock_change)
                    
                    if isinstance(classification, dict):
                        risk_levels.append(classification.get("risk_level", "standard"))
                        severities.append(classification.get("severity", "standard"))
                except:
                    pass
        except:
            pass

        # Determine overall risk level and severity
        def get_max_risk(levels):
            priority = {"blocked": 4, "specialist": 3, "standard": 2, "low-risk": 1, "none": 0}
            return max(levels, key=lambda x: priority.get(x, 0)) if levels else "low-risk"

        def get_max_severity(sev):
            priority = {"breaking": 4, "major": 3, "minor": 2, "editorial": 1, "none": 0}
            return max(sev, key=lambda x: priority.get(x, 0)) if sev else "editorial"

        max_risk = get_max_risk(risk_levels) if risk_levels else "standard"
        max_severity = get_max_severity(severities) if severities else "minor"

        return {
            "summary": {
                "total_changes": len(all_changes),
                "max_severity": max_severity,
                "risk_level": max_risk,
                "files_changed": len(changed_files)
            },
            "changes": all_changes,
            "validations": all_validations,
            "files": changed_files
        }

    except Exception as e:
        click.echo(f"Error analyzing PR changes: {e}", err=True)
        raise


def generate_pr_comment(analysis: Dict[str, Any]) -> str:
    """Generate a markdown comment for PR from analysis results."""
    summary = analysis.get("summary", {})
    changes = analysis.get("changes", [])
    validations = analysis.get("validations", {})
    
    if summary.get("total_changes", 0) == 0:
        return "✅ No RDF/OWL/SHACL changes detected in this PR."

    comment = "# 📊 Semantic Change Review\n\n"
    
    # Summary
    comment += "## Summary\n\n"
    comment += f"- **Changes detected**: {summary.get('total_changes', 0)}\n"
    comment += f"- **Risk level**: {summary.get('risk_level', 'unknown')}\n"
    comment += f"- **Severity**: {summary.get('max_severity', 'unknown')}\n"
    comment += f"- **Files changed**: {summary.get('files_changed', 0)}\n\n"

    # Risk indicator
    risk_level = summary.get('risk_level', 'unknown')
    if risk_level == 'blocked':
        comment += "⚠️ **BLOCKED**: Manual review required. This PR contains changes that require specialist review.\n\n"
    elif risk_level == 'specialist':
        comment += "⚠️ **SPECIALIST**: Review recommended. This PR contains complex semantic changes.\n\n"
    elif risk_level == 'standard':
        comment += "✓ **STANDARD**: Normal review process applies.\n\n"
    else:
        comment += "✓ **LOW RISK**: Changes are minor and safe.\n\n"

    # Changes table
    if changes:
        comment += "## Changes Detected\n\n"
        comment += "| File | Type | Category | Resource |\n"
        comment += "|------|------|----------|----------|\n"
        
        for change in changes[:20]:  # Limit to first 20
            file_name = Path(change.get("file", "unknown")).name
            change_type = change.get("type", "unknown")
            category = change.get("category", "unknown")
            resource = change.get("resource", "N/A")
            if resource and len(resource) > 40:
                resource = resource[:37] + "..."
            comment += f"| {file_name} | {change_type} | {category} | {resource} |\n"
        
        if len(changes) > 20:
            comment += f"\n*... and {len(changes) - 20} more changes*\n"

    # Validation summary
    before_valid = all(v.get("status") == "passed" for v in validations.get("before", []))
    after_valid = all(v.get("status") == "passed" for v in validations.get("after", []))
    
    comment += "\n## Validation\n\n"
    comment += f"- **Before**: {'✅ Valid' if before_valid else '❌ Invalid'}\n"
    comment += f"- **After**: {'✅ Valid' if after_valid else '❌ Invalid'}\n"

    comment += "\n---\n\n"
    comment += "*Generated by Semantic Change Review - Milestone 5 GitHub Integration*\n"

    return comment


# CLI Commands for M5

@click.group()
def github_cli():
    """GitHub integration commands for semantic change review."""
    pass


@github_cli.command()
@click.option("--before", required=True, help="Git ref to compare from (e.g., main)")
@click.option("--after", required=True, help="Git ref to compare to (e.g., HEAD)")
@click.option("--output", type=click.Path(), help="Output JSON file for changes")
def detect_pr_changes(before: str, after: str, output: Optional[str]):
    """Detect RDF/OWL file changes between git revisions."""
    try:
        changes = get_git_diff(before, after)
        
        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            with open(output, 'w') as f:
                json.dump(changes, f, indent=2)
            click.echo(f"Changes saved to {output}")
        else:
            click.echo(json.dumps(changes, indent=2))
            
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@github_cli.command()
@click.option("--before", required=True, help="Git ref to compare from (e.g., origin/main)")
@click.option("--after", required=True, help="Git ref to compare to (e.g., HEAD)")
@click.option("--output", type=click.Path(), help="Output JSON file for analysis")
@click.option("--explain", is_flag=True, help="Generate LLM explanations")
def analyze_pr(before: str, after: str, output: Optional[str], explain: bool):
    """Analyze semantic changes in a PR."""
    try:
        analysis = analyze_pr_changes(before, after, explain)
        
        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            with open(output, 'w') as f:
                json.dump(analysis, f, indent=2)
            click.echo(f"Analysis saved to {output}")
        else:
            click.echo(json.dumps(analysis, indent=2))
            
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@github_cli.command()
@click.option("--analysis", required=True, type=click.Path(exists=True), 
              help="Analysis JSON file")
@click.option("--output", type=click.Path(), help="Output markdown file")
def generate_pr_report(analysis: str, output: Optional[str]):
    """Generate a markdown report from PR analysis."""
    try:
        with open(analysis, 'r') as f:
            analysis_data = json.load(f)
        
        report = generate_pr_comment(analysis_data)
        
        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            with open(output, 'w') as f:
                f.write(report)
            click.echo(f"Report saved to {output}")
        else:
            click.echo(report)
            
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


if __name__ == "__main__":
    github_cli()
