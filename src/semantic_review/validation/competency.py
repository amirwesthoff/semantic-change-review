"""Competency questions framework for Milestone 2."""

from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum
from abc import ABC, abstractmethod

from rdflib import Graph


class QuestionType(str, Enum):
    """Types of competency questions."""
    
    EXISTENCE = "existence"  # Does X exist?
    COUNT = "count"  # How many X?
    RELATIONSHIP = "relationship"  # Is X related to Y?
    PROPERTY = "property"  # What is the property of X?
    CLASSIFICATION = "classification"  # Is X a Y?


@dataclass
class CompetencyQuestion:
    """A competency question to validate ontology semantics."""
    
    id: str
    description: str
    question_type: QuestionType
    sparql_query: str
    expected_result_type: str  # "boolean", "integer", "uri", "list"
    validation_rule: str = ""  # Human-readable description of what should be true
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "description": self.description,
            "type": self.question_type.value,
            "expected_result_type": self.expected_result_type,
            "validation_rule": self.validation_rule
        }


@dataclass
class CompetencyResult:
    """Result of executing a competency question."""
    
    question_id: str
    question_description: str
    passed: bool
    result: Any = None
    expected: Any = None
    error: str = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "question_id": self.question_id,
            "description": self.question_description,
            "passed": self.passed,
            "result": str(self.result) if self.result is not None else None,
            "expected": str(self.expected) if self.expected is not None else None,
            "error": self.error
        }


class CompetencyValidator:
    """Validates ontologies against competency questions."""
    
    def __init__(self):
        """Initialize the validator."""
        self.questions: Dict[str, CompetencyQuestion] = {}
    
    def add_question(self, question: CompetencyQuestion):
        """Add a competency question.
        
        Args:
            question: CompetencyQuestion to add
        """
        self.questions[question.id] = question
    
    def add_questions(self, questions: List[CompetencyQuestion]):
        """Add multiple competency questions.
        
        Args:
            questions: List of CompetencyQuestion objects
        """
        for question in questions:
            self.add_question(question)
    
    def validate(self, graph: Graph, 
                question_ids: List[str] = None) -> List[CompetencyResult]:
        """Validate a graph against competency questions.
        
        Args:
            graph: RDF graph to validate
            question_ids: Specific question IDs to validate (None = all)
            
        Returns:
            List of CompetencyResult objects
        """
        results = []
        
        questions_to_check = question_ids or list(self.questions.keys())
        
        for q_id in questions_to_check:
            if q_id not in self.questions:
                results.append(CompetencyResult(
                    question_id=q_id,
                    question_description="Unknown",
                    passed=False,
                    error=f"Question {q_id} not found"
                ))
                continue
            
            question = self.questions[q_id]
            result = self._execute_question(graph, question)
            results.append(result)
        
        return results
    
    def _execute_question(self, graph: Graph, 
                         question: CompetencyQuestion) -> CompetencyResult:
        """Execute a single competency question.
        
        Args:
            graph: RDF graph
            question: CompetencyQuestion to execute
            
        Returns:
            CompetencyResult
        """
        try:
            # Execute SPARQL query
            query_result = list(graph.query(question.sparql_query))
            
            # Determine pass/fail based on result type
            passed = self._evaluate_result(query_result, question.expected_result_type)
            
            return CompetencyResult(
                question_id=question.id,
                question_description=question.description,
                passed=passed,
                result=query_result if query_result else None
            )
        except Exception as e:
            return CompetencyResult(
                question_id=question.id,
                question_description=question.description,
                passed=False,
                error=str(e)
            )
    
    def _evaluate_result(self, result: Any, result_type: str) -> bool:
        """Evaluate if a query result passes validation.
        
        Args:
            result: Query result
            result_type: Expected result type
            
        Returns:
            True if result passes validation
        """
        if result_type == "boolean":
            # Result should be truthy
            return bool(result)
        elif result_type == "integer":
            # Result should be a non-zero number
            if isinstance(result, (list, tuple)):
                result = len(result)
            return result > 0 if isinstance(result, int) else False
        elif result_type == "uri":
            # Result should contain at least one URI
            return bool(result)
        elif result_type == "list":
            # Result should be a non-empty list
            return bool(result) if isinstance(result, (list, tuple)) else False
        
        return False
    
    def get_summary(self, results: List[CompetencyResult]) -> Dict[str, Any]:
        """Get summary statistics of competency validation.
        
        Args:
            results: List of CompetencyResult objects
            
        Returns:
            Summary dictionary with counts and percentages
        """
        if not results:
            return {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "errors": 0,
                "pass_rate": 0.0
            }
        
        passed = sum(1 for r in results if r.passed)
        failed = sum(1 for r in results if not r.passed and r.error is None)
        errors = sum(1 for r in results if r.error is not None)
        total = len(results)
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": (passed / total * 100) if total > 0 else 0.0
        }


def create_default_competency_questions(ontology_namespace: str) -> List[CompetencyQuestion]:
    """Create a set of default competency questions for any ontology.
    
    Args:
        ontology_namespace: Base namespace of the ontology (e.g., "http://example.org/risk/")
        
    Returns:
        List of default CompetencyQuestion objects
    """
    ns = ontology_namespace.rstrip("/")
    
    return [
        CompetencyQuestion(
            id="cq-1-classes-exist",
            description="Does the ontology define at least one class?",
            question_type=QuestionType.COUNT,
            sparql_query="""
                SELECT (COUNT(DISTINCT ?class) as ?count)
                WHERE {
                    ?class rdf:type rdfs:Class .
                }
            """,
            expected_result_type="integer",
            validation_rule="At least one class must be defined"
        ),
        
        CompetencyQuestion(
            id="cq-2-properties-exist",
            description="Does the ontology define at least one property?",
            question_type=QuestionType.COUNT,
            sparql_query="""
                SELECT (COUNT(DISTINCT ?prop) as ?count)
                WHERE {
                    {?prop rdf:type rdf:Property}
                    UNION {?prop rdf:type owl:ObjectProperty}
                    UNION {?prop rdf:type owl:DatatypeProperty}
                }
            """,
            expected_result_type="integer",
            validation_rule="At least one property must be defined"
        ),
        
        CompetencyQuestion(
            id="cq-3-class-hierarchy",
            description="Does the ontology establish class hierarchies?",
            question_type=QuestionType.RELATIONSHIP,
            sparql_query="""
                SELECT ?class ?superclass
                WHERE {
                    ?class rdfs:subClassOf ?superclass .
                    FILTER (?class != ?superclass)
                }
                LIMIT 1
            """,
            expected_result_type="list",
            validation_rule="At least one subclass relationship should exist"
        ),
        
        CompetencyQuestion(
            id="cq-4-property-domains",
            description="Are properties assigned to domain classes?",
            question_type=QuestionType.COUNT,
            sparql_query="""
                SELECT (COUNT(?prop) as ?count)
                WHERE {
                    {?prop rdfs:domain ?domain}
                    UNION {?prop schema:domain ?domain}
                }
            """,
            expected_result_type="integer",
            validation_rule="Properties should have defined domains"
        ),
        
        CompetencyQuestion(
            id="cq-5-property-ranges",
            description="Are property ranges defined?",
            question_type=QuestionType.COUNT,
            sparql_query="""
                SELECT (COUNT(?prop) as ?count)
                WHERE {
                    {?prop rdfs:range ?range}
                    UNION {?prop schema:range ?range}
                }
            """,
            expected_result_type="integer",
            validation_rule="Important properties should have defined ranges"
        ),
        
        CompetencyQuestion(
            id="cq-6-definitions",
            description="Are classes documented with definitions?",
            question_type=QuestionType.COUNT,
            sparql_query="""
                SELECT (COUNT(?class) as ?count)
                WHERE {
                    ?class rdf:type rdfs:Class .
                    {?class rdfs:comment ?def} UNION {?class skos:definition ?def}
                }
            """,
            expected_result_type="integer",
            validation_rule="Classes should have documentation"
        ),
        
        CompetencyQuestion(
            id="cq-7-no-orphaned-classes",
            description="Are there orphaned classes (not in hierarchy)?",
            question_type=QuestionType.COUNT,
            sparql_query="""
                SELECT (COUNT(?orphan) as ?count)
                WHERE {
                    ?orphan rdf:type rdfs:Class .
                    FILTER NOT EXISTS {
                        {?orphan rdfs:subClassOf ?parent . FILTER (?parent != ?orphan)}
                        UNION
                        {?child rdfs:subClassOf ?orphan . FILTER (?child != ?orphan)}
                    }
                    FILTER (?orphan != rdfs:Resource && ?orphan != owl:Thing)
                }
            """,
            expected_result_type="integer",
            validation_rule="All classes should be connected to the hierarchy"
        ),
        
        CompetencyQuestion(
            id="cq-8-no-circular-definitions",
            description="Are there circular subclass relationships?",
            question_type=QuestionType.COUNT,
            sparql_query="""
                SELECT (COUNT(?cycle) as ?count)
                WHERE {
                    ?class rdfs:subClassOf+ ?class .
                    BIND(?class as ?cycle)
                }
            """,
            expected_result_type="integer",
            validation_rule="No circular inheritance should exist"
        ),
    ]
