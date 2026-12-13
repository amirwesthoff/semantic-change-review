# Getting Started

## Installation

### Prerequisites

- **Python 3.11 or newer** (Windows PowerShell, macOS Terminal, or Linux shell)
- **Git** (for Git integration features)

### Step 1: Create Virtual Environment

```powershell
# Windows PowerShell
cd semantic-change-review
python -m venv venv
.\venv\Scripts\Activate.ps1
```

```bash
# macOS/Linux
cd semantic-change-review
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Package

```powershell
# Install in development mode with all dependencies
pip install -e .

# Install with development tools (testing, linting)
pip install -e ".[dev]"

# Install with web interface support
pip install -e ".[web]"
```

### Step 3: Verify Installation

```powershell
semantic-review --help
```

You should see the CLI help output with available commands.

## Running Tests

```powershell
pytest tests/unit -v
pytest tests/integration -v
pytest  # Run all tests
```

## Using the CLI

### Compare Two Local Directories

Compare semantic changes between two directories:

```powershell
# Compare current and proposed versions
semantic-review compare-local .\examples\risk-management\current .\examples\risk-management\scenarios\scenario-1

# Save report to file
semantic-review compare-local .\current .\proposed --output report.md
semantic-review compare-local .\current .\proposed --output report.json
```

### Compare Git Revisions

Compare changes between Git commits/branches:

```powershell
# Compare two branches
semantic-review compare-git main feature/my-changes

# Compare specific commits
semantic-review compare-git abc123def ghijkl456 --repo C:\path\to\repo

# Compare tags
semantic-review compare-git v1.0.0 v1.1.0

# Save report
semantic-review compare-git main develop --output review.md
```

### Validate Ontology

Validate an RDF/OWL ontology:

```powershell
semantic-review validate .\ontology.ttl
semantic-review validate .\shapes.ttl
```

### Run Demonstration Scenario

```powershell
# List available scenarios
semantic-review scenario --help

# Run a scenario
semantic-review scenario scenario-1
```

## Web Interface (Milestone 4)

```powershell
pip install -e ".[web]"
streamlit run app/streamlit_app.py
```

This will open a web browser with the demonstration interface.

## Configuration

### Optional: LLM Integration

To enable LLM-based explanations (optional):

```powershell
# Copy example configuration
cp .env.example .env

# Edit .env with your settings
# Example for OpenAI:
# LLM_PROVIDER=openai
# LLM_API_KEY=sk-...
# LLM_MODEL=gpt-4-turbo-preview
# LLM_TEMPERATURE=0.3
```

**Supported Providers:**
- `openai`: OpenAI GPT models
- `anthropic`: Anthropic Claude
- `openai-compatible`: Local Llama, Ollama, etc.

The application works without LLM configuration - all deterministic analysis remains functional.

## Understanding the Output

### Change Summary

Each detected change includes:
- **ID**: Unique change identifier (change-0001, etc.)
- **Category**: Change type (additive, structural, constraint_relaxation, etc.)
- **Resource**: Affected ontology concept
- **Details**: Technical explanation of the change

### Classification

The report includes a review classification:
- **low-risk**: Editorial or minor additive changes
- **standard**: Moderate changes requiring review
- **specialist**: Changes requiring domain expertise
- **blocked**: Failed validation or breaking changes

## Examples

### Scenario 1: Editorial Change

```powershell
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --output editorial-report.md
```

Expected output: Mostly formatting/comment changes with no semantic impact.

### Scenario 2: Constraint Relaxation

```powershell
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-2 `
  --output constraint-report.md
```

Expected output: Changes to cardinality or domain/range constraints.

## Troubleshooting

### "semantic-review: command not found"

- Ensure virtual environment is activated: `.\venv\Scripts\Activate.ps1`
- Reinstall: `pip install -e .`

### "No module named 'rdflib'"

- Install dependencies: `pip install -e .`

### Git integration not working

- Verify Git is installed: `git --version`
- Use absolute paths: `--repo C:\full\path\to\repo`

### Tests fail

- Ensure development tools are installed: `pip install -e ".[dev]"`
- Check Python version: `python --version` (requires 3.11+)

## Development

### Project Structure

```
src/semantic_review/
├── comparison/        # Semantic change detection
├── validation/        # SHACL and RDF validation
├── reporting/         # Report generation
├── explanation/       # LLM integration (optional)
├── impact/           # Dependency analysis (Milestone 2)
├── classification/   # Risk classification (Milestone 2)
├── utils/            # RDF and Git utilities
└── cli.py            # Command-line interface

examples/
├── risk-management/
│   ├── current/      # Baseline ontology
│   ├── scenarios/    # Demonstration scenarios
│   ├── data/         # Sample RDF data
│   └── dependencies/ # Dependency models

tests/
├── unit/             # Unit tests
└── integration/      # End-to-end tests
```

### Adding Custom Analysis

Extend `SemanticChangeDetector` in `src/semantic_review/comparison/detector.py`:

```python
class SemanticChangeDetector:
    def compare(self, current: Graph, proposed: Graph) -> List[SemanticChange]:
        # Add custom analysis here
        self._detect_custom_changes(current, proposed)
```

### Adding New Validation Tests

Extend validators in `src/semantic_review/validation/validator.py`:

```python
class RDFValidator:
    @staticmethod
    def validate_custom(graph: Graph) -> ValidationResult:
        # Custom validation logic
        return ValidationResult(...)
```

## Next Steps

1. **Explore Demonstration Scenarios**: Run each scenario and examine the reports
2. **Review Documentation**: Read `docs/architecture.md` and `docs/review-process.md`
3. **Configure Optional LLM**: Set up `.env` for business-readable explanations
4. **Adapt Examples**: Modify demonstration ontology for your domain
5. **Integrate with CI/CD**: Deploy GitHub Actions workflow (Milestone 5)

## Support

- Read [Architecture documentation](docs/architecture.md)
- Review [Limitations documentation](docs/limitations.md)
- Check [Review Process](docs/review-process.md)
- Run tests: `pytest -v`

---

**Version**: 0.1.0 (Milestone 1: Deterministic Foundation)

For latest updates and contribution guidelines, see the main README.
