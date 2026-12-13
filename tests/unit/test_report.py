"""Unit tests for reporting."""

import pytest
import json
from pathlib import Path
from semantic_review.reporting import ReviewReport, ReportBuilder
from semantic_review.comparison import SemanticChange, ChangeType, ChangeCategory
from semantic_review.validation import ValidationResult, ValidationStatus


def test_review_report_creation():
    """Test creating a review report."""
    report = ReviewReport(
        title="Test Report",
        created_at="2024-01-01T00:00:00"
    )
    
    assert report.title == "Test Report"
    assert report.review_classification == "standard"


def test_report_to_dict():
    """Test report serialization to dict."""
    report = ReviewReport(
        title="Test",
        created_at="2024-01-01T00:00:00",
        changes=[{"id": "test-1", "type": "added"}]
    )
    
    report_dict = report.to_dict()
    
    assert report_dict["title"] == "Test"
    assert len(report_dict["changes"]) == 1


def test_report_to_json():
    """Test report serialization to JSON."""
    report = ReviewReport(
        title="Test",
        created_at="2024-01-01T00:00:00"
    )
    
    json_str = report.to_json()
    parsed = json.loads(json_str)
    
    assert parsed["title"] == "Test"


def test_report_to_markdown():
    """Test report serialization to Markdown."""
    from rdflib import URIRef
    
    change = SemanticChange(
        id="change-001",
        change_type=ChangeType.ADDED,
        category=ChangeCategory.ADDITIVE,
        affected_resource=URIRef("http://example.org/Class1"),
        affected_resource_label="Class1",
        technical_explanation="Test change"
    )
    
    report = ReviewReport(
        title="Test Report",
        created_at="2024-01-01T00:00:00",
        changes=[change.to_dict()]
    )
    
    markdown = report.to_markdown()
    
    assert "Test Report" in markdown
    assert "change-001" in markdown
    assert "Class1" in markdown


def test_report_builder():
    """Test ReportBuilder pattern."""
    from rdflib import URIRef, Namespace
    from rdflib.namespace import RDF, OWL
    
    NS = Namespace("http://example.org/test/")
    
    changes = [
        SemanticChange(
            id="change-001",
            change_type=ChangeType.ADDED,
            category=ChangeCategory.ADDITIVE,
            affected_resource=NS.TestClass,
        )
    ]
    
    validation_results = [
        ValidationResult(
            test_name="Test",
            status=ValidationStatus.PASSED,
            description="Passed"
        )
    ]
    
    report = (
        ReportBuilder("Test Report")
        .set_versions("v1", "v2")
        .add_changes(changes)
        .add_validation_results(validation_results, validation_results)
        .set_review_classification("low-risk")
        .build()
    )
    
    assert report.title == "Test Report"
    assert report.current_version == "v1"
    assert report.proposed_version == "v2"
    assert len(report.changes) == 1
    assert report.review_classification == "low-risk"


def test_report_save_json(tmp_path):
    """Test saving report to JSON file."""
    report = ReviewReport(
        title="Test",
        created_at="2024-01-01T00:00:00"
    )
    
    output_file = tmp_path / "report.json"
    report.save_json(output_file)
    
    assert output_file.exists()
    
    # Verify content
    parsed = json.loads(output_file.read_text())
    assert parsed["title"] == "Test"


def test_report_save_markdown(tmp_path):
    """Test saving report to Markdown file."""
    report = ReviewReport(
        title="Test Report",
        created_at="2024-01-01T00:00:00"
    )
    
    output_file = tmp_path / "report.md"
    report.save_markdown(output_file)
    
    assert output_file.exists()
    
    # Verify content
    content = output_file.read_text()
    assert "Test Report" in content
