"""Unit tests for validation."""

import pytest
from pathlib import Path
from rdflib import Graph
from semantic_review.validation import (
    RDFValidator,
    SHACLValidator,
    ComparisonValidator,
    ValidationResult,
    ValidationStatus,
)
from semantic_review.utils import load_graph


@pytest.fixture
def test_data_dir():
    """Return path to test data directory."""
    return Path(__file__).parent.parent / "examples" / "risk-management" / "current"


def test_rdf_syntax_validation():
    """Test RDF syntax validation."""
    # Empty graph is valid
    graph = Graph()
    validator = RDFValidator()
    result = validator.validate_syntax(graph)
    
    assert result.status == ValidationStatus.PASSED
    assert "valid" in result.description.lower()


def test_triple_count_validation():
    """Test triple count validation."""
    from rdflib import URIRef, Literal, Namespace
    
    NS = Namespace("http://example.org/test/")
    
    # Non-empty graph
    graph = Graph()
    graph.add((NS.subject, NS.predicate, NS.object))
    
    validator = RDFValidator()
    result = validator.validate_triple_count(graph)
    
    assert result.status == ValidationStatus.PASSED
    assert "1" in result.description  # Should mention triple count
    
    # Empty graph
    empty_graph = Graph()
    result = validator.validate_triple_count(empty_graph)
    assert result.status == ValidationStatus.FAILED


def test_shacl_validation_not_supported():
    """Test SHACL validation gracefully handles missing pySHACL."""
    graph = Graph()
    shapes = Graph()
    
    validator = SHACLValidator()
    conforms, results = validator.validate_with_shapes(graph, shapes)
    
    # Should not crash - either returns valid or not_supported
    assert isinstance(conforms, bool)
    assert len(results) > 0


def test_comparison_validator():
    """Test validation comparison."""
    from semantic_review.validation import ValidationResult
    
    current_results = [
        ValidationResult(
            test_name="Test1",
            status=ValidationStatus.PASSED,
            description="Passed"
        ),
        ValidationResult(
            test_name="Test2",
            status=ValidationStatus.FAILED,
            description="Failed"
        )
    ]
    
    proposed_results = [
        ValidationResult(
            test_name="Test1",
            status=ValidationStatus.PASSED,
            description="Passed"
        ),
        ValidationResult(
            test_name="Test2",
            status=ValidationStatus.PASSED,
            description="Now passing"
        )
    ]
    
    comparison = ComparisonValidator.compare_validation_results(
        current_results,
        proposed_results
    )
    
    assert "Test1" in comparison["tests_consistently_passing"]
    assert "Test2" in comparison["tests_newly_passing"]
    assert comparison["compatibility_impact"] == "compatible"


def test_validation_result_serialization():
    """Test validation result to dict."""
    result = ValidationResult(
        test_name="Test",
        status=ValidationStatus.PASSED,
        description="Description"
    )
    
    result_dict = result.to_dict()
    
    assert result_dict["test_name"] == "Test"
    assert result_dict["status"] == "passed"
    assert result_dict["description"] == "Description"
