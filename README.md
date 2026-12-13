# Semantic Change Review PoC

A deterministic semantic change detection and analysis system for RDF/OWL/SHACL ontologies and vocabularies.

## Overview

Semantic Change Review demonstrates how changes to RDF/OWL ontologies, SHACL shapes, and SKOS vocabularies can be reviewed with minimal specialist knowledge. It combines:

- **Deterministic semantic change detection** using RDFLib and graph canonicalization
- **Automated validation** (SHACL, syntax, consistency checks)
- **Compatibility assessment** comparing validation outcomes
- **Semantic impact analysis** via dependency graphs
- **LLM-assisted explanations** for business-readable summaries (optional)
- **GitHub integration** for pull request reviews
- **Web interface** for scenario exploration

## Architecture Principle

**Deterministic tools establish what changed and what can be verified.** The LLM interprets these findings, explains their significance, and suggests considerations. The LLM never invents validation results, dependencies, or business consequences.

## Quick Start

### Prerequisites

- Python 3.11 or newer
- Git

### Installation

```powershell
# Clone or extract the repository
cd semantic-change-review

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest
```

### CLI Usage

```powershell
# Compare local directories
semantic-review compare-local .\examples\risk-management\current .\examples\risk-management\scenarios\scenario-1

# Compare Git revisions
semantic-review compare-git main feature/my-changes

# Run a demonstration scenario
semantic-review scenario scenario-1

# Validate an ontology
semantic-review validate .\path\to\ontology.ttl
```

### Web Interface

```powershell
pip install -e ".[web]"
streamlit run app/streamlit_app.py
```

## Project Structure

```
semantic-change-review/
├── README.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── .env.example
├── src/
│   └── semantic_review/
│       ├── __init__.py
│       ├── cli.py
│       ├── comparison/
│       │   ├── __init__.py
│       │   └── detector.py
│       ├── classification/
│       │   ├── __init__.py
│       │   └── classifier.py
│       ├── validation/
│       │   ├── __init__.py
│       │   └── validator.py
│       ├── impact/
│       │   ├── __init__.py
│       │   └── dependency_analyzer.py
│       ├── explanation/
│       │   ├── __init__.py
│       │   ├── llm_provider.py
│       │   └── deterministic_explainer.py
│       ├── reporting/
│       │   ├── __init__.py
│       │   ├── report.py
│       │   └── formatter.py
│       └── utils/
│           ├── __init__.py
│           ├── rdf_utils.py
│           └── git_utils.py
├── app/
│   └── streamlit_app.py
├── examples/
│   ├── risk-management/
│   │   ├── current/
│   │   │   ├── ontology.ttl
│   │   │   ├── shapes.ttl
│   │   │   └── vocabulary.ttl
│   │   ├── scenarios/
│   │   │   ├── scenario-1/
│   │   │   ├── scenario-2/
│   │   │   └── ...
│   │   ├── data/
│   │   │   └── sample-instances.ttl
│   │   ├── dependencies/
│   │   │   └── dependencies.ttl
│   │   └── competency-questions/
│   │       └── questions.yaml
│   └── config/
│       └── review-policies.yaml
├── tests/
│   ├── __init__.py
│   ├── unit/
│   │   ├── test_detector.py
│   │   ├── test_classifier.py
│   │   ├── test_validator.py
│   │   ├── test_dependency_analyzer.py
│   │   └── test_report.py
│   └── integration/
│       └── test_scenarios.py
├── .github/
│   └── workflows/
│       └── semantic-review.yml
└── docs/
    ├── architecture.md
    ├── getting-started.md
    ├── review-process.md
    └── limitations.md
```

## Milestones

### Milestone 1: Deterministic Foundation ✓ (In Progress)
- Repository structure
- Demonstration ontology
- RDF parsing and semantic comparison
- Change classification
- SHACL validation
- CLI
- Automated tests

### Milestone 2: Compatibility and Impact
- Validation comparison
- Competency-question tests
- Dependency analysis
- Structured reports
- Review policy rules

### Milestone 3: LLM Explanation
- Provider abstraction
- Structured LLM inputs/outputs
- Business-readable explanations
- Deterministic fallback

### Milestone 4: Web Interface
- Scenario selection
- Analysis execution
- Review dashboard
- Evidence inspection

### Milestone 5: GitHub Integration
- Git revision comparison
- GitHub Actions workflow
- Pull request summaries
- Documentation

## Documentation

- [Architecture](docs/architecture.md)
- [Getting Started](docs/getting-started.md)
- [Review Process](docs/review-process.md)
- [Limitations](docs/limitations.md)

## License

MIT
