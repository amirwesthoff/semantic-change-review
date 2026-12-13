"""Unit tests for RDF utilities."""

import pytest
from pathlib import Path
from rdflib import Graph, URIRef, Literal, Namespace
from semantic_review.utils import (
    load_graph,
    load_graphs_from_directory,
    normalize_term,
    get_classes_and_properties,
)


@pytest.fixture
def test_data_dir():
    """Return path to test data directory."""
    return Path(__file__).parent.parent / "examples" / "risk-management" / "current"


def test_load_graph(test_data_dir):
    """Test loading an RDF graph."""
    ontology_path = test_data_dir / "ontology.ttl"
    
    if not ontology_path.exists():
        pytest.skip("Test data not found")
    
    graph = load_graph(ontology_path)
    assert len(graph) > 0, "Graph should contain triples"


def test_load_graphs_from_directory(test_data_dir):
    """Test loading and merging multiple graphs."""
    if not test_data_dir.exists():
        pytest.skip("Test data directory not found")
    
    graph = load_graphs_from_directory(test_data_dir)
    assert len(graph) > 0, "Merged graph should contain triples"


def test_normalize_term():
    """Test RDF term normalization."""
    uri = URIRef("http://example.org/test")
    normalized = normalize_term(uri)
    assert normalized == "<http://example.org/test>"
    
    lit = Literal("test value")
    normalized = normalize_term(lit)
    assert 'test value' in normalized
    
    lit_typed = Literal("5", datatype=URIRef("http://www.w3.org/2001/XMLSchema#integer"))
    normalized = normalize_term(lit_typed)
    assert 'XMLSchema#integer' in normalized


def test_get_classes_and_properties(test_data_dir):
    """Test extraction of classes and properties."""
    ontology_path = test_data_dir / "ontology.ttl"
    
    if not ontology_path.exists():
        pytest.skip("Test data not found")
    
    graph = load_graph(ontology_path)
    classes, properties = get_classes_and_properties(graph)
    
    assert len(classes) > 0, "Should find OWL classes"
    assert len(properties) > 0, "Should find properties"
