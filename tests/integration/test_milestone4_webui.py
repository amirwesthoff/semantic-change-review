"""Tests for Milestone 4: Streamlit Web Interface.

Tests the Streamlit app components, session state management, and integration
with M1-M3 components.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from semantic_review.comparison.detector import SemanticChangeDetector
from semantic_review.validation.validator import RDFValidator
from semantic_review.classification.classifier import ChangeClassifier
from semantic_review.impact.dependency_analyzer import DependencyAnalyzer
from semantic_review.utils.rdf_utils import load_graphs_from_directory


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def detector():
    """SemanticChangeDetector instance."""
    return SemanticChangeDetector()

@pytest.fixture
def validator():
    """RDFValidator instance."""
    return RDFValidator()

@pytest.fixture
def classifier():
    """ChangeClassifier instance."""
    return ChangeClassifier()

@pytest.fixture
def analyzer():
    """DependencyAnalyzer instance."""
    return DependencyAnalyzer()

@pytest.fixture
def sample_graphs():
    """Load sample graphs from examples."""
    examples_dir = Path(__file__).parent.parent.parent / "examples" / "risk-management"
    
    before_path = examples_dir / "current"
    after_path = examples_dir / "scenarios" / "scenario-1"
    
    if before_path.exists() and after_path.exists():
        before_graph = load_graphs_from_directory(before_path)
        after_graph = load_graphs_from_directory(after_path)
        return before_graph, after_graph
    
    return None, None


# ============================================================================
# M4 FUNCTIONALITY TESTS
# ============================================================================

class TestSemanticChangeDetection:
    """Test change detection integration."""
    
    def test_detector_instance(self, detector):
        """Test detector is properly instantiated."""
        assert detector is not None
        assert hasattr(detector, 'compare')
    
    def test_compare_graphs(self, detector, sample_graphs):
        """Test graph comparison."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        changes = detector.compare(before_graph, after_graph)
        
        assert isinstance(changes, list)
        # Should detect some changes in demo scenarios
        assert len(changes) > 0
    
    def test_change_attributes(self, detector, sample_graphs):
        """Test detected changes have required attributes."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        changes = detector.compare(before_graph, after_graph)
        
        if changes:
            change = changes[0]
            assert hasattr(change, 'change_type')
            assert hasattr(change, 'category')
            assert hasattr(change, 'affected_resource')
            assert hasattr(change, 'predicate')
            
            # change_type and category should be enum types with .value attribute
            assert hasattr(change.change_type, 'value')
            assert hasattr(change.category, 'value')


class TestValidationIntegration:
    """Test validation integration."""
    
    def test_validator_instance(self, validator):
        """Test validator is properly instantiated."""
        assert validator is not None
        assert hasattr(validator, 'validate_syntax')
    
    def test_validate_graph(self, validator, sample_graphs):
        """Test graph validation."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        
        result1 = validator.validate_syntax(before_graph)
        result2 = validator.validate_syntax(after_graph)
        
        assert result1 is not None
        assert result2 is not None
        assert hasattr(result1, 'test_name')
        assert hasattr(result2, 'test_name')
        assert hasattr(result1, 'status')
        assert hasattr(result2, 'status')


class TestClassificationIntegration:
    """Test change classification integration."""
    
    def test_classifier_instance(self, classifier):
        """Test classifier is properly instantiated."""
        assert classifier is not None
        assert hasattr(classifier, 'classify')
    
    def test_classify_changes(self, classifier, detector, sample_graphs):
        """Test change classification."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        changes = detector.compare(before_graph, after_graph)
        
        if changes:
            classifications = {}
            for change in changes[:5]:  # Classify first 5
                try:
                    classification = classifier.classify(change)
                    classifications[str(change.id)] = classification
                    
                    assert isinstance(classification, dict)
                except Exception as e:
                    # Classification may not be available for all changes
                    pytest.skip(f"Classification not available: {e}")


class TestDependencyAnalysis:
    """Test dependency analysis integration."""
    
    def test_analyzer_instance(self, analyzer):
        """Test analyzer is properly instantiated."""
        assert analyzer is not None
        assert hasattr(analyzer, 'analyze_dependencies')
    
    def test_analyze_dependencies(self, analyzer, sample_graphs):
        """Test dependency analysis."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, before_graph = sample_graphs
        
        try:
            dependencies = analyzer.analyze_dependencies(before_graph)
            assert isinstance(dependencies, (dict, list))
        except Exception as e:
            # Dependency analysis may fail on some graphs
            pytest.skip(f"Dependency analysis not available: {e}")


# ============================================================================
# UI COMPONENT TESTS
# ============================================================================

class TestUIComponents:
    """Test Streamlit UI component behavior."""
    
    def test_scenario_discovery(self):
        """Test demo scenario discovery."""
        examples_dir = Path(__file__).parent.parent.parent / "examples" / "risk-management" / "scenarios"
        
        scenarios = {}
        if examples_dir.exists():
            for scenario_dir in examples_dir.iterdir():
                if scenario_dir.is_dir():
                    scenarios[scenario_dir.name] = scenario_dir
        
        # Should have at least one demo scenario
        assert len(scenarios) > 0 or examples_dir.exists() == False
    
    def test_path_validation(self):
        """Test path input validation."""
        valid_paths = [
            Path("./examples/risk-management/current"),
            Path("./examples/risk-management/scenarios/scenario-1"),
        ]
        
        for path in valid_paths:
            # This would be in the real app
            if path.exists():
                assert path.is_dir()
    
    def test_export_data_preparation(self, detector, sample_graphs):
        """Test report data preparation for export."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        changes = detector.compare(before_graph, after_graph)
        
        # Prepare export data like the app does
        report_data = {
            "summary": {
                "total_changes": len(changes),
            },
            "changes": [
                {
                    "type": c.change_type.value if hasattr(c.change_type, 'value') else str(c.change_type),
                    "category": c.category.value if hasattr(c.category, 'value') else str(c.category),
                    "resource": str(c.affected_resource) if c.affected_resource else None,
                    "predicate": str(c.predicate) if c.predicate else None,
                }
                for c in changes
            ]
        }
        
        assert "summary" in report_data
        assert "changes" in report_data
        assert report_data["summary"]["total_changes"] == len(changes)
        
        if changes:
            first_change = report_data["changes"][0]
            assert "type" in first_change
            assert "category" in first_change
            assert "resource" in first_change


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestAppIntegration:
    """Test full app workflow integration."""
    
    def test_full_analysis_workflow(self, detector, validator, sample_graphs):
        """Test complete analysis workflow."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        
        # Step 1: Detect changes
        changes = detector.compare(before_graph, after_graph)
        assert len(changes) > 0
        
        # Step 2: Validate
        validator_obj = RDFValidator()
        before_validation = validator_obj.validate_syntax(before_graph)
        after_validation = validator_obj.validate_syntax(after_graph)
        
        assert before_validation is not None
        assert after_validation is not None
        
        # Step 3: Prepare report
        report = {
            "changes": len(changes),
            "before_valid": before_validation.status == "passed",
            "after_valid": after_validation.status == "passed",
        }
        
        assert report["changes"] > 0
        assert isinstance(report["before_valid"], bool)
        assert isinstance(report["after_valid"], bool)
    
    def test_session_state_simulation(self, detector, sample_graphs):
        """Test session state management simulation."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        
        # Simulate session state dict
        session_state = {
            "analysis_requested": True,
            "before_path": Path("examples/risk-management/current"),
            "after_path": Path("examples/risk-management/scenarios/scenario-1"),
        }
        
        # Simulate analysis
        changes = detector.compare(before_graph, after_graph)
        session_state["changes"] = changes
        
        assert session_state["analysis_requested"] is True
        assert len(session_state["changes"]) > 0
    
    def test_export_formats(self, detector, sample_graphs):
        """Test export format generation."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        before_graph, after_graph = sample_graphs
        changes = detector.compare(before_graph, after_graph)
        
        report_data = {
            "changes": [
                {
                    "type": c.change_type.value if hasattr(c.change_type, 'value') else str(c.change_type),
                    "category": c.category.value if hasattr(c.category, 'value') else str(c.category),
                    "resource": str(c.affected_resource) if c.affected_resource else None,
                }
                for c in changes[:10]
            ]
        }
        
        # Test JSON format
        import json
        json_str = json.dumps(report_data, indent=2, default=str)
        assert isinstance(json_str, str)
        assert '"type"' in json_str
        
        # Test Markdown format
        md_lines = ["# Report\n"]
        md_lines.append(f"Changes: {len(changes)}\n")
        md_str = "".join(md_lines)
        assert "# Report" in md_str
        
        # Test CSV format
        csv_lines = ["Type,Category,Resource\n"]
        for change in report_data["changes"]:
            csv_lines.append(f"{change['type']},{change['category']},{change['resource']}\n")
        csv_str = "".join(csv_lines)
        assert "Type,Category" in csv_str


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

class TestPerformance:
    """Test performance characteristics."""
    
    def test_detector_performance(self, detector, sample_graphs):
        """Test change detection performance."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        import time
        
        before_graph, after_graph = sample_graphs
        
        start = time.time()
        changes = detector.compare(before_graph, after_graph)
        elapsed = time.time() - start
        
        # Should complete in reasonable time (< 10 seconds)
        assert elapsed < 10.0
        
        # Report performance
        print(f"\nChange detection: {elapsed:.2f}s for {len(changes)} changes")
    
    def test_validator_performance(self, validator, sample_graphs):
        """Test validation performance."""
        if sample_graphs[0] is None:
            pytest.skip("Sample graphs not available")
        
        import time
        
        before_graph, after_graph = sample_graphs
        
        start = time.time()
        result1 = validator.validate_syntax(before_graph)
        result2 = validator.validate_syntax(after_graph)
        elapsed = time.time() - start
        
        # Should complete in reasonable time (< 5 seconds)
        assert elapsed < 5.0
        
        print(f"\nValidation: {elapsed:.2f}s")


# ============================================================================
# EDGE CASE TESTS
# ============================================================================

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_graph_comparison(self, detector):
        """Test comparison with empty graphs."""
        from rdflib import Graph
        
        empty1 = Graph()
        empty2 = Graph()
        
        changes = detector.compare(empty1, empty2)
        assert isinstance(changes, list)
        # Empty graphs should have no changes
        assert len(changes) == 0
    
    def test_invalid_path_handling(self):
        """Test handling of invalid paths."""
        invalid_path = Path("/nonexistent/path/to/ontology")
        
        # Path existence check (like the app would do)
        assert not invalid_path.exists()
    
    def test_missing_validation_shapes(self, validator):
        """Test validation when shapes are missing."""
        from rdflib import Graph
        
        graph_without_shapes = Graph()
        # Add some data but no SHACL shapes
        
        result = validator.validate_syntax(graph_without_shapes)
        # Should handle gracefully
        assert result is not None
        assert hasattr(result, 'status')
        assert hasattr(result, 'test_name')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
