"""Change classification module for Milestone 2."""

from typing import List, Dict, Set
from dataclasses import dataclass, field
from enum import Enum

from semantic_review.comparison.detector import SemanticChange, ChangeCategory


class ReviewClassification(str, Enum):
    """Review classification levels."""
    
    LOW_RISK = "low-risk"
    STANDARD = "standard"
    SPECIALIST = "specialist"
    BLOCKED = "blocked"


@dataclass
class ClassificationResult:
    """Result of change classification."""
    
    classification: ReviewClassification
    rationale: str
    priority: int
    requires_approval: bool = False
    affected_areas: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "classification": self.classification.value,
            "rationale": self.rationale,
            "priority": self.priority,
            "requires_approval": self.requires_approval,
            "affected_areas": self.affected_areas,
            "recommendations": self.recommendations
        }


class ChangeClassifier:
    """Classifies semantic changes by risk and review requirements."""
    
    def __init__(self):
        """Initialize the classifier with default policies."""
        # Default policy: map change categories to review classification
        self.category_policies = {
            ChangeCategory.EDITORIAL: ReviewClassification.LOW_RISK,
            ChangeCategory.ADDITIVE: ReviewClassification.STANDARD,
            ChangeCategory.STRUCTURAL: ReviewClassification.SPECIALIST,
            ChangeCategory.CONSTRAINT_RELAXATION: ReviewClassification.SPECIALIST,
            ChangeCategory.CONSTRAINT_TIGHTENING: ReviewClassification.SPECIALIST,
            ChangeCategory.POTENTIALLY_BREAKING: ReviewClassification.BLOCKED,
            ChangeCategory.DEPRECATION: ReviewClassification.STANDARD,
            ChangeCategory.REMOVAL: ReviewClassification.BLOCKED,
            ChangeCategory.UNCLASSIFIED: ReviewClassification.STANDARD,
        }
        
        # Risk priority mapping (higher = more risky)
        self.category_priority = {
            ChangeCategory.EDITORIAL: 1,
            ChangeCategory.ADDITIVE: 2,
            ChangeCategory.DEPRECATION: 2,
            ChangeCategory.STRUCTURAL: 4,
            ChangeCategory.CONSTRAINT_RELAXATION: 4,
            ChangeCategory.CONSTRAINT_TIGHTENING: 5,
            ChangeCategory.POTENTIALLY_BREAKING: 7,
            ChangeCategory.REMOVAL: 10,
            ChangeCategory.UNCLASSIFIED: 3,
        }
    
    def classify(self, changes: List[SemanticChange]) -> ClassificationResult:
        """Classify a collection of changes.
        
        Args:
            changes: List of semantic changes
            
        Returns:
            ClassificationResult with overall review classification
        """
        if not changes:
            return ClassificationResult(
                classification=ReviewClassification.LOW_RISK,
                rationale="No changes detected",
                priority=0,
                requires_approval=False
            )
        
        # Analyze change categories
        categories = {}
        affected_resources = set()
        max_priority = 0
        
        for change in changes:
            cat = change.category
            categories[cat] = categories.get(cat, 0) + 1
            affected_resources.add(str(change.affected_resource))
            priority = self.category_priority.get(cat, 3)
            max_priority = max(max_priority, priority)
        
        # Determine overall classification based on highest-risk category present
        classification = self._determine_classification(categories)
        
        # Generate rationale
        rationale = self._generate_rationale(categories, len(changes))
        
        # Generate recommendations
        recommendations = self._generate_recommendations(categories)
        
        # Determine if approval is required
        requires_approval = classification in [
            ReviewClassification.SPECIALIST,
            ReviewClassification.BLOCKED
        ]
        
        return ClassificationResult(
            classification=classification,
            rationale=rationale,
            priority=max_priority,
            requires_approval=requires_approval,
            affected_areas=sorted(list(affected_resources)[:10]),  # Limit to 10
            recommendations=recommendations
        )
    
    def classify_change(self, change: SemanticChange) -> ReviewClassification:
        """Classify a single change.
        
        Args:
            change: A semantic change
            
        Returns:
            ReviewClassification for this change
        """
        return self.category_policies.get(
            change.category,
            ReviewClassification.STANDARD
        )
    
    def _determine_classification(self, categories: Dict) -> ReviewClassification:
        """Determine overall classification from category distribution."""
        # Blocked takes absolute priority
        if any(cat in categories for cat in [
            ChangeCategory.REMOVAL,
            ChangeCategory.POTENTIALLY_BREAKING
        ]):
            return ReviewClassification.BLOCKED
        
        # Specialist review for structural/constraint changes
        if any(cat in categories for cat in [
            ChangeCategory.STRUCTURAL,
            ChangeCategory.CONSTRAINT_RELAXATION,
            ChangeCategory.CONSTRAINT_TIGHTENING
        ]):
            return ReviewClassification.SPECIALIST
        
        # Standard review for additive/deprecation
        if any(cat in categories for cat in [
            ChangeCategory.ADDITIVE,
            ChangeCategory.DEPRECATION,
            ChangeCategory.UNCLASSIFIED
        ]):
            return ReviewClassification.STANDARD
        
        # Low-risk if only editorial
        if set(categories.keys()) == {ChangeCategory.EDITORIAL}:
            return ReviewClassification.LOW_RISK
        
        # Default to standard
        return ReviewClassification.STANDARD
    
    def _generate_rationale(self, categories: Dict, total_changes: int) -> str:
        """Generate a human-readable rationale."""
        parts = []
        
        total = sum(categories.values())
        
        if ChangeCategory.REMOVAL in categories:
            parts.append(f"{categories[ChangeCategory.REMOVAL]} removal(s)")
        
        if ChangeCategory.POTENTIALLY_BREAKING in categories:
            parts.append(f"{categories[ChangeCategory.POTENTIALLY_BREAKING]} potentially breaking change(s)")
        
        if ChangeCategory.STRUCTURAL in categories:
            parts.append(f"{categories[ChangeCategory.STRUCTURAL]} structural change(s)")
        
        if ChangeCategory.CONSTRAINT_TIGHTENING in categories:
            parts.append(f"{categories[ChangeCategory.CONSTRAINT_TIGHTENING]} constraint tightening(s)")
        
        if ChangeCategory.CONSTRAINT_RELAXATION in categories:
            parts.append(f"{categories[ChangeCategory.CONSTRAINT_RELAXATION]} constraint relaxation(s)")
        
        if ChangeCategory.ADDITIVE in categories:
            parts.append(f"{categories[ChangeCategory.ADDITIVE]} additive change(s)")
        
        if ChangeCategory.DEPRECATION in categories:
            parts.append(f"{categories[ChangeCategory.DEPRECATION]} deprecation(s)")
        
        if ChangeCategory.EDITORIAL in categories and len(categories) == 1:
            parts = [f"{categories[ChangeCategory.EDITORIAL]} editorial change(s)"]
        
        return "Detected: " + ", ".join(parts) if parts else f"{total} changes detected"
    
    def _generate_recommendations(self, categories: Dict) -> List[str]:
        """Generate recommendations based on change categories."""
        recommendations = []
        
        if ChangeCategory.REMOVAL in categories:
            recommendations.append("Verify all dependent systems can handle removed concepts")
            recommendations.append("Plan migration period for removal")
        
        if ChangeCategory.POTENTIALLY_BREAKING in categories:
            recommendations.append("Conduct comprehensive impact analysis")
            recommendations.append("Notify affected stakeholders")
        
        if ChangeCategory.CONSTRAINT_TIGHTENING in categories:
            recommendations.append("Assess impact on existing data")
            recommendations.append("Plan data migration if necessary")
        
        if ChangeCategory.CONSTRAINT_RELAXATION in categories:
            recommendations.append("Verify relaxed constraints align with business requirements")
            recommendations.append("Document reason for relaxation")
        
        if ChangeCategory.STRUCTURAL in categories:
            recommendations.append("Review OWL/RDFS hierarchy changes")
            recommendations.append("Verify reasoning implications")
        
        if ChangeCategory.DEPRECATION in categories:
            recommendations.append("Define deprecation timeline")
            recommendations.append("Provide migration path to replacements")
        
        return recommendations[:5]  # Limit to 5 recommendations
    
    def set_policy(self, category: ChangeCategory, 
                   classification: ReviewClassification):
        """Update the classification policy for a category.
        
        Args:
            category: Change category to update
            classification: New classification for this category
        """
        self.category_policies[category] = classification
    
    def set_priority(self, category: ChangeCategory, priority: int):
        """Update the priority for a category.
        
        Args:
            category: Change category to update
            priority: New priority (higher = more critical)
        """
        self.category_priority[category] = priority
