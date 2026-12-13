# Using Competency Questions with LLM Explanations

## Quick Start

### CLI Usage

Generate comprehensive LLM explanation that includes competency question validation:

```bash
python -m semantic_review.cli compare-local \
  path/to/before \
  path/to/after \
  --validate-competency \
  --explain
```

This will:
1. Detect semantic changes
2. Classify changes
3. Validate competency questions on proposed version
4. Generate LLM-enhanced explanation including semantic integrity assessment

### Streamlit App Usage

1. Open the Streamlit app:
   ```bash
   streamlit run app/streamlit_app.py
   ```

2. Use the Input tab to select files
3. Click "Run analysis"
4. The Results tab will automatically:
   - Detect changes
   - Validate competency questions
   - Display change summary

5. Go to the Export tab:
   - Check "Generate explanation using LLM"
   - Explanation will include competency validation results

## What Competency Questions Do

Competency questions validate that the ontology:

1. **CQ-1**: Defines at least one class
2. **CQ-2**: Defines at least one property
3. **CQ-3**: Establishes class hierarchies (subclass relationships)
4. **CQ-4**: Assigns properties to domain classes
5. **CQ-5**: Defines property ranges
6. **CQ-6**: Documents classes with definitions
7. **CQ-7**: Has no orphaned classes (all connected to hierarchy)
8. **CQ-8**: Has no circular inheritance relationships

## Understanding the Output

### Competency Section in LLM Explanation

When competency validation is included, you'll see:

```
## Competency Question Validation

### Semantic Integrity Assessment
**Overall Result:** 7/8 passed (87.5%)
**⚠️ Warning:** 1 competency check failed

**Failed Competency Questions:**
- Class hierarchy?: No hierarchy found

Competency validation checks whether the ontology maintains semantic integrity and
supports the essential use cases it was designed to handle. Failing competency questions
indicate potential impact on systems that rely on the ontology's semantic guarantees.
```

This tells you:
- **Pass rate**: Overall semantic health (87.5% = good)
- **Failed questions**: Which semantic guarantees are broken (class hierarchy missing)
- **Implications**: Why this matters for dependent systems

## Interpreting Results

### High Pass Rate (90%+)
✅ The ontology maintains strong semantic integrity after changes
- Safe to deploy in most scenarios
- Minimal risk to dependent systems

### Medium Pass Rate (70-90%)
⚠️ Some semantic guarantees are compromised
- Review failed questions carefully
- May require migration period for dependent systems
- Consider mitigation strategies

### Low Pass Rate (<70%)
🔴 Significant semantic integrity issues
- Major changes to ontology structure
- Could break dependent systems
- Requires extensive review and testing
- Plan migration strategy

## Customizing Competency Questions

To use custom competency questions instead of defaults:

```python
from semantic_review.validation.competency import CompetencyValidator, CompetencyQuestion, QuestionType

validator = CompetencyValidator()

# Add custom question
custom_question = CompetencyQuestion(
    id="custom-1",
    description="Your custom semantic check",
    question_type=QuestionType.COUNT,
    sparql_query="SELECT (COUNT(?x) as ?count) WHERE { ... }",
    expected_result_type="integer",
    validation_rule="Your rule description"
)

validator.add_question(custom_question)
results = validator.validate(graph)
```

## Exporting Results

### JSON Export
Includes full competency validation data:
```json
{
  "competency_results": {
    "summary": {
      "total": 8,
      "passed": 7,
      "failed": 1,
      "pass_rate": 87.5
    },
    "details": [...]
  }
}
```

### Markdown Export
Includes competency section in readable format:
```markdown
## Competency Question Validation

### Semantic Integrity Assessment
**Overall Result:** 7/8 passed (87.5%)
...
```

## Best Practices

1. **Always validate competency questions** when reviewing ontology changes
2. **Review failed questions carefully** - they indicate semantic impact
3. **Plan migrations** if competency pass rate drops significantly
4. **Document custom questions** if using non-default questions
5. **Track competency over time** to monitor ontology health

## Troubleshooting

### No competency results showing
- Ensure you used `--validate-competency` flag in CLI
- Or check that Streamlit app ran analysis (competency runs automatically)

### All questions failing
- Check ontology has basic classes and properties
- Verify SPARQL queries can execute on your graph
- May indicate corrupted or empty ontology

### Unexpected failures
- Some questions depend on ontology structure conventions
- Review question-specific validation rules
- Consider custom questions aligned with your ontology design

## See Also

- [MILESTONE5_ENHANCEMENT.md](MILESTONE5_ENHANCEMENT.md) - Technical details
- [MILESTONE5_SUMMARY.md](MILESTONE5_SUMMARY.md) - Implementation overview
- `src/semantic_review/validation/competency.py` - Question framework
- `src/semantic_review/explanation/prompt_builder.py` - LLM formatting
