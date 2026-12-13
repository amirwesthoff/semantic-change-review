"""Reporting module for structured change reports."""

from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json
from pathlib import Path

from semantic_review.comparison import SemanticChange, ChangeCategory
from semantic_review.validation import ValidationResult


@dataclass
class ReviewReport:
    """Structured change review report."""
    
    title: str
    created_at: str
    current_version: Optional[str] = None
    proposed_version: Optional[str] = None
    changes: List[Dict] = None
    validation_results: Dict = None
    compatibility_summary: Dict = None
    review_classification: str = "standard"  # low-risk, standard, specialist, blocked
    
    def __post_init__(self):
        if self.changes is None:
            self.changes = []
        if self.validation_results is None:
            self.validation_results = {}
        if self.compatibility_summary is None:
            self.compatibility_summary = {}
        if not self.created_at:
            self.created_at = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert report to dictionary."""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert report to JSON string."""
        return json.dumps(self.to_dict(), indent=2, default=str)
    
    def save_json(self, file_path: str | Path) -> None:
        """Save report to JSON file."""
        Path(file_path).write_text(self.to_json())
    
    def to_markdown(self) -> str:
        """Convert report to Markdown."""
        lines = []
        
        lines.append(f"# {self.title}\n")
        lines.append(f"**Generated:** {self.created_at}\n")
        
        if self.current_version or self.proposed_version:
            lines.append("## Versions\n")
            if self.current_version:
                lines.append(f"- **Current:** {self.current_version}\n")
            if self.proposed_version:
                lines.append(f"- **Proposed:** {self.proposed_version}\n")
        
        # Changes summary
        if self.changes:
            lines.append(f"## Changes ({len(self.changes)} detected)\n")
            
            by_category = {}
            for change in self.changes:
                cat = change.get("category", "unclassified")
                if cat not in by_category:
                    by_category[cat] = []
                by_category[cat].append(change)
            
            for category, changes in sorted(by_category.items()):
                lines.append(f"### {category.replace('_', ' ').title()} ({len(changes)})\n")
                for change in changes:
                    lines.append(f"- **{change['id']}**: {change.get('affected_resource_label', 'Unknown')}\n")
                    if change.get('technical_explanation'):
                        lines.append(f"  - {change['technical_explanation']}\n")
        
        # Validation
        if self.validation_results:
            lines.append("## Validation Results\n")
            current_val = self.validation_results.get("current", {})
            proposed_val = self.validation_results.get("proposed", {})
            
            if current_val:
                lines.append("### Current Version\n")
                for test, result in current_val.items():
                    status = result.get("status", "unknown").upper()
                    lines.append(f"- {test}: **{status}**\n")
            
            if proposed_val:
                lines.append("### Proposed Version\n")
                for test, result in proposed_val.items():
                    status = result.get("status", "unknown").upper()
                    lines.append(f"- {test}: **{status}**\n")
        
        # Compatibility
        if self.compatibility_summary:
            lines.append("## Compatibility Assessment\n")
            for key, value in self.compatibility_summary.items():
                lines.append(f"- {key}: {value}\n")
        
        # Review recommendation
        lines.append(f"## Review Classification\n")
        lines.append(f"**{self.review_classification.replace('_', ' ').title()}**\n")
        
        return "\n".join(lines)
    
    def save_markdown(self, file_path: str | Path) -> None:
        """Save report to Markdown file."""
        Path(file_path).write_text(self.to_markdown())


class ReportBuilder:
    """Builder for constructing review reports."""
    
    def __init__(self, title: str):
        self.report = ReviewReport(
            title=title,
            created_at=datetime.utcnow().isoformat(),
        )
    
    def set_versions(self, current: str, proposed: str) -> "ReportBuilder":
        """Set version identifiers."""
        self.report.current_version = current
        self.report.proposed_version = proposed
        return self
    
    def add_changes(self, changes: List[SemanticChange]) -> "ReportBuilder":
        """Add detected changes."""
        self.report.changes = [change.to_dict() for change in changes]
        return self
    
    def add_validation_results(
        self,
        current_results: List[ValidationResult],
        proposed_results: List[ValidationResult]
    ) -> "ReportBuilder":
        """Add validation results."""
        self.report.validation_results = {
            "current": {r.test_name: r.to_dict() for r in current_results},
            "proposed": {r.test_name: r.to_dict() for r in proposed_results},
        }
        return self
    
    def set_compatibility_summary(self, summary: Dict) -> "ReportBuilder":
        """Set compatibility assessment."""
        self.report.compatibility_summary = summary
        return self
    
    def set_review_classification(self, classification: str) -> "ReportBuilder":
        """Set review classification."""
        self.report.review_classification = classification
        return self
    
    def build(self) -> ReviewReport:
        """Build the report."""
        return self.report
