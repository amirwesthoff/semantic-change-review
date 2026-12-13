# Review Process

## Overview

Semantic Change Review implements a deterministic review process that separates:
1. **What changed** (deterministic tools)
2. **What it means** (semantic analysis)
3. **What matters** (business context)

## Review Workflow

```
┌─────────────────────────────────────────────────────────────┐
│ INPUT: Current and Proposed RDF/OWL/SHACL                 │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │  RDF Parsing & Loading  │
        │  (Deterministic)        │
        └────────────┬────────────┘
                     │
        ┌────────────▼─────────────────┐
        │ Semantic Change Detection    │
        │ - OWL class changes          │
        │ - Property modifications     │
        │ - SHACL shape updates        │
        │ - SKOS vocabulary changes    │
        │ (Deterministic)              │
        └────────────┬─────────────────┘
                     │
        ┌────────────▼────────────────────┐
        │ Change Classification           │
        │ - Type (added/removed/modified) │
        │ - Category (impact level)       │
        │ - Risk assessment               │
        │ (Deterministic)                 │
        └────────────┬────────────────────┘
                     │
        ┌────────────▼──────────────────┐
        │ Validation                     │
        │ - RDF syntax check             │
        │ - SHACL shape validation       │
        │ - Compatibility assessment     │
        │ (Deterministic)                │
        └────────────┬──────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Impact Analysis              │
        │ - Dependency mapping         │
        │ - Affected resources         │
        │ (Deterministic)              │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ LLM Explanation (Optional)   │
        │ - Business-readable summary  │
        │ - Risk interpretation        │
        │ - Recommendations            │
        │ (Assisted, never invents)    │
        └────────────┬────────────────┘
                     │
        ┌────────────▼─────────────────┐
        │ Review Classification         │
        │ - low-risk: Can be auto-approved
        │ - standard: Needs review     │
        │ - specialist: Expert needed  │
        │ - blocked: Requires fixes    │
        │ (Policy-based)               │
        └────────────┬─────────────────┘
                     │
      ┌──────────────▼──────────────┐
      │ OUTPUT: Structured Report   │
      │ - JSON for systems          │
      │ - Markdown for humans       │
      │ - HTML dashboard (future)   │
      └─────────────────────────────┘
```

## Change Categories Explained

### Editorial
**Definition:** Comments, labels, documentation changes with no formal semantic impact.

**Example:** Updating a class comment from "A risk" to "A potential risk that impacts business objectives"

**Review Action:** Typically auto-approved; informational only.

### Additive
**Definition:** New classes, properties, or axioms added without modifying existing definitions.

**Example:** Adding a new Risk subclass `OperationalRisk`

**Review Action:** Standard review - verify necessity and correctness.

### Structural
**Definition:** Changes to class hierarchies, property domains/ranges, or ontology structure.

**Example:** Adding a superclass to an existing class

**Review Action:** Specialist review - impacts downstream reasoning and inferences.

### Constraint Relaxation
**Definition:** Removing or weakening validation constraints, cardinality limits, or domain/range restrictions.

**Example:** Changing Risk owner from required (minCardinality 1) to optional (minCardinality 0)

**Review Action:** Specialist review - may allow previously invalid data.

### Constraint Tightening
**Definition:** Adding or strengthening constraints that may invalidate existing data.

**Example:** Reducing maximum number of Risk treatments from 10 to 5

**Review Action:** Specialist review - requires data migration assessment.

### Potentially Breaking
**Definition:** Removals or modifications that may break dependent systems or applications.

**Example:** Removing a widely-used property or class

**Review Action:** Blocked until impact assessment complete.

### Deprecation
**Definition:** Marking concepts as deprecated while maintaining backward compatibility.

**Example:** Setting a SKOS concept `deprecation: true`

**Review Action:** Standard review - provides migration period.

### Removal
**Definition:** Deleting classes, properties, or concepts from ontology.

**Example:** Completely removing the `LegacyRisk` class

**Review Action:** Blocked - requires explicit stakeholder approval.

## Review Classification

The system assigns a review classification based on detected changes:

| Classification | Criteria | Action |
|---|---|---|
| **low-risk** | Only editorial changes; no structural modifications | May be auto-approved |
| **standard** | Additive or minor changes requiring normal review | Route to subject matter expert |
| **specialist** | Structural changes, constraint modifications | Route to ontology specialist |
| **blocked** | Breaking changes, failed validation | Requires fixes before proceeding |

## Validation Framework

### Validation Types

1. **RDF Syntax Validation**
   - Checks RDF is well-formed
   - Status: Pass/Fail/Inconclusive

2. **SHACL Shape Validation**
   - Validates data against shapes
   - Compares current vs proposed conformance
   - Status: Pass/Fail/Not Supported

3. **Compatibility Assessment**
   - Identifies records newly failing under proposed shapes
   - Identifies records newly passing
   - Assesses data migration impact

### Validation Status

- **PASSED**: Test executed successfully
- **FAILED**: Test executed and found issues
- **NOT_EXECUTED**: Test not applicable (never reported as passed)
- **NOT_SUPPORTED**: Test cannot run (missing tool)
- **INCONCLUSIVE**: Unable to determine result

## Decision Support

The system provides evidence for human decisions:

```
DETERMINISTIC FINDINGS
├── Exact changes detected
├── Validation results (pass/fail/inconclusive)
├── Affected resources identified
└── Dependent concepts mapped

ANALYSIS
├── Change category assessment
├── Risk level evaluation
└── Compatibility implications

RECOMMENDATION (Optional LLM)
├── Business-readable summary
├── Practical implications
├── Questions for reviewer
└── Suggested next steps

HUMAN DECISION
└── Approve / Request Changes / Reject
```

## For Different Stakeholders

### Business/Product Owner
1. Read LLM-generated explanation
2. Review compatibility assessment
3. Assess business impact
4. Approve or request changes

### Ontology Specialist
1. Review detected changes
2. Examine validation results
3. Check dependency analysis
4. Verify semantic correctness
5. Approve or recommend modifications

### Data Governance Officer
1. Review compatibility findings
2. Assess data migration impact
3. Check dependency implications
4. Approve or request data preparation

### System Administrator
1. Review structural changes
2. Check affected applications
3. Plan implementation timing
4. Coordinate deployment

## Best Practices

### Before Making Changes
1. Document the business rationale
2. Identify affected stakeholders
3. Plan validation strategy
4. Consider backward compatibility

### During Proposal
1. Use clear naming conventions
2. Update all documentation
3. Create test data scenarios
4. Consider migration paths

### During Review
1. Focus on evidence, not opinions
2. Verify LLM explanations against facts
3. Consider long-term implications
4. Document decisions
5. Plan communication

### After Approval
1. Document approved changes
2. Plan rollout strategy
3. Prepare stakeholder communication
4. Set up monitoring
5. Plan rollback procedure

## Limitations

- **No automatic reasoning**: OWL reasoning requires optional Hermit/Pellet integration
- **Limited SHACL coverage**: Complex SHACL constructs may not validate
- **No inference validation**: Downstream reasoning must be manually verified
- **LLM interpretations**: Optional explanations may contain errors
- **Dependency mapping**: Requires explicit dependency documentation

See [Limitations](limitations.md) for complete details.

## Examples

### Example 1: Editorial Change Approval

```
Input: Comment updated on Risk class

Deterministic Output:
├─ Change: Modified comment
├─ Category: Editorial
├─ Impact: None on formal semantics
└─ Classification: low-risk

Recommendation: "Only documentation changed. No semantic impact."

Action: Auto-approve (or standard review if policy requires)
```

### Example 2: Constraint Relaxation Review

```
Input: Risk hasOwner changed from minCardinality 1 to 0

Deterministic Output:
├─ Change: Removed cardinality restriction
├─ Category: Constraint relaxation
├─ Validation: Existing data still valid
└─ Classification: standard

Recommendation: "Risk can now have no owner. Affects governance rules.
 Review existing processes and approve if intentional."

Action: Route to governance team for decision
```

### Example 3: Blocking Change

```
Input: Risk class removed entirely

Deterministic Output:
├─ Change: Class removal
├─ Category: Potentially breaking
├─ Dependencies: 15 properties, 8 shapes, 42 instances found
└─ Classification: blocked

Recommendation: "Critical class removed. 15 dependent properties affected.
 Data migration plan required. 42 existing risk records need handling."

Action: Blocked - requires explicit mitigation before approval
```

---

**Always remember**: The system detects *what* changed. Humans decide *whether* it's acceptable.
