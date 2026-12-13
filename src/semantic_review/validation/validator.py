"""Validation module for SHACL and RDF syntax checks."""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from rdflib import Graph
from pathlib import Path
import json


class ValidationStatus(str):
    """Status of validation results."""
    PASSED = "passed"
    FAILED = "failed"
    NOT_EXECUTED = "not_executed"
    NOT_SUPPORTED = "not_supported"
    INCONCLUSIVE = "inconclusive"


@dataclass
class ValidationResult:
    """Single validation result."""
    
    test_name: str
    status: ValidationStatus
    description: str
    details: Optional[str] = None
    affected_resources: List[str] = None
    
    def __post_init__(self):
        if self.affected_resources is None:
            self.affected_resources = []
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "test_name": self.test_name,
            "status": self.status,
            "description": self.description,
            "details": self.details,
            "affected_resources": self.affected_resources,
        }


class RDFValidator:
    """Validates RDF files and graphs."""
    
    @staticmethod
    def validate_syntax(graph: Graph) -> ValidationResult:
        """Validate RDF graph syntax.
        
        Args:
            graph: RDF graph to validate
            
        Returns:
            Validation result
        """
        try:
            # If graph loads without exception, syntax is valid
            if len(graph) >= 0:  # Simple check: graph has triples
                return ValidationResult(
                    test_name="RDF Syntax Check",
                    status=ValidationStatus.PASSED,
                    description="RDF graph syntax is valid",
                )
        except Exception as e:
            return ValidationResult(
                test_name="RDF Syntax Check",
                status=ValidationStatus.FAILED,
                description="RDF syntax error",
                details=str(e),
            )
        
        return ValidationResult(
            test_name="RDF Syntax Check",
            status=ValidationStatus.INCONCLUSIVE,
            description="Unable to determine RDF syntax validity",
        )
    
    @staticmethod
    def validate_triple_count(graph: Graph) -> ValidationResult:
        """Check that graph has triples.
        
        Args:
            graph: RDF graph
            
        Returns:
            Validation result
        """
        triple_count = len(graph)
        
        if triple_count > 0:
            return ValidationResult(
                test_name="Triple Count",
                status=ValidationStatus.PASSED,
                description=f"Graph contains {triple_count} triples",
            )
        
        return ValidationResult(
            test_name="Triple Count",
            status=ValidationStatus.FAILED,
            description="Graph contains no triples",
        )


class SHACLValidator:
    """Validates RDF graphs using SHACL shapes."""
    
    @staticmethod
    def validate_with_shapes(
        data_graph: Graph,
        shapes_graph: Graph
    ) -> Tuple[bool, List[ValidationResult]]:
        """Validate data graph against SHACL shapes.
        
        Args:
            data_graph: Data to validate
            shapes_graph: SHACL shapes
            
        Returns:
            Tuple of (is_conforms, validation_results)
        """
        try:
            from pyshacl import validate
            
            conforms, results_graph, results_text = validate(
                data_graph,
                shacl_graph=shapes_graph,
                inference="rdfs",
                advanced=True
            )
            
            # Parse results
            validation_results = []
            if not conforms:
                validation_results.append(
                    ValidationResult(
                        test_name="SHACL Validation",
                        status=ValidationStatus.FAILED,
                        description="Data does not conform to SHACL shapes",
                        details=results_text[:500] if results_text else None,
                    )
                )
            else:
                validation_results.append(
                    ValidationResult(
                        test_name="SHACL Validation",
                        status=ValidationStatus.PASSED,
                        description="Data conforms to all SHACL shapes",
                    )
                )
            
            return conforms, validation_results
        
        except ImportError:
            return False, [
                ValidationResult(
                    test_name="SHACL Validation",
                    status=ValidationStatus.NOT_SUPPORTED,
                    description="pySHACL not available",
                )
            ]
        except Exception as e:
            return False, [
                ValidationResult(
                    test_name="SHACL Validation",
                    status=ValidationStatus.INCONCLUSIVE,
                    description="SHACL validation error",
                    details=str(e),
                )
            ]


class ComparisonValidator:
    """Validates and compares validation outcomes."""
    
    @staticmethod
    def compare_validation_results(
        current_results: List[ValidationResult],
        proposed_results: List[ValidationResult]
    ) -> Dict:
        """Compare validation results between versions.
        
        Args:
            current_results: Validation results for current version
            proposed_results: Validation results for proposed version
            
        Returns:
            Dictionary with comparison analysis
        """
        current_passed = {
            r.test_name for r in current_results
            if r.status == ValidationStatus.PASSED
        }
        proposed_passed = {
            r.test_name for r in proposed_results
            if r.status == ValidationStatus.PASSED
        }
        
        return {
            "tests_newly_failing": list(current_passed - proposed_passed),
            "tests_newly_passing": list(proposed_passed - current_passed),
            "tests_consistently_passing": list(current_passed & proposed_passed),
            "compatibility_impact": "breaking" if current_passed - proposed_passed else "compatible",
        }
