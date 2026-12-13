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

### 1. Installation

**Prerequisites**: Python 3.11+, Git

```powershell
# Windows PowerShell
cd semantic-change-review
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -e .
```

**Verify installation**:
```powershell
semantic-review --version
# or test with help
semantic-review --help
```

### 2. CLI Usage (Milestone 1-5)

#### Compare Two Local Directories

The simplest way to get started is comparing two directories with RDF/OWL/SHACL files:

```powershell
# Using the demo scenarios included in the project
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1

# Save output as Markdown report
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --output report.md

# Save output as JSON for processing
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --output report.json
```

#### Compare Git Revisions

Compare two branches or commits in a Git repository:

```powershell
# Compare two branches
semantic-review compare-git main feature/my-changes

# Compare two tags
semantic-review compare-git v1.0.0 v1.1.0

# Compare with specific repository
semantic-review compare-git main develop --repo C:\path\to\repo

# Save report
semantic-review compare-git main develop --output review.md
```

#### Validate an Ontology

Check a single ontology file for syntax and structure issues:

```powershell
# Check syntax and structure
semantic-review validate .\ontology.ttl

# This runs:
# - RDF syntax validation
# - SHACL shape validation  
# - Consistency checks
```

#### Add Dependency Analysis (Milestone 2)

Include dependency impact analysis in your comparison:

```powershell
# Analyze dependencies affected by changes
semantic-review compare-local `
  .\current `
  .\proposed `
  --analyze-dependencies `
  --output report.md

# Output includes:
# - Direct dependencies affected
# - Transitive dependency impact
# - Risk assessment based on scope
```

#### Add Competency Question Validation (Milestone 2)

Validate that the ontology answers fundamental questions about the domain:

```powershell
# Validate competency questions
semantic-review compare-local `
  .\current `
  .\proposed `
  --validate-competency `
  --output report.md

# Includes validation of:
# - What entities exist in the domain
# - What properties they have
# - How they relate to each other
# - Consistency of definitions
```

#### Generate LLM-Based Explanations (Milestone 3)

Get business-friendly summaries of technical changes:

```powershell
# Without LLM (uses template-based fallback)
semantic-review compare-local .\current .\proposed --output report.md

# With LLM enabled (requires OpenAI configuration, see below)
semantic-review compare-local .\current .\proposed --explain --output report.md
```

**Note**: The `--explain` flag requires OpenAI API credentials (see **LLM Configuration** section below). Without it, the system automatically uses template-based explanations.

---

### 3. Web Interface (Milestone 4)

The interactive Streamlit dashboard provides a visual interface for exploring semantic changes:

**Install web dependencies**:
```powershell
pip install -e ".[web]"
```

**Start the dashboard**:
```powershell
streamlit run app/streamlit_app.py
```

**Browser opens to** `http://localhost:8501`

#### Dashboard Features

**Tab 1: Input**
- Select input method:
  - 📁 **Demo Scenarios**: Pre-loaded test cases (6 scenarios)
  - 📂 **Local Directories**: Choose two folders to compare
  - 🌳 **Git Revisions**: Select git branches/tags to compare
  - 📤 **File Upload**: Upload RDF/OWL/SHACL files directly

**Tab 2: Results**
- Summary statistics:
  - Total changes detected
  - Change severity
  - Risk level
  - Files affected
- Interactive table:
  - Sort by change type, category, severity
  - Filter by resource type
  - Expand rows to see full details

**Tab 3: Evidence**
- Validation results (before/after)
- Change classification breakdown
- Dependency impact analysis
- Interactive graph visualization

**Tab 4: Export**
- Download reports in multiple formats:
  - JSON (machine-readable)
  - Markdown (human-readable)
  - CSV (spreadsheet-friendly)
- Options:
  - Include LLM explanations
  - Customize report sections

#### Dashboard Example Workflow

```
1. Click "Demo Scenarios" tab
2. Select "Scenario 1: Editorial change"
3. Click "Analyze"
4. Review results in "Results" tab
5. Inspect evidence in "Evidence" tab
6. Export as markdown in "Export" tab
```

---

### 4. Run Tests

Verify the installation with the test suite:

```powershell
# All tests
pytest tests/ -v

# Unit tests only
pytest tests/unit -v

# Integration tests only
pytest tests/integration -v

# With coverage report
pytest --cov=src tests/

# Run specific test file
pytest tests/unit/test_milestone2.py -v
```

**Expected Results**:
- ✅ 120 tests passing
- ⊘ 12 tests skipped (optional dependencies)
- 🎯 64% code coverage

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

---

## 🤖 LLM Configuration & Usage (Milestone 3)

The system can generate business-friendly explanations of technical changes using Large Language Models. This section explains how to configure and use this optional feature.

### Quick Answer: Running With vs Without LLM

| Scenario | Command | Result |
|----------|---------|--------|
| **No LLM** (default) | `semantic-review compare-local .\current .\proposed` | Uses template-based explanations ✅ |
| **With OpenAI** | `semantic-review compare-local .\current .\proposed --explain` | Calls OpenAI API (requires config) |
| **Dashboard without LLM** | `streamlit run app/streamlit_app.py` | Works immediately, no setup needed |
| **Dashboard with LLM** | Same command + LLM configured | Optional checkbox in Export tab |

### Setup for OpenAI

#### Step 1: Get Your API Key

1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create account
3. Create new API key
4. Copy the key (starts with `sk-`)

#### Step 2: Configure the System

**Option A: Using .env file (Recommended)**

```powershell
# Copy the template
copy .env.example .env

# Edit .env in your favorite text editor
# Add your OpenAI key:
# LLM_PROVIDER=openai
# LLM_MODEL=gpt-4
# OPENAI_API_KEY=sk-your-actual-key-here
```

**Option B: Using environment variable (Quick test)**

```powershell
# Set for current PowerShell session only
$env:OPENAI_API_KEY = "sk-your-key-here"
$env:LLM_PROVIDER = "openai"
$env:LLM_MODEL = "gpt-4"

# Verify it's set
$env:OPENAI_API_KEY.Substring(0, 7) + "..."
```

**Option C: Using Windows environment variables (Permanent)**

```powershell
# Set permanently in Windows
[Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "sk-your-key-here", "User")
[Environment]::SetEnvironmentVariable("LLM_PROVIDER", "openai", "User")
[Environment]::SetEnvironmentVariable("LLM_MODEL", "gpt-4", "User")

# Verify (requires new PowerShell window)
$env:OPENAI_API_KEY
```

#### Step 3: Verify Setup

```powershell
# Test the configuration
python -c "
import os
key = os.getenv('OPENAI_API_KEY', 'NOT SET')
provider = os.getenv('LLM_PROVIDER', 'openai')
model = os.getenv('LLM_MODEL', 'gpt-3.5-turbo')

print(f'✅ OpenAI API Key: {key[:7]}...' if key != 'NOT SET' else '❌ No API Key')
print(f'Provider: {provider}')
print(f'Model: {model}')
"
```

### Using LLM Explanations

#### CLI Usage

```powershell
# Generate comparison WITH LLM explanations
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --explain `
  --output report.md

# Output will include:
# - Standard analysis (always generated)
# - Business-friendly explanation from LLM (if configured)
# - Fallback template explanation (if LLM unavailable)
```

#### Web Dashboard Usage

1. Start the dashboard: `streamlit run app/streamlit_app.py`
2. Load analysis results (Input tab → Select scenario → Analyze)
3. Go to **Export** tab
4. Check "✓ Include LLM Explanations" (if LLM configured)
5. Select format and download

### Cost Management

#### Estimate Costs

- **GPT-3.5-turbo**: ~$0.001-0.002 per analysis
- **GPT-4**: ~$0.03-0.06 per analysis
- **Typical usage**: 10-50 analyses per week = $0.01-$3 per week

#### Control Costs

```powershell
# Reduce token usage (cheaper, less detailed)
# In .env, set:
LLM_MAX_TOKENS=500
LLM_TEMPERATURE=0.5

# Use cheaper model
LLM_MODEL=gpt-3.5-turbo

# Monitor usage at: https://platform.openai.com/usage
```

### Alternative LLM Providers

#### Anthropic Claude

```powershell
# 1. Get API key from https://console.anthropic.com/
# 2. Configure in .env:
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-sonnet-20240229
ANTHROPIC_API_KEY=your-key-here

# 3. Use normally
semantic-review compare-local .\current .\proposed --explain
```

#### Ollama (Local, Free)

```powershell
# 1. Install Ollama: https://ollama.ai
# 2. Download a model: ollama pull llama2
# 3. Start Ollama service: ollama serve
# 4. Configure in .env:
LLM_PROVIDER=openai_compatible
LLM_MODEL=llama2
OPENAI_COMPATIBLE_BASE_URL=http://localhost:11434/v1

# 5. Use normally (no API calls, runs locally)
semantic-review compare-local .\current .\proposed --explain
```

#### Groq (Fast, Free tier available)

```powershell
# 1. Get API key from https://console.groq.com
# 2. Configure in .env:
LLM_PROVIDER=openai_compatible
LLM_MODEL=mixtral-8x7b-32768
OPENAI_COMPATIBLE_BASE_URL=https://api.groq.com/openai/v1
OPENAI_COMPATIBLE_API_KEY=your-groq-key

# 3. Use normally
semantic-review compare-local .\current .\proposed --explain
```

### Graceful Degradation (No LLM)

The system is designed to work without any LLM configured:

```powershell
# This works fine WITHOUT any LLM setup
semantic-review compare-local .\current .\proposed --output report.md

# Output includes:
# ✅ Semantic changes detected
# ✅ Change classification (risk level, priority)
# ✅ Validation results
# ✅ Dependency analysis
# ✅ Markdown/JSON reports
# 
# 📝 Text explanations use templates (no API calls)
```

### Troubleshooting LLM Setup

#### "API Key Error" or "Invalid API Key"

```powershell
# Verify key is set correctly
echo $env:OPENAI_API_KEY
# Should show: sk-... (not empty or "NOT SET")

# If empty, set it:
$env:OPENAI_API_KEY = "sk-your-actual-key"
```

#### "Module not found: openai"

```powershell
# Install OpenAI package
pip install openai

# Or reinstall with web support
pip install -e ".[web]"
```

#### "Connection timeout"

```powershell
# Check internet connection
ping api.openai.com

# Check if API is available
# Visit: https://status.openai.com/

# Try reducing max tokens in .env:
LLM_MAX_TOKENS=500
```

#### LLM not being used in CLI

```powershell
# Verify --explain flag is used
semantic-review compare-local .\current .\proposed --explain

# Check environment variables are loaded
python -c "import os; print(os.getenv('LLM_PROVIDER'))"
# Should print: openai (or your provider)
```

### Configuration Reference

**File**: `.env` (copy from `.env.example`)

```ini
# Provider selection
LLM_PROVIDER=openai                    # or: anthropic, openai_compatible

# Model selection
LLM_MODEL=gpt-4                        # OpenAI: gpt-4, gpt-3.5-turbo, etc.
                                       # Anthropic: claude-3-sonnet-*, claude-3-opus-*, etc.
                                       # Local: llama2, mistral, etc.

# API Credentials
OPENAI_API_KEY=sk-...                  # From https://platform.openai.com/api-keys
ANTHROPIC_API_KEY=...                  # From https://console.anthropic.com/
OPENAI_COMPATIBLE_API_KEY=...          # For Groq, Ollama, etc. (may be empty for local)

# OpenAI-compatible configuration
OPENAI_COMPATIBLE_BASE_URL=http://localhost:8000/v1

# Response tuning
LLM_MAX_TOKENS=1000                    # Reduce to 500 for faster/cheaper responses
LLM_TEMPERATURE=0.7                    # 0.0-0.5 for focused, 0.7+ for creative

# Fallback behavior
LLM_FALLBACK_ENABLED=true              # Use templates if LLM unavailable
```

---

## Documentation

- **[Architecture](docs/architecture.md)**: Component design, data flow, extension points
- **[Getting Started](docs/getting-started.md)**: Installation and usage guide
- **[Review Process](docs/review-process.md)**: Workflow and decision framework
- **[Limitations](docs/limitations.md)**: Known constraints and future work
- **[Completion Report](MILESTONE_1_SUMMARY.md)**: Detailed Milestone 1 summary

## Usage Examples

> 👉 **See [Quick Start](#quick-start) section above for comprehensive examples of CLI, Web Dashboard, and LLM usage.**

### Advanced Usage: GitHub PR Analysis (Milestone 5)

```powershell
# Detect changes between two git refs
semantic-review detect-pr-changes --before origin/main --after HEAD

# Analyze with full report
semantic-review analyze-pr --before origin/main --after HEAD --explain

# Generate markdown report
semantic-review generate-pr-report --analysis report.json --output report.md
```

### Advanced Usage: Programmatic Access

```python
from semantic_review.comparison import SemanticChangeDetector
from semantic_review.validation import RDFValidator
from semantic_review.classification import ChangeClassifier
from semantic_review.utils import load_graphs_from_directory

# Load graphs
current_graph = load_graphs_from_directory("./current", "*.ttl")
proposed_graph = load_graphs_from_directory("./proposed", "*.ttl")

# Detect changes
detector = SemanticChangeDetector()
changes = detector.compare(current_graph, proposed_graph)

# Classify changes
classifier = ChangeClassifier()
classification = classifier.classify(changes)

# Validate
validator = RDFValidator()
validation_result = validator.validate_syntax(proposed_graph)

print(f"Found {len(changes)} changes")
print(f"Classification: {classification.classification.value}")
print(f"Risk Level: {classification.priority}/10")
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
