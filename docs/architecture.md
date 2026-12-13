# Architecture

## Overview

Semantic Change Review is built on the principle that **deterministic tools establish what changed and what can be verified**, while the LLM interprets these findings and explains their significance.

## Component Architecture

### 1. Data Layer (utils/)

**Responsibilities:**
- Loading RDF graphs from files and directories
- Git repository integration
- RDF term normalization
- Blank node matching using structural signatures

**Key Classes:**
- `RDFUtils`: Graph loading and term operations
- `GitUtils`: Git revision management

**Design Pattern:** Factory pattern for graph loading

---

### 2. Comparison Layer (comparison/)

**Responsibilities:**
- Detecting semantic changes between ontologies
- Classifying changes (added, removed, modified, etc.)
- Categorizing changes (editorial, structural, constraint relaxation, etc.)
- Analyzing OWL/RDF class relationships
- Analyzing SHACL shape changes
- Analyzing SKOS vocabulary changes

**Key Classes:**
- `SemanticChangeDetector`: Main change detection engine
- `SemanticChange`: Dataclass representing a single change

**Key Methods:**
- `compare(current, proposed)`: Returns list of SemanticChange objects

**Design Pattern:** Observer pattern for change detection

---

### 3. Validation Layer (validation/)

**Responsibilities:**
- Validating RDF syntax
- Validating with SHACL shapes (via pySHACL)
- Comparing validation outcomes between versions
- Tracking test status (passed, failed, not executed, inconclusive)

**Key Classes:**
- `RDFValidator`: RDF syntax validation
- `SHACLValidator`: SHACL shape validation
- `ComparisonValidator`: Cross-version comparison

**Key Methods:**
- `validate_syntax(graph)`: Returns ValidationResult
- `validate_with_shapes(data, shapes)`: Returns (conforms, results)

---

### 4. Impact Layer (impact/) [Milestone 2]

**Responsibilities:**
- Building dependency models from RDF
- Analyzing impact propagation
- Identifying affected resources

**Key Classes:**
- `DependencyAnalyzer`: Analyzes concept dependencies

---

### 5. Classification Layer (classification/) [Milestone 2]

**Responsibilities:**
- Classifying changes by risk level
- Applying review policies
- Determining review classification

**Key Classes:**
- `ChangeClassifier`: Change classification engine

---

### 6. Explanation Layer (explanation/) [Milestone 3]

**Responsibilities:**
- Generating business-readable explanations
- LLM provider abstraction
- Structured prompt construction
- Response validation

**Key Classes:**
- `LLMExplainer`: LLM-based explanation generator

---

### 7. Reporting Layer (reporting/)

**Responsibilities:**
- Assembling structured change reports
- Serializing to JSON and Markdown
- Building reports with ReportBuilder pattern

**Key Classes:**
- `ReviewReport`: Structured report dataclass
- `ReportBuilder`: Report construction

---

### 8. CLI Layer (cli.py)

**Responsibilities:**
- Command-line interface
- Coordinating comparison, validation, and reporting
- Supporting local directory and Git revision comparisons

**Commands:**
- `compare-local`: Compare two local directories
- `compare-git`: Compare two Git revisions
- `validate`: Validate a single ontology
- `scenario`: Run demonstration scenarios

---

## Data Flow

```
Input (Local Dir or Git Revision)
    ↓
[RDFUtils] Load graphs
    ↓
[SemanticChangeDetector] Compare and classify changes
    ↓
[RDFValidator] Validate both versions
    ↓
[SHACLValidator] Validate with shapes
    ↓
[Comparison Validator] Compare outcomes
    ↓
[ReportBuilder] Assemble report
    ↓
[LLMExplainer] Generate explanation (optional)
    ↓
Output (JSON/Markdown report + CLI display)
```

## Key Design Decisions

### 1. Blank Node Matching

Blank nodes are matched using structural signatures rather than relying on unstable identifiers. This prevents false positives when RDF serialization changes node naming.

```python
def get_blank_node_signature(graph, bnode):
    # Creates hash of outgoing properties and values
    # Enables matching across serializations
```

### 2. Deterministic vs. LLM Processing

- **Deterministic:** Change detection, validation, compatibility assessment
- **LLM:** Explanation, context interpretation, suggestion (never override deterministic results)

The LLM never invents validation results or dependencies.

### 3. Change Classification

Each change is tagged with:
- `ChangeType`: added, removed, modified, formatting_only
- `ChangeCategory`: editorial, additive, structural, constraint_relaxation, constraint_tightening, potentially_breaking, deprecation, removal, unclassified

This dual categorization enables:
- Filtering by risk level
- Identifying which changes require investigation
- Building policies on specific categories

### 4. Validation Status Tracking

Three distinct statuses to prevent false negatives:
- `PASSED`: Test ran and succeeded
- `FAILED`: Test ran and failed
- `NOT_EXECUTED`: Test not applicable (never reported as passed)

### 5. Git Integration

Uses temporary directories to extract revisions without modifying the repository. Supports:
- Commit hashes
- Branch names
- Tags
- File glob patterns

## Module Dependencies

```
cli.py
  ├── comparison/ (SemanticChangeDetector)
  ├── validation/ (RDFValidator, SHACLValidator)
  ├── reporting/ (ReportBuilder)
  ├── explanation/ (LLMExplainer)
  └── utils/ (load_graphs_from_directory, compare_git_revisions)

comparison/
  └── utils/ (normalize_term, get_classes_and_properties)

validation/
  └── (independent)

reporting/
  ├── comparison/ (SemanticChange)
  └── validation/ (ValidationResult)

explanation/
  └── (independent - will depend on LLM provider configs)

utils/
  └── (independent)
```

## Extension Points

### Adding LLM Providers

Implement `LLMExplainer.explain()` to support different providers:
- OpenAI GPT
- Anthropic Claude
- OpenAI-compatible APIs (Local Llama, etc.)

### Adding Semantic Reasoning

Extend `SemanticChangeDetector` to integrate OWL reasoners:
- Hermit
- Pellet
- FaCT++

### Adding Custom Validation Tests

Extend `RDFValidator` and `SHACLValidator` to add domain-specific checks:
- Custom SPARQL queries
- Domain-specific constraints
- Ontology-specific patterns

## Testing Strategy

1. **Unit Tests:** Individual components in isolation
2. **Integration Tests:** End-to-end scenario processing
3. **Example Scenarios:** Six demonstration scenarios with known expected results

No tests assume implementation details; all test behavior and contracts.
