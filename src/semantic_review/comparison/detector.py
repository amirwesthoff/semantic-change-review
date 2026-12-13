"""Semantic change detection - RDF-aware comparison of ontologies and shapes."""

from typing import List, Dict, Set, Tuple, Optional
from dataclasses import dataclass, field
from rdflib import Graph, URIRef, Literal, BNode
from rdflib.namespace import RDF, RDFS, OWL, SKOS
from enum import Enum
from semantic_review.utils import (
    get_classes_and_properties,
    normalize_term,
    get_named_resources,
    find_blank_node_matches,
    get_blank_node_signature,
)


class ChangeType(str, Enum):
    """Types of detected changes."""
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    FORMATTING_ONLY = "formatting_only"


class ChangeCategory(str, Enum):
    """Categories for classifying changes."""
    EDITORIAL = "editorial"
    ADDITIVE = "additive"
    STRUCTURAL = "structural"
    CONSTRAINT_RELAXATION = "constraint_relaxation"
    CONSTRAINT_TIGHTENING = "constraint_tightening"
    POTENTIALLY_BREAKING = "potentially_breaking"
    DEPRECATION = "deprecation"
    REMOVAL = "removal"
    UNCLASSIFIED = "unclassified"


@dataclass
class SemanticChange:
    """Represents a detected semantic change."""
    
    id: str
    change_type: ChangeType
    category: ChangeCategory
    affected_resource: Optional[URIRef] = None
    affected_resource_label: Optional[str] = None
    previous_value: Optional[str] = None
    proposed_value: Optional[str] = None
    predicate: Optional[URIRef] = None
    evidence: List[Dict] = field(default_factory=list)
    technical_explanation: str = ""
    compatibility_implications: List[str] = field(default_factory=list)
    requires_investigation: bool = False
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation."""
        return {
            "id": self.id,
            "change_type": self.change_type.value,
            "category": self.category.value,
            "affected_resource": str(self.affected_resource) if self.affected_resource else None,
            "affected_resource_label": self.affected_resource_label,
            "previous_value": self.previous_value,
            "proposed_value": self.proposed_value,
            "predicate": str(self.predicate) if self.predicate else None,
            "technical_explanation": self.technical_explanation,
            "compatibility_implications": self.compatibility_implications,
            "requires_investigation": self.requires_investigation,
        }


class SemanticChangeDetector:
    """Detects semantic changes between two RDF graphs."""
    
    def __init__(self):
        self.changes: List[SemanticChange] = []
        self.change_counter = 0
    
    def _next_id(self) -> str:
        """Generate next change ID."""
        self.change_counter += 1
        return f"change-{self.change_counter:04d}"
    
    def _get_resource_label(self, graph: Graph, resource: URIRef) -> Optional[str]:
        """Get rdfs:label or skos:prefLabel for a resource."""
        for label_pred in [RDFS.label, SKOS.prefLabel]:
            for obj in graph.objects(resource, label_pred):
                if isinstance(obj, Literal):
                    return str(obj)
        return None
    
    def compare(self, current: Graph, proposed: Graph) -> List[SemanticChange]:
        """Compare two RDF graphs and detect semantic changes.
        
        Args:
            current: Current/baseline RDF graph
            proposed: Proposed/changed RDF graph
            
        Returns:
            List of detected semantic changes
        """
        self.changes = []
        self.change_counter = 0
        
        # Analyze triple-level changes
        self._detect_triple_level_changes(current, proposed)
        
        # Analyze class changes (OWL/RDF)
        self._detect_class_changes(current, proposed)
        
        # Analyze property changes
        self._detect_property_changes(current, proposed)
        
        # Analyze SHACL shape changes
        self._detect_shape_changes(current, proposed)
        
        # Analyze SKOS vocabulary changes
        self._detect_vocabulary_changes(current, proposed)
        
        return self.changes
    
    def _detect_triple_level_changes(self, current: Graph, proposed: Graph) -> None:
        """Detect added and removed triples."""
        current_triples = set(current)
        proposed_triples = set(proposed)
        
        # Triples only in proposed version (added)
        for s, p, o in proposed_triples - current_triples:
            if isinstance(s, URIRef):
                self._record_addition(s, p, o, current, proposed)
        
        # Triples only in current version (removed)
        for s, p, o in current_triples - proposed_triples:
            if isinstance(s, URIRef):
                self._record_removal(s, p, o, current, proposed)
    
    def _record_addition(
        self, subject: URIRef, predicate: URIRef, obj,
        current: Graph, proposed: Graph
    ) -> None:
        """Record an added triple."""
        change = SemanticChange(
            id=self._next_id(),
            change_type=ChangeType.ADDED,
            category=ChangeCategory.ADDITIVE,
            affected_resource=subject,
            affected_resource_label=self._get_resource_label(proposed, subject),
            proposed_value=normalize_term(obj),
            predicate=predicate,
            technical_explanation=f"Added triple: {subject} {predicate} {normalize_term(obj)}",
        )
        
        # Determine if this is potentially breaking
        if predicate == RDFS.subClassOf or predicate == RDFS.subPropertyOf:
            change.category = ChangeCategory.STRUCTURAL
            change.compatibility_implications.append(
                "Class/property hierarchy changed - may affect reasoning and inferences"
            )
            change.requires_investigation = True
        
        self.changes.append(change)
    
    def _record_removal(
        self, subject: URIRef, predicate: URIRef, obj,
        current: Graph, proposed: Graph
    ) -> None:
        """Record a removed triple."""
        change = SemanticChange(
            id=self._next_id(),
            change_type=ChangeType.REMOVED,
            category=ChangeCategory.REMOVAL,
            affected_resource=subject,
            affected_resource_label=self._get_resource_label(current, subject),
            previous_value=normalize_term(obj),
            predicate=predicate,
            technical_explanation=f"Removed triple: {subject} {predicate} {normalize_term(obj)}",
            requires_investigation=True,
        )
        
        # Assess impact
        if predicate in [RDFS.subClassOf, RDFS.subPropertyOf]:
            change.category = ChangeCategory.POTENTIALLY_BREAKING
            change.compatibility_implications.append(
                "Class/property hierarchy removed - may break dependent systems"
            )
        elif predicate == RDF.type and obj == OWL.Class:
            change.category = ChangeCategory.POTENTIALLY_BREAKING
            change.compatibility_implications.append("Class definition removed")
        elif predicate == RDFS.range or predicate == RDFS.domain:
            change.category = ChangeCategory.CONSTRAINT_RELAXATION
            change.compatibility_implications.append(
                "Property constraint removed - existing data may become invalid"
            )
        
        self.changes.append(change)
    
    def _detect_class_changes(self, current: Graph, proposed: Graph) -> None:
        """Detect changes in OWL class definitions."""
        current_classes, _ = get_classes_and_properties(current)
        proposed_classes, _ = get_classes_and_properties(proposed)
        
        # New classes
        for cls in proposed_classes - current_classes:
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.ADDED,
                category=ChangeCategory.ADDITIVE,
                affected_resource=cls,
                affected_resource_label=self._get_resource_label(proposed, cls),
                technical_explanation=f"New class definition: {cls}",
            )
            self.changes.append(change)
        
        # Removed classes
        for cls in current_classes - proposed_classes:
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.REMOVED,
                category=ChangeCategory.REMOVAL,
                affected_resource=cls,
                affected_resource_label=self._get_resource_label(current, cls),
                technical_explanation=f"Class definition removed: {cls}",
                requires_investigation=True,
            )
            change.compatibility_implications.append("Class no longer defined")
            self.changes.append(change)
        
        # Modified classes - check subclass relationships
        for cls in current_classes & proposed_classes:
            self._detect_subclass_changes(cls, current, proposed)
    
    def _detect_subclass_changes(self, cls: URIRef, current: Graph, proposed: Graph) -> None:
        """Detect changes in subclass relationships."""
        current_superclasses = set(current.objects(cls, RDFS.subClassOf))
        proposed_superclasses = set(proposed.objects(cls, RDFS.subClassOf))
        
        # Added superclasses
        for superclass in proposed_superclasses - current_superclasses:
            if isinstance(superclass, URIRef):
                change = SemanticChange(
                    id=self._next_id(),
                    change_type=ChangeType.MODIFIED,
                    category=ChangeCategory.STRUCTURAL,
                    affected_resource=cls,
                    affected_resource_label=self._get_resource_label(proposed, cls),
                    proposed_value=str(superclass),
                    technical_explanation=f"Added superclass: {superclass}",
                    requires_investigation=True,
                )
                change.compatibility_implications.append(
                    "New parent class may introduce additional constraints"
                )
                self.changes.append(change)
        
        # Removed superclasses
        for superclass in current_superclasses - proposed_superclasses:
            if isinstance(superclass, URIRef):
                change = SemanticChange(
                    id=self._next_id(),
                    change_type=ChangeType.MODIFIED,
                    category=ChangeCategory.CONSTRAINT_RELAXATION,
                    affected_resource=cls,
                    affected_resource_label=self._get_resource_label(current, cls),
                    previous_value=str(superclass),
                    technical_explanation=f"Removed superclass: {superclass}",
                    requires_investigation=True,
                )
                change.compatibility_implications.append(
                    "Removed parent class may allow invalid instances"
                )
                self.changes.append(change)
    
    def _detect_property_changes(self, current: Graph, proposed: Graph) -> None:
        """Detect changes in property definitions."""
        _, current_props = get_classes_and_properties(current)
        _, proposed_props = get_classes_and_properties(proposed)
        
        # New properties
        for prop in proposed_props - current_props:
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.ADDED,
                category=ChangeCategory.ADDITIVE,
                affected_resource=prop,
                affected_resource_label=self._get_resource_label(proposed, prop),
                technical_explanation=f"New property definition: {prop}",
            )
            self.changes.append(change)
        
        # Removed properties
        for prop in current_props - proposed_props:
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.REMOVED,
                category=ChangeCategory.REMOVAL,
                affected_resource=prop,
                affected_resource_label=self._get_resource_label(current, prop),
                technical_explanation=f"Property definition removed: {prop}",
                requires_investigation=True,
            )
            change.compatibility_implications.append("Property no longer defined")
            self.changes.append(change)
        
        # Modified properties - check domain/range
        for prop in current_props & proposed_props:
            self._detect_property_constraint_changes(prop, current, proposed)
    
    def _detect_property_constraint_changes(
        self, prop: URIRef, current: Graph, proposed: Graph
    ) -> None:
        """Detect changes in property domain and range."""
        current_domains = set(current.objects(prop, RDFS.domain))
        proposed_domains = set(proposed.objects(prop, RDFS.domain))
        current_ranges = set(current.objects(prop, RDFS.range))
        proposed_ranges = set(proposed.objects(prop, RDFS.range))
        
        # Domain changes
        if current_domains != proposed_domains:
            added = proposed_domains - current_domains
            removed = current_domains - proposed_domains
            
            for domain in added:
                change = SemanticChange(
                    id=self._next_id(),
                    change_type=ChangeType.MODIFIED,
                    category=ChangeCategory.STRUCTURAL,
                    affected_resource=prop,
                    affected_resource_label=self._get_resource_label(proposed, prop),
                    proposed_value=str(domain),
                    predicate=RDFS.domain,
                    technical_explanation=f"Added domain constraint: {domain}",
                    requires_investigation=True,
                )
                self.changes.append(change)
            
            for domain in removed:
                change = SemanticChange(
                    id=self._next_id(),
                    change_type=ChangeType.MODIFIED,
                    category=ChangeCategory.CONSTRAINT_RELAXATION,
                    affected_resource=prop,
                    affected_resource_label=self._get_resource_label(current, prop),
                    previous_value=str(domain),
                    predicate=RDFS.domain,
                    technical_explanation=f"Removed domain constraint: {domain}",
                    requires_investigation=True,
                )
                self.changes.append(change)
        
        # Range changes
        if current_ranges != proposed_ranges:
            added = proposed_ranges - current_ranges
            removed = current_ranges - proposed_ranges
            
            for rng in added:
                change = SemanticChange(
                    id=self._next_id(),
                    change_type=ChangeType.MODIFIED,
                    category=ChangeCategory.STRUCTURAL,
                    affected_resource=prop,
                    affected_resource_label=self._get_resource_label(proposed, prop),
                    proposed_value=str(rng),
                    predicate=RDFS.range,
                    technical_explanation=f"Added range constraint: {rng}",
                    requires_investigation=True,
                )
                self.changes.append(change)
            
            for rng in removed:
                change = SemanticChange(
                    id=self._next_id(),
                    change_type=ChangeType.MODIFIED,
                    category=ChangeCategory.CONSTRAINT_RELAXATION,
                    affected_resource=prop,
                    affected_resource_label=self._get_resource_label(current, prop),
                    previous_value=str(rng),
                    predicate=RDFS.range,
                    technical_explanation=f"Removed range constraint: {rng}",
                    requires_investigation=True,
                )
                self.changes.append(change)
    
    def _detect_shape_changes(self, current: Graph, proposed: Graph) -> None:
        """Detect changes in SHACL shapes."""
        from rdflib.namespace import SH
        
        current_shapes = set(current.subjects(RDF.type, SH.NodeShape))
        proposed_shapes = set(proposed.subjects(RDF.type, SH.NodeShape))
        
        # New shapes
        for shape in proposed_shapes - current_shapes:
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.ADDED,
                category=ChangeCategory.ADDITIVE,
                affected_resource=shape,
                affected_resource_label=self._get_resource_label(proposed, shape),
                technical_explanation=f"New SHACL shape defined: {shape}",
            )
            self.changes.append(change)
        
        # Removed shapes
        for shape in current_shapes - proposed_shapes:
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.REMOVED,
                category=ChangeCategory.POTENTIALLY_BREAKING,
                affected_resource=shape,
                affected_resource_label=self._get_resource_label(current, shape),
                technical_explanation=f"SHACL shape removed: {shape}",
                requires_investigation=True,
            )
            change.compatibility_implications.append("Validation rules removed")
            self.changes.append(change)
    
    def _detect_vocabulary_changes(self, current: Graph, proposed: Graph) -> None:
        """Detect changes in SKOS vocabulary concepts."""
        current_concepts = set(current.subjects(RDF.type, SKOS.Concept))
        proposed_concepts = set(proposed.subjects(RDF.type, SKOS.Concept))
        
        # New concepts
        for concept in proposed_concepts - current_concepts:
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.ADDED,
                category=ChangeCategory.ADDITIVE,
                affected_resource=concept,
                affected_resource_label=self._get_resource_label(proposed, concept),
                technical_explanation=f"New SKOS concept: {concept}",
            )
            self.changes.append(change)
        
        # Removed concepts
        for concept in current_concepts - proposed_concepts:
            is_deprecated = any(proposed.objects(concept, RDF.type))  # Check if deprecated
            category = ChangeCategory.DEPRECATION if is_deprecated else ChangeCategory.REMOVAL
            
            change = SemanticChange(
                id=self._next_id(),
                change_type=ChangeType.REMOVED,
                category=category,
                affected_resource=concept,
                affected_resource_label=self._get_resource_label(current, concept),
                technical_explanation=f"SKOS concept removed: {concept}",
                requires_investigation=True,
            )
            change.compatibility_implications.append(
                "Concept no longer in vocabulary - affected data needs review"
            )
            self.changes.append(change)
        
        # Check for deprecated concepts
        for concept in current_concepts & proposed_concepts:
            current_deprecated = list(current.objects(concept, SKOS.deprecated))
            proposed_deprecated = list(proposed.objects(concept, SKOS.deprecated))
            
            if not current_deprecated and proposed_deprecated:
                change = SemanticChange(
                    id=self._next_id(),
                    change_type=ChangeType.MODIFIED,
                    category=ChangeCategory.DEPRECATION,
                    affected_resource=concept,
                    affected_resource_label=self._get_resource_label(proposed, concept),
                    technical_explanation=f"SKOS concept marked as deprecated: {concept}",
                    requires_investigation=True,
                )
                change.compatibility_implications.append(
                    "Concept deprecated but still usable - migration period recommended"
                )
                self.changes.append(change)
