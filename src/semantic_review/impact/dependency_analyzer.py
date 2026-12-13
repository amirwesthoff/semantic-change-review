"""Dependency analysis module for Milestone 2."""

from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, field
from rdflib import Graph, URIRef, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import DCTERMS


@dataclass
class Dependency:
    """Represents a dependency relationship between concepts."""
    
    source: str
    target: str
    dependency_type: str
    weight: float = 1.0
    description: str = ""
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "source": self.source,
            "target": self.target,
            "type": self.dependency_type,
            "weight": self.weight,
            "description": self.description
        }


@dataclass
class DependencyGraph:
    """Represents the complete dependency graph."""
    
    concepts: Set[str] = field(default_factory=set)
    dependencies: List[Dependency] = field(default_factory=list)
    impact_graph: Dict[str, Set[str]] = field(default_factory=dict)
    dependents_graph: Dict[str, Set[str]] = field(default_factory=dict)
    
    def add_dependency(self, source: str, target: str, dep_type: str, 
                      weight: float = 1.0, description: str = ""):
        """Add a dependency to the graph."""
        self.concepts.add(source)
        self.concepts.add(target)
        self.dependencies.append(
            Dependency(source, target, dep_type, weight, description)
        )
        
        # Build impact graph (source -> target mappings)
        if source not in self.impact_graph:
            self.impact_graph[source] = set()
        self.impact_graph[source].add(target)
        
        # Build dependents graph (target -> source mappings)
        if target not in self.dependents_graph:
            self.dependents_graph[target] = set()
        self.dependents_graph[target].add(source)
    
    def get_dependencies(self, concept: str) -> Set[str]:
        """Get direct dependencies of a concept."""
        return self.impact_graph.get(concept, set())
    
    def get_dependents(self, concept: str) -> Set[str]:
        """Get concepts that depend on this one."""
        return self.dependents_graph.get(concept, set())
    
    def get_transitive_dependencies(self, concept: str) -> Set[str]:
        """Get all transitive dependencies (all concepts this one depends on)."""
        visited = set()
        to_visit = {concept}
        
        while to_visit:
            current = to_visit.pop()
            if current in visited:
                continue
            visited.add(current)
            
            deps = self.get_dependencies(current)
            to_visit.update(deps - visited)
        
        visited.discard(concept)
        return visited
    
    def get_transitive_dependents(self, concept: str) -> Set[str]:
        """Get all transitive dependents (all concepts that depend on this one)."""
        visited = set()
        to_visit = {concept}
        
        while to_visit:
            current = to_visit.pop()
            if current in visited:
                continue
            visited.add(current)
            
            dependents = self.get_dependents(current)
            to_visit.update(dependents - visited)
        
        visited.discard(concept)
        return visited


class DependencyAnalyzer:
    """Analyzes semantic dependencies between ontology concepts."""
    
    # Namespace for semantic review properties
    SR = Namespace("http://example.org/semantic-review/")
    
    def __init__(self):
        """Initialize the analyzer."""
        pass
    
    def analyze_dependencies(self, graph: Graph) -> DependencyGraph:
        """Analyze dependencies in an RDF graph.
        
        Args:
            graph: RDF graph to analyze
            
        Returns:
            DependencyGraph object with all discovered dependencies
        """
        dep_graph = DependencyGraph()
        
        # Analyze explicit dependency relationships
        self._analyze_explicit_dependencies(graph, dep_graph)
        
        # Analyze class hierarchy dependencies
        self._analyze_class_hierarchy(graph, dep_graph)
        
        # Analyze property domain/range dependencies
        self._analyze_property_dependencies(graph, dep_graph)
        
        # Analyze SHACL shape dependencies
        self._analyze_shape_dependencies(graph, dep_graph)
        
        # Analyze SKOS concept scheme dependencies
        self._analyze_skos_dependencies(graph, dep_graph)
        
        return dep_graph
    
    def _analyze_explicit_dependencies(self, graph: Graph, dep_graph: DependencyGraph):
        """Analyze explicitly declared dependencies via sr:dependsOn."""
        for subj, obj in graph.subject_objects(self.SR.dependsOn):
            source = str(subj)
            target = str(obj)
            reason = None
            
            # Look for sr:dependencyReason
            for _, p, o in graph.triples((subj, self.SR.dependencyReason, None)):
                reason = str(o) if isinstance(o, Literal) else None
            
            dep_graph.add_dependency(
                source, target, "explicit",
                weight=1.0,
                description=reason or "Explicitly declared dependency"
            )
    
    def _analyze_class_hierarchy(self, graph: Graph, dep_graph: DependencyGraph):
        """Analyze dependencies from class hierarchies (rdfs:subClassOf)."""
        for subj, obj in graph.subject_objects(RDFS.subClassOf):
            source = str(subj)
            target = str(obj)
            
            if isinstance(obj, URIRef) and str(obj) != str(RDFS.Resource):
                dep_graph.add_dependency(
                    source, target, "subclass",
                    weight=0.8,
                    description="Subclass relationship"
                )
    
    def _analyze_property_dependencies(self, graph: Graph, dep_graph: DependencyGraph):
        """Analyze dependencies from property domain/range."""
        for prop in graph.subjects(RDF.type, RDF.Property):
            prop_str = str(prop)
            
            # Domain dependencies
            for domain in graph.objects(prop, RDFS.domain):
                domain_str = str(domain)
                dep_graph.add_dependency(
                    domain_str, prop_str, "property_domain",
                    weight=0.6,
                    description="Uses property in domain"
                )
            
            # Range dependencies
            for range_obj in graph.objects(prop, RDFS.range):
                range_str = str(range_obj)
                dep_graph.add_dependency(
                    prop_str, range_str, "property_range",
                    weight=0.6,
                    description="Property has range"
                )
        
        # Also check OWL object properties
        for prop in graph.subjects(RDF.type, OWL.ObjectProperty):
            prop_str = str(prop)
            
            for domain in graph.objects(prop, RDFS.domain):
                domain_str = str(domain)
                dep_graph.add_dependency(
                    domain_str, prop_str, "property_domain",
                    weight=0.6,
                    description="Uses property in domain"
                )
            
            for range_obj in graph.objects(prop, RDFS.range):
                range_str = str(range_obj)
                dep_graph.add_dependency(
                    prop_str, range_str, "property_range",
                    weight=0.6,
                    description="Property has range"
                )
    
    def _analyze_shape_dependencies(self, graph: Graph, dep_graph: DependencyGraph):
        """Analyze dependencies from SHACL shapes."""
        SHACL = Namespace("http://www.w3.org/ns/shacl#")
        
        for shape in graph.subjects(RDF.type, SHACL.NodeShape):
            shape_str = str(shape)
            
            # sh:targetClass dependencies
            for target in graph.objects(shape, SHACL.targetClass):
                target_str = str(target)
                dep_graph.add_dependency(
                    target_str, shape_str, "shape_target",
                    weight=0.7,
                    description="Validated by SHACL shape"
                )
            
            # Property shapes (sh:property)
            for prop_shape in graph.objects(shape, SHACL.property):
                for path in graph.objects(prop_shape, SHACL.path):
                    path_str = str(path)
                    dep_graph.add_dependency(
                        shape_str, path_str, "shape_property",
                        weight=0.5,
                        description="Shape constrains property"
                    )
    
    def _analyze_skos_dependencies(self, graph: Graph, dep_graph: DependencyGraph):
        """Analyze dependencies from SKOS concept schemes."""
        SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
        
        for concept in graph.subjects(RDF.type, SKOS.Concept):
            concept_str = str(concept)
            
            # Broader concept dependencies
            for broader in graph.objects(concept, SKOS.broader):
                broader_str = str(broader)
                dep_graph.add_dependency(
                    concept_str, broader_str, "skos_broader",
                    weight=0.5,
                    description="Narrower concept"
                )
            
            # Scheme membership
            for scheme in graph.objects(concept, SKOS.inScheme):
                scheme_str = str(scheme)
                dep_graph.add_dependency(
                    concept_str, scheme_str, "skos_scheme",
                    weight=0.4,
                    description="Member of concept scheme"
                )
    
    def analyze_impact(self, dep_graph: DependencyGraph, 
                      changed_concepts: Set[str]) -> Dict[str, Set[str]]:
        """Analyze the impact of changes to a set of concepts.
        
        Args:
            dep_graph: The dependency graph
            changed_concepts: Set of concepts that have changed
            
        Returns:
            Dictionary mapping changed concepts to their affected dependents
        """
        impact = {}
        
        for concept in changed_concepts:
            # Get concepts that depend ON this concept (affected by this change)
            # These are the dependents, not the dependencies
            affected = dep_graph.get_transitive_dependents(concept)
            if affected:
                impact[concept] = affected
        
        return impact
    
    def find_circular_dependencies(self, dep_graph: DependencyGraph) -> List[List[str]]:
        """Find circular dependencies in the graph.
        
        Args:
            dep_graph: The dependency graph
            
        Returns:
            List of dependency cycles (each cycle is a list of concepts)
        """
        cycles = []
        visited = set()
        rec_stack = set()
        path = []
        
        def dfs(concept: str):
            visited.add(concept)
            rec_stack.add(concept)
            path.append(concept)
            
            for neighbor in dep_graph.get_dependencies(concept):
                if neighbor not in visited:
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Found a cycle
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    cycles.append(cycle)
            
            path.pop()
            rec_stack.discard(concept)
        
        for concept in dep_graph.concepts:
            if concept not in visited:
                dfs(concept)
        
        return cycles
