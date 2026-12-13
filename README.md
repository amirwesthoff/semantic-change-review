# Semantic Change Review PoC

A deterministic semantic change detection and analysis system for RDF/OWL/SHACL ontologies and vocabularies.

## ✅ Milestone 1: Deterministic Foundation (COMPLETE)

The core semantic change analysis engine is fully implemented and tested. See [MILESTONE_1_SUMMARY.md](MILESTONE_1_SUMMARY.md) for detailed completion report.

## ✅ Milestone 2: Compatibility and Impact (COMPLETE)

Dependency analysis, change classification, and competency questions are fully implemented. See [MILESTONE_2_SUMMARY.md](MILESTONE_2_SUMMARY.md) for detailed completion report.

**New Features**:
- **DependencyAnalyzer**: Extract and navigate RDF dependency graphs
- **ChangeClassifier**: Risk-based change classification (low-risk/standard/specialist/blocked)
- **CompetencyValidator**: SPARQL-based ontology validation
- **CLI Integration**: `--analyze-dependencies` and `--validate-competency` flags

## Overview

Semantic Change Review demonstrates how changes to RDF/OWL ontologies, SHACL shapes, and SKOS vocabularies can be reviewed with minimal specialist knowledge. It combines:

- **Deterministic semantic change detection** using RDFLib and graph canonicalization
- **Automated validation** (SHACL, syntax, consistency checks)
- **Compatibility assessment** comparing validation outcomes
- **Semantic impact analysis** via dependency graphs (Milestone 2)
- **LLM-assisted explanations** for business-readable summaries (Milestone 3, optional)
- **GitHub integration** for pull request reviews (Milestone 5)
- **Web interface** for scenario exploration (Milestone 4)

## Architecture Principle

**Deterministic tools establish what changed and what can be verified.** The LLM interprets these findings, explains their significance, and suggests considerations. The LLM never invents validation results, dependencies, or business consequences.

## Quick Start

### Installation

```powershell
# Windows PowerShell
cd semantic-change-review
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -e .
```

### Try It Now

```powershell
# Compare two local directories
semantic-review compare-local .\examples\risk-management\current .\examples\risk-management\scenarios\scenario-1

# Generate a report
semantic-review compare-local .\current .\proposed --output report.md

# Validate an ontology
semantic-review validate .\ontology.ttl

# Run tests
pytest tests/unit -v
```

### Web Interface (Milestone 4)

```powershell
pip install -e ".[web]"
streamlit run app/streamlit_app.py
```

## Project Structure

```
semantic-change-review/
├── README.md                          # This file
├── MILESTONE_2_SUMMARY.md             # M2 completion report
├── LICENSE                            # MIT License
├── pyproject.toml                     # Dependencies and packaging
├── src/
│   └── semantic_review/
│       ├── cli.py                     # CLI commands
│       ├── comparison/                # Semantic change detection
│       │   └── detector.py
│       ├── validation/                # SHACL and RDF validation
│       │   └── validator.py
│       ├── reporting/                 # Report generation
│       │   └── report.py
│       ├── classification/            # Change classification (M2)
│       │   └── classifier.py
│       ├── impact/                    # Dependency analysis (M2)
│       │   └── dependency_analyzer.py
│       ├── validation/                # Validation framework (M1/M2)
│       │   ├── validator.py
│       │   └── competency.py          # Competency questions (M2)
│       ├── explanation/               # LLM integration (M3)
│       └── utils/                     # RDF and Git utilities
│           ├── rdf_utils.py
│           └── git_utils.py
├── examples/
│   └── risk-management/               # Demonstration ontology
│       ├── current/                   # Baseline version
│       │   ├── ontology.ttl
│       │   ├── shapes.ttl
│       │   └── vocabulary.ttl
│       ├── scenarios/                 # 6 test scenarios
│       └── dependencies.ttl           # Dependency models (M2)
├── tests/
│   ├── unit/                          # Unit tests (100% pass)
│   │   ├── test_detector.py           # M1 tests
│   │   ├── test_validator.py          # M1 tests
│   │   ├── test_report.py             # M1 tests
│   │   ├── test_rdf_utils.py          # M1 tests
│   │   └── test_milestone2.py         # M2 tests (27 tests)
│   └── integration/                   # E2E tests
├── docs/
│   ├── architecture.md                # System design
│   ├── getting-started.md             # Installation guide
│   ├── review-process.md              # Review workflow
│   └── limitations.md                 # Known limitations
└── app/
    └── streamlit_app.py               # Web UI (Milestone 4)
```

## Features

### ✅ Implemented (Milestones 1-4)

#### Milestone 1: Deterministic Foundation
- **Semantic Change Detection**
  - OWL/RDFS class and property changes
  - SHACL shape modifications
  - SKOS vocabulary updates
  - Blank node matching via structural signatures
  - Change classification (editorial, structural, breaking, etc.)

- **Validation Framework**
  - RDF syntax checking
  - SHACL shape validation
  - Validation status tracking (passed/failed/not_executed/inconclusive)
  - Compatibility assessment between versions

- **Report Generation**
  - JSON format (machine-readable)
  - Markdown format (human-readable)
  - Structured change summary
  - Validation results
  - Review classification

- **CLI Commands**
  - `compare-local`: Compare two local directories
  - `compare-git`: Compare Git revisions
  - `validate`: Single ontology validation
  - `scenario`: Demonstration scenarios (framework)

- **Testing**
  - 17 unit tests (100% pass rate)
  - 42% code coverage (86% in validation)
  - Real ontology with 6 test scenarios
  - No external service dependencies

#### Milestone 2: Compatibility and Impact
- **Dependency Analysis**
  - Extract and navigate RDF dependency graphs
  - Support for explicit, hierarchy, property, shape, and SKOS dependencies
  - Circular dependency detection
  - Impact propagation analysis (transitive dependents)
  - 97 dependencies in demonstration ontology

- **Change Classification**
  - Risk-based review classification (4 levels)
  - Policy-based categorization (customizable)
  - Risk priority calculation (1-10 scale)
  - Automatic recommendation generation
  - 65 concepts analyzed in demonstration ontology

- **Competency Questions Framework**
  - SPARQL-based semantic validation
  - 8 built-in fundamental ontology questions
  - Multiple result type validation
  - Extensible framework for custom questions
  - 100% pass rate on demonstration ontology

- **CLI Enhancements**
  - `--analyze-dependencies` flag for impact analysis
  - `--validate-competency` flag for question validation
  - Enhanced output with priorities and recommendations

- **Testing**
  - 27 additional unit tests (100% pass rate)
  - 50% code coverage (84% in classifier, 61% in analyzer, 58% in competency)
  - Comprehensive integration with M1 components

#### Milestone 3: LLM Explanation
- **Provider Abstraction**: OpenAI, Anthropic, OpenAI-compatible backends (Ollama, Groq, local LLMs)
- **PromptBuilder**: Structured prompt construction from M2 analysis results
- **ResponseValidator**: Safety-first validation with dangerous pattern detection
- **LLMExplainer**: Main orchestrator with automatic fallback to template-based explanations
- **CLI Integration**: `--explain` flag for explanation generation
- **Comprehensive Testing**: 44 tests with 41 passing + 3 skipped for optional deps

#### Milestone 4: Web Interface
- **Interactive Dashboard**: 4-tab interface (Input, Results, Evidence, Export)
- **Multiple Input Modes**: Demo scenarios, local directories, Git revisions, file upload
- **Results Display**: Summary statistics, sortable/filterable change table, expandable details
- **Evidence Inspection**: Validation results, classification breakdown, dependency analysis
- **Report Export**: JSON, Markdown, CSV formats with optional LLM explanations
- **Session State**: Persistent analysis results across tab navigation
- **Resource Caching**: Performance optimization with @st.cache_resource
- **Testing**: 20 integration tests covering all M4 features, 100 total tests (100% pass rate)

#### Milestone 5: GitHub Integration
- **GitHub Actions Workflow**: Automatically analyzes RDF changes on pull requests
- **PR Comments**: Posts detailed analysis with risk assessments and change summaries
- **Status Checks**: Creates GitHub status checks with change severity indicators
- **Artifact Uploads**: Stores analysis results for audit trails and compliance
- **Issue Creation**: Automatically creates issues for high-risk (blocked) changes
- **CLI Commands**: 3 new commands for PR analysis and report generation
- **Git Integration**: Retrieves file content from git history for semantic analysis
- **Testing**: 20 integration tests covering all M5 features, 100 total tests (100% pass rate)

## ✅ Milestone 3: LLM Explanation (COMPLETE)

LLM-based explanation generation with multi-provider support is fully implemented and tested. See [MILESTONE_3_SUMMARY.md](MILESTONE_3_SUMMARY.md) for detailed completion report.

**New Features**:
- **Provider Abstraction**: OpenAI, Anthropic, OpenAI-compatible backends (Ollama, Groq, local LLMs)
- **PromptBuilder**: Structured prompt construction from M2 analysis results
- **ResponseValidator**: Safety-first validation with dangerous pattern detection
- **LLMExplainer**: Main orchestrator with automatic fallback to template-based explanations
- **CLI Integration**: `--explain` flag for explanation generation
- **Comprehensive Testing**: 44 tests with 41 passing + 3 skipped for optional deps

## ✅ Milestone 4: Web Interface (COMPLETE)

Comprehensive Streamlit web dashboard is fully implemented and tested. See [MILESTONE_4_SUMMARY.md](MILESTONE_4_SUMMARY.md) for detailed completion report.

**New Features**:
- **Interactive Dashboard**: 4-tab interface (Input, Results, Evidence, Export)
- **Multiple Input Modes**: Demo scenarios, local directories, Git revisions, file upload
- **Results Display**: Summary statistics, sortable/filterable change table, expandable details
- **Evidence Inspection**: Validation results, classification breakdown, dependency analysis
- **Report Export**: JSON, Markdown, CSV formats with optional LLM explanations
- **Session State**: Persistent analysis results across tab navigation
- **Resource Caching**: Performance optimization with @st.cache_resource
- **Comprehensive Testing**: 20 integration tests covering all M4 features

## ✅ Milestone 5: GitHub Integration (COMPLETE)

GitHub Actions workflow for automatic semantic change analysis in pull requests is fully implemented and tested. See [MILESTONE_5_SUMMARY.md](MILESTONE_5_SUMMARY.md) for detailed completion report.

**New Features**:
- **GitHub Actions Workflow**: Automatically analyzes RDF changes on pull requests
- **PR Comments**: Posts detailed analysis results with risk assessments
- **Status Checks**: Creates GitHub status checks with change severity
- **Artifact Uploads**: Stores analysis results for audit and compliance
- **Issue Creation**: Automatically creates issues for high-risk changes
- **CLI Commands**: 3 new commands for PR analysis automation
- **Comprehensive Testing**: 20 integration tests covering all M5 features

## Documentation

- **[Architecture](docs/architecture.md)**: Component design, data flow, extension points
- **[Getting Started](docs/getting-started.md)**: Installation and usage guide
- **[Review Process](docs/review-process.md)**: Workflow and decision framework
- **[Limitations](docs/limitations.md)**: Known constraints and future work
- **[Completion Report](MILESTONE_1_SUMMARY.md)**: Detailed Milestone 1 summary

## Usage Examples

### Compare Local Directories

```powershell
semantic-review compare-local .\current .\proposed

# With report output
semantic-review compare-local .\current .\proposed --output review.md
```

### Compare Git Revisions

```powershell
# Compare branches
semantic-review compare-git main feature/my-changes --repo C:\path\to\repo

# Compare tags
semantic-review compare-git v1.0.0 v1.1.0

# Save report
semantic-review compare-git main develop --output report.json
```

### Validate Ontology

```powershell
semantic-review validate .\ontology.ttl
```

## Demonstration Ontology

The project includes a risk management ontology demonstrating:

- **OWL/RDFS**: 12 classes, 10 properties, class hierarchies, restrictions
- **SHACL**: 8 NodeShapes with cardinality, datatype, and class constraints
- **SKOS**: Controlled vocabulary with 15 concepts, narrower/broader relationships
- **Sample Data**: Instance data for testing validation
- **6 Scenarios**: Editorial, constraint relaxation, constraint tightening, removal, hierarchy, deprecation

## Command Reference

```
semantic-review compare-local <dir1> <dir2> [--pattern *.ttl] [--output report.md]
semantic-review compare-git <rev1> <rev2> [--repo .] [--pattern *.ttl] [--output report.json]
semantic-review validate <ontology.ttl>
semantic-review scenario <scenario-name>
```

## Development

### Run Tests

```powershell
pytest tests/unit -v              # Unit tests
pytest tests/integration -v       # Integration tests
pytest --cov=src                  # With coverage report
```

### Code Quality

```powershell
black src/                        # Format
ruff check src/                   # Lint
mypy src/                         # Type check
```

### Extend the System

Add custom validators in `src/semantic_review/validation/validator.py`:
```python
class RDFValidator:
    @staticmethod
    def validate_custom(graph: Graph) -> ValidationResult:
        # Your validation logic
        return ValidationResult(...)
```

Add custom change detection in `src/semantic_review/comparison/detector.py`:
```python
class SemanticChangeDetector:
    def compare(self, current: Graph, proposed: Graph) -> List[SemanticChange]:
        self._detect_custom_changes(current, proposed)
```

## Requirements

- **Python**: 3.11 or newer
- **Git**: For Git integration features
- **Dependencies**: RDFLib, pySHACL, Click, Pydantic (auto-installed)

No Docker, cloud services, or administrator privileges required for local analysis.

## Configuration (Optional)

For LLM-based explanations (Milestone 3):

```powershell
cp .env.example .env
# Edit .env with API keys and model names
```

Supported providers: OpenAI, Anthropic, OpenAI-compatible (Ollama, local LLMs, etc.)

## License

MIT License - See [LICENSE](LICENSE) file

## Contributing

This PoC demonstrates the concept and is ready for:
- Publication as open-source reference implementation
- Adaptation to specific ontology domains
- Integration with existing knowledge management systems
- Extension with custom semantic rules

## Roadmap

- **Milestone 1 (COMPLETE)**: Deterministic analysis foundation ✅
- **Milestone 2 (COMPLETE)**: Impact and dependency analysis ✅
- **Milestone 3 (COMPLETE)**: LLM-assisted explanations ✅
- **Milestone 4 (COMPLETE)**: Web dashboard interface ✅
- **Milestone 5 (COMPLETE)**: GitHub Actions integration ✅

See [MILESTONE_1_SUMMARY.md](MILESTONE_1_SUMMARY.md), [MILESTONE_2_SUMMARY.md](MILESTONE_2_SUMMARY.md), [MILESTONE_3_SUMMARY.md](MILESTONE_3_SUMMARY.md), [MILESTONE_4_SUMMARY.md](MILESTONE_4_SUMMARY.md), and [MILESTONE_5_SUMMARY.md](MILESTONE_5_SUMMARY.md) for detailed progress and [docs/](docs/) for comprehensive guides.
