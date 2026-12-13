"""Tests for Milestone 2: Compatibility and Impact."""

import pytest
from pathlib import Path

from semantic_review.impact.dependency_analyzer import (
    DependencyAnalyzer, DependencyGraph, Dependency
)
from semantic_review.classification.classifier import (
    ChangeClassifier, ReviewClassification
)
from semantic_review.validation.competency import (
    CompetencyValidator, CompetencyQuestion, QuestionType,
    create_default_competency_questions
)
from semantic_review.comparison.detector import (
    SemanticChange, ChangeType, ChangeCategory
)
from semantic_review.utils.rdf_utils import load_graph, load_graphs_from_directory


# Test fixtures
@pytest.fixture
def risk_ontology():
    """Load the risk management ontology."""
    example_dir = Path(__file__).parent.parent.parent.parent / "examples" / "risk-management" / "current"
    if not example_dir.exists():
        pytest.skip("Example ontology not found")
    return load_graphs_from_directory(str(example_dir))


@pytest.fixture
def dependency_analyzer():
    """Create a DependencyAnalyzer instance."""
    return DependencyAnalyzer()


@pytest.fixture
def change_classifier():
    """Create a ChangeClassifier instance."""
    return ChangeClassifier()


@pytest.fixture
def competency_validator():
    """Create a CompetencyValidator instance."""
    return CompetencyValidator()


# DependencyAnalyzer Tests

class TestDependencyAnalyzer:
    """Test dependency analysis functionality."""
    
    def test_dependency_analyzer_initialization(self, dependency_analyzer):
        """Test that analyzer initializes correctly."""
        assert dependency_analyzer is not None
        assert hasattr(dependency_analyzer, 'analyze_dependencies')
    
    def test_dependency_graph_initialization(self):
        """Test DependencyGraph initialization."""
        graph = DependencyGraph()
        assert len(graph.concepts) == 0
        assert len(graph.dependencies) == 0
        assert len(graph.impact_graph) == 0
        assert len(graph.dependents_graph) == 0
    
    def test_add_dependency(self):
        """Test adding dependencies to graph."""
        graph = DependencyGraph()
        graph.add_dependency("A", "B", "explicit", 1.0, "A depends on B")
        
        assert "A" in graph.concepts
        assert "B" in graph.concepts
        assert len(graph.dependencies) == 1
        assert "B" in graph.get_dependencies("A")
    
    def test_get_direct_dependencies(self):
        """Test retrieving direct dependencies."""
        graph = DependencyGraph()
        graph.add_dependency("A", "B", "explicit")
        graph.add_dependency("A", "C", "explicit")
        graph.add_dependency("B", "D", "explicit")
        
        a_deps = graph.get_dependencies("A")
        assert "B" in a_deps
        assert "C" in a_deps
        assert "D" not in a_deps
    
    def test_get_dependents(self):
        """Test retrieving dependents."""
        graph = DependencyGraph()
        graph.add_dependency("A", "B", "explicit")
        graph.add_dependency("C", "B", "explicit")
        
        b_dependents = graph.get_dependents("B")
        assert "A" in b_dependents
        assert "C" in b_dependents
    
    def test_transitive_dependencies(self):
        """Test transitive dependency calculation."""
        graph = DependencyGraph()
        # A -> B -> C -> D
        graph.add_dependency("A", "B", "explicit")
        graph.add_dependency("B", "C", "explicit")
        graph.add_dependency("C", "D", "explicit")
        
        a_trans = graph.get_transitive_dependencies("A")
        assert "B" in a_trans
        assert "C" in a_trans
        assert "D" in a_trans
    
    def test_transitive_dependents(self):
        """Test transitive dependents calculation."""
        graph = DependencyGraph()
        # A -> B -> C
        graph.add_dependency("A", "B", "explicit")
        graph.add_dependency("B", "C", "explicit")
        
        c_dependents = graph.get_transitive_dependents("C")
        assert "B" in c_dependents
        assert "A" in c_dependents
    
    def test_circular_dependency_detection(self, dependency_analyzer):
        """Test detection of circular dependencies."""
        graph = DependencyGraph()
        # A -> B -> C -> A (cycle)
        graph.add_dependency("A", "B", "explicit")
        graph.add_dependency("B", "C", "explicit")
        graph.add_dependency("C", "A", "explicit")
        
        cycles = dependency_analyzer.find_circular_dependencies(graph)
        assert len(cycles) > 0
    
    def test_analyze_dependencies_with_risk_ontology(self, risk_ontology, dependency_analyzer):
        """Test analyzing dependencies in real ontology."""
        dep_graph = dependency_analyzer.analyze_dependencies(risk_ontology)
        
        assert len(dep_graph.concepts) > 0
        assert len(dep_graph.dependencies) > 0
    
    def test_analyze_impact(self):
        """Test impact analysis."""
        graph = DependencyGraph()
        # A depends on B
        # B depends on C and D
        graph.add_dependency("A", "B", "explicit")
        graph.add_dependency("B", "C", "explicit")
        graph.add_dependency("B", "D", "explicit")
        
        analyzer = DependencyAnalyzer()
        
        # When B changes, what depends on B is affected: A
        impact = analyzer.analyze_impact(graph, {"B"})
        
        assert "B" in impact
        assert "A" in impact["B"]  # A is affected because it depends on B
    
    def test_analyze_impact_propagation(self):
        """Test impact propagation through dependency chain."""
        graph = DependencyGraph()
        # A -> B -> C -> D (chain: A depends on B, B depends on C, C depends on D)
        graph.add_dependency("A", "B", "explicit")
        graph.add_dependency("B", "C", "explicit")
        graph.add_dependency("C", "D", "explicit")
        
        analyzer = DependencyAnalyzer()
        
        # When D changes, C is affected (depends on D)
        # When C changes, B and all transitives are affected
        impact = analyzer.analyze_impact(graph, {"D"})
        assert "D" in impact
        # C depends on D, B depends on C, A depends on B
        # So changing D affects C, B, and A transitively
        affected_by_d = impact.get("D", set())
        assert "C" in affected_by_d


# ChangeClassifier Tests

class TestChangeClassifier:
    """Test change classification functionality."""
    
    def test_classifier_initialization(self, change_classifier):
        """Test classifier initializes with default policies."""
        assert change_classifier is not None
        assert len(change_classifier.category_policies) > 0
        assert len(change_classifier.category_priority) > 0
    
    def test_classify_empty_changes(self, change_classifier):
        """Test classifying empty change list."""
        result = change_classifier.classify([])
        assert result.classification == ReviewClassification.LOW_RISK
        assert result.priority == 0
    
    def test_classify_editorial_only(self, change_classifier):
        """Test classifying editorial-only changes."""
        changes = [
            SemanticChange(
                id="change-1",
                change_type=ChangeType.MODIFIED,
                category=ChangeCategory.EDITORIAL,
                affected_resource="http://example.org/Risk",
                evidence=[{"type": "comment", "value": "Updated"}],
                technical_explanation="Comment updated"
            )
        ]
        result = change_classifier.classify(changes)
        assert result.classification == ReviewClassification.LOW_RISK
    
    def test_classify_additive_changes(self, change_classifier):
        """Test classifying additive changes."""
        changes = [
            SemanticChange(
                id="change-1",
                change_type=ChangeType.ADDED,
                category=ChangeCategory.ADDITIVE,
                affected_resource="http://example.org/NewRisk",
                evidence=[{"type": "added", "value": "New class"}],
                technical_explanation="New class added"
            )
        ]
        result = change_classifier.classify(changes)
        assert result.classification == ReviewClassification.STANDARD
    
    def test_classify_structural_changes(self, change_classifier):
        """Test classifying structural changes."""
        changes = [
            SemanticChange(
                id="change-1",
                change_type=ChangeType.MODIFIED,
                category=ChangeCategory.STRUCTURAL,
                affected_resource="http://example.org/Risk",
                evidence=[{"type": "hierarchy", "value": "Changed"}],
                technical_explanation="Class hierarchy changed"
            )
        ]
        result = change_classifier.classify(changes)
        assert result.classification == ReviewClassification.SPECIALIST
    
    def test_classify_removal_changes(self, change_classifier):
        """Test classifying removal changes (blocked)."""
        changes = [
            SemanticChange(
                id="change-1",
                change_type=ChangeType.REMOVED,
                category=ChangeCategory.REMOVAL,
                affected_resource="http://example.org/OldRisk",
                evidence=[{"type": "removed", "value": "Class deleted"}],
                technical_explanation="Class removed"
            )
        ]
        result = change_classifier.classify(changes)
        assert result.classification == ReviewClassification.BLOCKED
        assert result.requires_approval is True
    
    def test_classify_mixed_changes(self, change_classifier):
        """Test classifying mixed change types."""
        changes = [
            SemanticChange(
                id="change-1",
                change_type=ChangeType.MODIFIED,
                category=ChangeCategory.EDITORIAL,
                affected_resource="http://example.org/Risk",
                evidence=[{"type": "comment"}],
                technical_explanation="Comment updated"
            ),
            SemanticChange(
                id="change-2",
                change_type=ChangeType.ADDED,
                category=ChangeCategory.ADDITIVE,
                affected_resource="http://example.org/NewClass",
                evidence=[{"type": "added"}],
                technical_explanation="New class added"
            ),
            SemanticChange(
                id="change-3",
                change_type=ChangeType.REMOVED,
                category=ChangeCategory.REMOVAL,
                affected_resource="http://example.org/OldClass",
                evidence=[{"type": "removed"}],
                technical_explanation="Class removed"
            )
        ]
        result = change_classifier.classify(changes)
        assert result.classification == ReviewClassification.BLOCKED
    
    def test_classify_single_change(self, change_classifier):
        """Test classifying a single change."""
        change = SemanticChange(
            id="change-1",
            change_type=ChangeType.ADDED,
            category=ChangeCategory.ADDITIVE,
            affected_resource="http://example.org/NewClass",
            evidence=[{"type": "added"}],
            technical_explanation="Added"
        )
        classification = change_classifier.classify_change(change)
        assert classification == ReviewClassification.STANDARD
    
    def test_set_custom_policy(self, change_classifier):
        """Test updating classification policy."""
        change_classifier.set_policy(
            ChangeCategory.ADDITIVE,
            ReviewClassification.SPECIALIST
        )
        
        change = SemanticChange(
            id="change-1",
            change_type=ChangeType.ADDED,
            category=ChangeCategory.ADDITIVE,
            affected_resource="http://example.org/NewClass",
            evidence=[{"type": "added"}],
            technical_explanation="Added"
        )
        
        # Test single change classification respects custom policy
        classification = change_classifier.classify_change(change)
        assert classification == ReviewClassification.SPECIALIST


# CompetencyValidator Tests

class TestCompetencyValidator:
    """Test competency question validation."""
    
    def test_validator_initialization(self, competency_validator):
        """Test validator initializes correctly."""
        assert competency_validator is not None
        assert len(competency_validator.questions) == 0
    
    def test_add_competency_question(self, competency_validator):
        """Test adding a competency question."""
        question = CompetencyQuestion(
            id="cq-test",
            description="Test question",
            question_type=QuestionType.EXISTENCE,
            sparql_query="SELECT * WHERE { ?x ?y ?z } LIMIT 1",
            expected_result_type="list"
        )
        competency_validator.add_question(question)
        assert "cq-test" in competency_validator.questions
    
    def test_add_multiple_questions(self, competency_validator):
        """Test adding multiple questions."""
        questions = [
            CompetencyQuestion(
                id=f"cq-{i}",
                description=f"Question {i}",
                question_type=QuestionType.COUNT,
                sparql_query="SELECT (COUNT(*) as ?count) WHERE { ?x ?y ?z }",
                expected_result_type="integer"
            )
            for i in range(3)
        ]
        competency_validator.add_questions(questions)
        assert len(competency_validator.questions) == 3
    
    def test_validate_with_risk_ontology(self, risk_ontology, competency_validator):
        """Test validating ontology with competency questions."""
        questions = create_default_competency_questions("http://example.org/risk/")
        competency_validator.add_questions(questions)
        
        results = competency_validator.validate(risk_ontology)
        
        assert len(results) > 0
        assert all(hasattr(r, 'question_id') for r in results)
    
    def test_validate_specific_questions(self, risk_ontology, competency_validator):
        """Test validating specific questions."""
        questions = create_default_competency_questions("http://example.org/risk/")
        competency_validator.add_questions(questions)
        
        results = competency_validator.validate(risk_ontology, ["cq-1-classes-exist"])
        
        assert len(results) == 1
        assert results[0].question_id == "cq-1-classes-exist"
    
    def test_get_validation_summary(self, competency_validator):
        """Test getting validation summary."""
        from semantic_review.validation.competency import CompetencyResult
        
        results = [
            CompetencyResult(
                question_id="cq-1",
                question_description="Q1",
                passed=True
            ),
            CompetencyResult(
                question_id="cq-2",
                question_description="Q2",
                passed=False
            ),
            CompetencyResult(
                question_id="cq-3",
                question_description="Q3",
                passed=True,
                error="Query error"
            )
        ]
        
        summary = competency_validator.get_summary(results)
        
        assert summary["total"] == 3
        assert summary["passed"] == 2
        assert summary["failed"] == 1
        assert summary["errors"] == 1
    
    def test_default_competency_questions(self):
        """Test that default competency questions are created."""
        questions = create_default_competency_questions("http://example.org/test/")
        
        assert len(questions) > 0
        assert all(isinstance(q, CompetencyQuestion) for q in questions)
        
        # Check specific question types
        q_ids = {q.id for q in questions}
        assert "cq-1-classes-exist" in q_ids
        assert "cq-2-properties-exist" in q_ids
