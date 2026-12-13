"""RDF utility functions for parsing, graph operations and canonicalization."""

from typing import Set, Dict, List, Tuple, Optional
from rdflib import Graph, URIRef, Namespace, Literal, BNode
from rdflib.graph import ConjunctiveGraph
from pathlib import Path
import hashlib


def load_graph(file_path: str | Path) -> Graph:
    """Load an RDF graph from a file.
    
    Args:
        file_path: Path to RDF file (Turtle, RDF/XML, N-Triples, etc.)
        
    Returns:
        Loaded RDFLib Graph
        
    Raises:
        FileNotFoundError: If file does not exist
        Exception: If parsing fails
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"RDF file not found: {file_path}")
    
    graph = Graph()
    try:
        # Detect format from extension
        fmt = None
        if file_path.suffix.lower() == ".ttl":
            fmt = "turtle"
        elif file_path.suffix.lower() in [".xml", ".rdf"]:
            fmt = "xml"
        elif file_path.suffix.lower() == ".nt":
            fmt = "nt"
        elif file_path.suffix.lower() == ".n3":
            fmt = "n3"
        
        graph.parse(str(file_path), format=fmt)
        return graph
    except Exception as e:
        raise Exception(f"Failed to parse RDF file {file_path}: {e}")


def merge_graphs(*graphs: Graph) -> Graph:
    """Merge multiple RDF graphs into a single graph.
    
    Args:
        *graphs: Variable number of RDFLib Graph objects
        
    Returns:
        Merged graph containing all triples
    """
    merged = Graph()
    for graph in graphs:
        merged += graph
    return merged


def load_graphs_from_directory(dir_path: str | Path, pattern: str = "*.ttl") -> Graph:
    """Load all RDF files from a directory and merge them.
    
    Args:
        dir_path: Directory containing RDF files
        pattern: File pattern to match (default "*.ttl")
        
    Returns:
        Merged graph from all matching files
    """
    dir_path = Path(dir_path)
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {dir_path}")
    
    graphs = []
    for file in sorted(dir_path.glob(pattern)):
        if file.is_file():
            graphs.append(load_graph(file))
    
    return merge_graphs(*graphs) if graphs else Graph()


def get_blank_node_signature(graph: Graph, bnode: BNode) -> str:
    """Generate a signature for a blank node based on its structure.
    
    This helps match blank nodes across different RDF serializations
    by computing a canonical signature based on:
    - Outgoing properties and their values
    - Property types
    - Connected node types
    
    Args:
        graph: The RDF graph
        bnode: The blank node
        
    Returns:
        A canonical signature string
    """
    signatures = []
    
    # Get all triples where bnode is the subject
    for predicate, obj in graph.predicate_objects(bnode):
        if isinstance(obj, BNode):
            # Recursively hash connected blank nodes
            obj_sig = get_blank_node_signature(graph, obj)
        else:
            obj_sig = str(obj)
        
        sig = f"{str(predicate)}:{obj_sig}"
        signatures.append(sig)
    
    # Sort for consistency
    signatures.sort()
    combined = "|".join(signatures)
    return hashlib.sha256(combined.encode()).hexdigest()


def find_blank_node_matches(
    graph1: Graph, 
    graph2: Graph,
    bnode1: BNode
) -> Optional[BNode]:
    """Find matching blank node in graph2 that corresponds to bnode1 in graph1.
    
    Uses structural signatures to match blank nodes rather than relying on
    unstable identifiers.
    
    Args:
        graph1: First graph
        graph2: Second graph
        bnode1: Blank node from graph1
        
    Returns:
        Matching BNode from graph2, or None if no match found
    """
    target_sig = get_blank_node_signature(graph1, bnode1)
    
    for bnode2 in graph2.subjects(predicate=None):
        if isinstance(bnode2, BNode):
            if get_blank_node_signature(graph2, bnode2) == target_sig:
                return bnode2
    
    return None


def normalize_term(term: URIRef | Literal | BNode) -> str:
    """Convert an RDF term to a normalized string representation.
    
    Args:
        term: RDF term (URIRef, Literal, or BNode)
        
    Returns:
        Normalized string representation
    """
    if isinstance(term, Literal):
        # Include datatype and language tag for literals
        if term.datatype:
            return f'"{term}"^^<{term.datatype}>'
        elif term.language:
            return f'"{term}"@{term.language}'
        return f'"{term}"'
    elif isinstance(term, URIRef):
        return f"<{term}>"
    elif isinstance(term, BNode):
        return f"_:{term}"
    else:
        return str(term)


def get_triple_patterns(graph: Graph, subject_type: Optional[type] = None) -> Set[Tuple[str, str, str]]:
    """Get normalized patterns of all triples in graph.
    
    Args:
        graph: RDF graph
        subject_type: Optionally filter by subject type (URIRef, BNode, Literal)
        
    Returns:
        Set of normalized triple patterns (subject_pattern, predicate, object_pattern)
    """
    patterns = set()
    
    for s, p, o in graph:
        if subject_type and not isinstance(s, subject_type):
            continue
        
        # Create patterns: use types instead of full URIs
        s_pattern = type(s).__name__
        p_pattern = str(p)
        o_pattern = type(o).__name__
        
        patterns.add((s_pattern, p_pattern, o_pattern))
    
    return patterns


def get_named_resources(graph: Graph) -> Dict[URIRef, List[Tuple]]:
    """Get all named resources (URIs) and their properties.
    
    Args:
        graph: RDF graph
        
    Returns:
        Dictionary mapping URIRef to list of property tuples (predicate, object)
    """
    resources = {}
    
    for subject in graph.subjects():
        if isinstance(subject, URIRef):
            if subject not in resources:
                resources[subject] = []
            
            for predicate, obj in graph.predicate_objects(subject):
                resources[subject].append((predicate, obj))
    
    return resources


def terms_equivalent(term1: URIRef | Literal, term2: URIRef | Literal) -> bool:
    """Check if two RDF terms are semantically equivalent.
    
    Args:
        term1: First RDF term
        term2: Second RDF term
        
    Returns:
        True if terms are equivalent
    """
    if isinstance(term1, Literal) and isinstance(term2, Literal):
        return (
            str(term1) == str(term2) and
            term1.datatype == term2.datatype and
            term1.language == term2.language
        )
    
    return term1 == term2


def get_classes_and_properties(graph: Graph) -> Tuple[Set[URIRef], Set[URIRef]]:
    """Extract all class and property definitions from an ontology.
    
    Args:
        graph: RDF graph (ontology)
        
    Returns:
        Tuple of (classes_set, properties_set)
    """
    from rdflib.namespace import RDF, RDFS, OWL
    
    classes = set()
    properties = set()
    
    # Find OWL classes
    for subject in graph.subjects(RDF.type, OWL.Class):
        classes.add(subject)
    
    # Find properties
    for subject in graph.subjects(RDF.type, OWL.ObjectProperty):
        properties.add(subject)
    
    for subject in graph.subjects(RDF.type, OWL.DatatypeProperty):
        properties.add(subject)
    
    for subject in graph.subjects(RDF.type, RDF.Property):
        if subject not in classes:
            properties.add(subject)
    
    return classes, properties
