"""Command-line interface for semantic change review."""

import click
from pathlib import Path
from typing import Optional
import json
import os
from dotenv import load_dotenv
import subprocess

from .comparison import SemanticChangeDetector
from .validation import RDFValidator, SHACLValidator, ComparisonValidator
from .validation.competency import CompetencyValidator, create_default_competency_questions
from .reporting import ReportBuilder
from .classification.classifier import ChangeClassifier
from .impact.dependency_analyzer import DependencyAnalyzer
from .explanation import LLMExplainer, LLMConfig, create_provider
from .utils import (
    load_graphs_from_directory,
    is_git_repository,
    compare_git_revisions,
)

# Load .env file if it exists
load_dotenv()


@click.group()
def cli():
    """Semantic Change Review - Deterministic semantic change detection and analysis."""
    pass


@cli.command()
@click.argument("current_dir", type=click.Path(exists=True, file_okay=False))
@click.argument("proposed_dir", type=click.Path(exists=True, file_okay=False))
@click.option(
    "--pattern",
    default="*.ttl",
    help="File pattern to match (default: *.ttl)"
)
@click.option(
    "--output",
    type=click.Path(),
    help="Output report path (JSON or Markdown)"
)
@click.option(
    "--analyze-dependencies",
    is_flag=True,
    help="Analyze dependency impacts (Milestone 2)"
)
@click.option(
    "--validate-competency",
    is_flag=True,
    help="Validate competency questions (Milestone 2)"
)
@click.option(
    "--explain",
    is_flag=True,
    help="Generate LLM-based explanation (Milestone 3)"
)
def compare_local(
    current_dir: str,
    proposed_dir: str,
    pattern: str,
    output: Optional[str],
    analyze_dependencies: bool,
    validate_competency: bool,
    explain: bool
):
    """Compare two local directories containing RDF/OWL/SHACL files."""
    click.echo("Loading graphs...")

    
    try:
        current_graph = load_graphs_from_directory(current_dir, pattern)
        proposed_graph = load_graphs_from_directory(proposed_dir, pattern)
        
        click.echo(f"Current: {len(current_graph)} triples")
        click.echo(f"Proposed: {len(proposed_graph)} triples")
        
        # Detect changes
        click.echo("Detecting semantic changes...")
        detector = SemanticChangeDetector()
        changes = detector.compare(current_graph, proposed_graph)
        
        click.echo(f"Found {len(changes)} changes")
        
        # M2: Classify changes
        click.echo("Classifying changes...")
        classifier = ChangeClassifier()
        classification_result = classifier.classify(changes)
        
        # Validate both versions
        click.echo("Validating graphs...")
        validator = RDFValidator()
        current_valid = validator.validate_syntax(current_graph)
        proposed_valid = validator.validate_syntax(proposed_graph)
        
        # M2: Analyze dependencies if requested
        dependency_impact = None
        if analyze_dependencies:
            click.echo("Analyzing dependencies...")
            analyzer = DependencyAnalyzer()
            current_deps = analyzer.analyze_dependencies(current_graph)
            
            # Find changed resource URIs
            changed_resources = {str(c.affected_resource) for c in changes}
            if changed_resources:
                dependency_impact = analyzer.analyze_impact(
                    current_deps, changed_resources
                )
                if dependency_impact:
                    for resource, affected in dependency_impact.items():
                        click.echo(f"  {resource} impacts {len(affected)} dependents")
        
        # M2: Validate competency questions if requested
        competency_results = None
        if validate_competency:
            click.echo("Validating competency questions...")
            comp_validator = CompetencyValidator()
            questions = create_default_competency_questions("http://example.org/")
            comp_validator.add_questions(questions)
            competency_results = comp_validator.validate(proposed_graph)
            comp_summary = comp_validator.get_summary(competency_results)
            click.echo(f"  Competency: {comp_summary['passed']}/{comp_summary['total']} passed")
        
        # Build report
        report = ReportBuilder("Local Directory Comparison")
        report.set_versions(current_dir, proposed_dir)
        report.add_changes(changes)
        report.add_validation_results([current_valid], [proposed_valid])
        
        # M3: Generate LLM explanation if requested
        explanation = None
        if explain:
            click.echo("Generating explanation...")
            
            # Try to load LLM configuration
            llm_config = LLMConfig.from_env()
            if llm_config:
                try:
                    provider = create_provider(llm_config)
                    explainer = LLMExplainer(provider)
                    
                    # Prepare report data for explanation
                    report_data = {
                        "changes": [
                            {
                                "id": c.id,
                                "category": c.category.value,
                                "technical_explanation": c.technical_explanation,
                                "affected_resource_label": c.affected_resource_label or str(c.affected_resource)
                            }
                            for c in changes
                        ],
                        "classification_result": {
                            "classification": classification_result.classification.value,
                            "priority": classification_result.priority,
                            "requires_approval": classification_result.requires_approval
                        },
                        "validation_results": {
                            "current": {k: {"status": v.status.value} for k, v in current_valid.results.items()} if hasattr(current_valid, 'results') else {},
                            "proposed": {k: {"status": v.status.value} for k, v in proposed_valid.results.items()} if hasattr(proposed_valid, 'results') else {}
                        },
                        "dependency_impact": dependency_impact
                    }
                    
                    # Add competency results if available
                    if competency_results:
                        report_data["competency_results"] = {
                            "summary": comp_validator.get_summary(competency_results),
                            "details": [r.to_dict() for r in competency_results]
                        }
                    
                    explanation = explainer.explain(
                        report_data,
                        use_llm=True,
                        include_validation=True,
                        include_dependencies=analyze_dependencies,
                        include_competency=bool(competency_results)
                    )
                    click.echo("Explanation generated successfully")
                except Exception as e:
                    click.echo(f"Warning: Could not generate LLM explanation: {e}", err=True)
            else:
                # Use fallback explanation generation
                explainer = LLMExplainer()
                
                report_data = {
                    "changes": [
                        {
                            "id": c.id,
                            "category": c.category.value,
                            "technical_explanation": c.technical_explanation,
                            "affected_resource_label": c.affected_resource_label or str(c.affected_resource)
                        }
                        for c in changes
                    ],
                    "classification_result": {
                        "classification": classification_result.classification.value,
                        "priority": classification_result.priority,
                        "requires_approval": classification_result.requires_approval
                    }
                }
                
                # Add competency results if available
                if competency_results:
                    report_data["competency_results"] = {
                        "summary": comp_validator.get_summary(competency_results),
                        "details": [r.to_dict() for r in competency_results]
                    }
                
                explanation = explainer.explain(
                    report_data,
                    use_llm=False,
                    include_competency=bool(competency_results)
                )
                click.echo("Template-based explanation generated (configure .env for LLM)")
        
        # Display results
        click.echo("\n" + "="*60)
        click.echo("CHANGE SUMMARY")
        click.echo("="*60)
        
        for change in changes:
            click.echo(f"\n{change.id}: {change.category.value}")
            click.echo(f"  Resource: {change.affected_resource_label or change.affected_resource}")
            if change.technical_explanation:
                click.echo(f"  Details: {change.technical_explanation}")
        
        click.echo("\n" + "="*60)
        click.echo(f"Classification: {classification_result.classification.value}")
        click.echo(f"Priority: {classification_result.priority}/10")
        click.echo(f"Rationale: {classification_result.rationale}")
        if classification_result.recommendations:
            click.echo("Recommendations:")
            for rec in classification_result.recommendations:
                click.echo(f"  - {rec}")
        click.echo("="*60)
        
        # Display explanation if generated
        if explanation:
            click.echo("\n" + "="*60)
            click.echo("EXPLANATION")
            click.echo("="*60)
            click.echo(explanation)
            click.echo("="*60)
        
        # Save report if output specified
        if output:
            output_path = Path(output)
            if output_path.suffix.lower() == ".json":
                final_report.save_json(output_path)
            else:
                final_report.save_markdown(output_path)
            click.echo(f"\nReport saved to {output_path}")
    
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@cli.command()
@click.argument("current_rev")
@click.argument("proposed_rev")
@click.option(
    "--pattern",
    multiple=True,
    default=["*.ttl", "*.owl", "*.rdf"],
    help="File patterns to include"
)
@click.option(
    "--repo",
    type=click.Path(exists=True, file_okay=False),
    default=".",
    help="Repository path"
)
@click.option(
    "--output",
    type=click.Path(),
    help="Output report path"
)
def compare_git(
    current_rev: str,
    proposed_rev: str,
    pattern: tuple,
    repo: str,
    output: Optional[str]
):
    """Compare two Git revisions."""
    if not is_git_repository(repo):
        click.echo(f"Error: {repo} is not a Git repository", err=True)
        raise click.Exit(1)
    
    click.echo(f"Comparing {current_rev} vs {proposed_rev}...")
    
    try:
        current_graph, proposed_graph = compare_git_revisions(
            current_rev,
            proposed_rev,
            list(pattern),
            repo
        )
        
        click.echo(f"Current: {len(current_graph)} triples")
        click.echo(f"Proposed: {len(proposed_graph)} triples")
        
        # Same analysis as local
        detector = SemanticChangeDetector()
        changes = detector.compare(current_graph, proposed_graph)
        
        click.echo(f"Found {len(changes)} changes")
        
        # Build and display report
        report = ReportBuilder("Git Revision Comparison")
        report.set_versions(current_rev, proposed_rev)
        report.add_changes(changes)
        
        if any(c.requires_investigation for c in changes):
            classification = "specialist"
        else:
            classification = "standard"
        
        report.set_review_classification(classification)
        final_report = report.build()
        
        click.echo("\n" + "="*60)
        click.echo("CHANGES")
        click.echo("="*60)
        
        for change in changes:
            click.echo(f"\n{change.id}: {change.category.value}")
            click.echo(f"  {change.technical_explanation}")
        
        if output:
            output_path = Path(output)
            if output_path.suffix.lower() == ".json":
                final_report.save_json(output_path)
            else:
                final_report.save_markdown(output_path)
            click.echo(f"\nReport saved to {output_path}")
    
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@cli.command()
@click.argument("ontology_path", type=click.Path(exists=True))
def validate(ontology_path: str):
    """Validate an RDF/OWL ontology."""
    click.echo(f"Validating {ontology_path}...")
    
    try:
        from .utils import load_graph
        graph = load_graph(ontology_path)
        
        validator = RDFValidator()
        syntax_result = validator.validate_syntax(graph)
        triple_result = validator.validate_triple_count(graph)
        
        click.echo(f"\nRDF Syntax: {syntax_result.status}")
        if syntax_result.details:
            click.echo(f"  {syntax_result.details}")
        
        click.echo(f"Triple Count: {triple_result.status}")
        click.echo(f"  {triple_result.description}")
    
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@cli.command()
@click.argument("scenario_name")
def scenario(scenario_name: str):
    """Run a demonstration scenario."""
    example_dir = Path(__file__).parent.parent.parent / "examples" / "risk-management"
    
    scenario_map = {
        "scenario-1": "Editorial change",
        "scenario-2": "Constraint relaxation",
        "scenario-3": "Constraint tightening",
        "scenario-4": "Property removal",
        "scenario-5": "Class hierarchy change",
        "scenario-6": "Vocabulary deprecation",
    }
    
    if scenario_name not in scenario_map:
        click.echo(f"Unknown scenario: {scenario_name}", err=True)
        click.echo(f"Available: {', '.join(scenario_map.keys())}", err=True)
        raise click.Exit(1)
    
    click.echo(f"Running {scenario_map[scenario_name]}...")
    click.echo(f"(Scenario: {scenario_name})")
    
    # For now, just show placeholder
    click.echo("Scenario demonstration not yet implemented.")
    click.echo("Will be available after example scenarios are created.")


# Milestone 5: GitHub Integration Commands

@cli.command()
@click.option("--before", required=True, help="Git ref to compare from (e.g., main)")
@click.option("--after", required=True, help="Git ref to compare to (e.g., HEAD)")
@click.option("--output", type=click.Path(), help="Output JSON file for changes")
def detect_pr_changes(before: str, after: str, output: Optional[str]):
    """Detect RDF/OWL file changes between git revisions."""
    from .github_cli import get_git_diff
    
    try:
        changes = get_git_diff(before, after)
        
        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            with open(output, 'w') as f:
                json.dump(changes, f, indent=2)
            click.echo(f"Changes saved to {output}")
        else:
            click.echo(json.dumps(changes, indent=2))
            
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@cli.command()
@click.option("--before", required=True, help="Git ref to compare from (e.g., origin/main)")
@click.option("--after", required=True, help="Git ref to compare to (e.g., HEAD)")
@click.option("--output", type=click.Path(), help="Output JSON file for analysis")
@click.option("--explain", is_flag=True, help="Generate LLM explanations")
def analyze_pr(before: str, after: str, output: Optional[str], explain: bool):
    """Analyze semantic changes in a PR."""
    from .github_cli import analyze_pr_changes
    
    try:
        analysis = analyze_pr_changes(before, after, explain)
        
        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            with open(output, 'w') as f:
                json.dump(analysis, f, indent=2)
            click.echo(f"Analysis saved to {output}")
        else:
            click.echo(json.dumps(analysis, indent=2))
            
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


@cli.command()
@click.option("--analysis", required=True, type=click.Path(exists=True), 
              help="Analysis JSON file")
@click.option("--output", type=click.Path(), help="Output markdown file")
def generate_pr_report(analysis: str, output: Optional[str]):
    """Generate a markdown report from PR analysis."""
    from .github_cli import generate_pr_comment
    
    try:
        with open(analysis, 'r') as f:
            analysis_data = json.load(f)
        
        report = generate_pr_comment(analysis_data)
        
        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            with open(output, 'w') as f:
                f.write(report)
            click.echo(f"Report saved to {output}")
        else:
            click.echo(report)
            
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        raise click.Exit(1)


def main():
    """Entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()
