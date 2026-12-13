# Milestone 4: Web Interface - Streamlit Dashboard

## Overview

Milestone 4 provides an interactive web dashboard for the Semantic Change Review system, enabling non-technical users to explore, analyze, and understand semantic changes in RDF/OWL ontologies without using the command line.

## Features

### 1. **Demo Scenario Exploration**
- Pre-loaded demonstration scenarios from the examples directory
- One-click scenario selection and analysis
- Interactive browsing of ontology versions

### 2. **Flexible Input Modes**
- **Demo Scenarios**: Built-in examples for learning and testing
- **Local Directories**: Compare any two local ontology directories
- **Git Revisions**: Compare any two Git commits/branches/tags
- **File Upload**: Direct file upload without file system access

### 3. **Semantic Change Analysis**
- Visual summary of detected changes (added, removed, modified)
- Filterable and sortable change table
- Expandable change details with triple information
- RDF term normalization and display

### 4. **Evidence Inspection**
- **Validation Results**: Syntax validation comparison between versions
- **Change Classification**: Risk-based classification (high/medium/low)
- **Dependency Analysis**: Visualize concept relationships
- **Drill-down Details**: Inspect individual violations and dependencies

### 5. **Report Generation & Export**
- **JSON Export**: Complete structured data export
- **Markdown Export**: Formatted narrative report with summaries
- **CSV Export**: Spreadsheet-compatible change list
- **LLM Explanations**: Optional AI-generated business-readable summaries

### 6. **Professional UI**
- Responsive multi-tab interface
- Consistent styling and color schemes
- Progress indicators for long-running operations
- Error handling with helpful messages
- Mobile-friendly design

## Installation

### Prerequisites
- Python 3.11+
- Semantic Change Review package installed

### Setup

```bash
# Install with web interface optional dependency
pip install -e ".[web]"

# Or install Streamlit separately
pip install streamlit>=1.28.0
```

### Configuration

Create or edit `.env` file for LLM integration (optional):

```bash
# .env
LLM_PROVIDER=openai  # or anthropic, openai_compatible
LLM_MODEL=gpt-4-turbo
OPENAI_API_KEY=sk-...

# Or use environment variables
export OPENAI_API_KEY=sk-...
```

## Usage

### Start the Web Interface

```bash
# Run from project root
streamlit run app/streamlit_app.py

# Or specify custom port
streamlit run app/streamlit_app.py --server.port 8502

# Or via CLI
semantic-review web
```

The interface will open at `http://localhost:8501`

### Workflow

1. **Input Selection Tab**
   - Choose input mode (Demo/Local/Git/Upload)
   - Configure comparison parameters
   - Click "Run Analysis" to start

2. **Results Tab**
   - Review summary statistics
   - Browse change table with filters
   - Expand individual changes for details
   - See validation status

3. **Evidence Tab**
   - Inspect validation details
   - Classify changes by risk
   - Analyze dependency relationships
   - Review violation details

4. **Export Tab**
   - Generate and download reports
   - Choose export format (JSON/Markdown/CSV)
   - Optional: Add LLM-generated explanations

## Application Architecture

### Component Structure

```
streamlit_app.py
├── Session State & Caching
│   ├── Cached detector, validator, classifier instances
│   └── Analysis results storage
├── Sidebar Configuration
│   └── Input mode selection
├── Input Tab
│   ├── Demo scenario loader
│   ├── Local directory input
│   ├── Git revision input
│   └── File upload interface
├── Results Tab
│   ├── Summary statistics display
│   ├── Changes table with filtering
│   └── Change detail expansion
├── Evidence Tab
│   ├── Validation results display
│   ├── Classification results
│   └── Dependency analysis
└── Export Tab
    ├── Report data preparation
    ├── Export options (JSON/Markdown/CSV)
    └── LLM explanation integration
```

### Data Flow

```
User Input (Sidebar)
    ↓
Input Tab Selection (Local/Git/Upload/Demo)
    ↓
Run Analysis Button
    ↓
Load Graphs → Detect Changes → Validate
    ↓
Store in Session State
    ↓
Display in Results Tab
    ↓
User Navigation to Evidence/Export Tabs
    ↓
Classification/Dependencies (on demand)
    ↓
Report Generation & Export
```

### Session State Management

The app uses Streamlit's session state for:
- **analysis_requested**: Flag to trigger analysis
- **changes**: List of detected SemanticChange objects
- **before_validation**: Baseline validation results
- **after_validation**: Proposed validation results
- **classifications**: Change risk classifications
- **before_graph**: Baseline RDF graph
- **after_graph**: Proposed RDF graph

### Caching Strategy

Resource-intensive objects are cached at the session level:
- `get_detector()`: SemanticChangeDetector instance
- `get_validator()`: RDFValidator instance
- `get_classifier()`: ChangeClassifier instance
- `get_dependency_analyzer()`: DependencyAnalyzer instance

## User Interface Details

### Tabs

| Tab | Purpose |
|-----|---------|
| **Input** | Select input source and configure comparison |
| **Results** | View detected changes with filtering and details |
| **Evidence** | Inspect validation, classification, dependencies |
| **Export** | Generate and download reports |

### Input Modes

#### Demo Scenarios
- Automatic scenario discovery from `examples/risk-management/scenarios/`
- One-click selection and analysis
- Pre-configured baseline comparison

#### Local Directories
- Text input fields for before/after paths
- File discovery and RDF loading
- Support for `.ttl`, `.owl`, `.rdf` files

#### Git Revisions
- Repository path input
- File glob pattern configuration
- Revision/branch/tag specification
- Automatic checkout and cleanup

#### File Upload
- Drag-and-drop file upload
- Support for multiple files
- Separate before/after upload areas

### Results Display

#### Summary Section
- Metric cards showing: Total Changes, Added, Removed, Modified
- Color-coded metrics for quick understanding

#### Change Table
- Sortable columns: Type, Category, Subject, Predicate
- Multi-select filtering by type and category
- Pagination for large result sets (100+ changes)

#### Detail View
- Expandable change details
- RDF term display with truncation
- Full URI/IRI display on hover

### Evidence Inspector

#### Validation Evidence
- Side-by-side before/after validation status
- Test count and violation details
- Expandable violation list

#### Classification Evidence
- Risk level distribution (High/Medium/Low)
- Metric cards for each risk category
- Detailed classification rationale

#### Dependency Evidence
- Dependency graph visualization (JSON display)
- Outgoing and incoming edge lists
- Impact propagation analysis

### Export Options

#### JSON Export
- Complete structured data export
- All changes with full RDF triples
- Validation results and classifications
- Timestamps and metadata

#### Markdown Export
- Formatted narrative report
- Summary statistics with counts
- Change highlights (first 10 shown)
- Professional formatting for sharing

#### CSV Export
- Spreadsheet-compatible format
- Change list (Type, Category, Subject, Predicate)
- Up to 100 changes per export
- Excel/Google Sheets compatible

## Configuration Options

### Streamlit Configuration (`.streamlit/config.toml`)

```toml
[theme]
primaryColor = "#1f77b4"        # Primary accent color
backgroundColor = "#ffffff"     # Page background
secondaryBackgroundColor = "#f0f2f6"  # Sidebar/widget bg
textColor = "#262730"          # Text color
font = "sans serif"            # Font family

[client]
showErrorDetails = true        # Show full error messages

[server]
headless = true               # Disable dev UI
port = 8501                   # Port for web server
```

### Environment Configuration (.env)

```bash
# LLM Configuration (optional)
LLM_PROVIDER=openai
LLM_MODEL=gpt-4-turbo
OPENAI_API_KEY=sk-...

# Or for Anthropic
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Or for local LLM
LLM_PROVIDER=openai_compatible
OPENAI_COMPATIBLE_BASE_URL=http://localhost:8000/v1
OPENAI_API_KEY=any-key
```

## Deployment

### Local Development

```bash
streamlit run app/streamlit_app.py --logger.level=debug
```

### Production Deployment

#### Using Streamlit Cloud

```bash
# Push to GitHub and connect via Streamlit Cloud
# https://share.streamlit.io
```

#### Using Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e ".[web]"
EXPOSE 8501
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.headless", "true"]
```

#### Using systemd (Linux)

```ini
[Unit]
Description=Semantic Change Review Web Interface
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/semantic-change-review
ExecStart=/usr/bin/python -m streamlit run app/streamlit_app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Troubleshooting

### App won't start
- Check Python version: `python --version` (requires 3.11+)
- Verify Streamlit installation: `pip show streamlit`
- Check for port conflicts: `streamlit run app/streamlit_app.py --server.port 8502`

### Analysis hangs or times out
- Large ontologies may require more time
- Try reducing file size or using demo scenarios
- Check system memory availability

### LLM explanations not working
- Verify `.env` configuration with correct API keys
- Check API rate limits and quotas
- Test API connectivity: `curl https://api.openai.com/v1/models`

### Validation results empty
- Ensure SHACL shapes are present in ontology
- Check RDF graph loading with CLI: `semantic-review validate`
- Verify file permissions and format

## Performance Characteristics

### Typical Performance

| Operation | Time | Notes |
|-----------|------|-------|
| Load demo scenario | <1s | Pre-loaded example ontologies |
| Compare small graphs | 1-3s | <10K triples each |
| Detect changes | 2-5s | Depends on similarity |
| Validate syntax | <1s | Per graph |
| Classify changes | 1-2s | Policy-based classification |
| Generate explanation | 3-10s | LLM API call latency |

### Memory Usage

- Base app: ~100MB
- Loaded graph: ~50-100MB per 10K triples
- Session state: Grows with analysis results

### Scalability Limits

- Max recommended graph size: 100K triples
- Max recommended change count: 10K+ (pagination)
- Concurrent users: 1 (single-threaded Streamlit)

## Known Limitations

1. **Single User**: Streamlit is single-threaded; not designed for concurrent users
2. **Large Graphs**: Performance degrades with 100K+ triple graphs
3. **Git Integration**: Not yet fully implemented (placeholder)
4. **No Result Caching**: Each analysis re-runs from scratch
5. **Limited Visualization**: Changes shown as tables, not graphs

## Future Enhancements

1. **Result Caching**: Cache analysis results to avoid re-running
2. **Graph Visualization**: Interactive Cytoscape.js graphs for dependencies
3. **Streaming Results**: Progressive display of results as analysis progresses
4. **Multi-user Support**: Upgrade to Dash or similar for concurrent users
5. **Advanced Filtering**: SPARQL-based custom filtering
6. **Annotation System**: Add notes and comments to changes
7. **Collaboration**: Comment threads and discussion features
8. **Historical Tracking**: Compare multiple revisions over time
9. **Custom Rules**: User-defined change classification rules
10. **API Endpoint**: REST API for programmatic access

## Testing

### Manual Testing Workflow

1. Start app: `streamlit run app/streamlit_app.py`
2. Test Demo Scenarios input mode
3. Test Local Directories with example files
4. Test File Upload with TTL files
5. Test filtering and sorting in Results tab
6. Test export options in Export tab

### Automated Testing

```bash
# Run Streamlit app tests
pytest tests/integration/ -v -k streamlit

# Test specific features
pytest tests/integration/test_streamlit_ui.py::test_demo_scenarios -v
```

## Related Documentation

- [Architecture](../docs/architecture.md): System design and components
- [Getting Started](../docs/getting-started.md): CLI usage and examples
- [Milestone 3: LLM Explanations](../MILESTONE_3_SUMMARY.md): LLM integration details
- [CLI Reference](../docs/cli-reference.md): Command-line tool documentation

## Support

For issues, feature requests, or contributions:
- Create an issue on GitHub
- See CONTRIBUTING.md for development guidelines
- Check existing issues for solutions
