"""Structured prompt construction for LLM explanations."""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from semantic_review.comparison import ChangeCategory


@dataclass
class PromptTemplate:
    """Template for structured LLM prompts."""
    
    system_prompt: str
    task_description: str
    context_template: str
    output_format: str


class PromptBuilder:
    """Builds structured prompts from semantic change data."""
    
    # System prompt establishes the LLM's role
    SYSTEM_PROMPT = """You are a semantic ontology change reviewer with deep knowledge of:
- OWL/RDFS semantics and reasoning
- RDF data structures and graph concepts
- SHACL shape validation and constraints
- SKOS controlled vocabularies
- Impact analysis on dependent systems

Your role is to interpret deterministic analysis results (detected changes, validation status, 
classifications) and explain their business significance in accessible language. 

IMPORTANT: You must NEVER invent validation results, dependencies, or change details.
You ONLY interpret and explain the provided deterministic analysis."""
    
    # Context template for structuring the analysis data
    CHANGE_CONTEXT_TEMPLATE = """## Detected Changes ({count})

{changes}

## Classification Summary
- Review Level: {review_level}
- Priority: {priority}/10
- Requires Approval: {requires_approval}"""
    
    VALIDATION_CONTEXT_TEMPLATE = """## Validation Status

### Current Version
{current_validation}

### Proposed Version
{proposed_validation}"""
    
    COMPETENCY_CONTEXT_TEMPLATE = """## Competency Question Validation

### Semantic Integrity Assessment
{competency_results}

Competency validation checks whether the ontology maintains semantic integrity and
supports the essential use cases it was designed to handle. Failing competency questions
indicate potential impact on systems that rely on the ontology's semantic guarantees."""
    
    DEPENDENCY_CONTEXT_TEMPLATE = """## Dependency Impact Analysis

Affected by changes:
{affected_concepts}

Concepts dependent on changes:
{dependents}"""
    
    def __init__(self):
        """Initialize prompt builder."""
        self.max_changes_shown = 15
        self.max_tokens = 1000
    
    def build_explanation_prompt(
        self,
        report_data: Dict[str, Any],
        include_validation: bool = True,
        include_dependencies: bool = False,
        include_competency: bool = True
    ) -> str:
        """Build a complete prompt for generating explanations.
        
        Args:
            report_data: Structured report data with changes, validation, classification
            include_validation: Whether to include validation results in context
            include_dependencies: Whether to include dependency impact analysis
            include_competency: Whether to include competency question results
            
        Returns:
            Complete prompt ready for LLM
        """
        lines = []
        
        # System context
        lines.append(self.SYSTEM_PROMPT)
        lines.append("\n")
        
        # Change data
        changes = report_data.get("changes", [])
        changes_text = self._format_changes(changes)
        
        classification = report_data.get("classification_result", {})
        review_level = classification.get("classification", "standard")
        priority = classification.get("priority", 5)
        requires_approval = classification.get("requires_approval", False)
        
        context = self.CHANGE_CONTEXT_TEMPLATE.format(
            count=len(changes),
            changes=changes_text,
            review_level=review_level.replace("_", " ").title(),
            priority=priority,
            requires_approval="Yes" if requires_approval else "No"
        )
        lines.append(context)
        lines.append("\n")
        
        # Validation context (optional)
        if include_validation:
            val_results = report_data.get("validation_results", {})
            if val_results:
                current_val = self._format_validation_results(val_results.get("current", {}))
                proposed_val = self._format_validation_results(val_results.get("proposed", {}))
                
                val_context = self.VALIDATION_CONTEXT_TEMPLATE.format(
                    current_validation=current_val or "No results",
                    proposed_validation=proposed_val or "No results"
                )
                lines.append(val_context)
                lines.append("\n")
        
        # Competency validation context (optional)
        if include_competency:
            comp_results = report_data.get("competency_results", {})
            if comp_results:
                comp_text = self._format_competency_results(comp_results)
                comp_context = self.COMPETENCY_CONTEXT_TEMPLATE.format(
                    competency_results=comp_text
                )
                lines.append(comp_context)
                lines.append("\n")
        
        # Dependency context (optional)
        if include_dependencies:
            dep_impact = report_data.get("dependency_impact", {})
            if dep_impact:
                affected = self._format_affected_concepts(dep_impact)
                dependents = self._format_dependent_concepts(dep_impact)
                
                dep_context = self.DEPENDENCY_CONTEXT_TEMPLATE.format(
                    affected_concepts=affected or "None",
                    dependents=dependents or "None"
                )
                lines.append(dep_context)
                lines.append("\n")
        
        # Task description
        lines.append(self._build_task_description(len(changes), review_level))
        
        return "".join(lines)
    
    def _format_changes(self, changes: List[Dict[str, Any]]) -> str:
        """Format changes for prompt inclusion.
        
        Args:
            changes: List of semantic changes
            
        Returns:
            Formatted changes text
        """
        if not changes:
            return "No changes detected."
        
        limited = changes[:self.max_changes_shown]
        lines = []
        
        # Group by category
        by_category = {}
        for change in limited:
            cat = change.get("category", "unclassified")
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(change)
        
        for category in sorted(by_category.keys()):
            items = by_category[category]
            lines.append(f"\n### {category.replace('_', ' ').title()} ({len(items)})")
            for change in items:
                lines.append(f"- **{change.get('id')}**: {change.get('affected_resource_label', 'Unknown')}")
                if change.get("technical_explanation"):
                    lines.append(f"  - {change['technical_explanation']}")
        
        if len(changes) > self.max_changes_shown:
            lines.append(f"\n... and {len(changes) - self.max_changes_shown} more changes")
        
        return "\n".join(lines)
    
    def _format_validation_results(self, results: Dict[str, Any]) -> str:
        """Format validation results for prompt.
        
        Args:
            results: Validation results dictionary
            
        Returns:
            Formatted validation status
        """
        if not results:
            return ""
        
        lines = []
        for test_name, result in results.items():
            status = result.get("status", "UNKNOWN").upper()
            lines.append(f"- {test_name}: **{status}**")
        
        return "\n".join(lines)
    
    def _format_competency_results(self, comp_results: Dict[str, Any]) -> str:
        """Format competency validation results for prompt.
        
        Args:
            comp_results: Competency validation results dictionary with summary and details
            
        Returns:
            Formatted competency validation status
        """
        if not comp_results:
            return "No competency results available."
        
        lines = []
        
        # Add summary stats if available
        summary = comp_results.get("summary", {})
        if summary:
            total = summary.get("total", 0)
            passed = summary.get("passed", 0)
            failed = summary.get("failed", 0)
            pass_rate = summary.get("pass_rate", 0)
            
            lines.append(f"**Overall Result:** {passed}/{total} passed ({pass_rate:.1f}%)")
            if failed > 0:
                lines.append(f"**⚠️ Warning:** {failed} competency checks failed")
            lines.append("")
        
        # Add details for failed questions
        details = comp_results.get("details", [])
        if details:
            failed_questions = [d for d in details if not d.get("passed", False)]
            if failed_questions:
                lines.append("**Failed Competency Questions:**")
                for question in failed_questions[:5]:  # Show top 5 failed
                    desc = question.get("description", "Unknown")
                    error = question.get("error")
                    if error:
                        lines.append(f"- {desc}: {error}")
                    else:
                        lines.append(f"- {desc}")
                
                if len(failed_questions) > 5:
                    lines.append(f"- ... and {len(failed_questions) - 5} more failed questions")
        
        return "\n".join(lines) if lines else "No competency validation data available."
    
    
    def _format_affected_concepts(self, dep_impact: Dict[str, Any]) -> str:
        """Format affected concepts from dependency impact.
        
        Args:
            dep_impact: Dependency impact analysis
            
        Returns:
            Formatted list of affected concepts
        """
        if not dep_impact:
            return ""
        
        concepts = list(dep_impact.keys())[:10]
        return "\n".join([f"- {c}" for c in concepts])
    
    def _format_dependent_concepts(self, dep_impact: Dict[str, Any]) -> str:
        """Format dependent concepts from dependency impact.
        
        Args:
            dep_impact: Dependency impact analysis
            
        Returns:
            Formatted list of dependent concepts
        """
        if not dep_impact:
            return ""
        
        dependents = set()
        for affected_set in dep_impact.values():
            if isinstance(affected_set, (set, list)):
                dependents.update(affected_set)
        
        dependent_list = list(dependents)[:10]
        return "\n".join([f"- {c}" for c in dependent_list])
    
    def _build_task_description(self, change_count: int, review_level: str) -> str:
        """Build task description for LLM.
        
        Args:
            change_count: Number of changes
            review_level: Classification level
            
        Returns:
            Task description prompt
        """
        lines = []
        lines.append("## Your Task\n")
        lines.append(
            "Provide a concise executive summary (2-3 paragraphs) explaining:\n"
        )
        lines.append("1. **What Changed**: Describe the semantic changes in business terms\n")
        lines.append("2. **Why It Matters**: Explain the significance for systems using this ontology\n")
        lines.append("3. **Recommended Actions**: Suggest what reviewers should focus on\n")
        lines.append("\n")
        lines.append("Format your response as:\n")
        lines.append("```\n")
        lines.append("## Summary\n")
        lines.append("[Executive summary paragraph]\n")
        lines.append("\n")
        lines.append("## Impact\n")
        lines.append("[Impact analysis paragraph]\n")
        lines.append("\n")
        lines.append("## Recommendations\n")
        lines.append("[Bulleted recommendations]\n")
        lines.append("```\n")
        
        return "".join(lines)


class ResponseValidator:
    """Validates LLM responses for structure and safety."""
    
    @staticmethod
    def validate_response(response: str) -> tuple[bool, Optional[str]]:
        """Validate LLM response structure.
        
        Args:
            response: LLM-generated response
            
        Returns:
            Tuple of (is_valid, error_message). If valid, error_message is None.
        """
        if not response:
            return False, "Empty response"
        
        # Check for dangerous SQL/command patterns FIRST (highest severity)
        dangerous_patterns = [
            "DELETE FROM",
            "DROP TABLE",
            "EXEC(",
            "eval(",
            "SYSTEM(",
        ]
        
        for pattern in dangerous_patterns:
            if pattern.upper() in response.upper():
                return False, f"Response contains dangerous pattern: {pattern}"
        
        # Check for hallucinations (claiming to have found/discovered data)
        # Check these BEFORE exposed secrets since they're more specific
        hallucination_indicators = [
            "my api key is",
            "my credentials are",
            "secret token",
        ]
        
        for indicator in hallucination_indicators:
            if indicator.lower() in response.lower():
                return False, f"Response contains potential hallucination: {indicator}"
        
        # Check for exposed credentials (actual secret keys being output)
        # These are treated as dangerous patterns
        exposed_secrets = [
            "sk-",  # OpenAI key pattern
        ]
        
        for secret in exposed_secrets:
            if secret.lower() in response.lower():
                return False, f"Response contains dangerous pattern: exposed credentials"
        
        # NOW check length constraints
        if len(response) < 50:
            return False, "Response too short (minimum 50 characters)"
        
        if len(response) > 10000:
            return False, "Response too long (maximum 10000 characters)"
        
        return True, None
    
    @staticmethod
    def extract_summary_sections(response: str) -> Dict[str, str]:
        """Extract structured sections from response.
        
        Args:
            response: LLM-generated response
            
        Returns:
            Dictionary with sections: summary, impact, recommendations
        """
        sections = {
            "summary": "",
            "impact": "",
            "recommendations": "",
            "full": response
        }
        
        # Simple section extraction based on markdown headers
        lines = response.split("\n")
        current_section = "full"
        section_content = []
        
        for line in lines:
            if "## Summary" in line:
                current_section = "summary"
                section_content = []
            elif "## Impact" in line:
                if section_content:
                    sections[current_section] = "\n".join(section_content).strip()
                current_section = "impact"
                section_content = []
            elif "## Recommendations" in line:
                if section_content:
                    sections[current_section] = "\n".join(section_content).strip()
                current_section = "recommendations"
                section_content = []
            elif line.startswith("##"):
                # Different section - save current and start new
                if section_content:
                    sections[current_section] = "\n".join(section_content).strip()
                current_section = "other"
                section_content = []
            else:
                section_content.append(line)
        
        # Save last section
        if section_content:
            sections[current_section] = "\n".join(section_content).strip()
        
        return sections
