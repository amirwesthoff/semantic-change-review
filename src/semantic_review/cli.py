"""Command-line interface for semantic change review."""

import click
from pathlib import Path
from typing import Optional
import json

from .comparison import SemanticChangeDetector
from .validation import RDFValidator, SHACLValidator, ComparisonValidator
from .reporting import ReportBuilder
from .utils import (
    load_graphs_from_directory,
    is_git_repository,
    compare_git_revisions,
)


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
def compare_local(
    current_dir: str,
    proposed_dir: str,
    pattern: str,
    output: Optional[str]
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
        
        # Validate both versions
        click.echo("Validating graphs...")
        validator = RDFValidator()
        current_valid = validator.validate_syntax(current_graph)
        proposed_valid = validator.validate_syntax(proposed_graph)
        
        # Build report
        report = ReportBuilder("Local Directory Comparison")
        report.set_versions(current_dir, proposed_dir)
        report.add_changes(changes)
        report.add_validation_results([current_valid], [proposed_valid])
        
        # Determine classification
        if len(changes) == 0:
            classification = "low-risk"
        elif any(c.requires_investigation for c in changes):
            classification = "specialist"
        else:
            classification = "standard"
        
        report.set_review_classification(classification)
        final_report = report.build()
        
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
        click.echo(f"Classification: {classification}")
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


def main():
    """Entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()
