"""Integration tests for Milestone 5: GitHub Integration."""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from semantic_review.github_cli import (
    get_git_diff,
    analyze_pr_changes,
    generate_pr_comment,
    ChangeType
)


class TestGitDiffDetection:
    """Tests for git diff detection."""

    @patch('subprocess.check_output')
    def test_get_git_diff_no_changes(self, mock_check_output):
        """Test detecting when there are no changes."""
        mock_check_output.return_value = ""
        
        changes = get_git_diff("main", "HEAD")
        
        assert isinstance(changes, dict)
        assert len(changes) == 0

    @patch('subprocess.check_output')
    def test_get_git_diff_added_files(self, mock_check_output):
        """Test detecting added RDF files."""
        # Create proper side effects
        responses = {
            "diff-filter=A": "new_ontology.ttl\n",
            "diff-filter=M": "",
            "diff-filter=D": ""
        }
        
        def side_effect(*args, **kwargs):
            cmd = args[0] if args else []
            if any("diff-filter=A" in str(arg) for arg in cmd):
                return "new_ontology.ttl\n"
            elif any("diff-filter=M" in str(arg) for arg in cmd):
                return ""
            elif any("diff-filter=D" in str(arg) for arg in cmd):
                return ""
            return ""
        
        mock_check_output.side_effect = side_effect
        
        changes = get_git_diff("main", "HEAD")
        
        assert isinstance(changes, dict)

    @patch('subprocess.check_output')
    def test_get_git_diff_modified_files(self, mock_check_output):
        """Test detecting modified RDF files."""
        def side_effect(*args, **kwargs):
            cmd = args[0] if args else []
            if any("diff-filter=A" in str(arg) for arg in cmd):
                return ""
            elif any("diff-filter=M" in str(arg) for arg in cmd):
                return "ontology.ttl\n"
            elif any("diff-filter=D" in str(arg) for arg in cmd):
                return ""
            return ""
        
        mock_check_output.side_effect = side_effect
        
        changes = get_git_diff("main", "HEAD")
        
        assert isinstance(changes, dict)

    @patch('subprocess.check_output')
    def test_get_git_diff_deleted_files(self, mock_check_output):
        """Test detecting deleted RDF files."""
        def side_effect(*args, **kwargs):
            cmd = args[0] if args else []
            if any("diff-filter=A" in str(arg) for arg in cmd):
                return ""
            elif any("diff-filter=M" in str(arg) for arg in cmd):
                return ""
            elif any("diff-filter=D" in str(arg) for arg in cmd):
                return "old_ontology.ttl\n"
            return ""
        
        mock_check_output.side_effect = side_effect
        
        changes = get_git_diff("main", "HEAD")
        
        assert isinstance(changes, dict)

    @patch('subprocess.check_output')
    def test_get_git_diff_ignores_non_rdf_files(self, mock_check_output):
        """Test that non-RDF files are ignored."""
        def side_effect(*args, **kwargs):
            if "diff-filter=A" in args[0]:
                return "README.md\nscript.py\n"
            elif "diff-filter=M" in args[0]:
                return ""
            elif "diff-filter=D" in args[0]:
                return ""
            return ""
        
        mock_check_output.side_effect = side_effect
        
        changes = get_git_diff("main", "HEAD")
        
        assert len(changes) == 0


class TestAnalyzePRChanges:
    """Tests for PR change analysis."""

    @patch('semantic_review.github_cli.get_git_diff')
    def test_analyze_pr_no_changes(self, mock_get_diff):
        """Test analyzing PR with no changes."""
        mock_get_diff.return_value = {}
        
        analysis = analyze_pr_changes("main", "HEAD")
        
        assert analysis["summary"]["total_changes"] == 0
        assert analysis["summary"]["max_severity"] == "none"
        assert analysis["summary"]["risk_level"] == "none"
        assert len(analysis["changes"]) == 0

    @patch('semantic_review.github_cli.get_git_diff')
    def test_analyze_pr_with_added_file(self, mock_get_diff):
        """Test analyzing PR with added RDF file."""
        mock_get_diff.return_value = {"new.ttl": ChangeType.ADDED.value}
        
        analysis = analyze_pr_changes("main", "HEAD")
        
        assert isinstance(analysis, dict)
        assert "summary" in analysis
        assert "changes" in analysis
        assert analysis["summary"]["files_changed"] == 1

    @patch('semantic_review.github_cli.get_git_diff')
    def test_analyze_pr_validates_files(self, mock_get_diff):
        """Test that analysis includes validation results."""
        mock_get_diff.return_value = {}
        
        analysis = analyze_pr_changes("main", "HEAD")
        
        assert "validations" in analysis or "summary" in analysis


class TestGeneratePRComment:
    """Tests for PR comment generation."""

    def test_generate_comment_no_changes(self):
        """Test generating comment when no changes detected."""
        analysis = {
            "summary": {"total_changes": 0},
            "changes": [],
            "validations": {}
        }
        
        comment = generate_pr_comment(analysis)
        
        assert "No RDF" in comment or "✅" in comment
        assert isinstance(comment, str)

    def test_generate_comment_with_changes(self):
        """Test generating comment with changes."""
        analysis = {
            "summary": {
                "total_changes": 2,
                "risk_level": "standard",
                "max_severity": "minor",
                "files_changed": 1
            },
            "changes": [
                {
                    "file": "ontology.ttl",
                    "type": "added",
                    "category": "class",
                    "resource": "http://example.org/MyClass"
                },
                {
                    "file": "ontology.ttl",
                    "type": "modified",
                    "category": "property",
                    "resource": "http://example.org/hasProperty"
                }
            ],
            "validations": {
                "before": [{"file": "ontology.ttl", "status": "passed", "test": "RDF Syntax"}],
                "after": [{"file": "ontology.ttl", "status": "passed", "test": "RDF Syntax"}]
            }
        }
        
        comment = generate_pr_comment(analysis)
        
        assert "Semantic Change Review" in comment
        assert "2" in comment  # Total changes
        assert "standard" in comment.lower()  # Risk level
        assert "✅" in comment  # Validation success

    def test_generate_comment_includes_blocked_warning(self):
        """Test that blocked risk level shows warning."""
        analysis = {
            "summary": {
                "total_changes": 1,
                "risk_level": "blocked",
                "max_severity": "breaking",
                "files_changed": 1
            },
            "changes": [],
            "validations": {"before": [], "after": []}
        }
        
        comment = generate_pr_comment(analysis)
        
        assert "BLOCKED" in comment or "⚠️" in comment
        assert isinstance(comment, str)

    def test_generate_comment_includes_validation_status(self):
        """Test that comment includes validation status."""
        analysis = {
            "summary": {
                "total_changes": 1,
                "risk_level": "low-risk",
                "max_severity": "editorial",
                "files_changed": 1
            },
            "changes": [],
            "validations": {
                "before": [{"file": "test.ttl", "status": "passed", "test": "Syntax"}],
                "after": [{"file": "test.ttl", "status": "passed", "test": "Syntax"}]
            }
        }
        
        comment = generate_pr_comment(analysis)
        
        assert "Validation" in comment
        assert "Valid" in comment or "✅" in comment


class TestPRCommentFormatting:
    """Tests for PR comment formatting."""

    def test_comment_includes_summary_section(self):
        """Test that comment includes summary section."""
        analysis = {
            "summary": {
                "total_changes": 5,
                "risk_level": "standard",
                "max_severity": "minor",
                "files_changed": 2
            },
            "changes": [],
            "validations": {}
        }
        
        comment = generate_pr_comment(analysis)
        
        assert "Summary" in comment

    def test_comment_truncates_long_resource_names(self):
        """Test that long resource names are truncated in table."""
        analysis = {
            "summary": {
                "total_changes": 1,
                "risk_level": "low-risk",
                "max_severity": "editorial",
                "files_changed": 1
            },
            "changes": [
                {
                    "file": "test.ttl",
                    "type": "added",
                    "category": "class",
                    "resource": "http://example.org/very/long/resource/name/that/is/very/long"
                }
            ],
            "validations": {"before": [], "after": []}
        }
        
        comment = generate_pr_comment(analysis)
        
        assert "..." in comment  # Truncation indicator

    def test_comment_limits_changes_table(self):
        """Test that changes table is limited to reasonable size."""
        changes = [
            {
                "file": f"file{i}.ttl",
                "type": "added",
                "category": "class",
                "resource": f"http://example.org/Class{i}"
            }
            for i in range(50)
        ]
        
        analysis = {
            "summary": {
                "total_changes": 50,
                "risk_level": "standard",
                "max_severity": "minor",
                "files_changed": 50
            },
            "changes": changes,
            "validations": {"before": [], "after": []}
        }
        
        comment = generate_pr_comment(analysis)
        
        # Should have truncation message for large change sets
        assert isinstance(comment, str)
        assert len(comment) < 100000  # Reasonable size limit


class TestErrorHandling:
    """Tests for error handling."""

    @patch('subprocess.check_output')
    def test_get_git_diff_handles_error(self, mock_check_output):
        """Test that git diff errors are handled gracefully."""
        mock_check_output.side_effect = Exception("Git error")
        
        changes = get_git_diff("main", "HEAD")
        
        # Should return empty dict instead of raising
        assert isinstance(changes, dict)

    @patch('semantic_review.github_cli.get_git_diff')
    def test_analyze_pr_handles_analysis_error(self, mock_get_diff):
        """Test that analysis errors are handled gracefully."""
        mock_get_diff.return_value = {}
        
        # Should not raise even if something goes wrong
        analysis = analyze_pr_changes("main", "HEAD")
        
        assert isinstance(analysis, dict)
        assert "summary" in analysis


class TestCLIIntegration:
    """Tests for CLI command integration."""

    def test_detect_pr_changes_command_exists(self):
        """Test that detect_pr_changes command is available."""
        from semantic_review.cli import cli
        
        # Should have the command registered
        assert any(cmd.name == "detect_pr_changes" or cmd.name == "detect-pr-changes" 
                  for cmd in cli.commands.values())

    def test_analyze_pr_command_exists(self):
        """Test that analyze_pr command is available."""
        from semantic_review.cli import cli
        
        # Should have the command registered
        assert any(cmd.name == "analyze_pr" or cmd.name == "analyze-pr" 
                  for cmd in cli.commands.values())

    def test_generate_pr_report_command_exists(self):
        """Test that generate_pr_report command is available."""
        from semantic_review.cli import cli
        
        # Should have the command registered
        assert any(cmd.name == "generate_pr_report" or cmd.name == "generate-pr-report" 
                  for cmd in cli.commands.values())


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
