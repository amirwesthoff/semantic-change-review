# Milestone 5 Enhancement: LLM Explanation with Competency Questions

## Overview

Enhanced the LLM explanation generation to be **deeper and more comprehensive** by incorporating competency question results. Previously, the LLM explanation was superficial because it only received information about detected changes, validation status, and classification. 

This enhancement ensures the LLM now understands:
1. **Semantic integrity checks** - Which competency questions passed/failed
2. **Impact indicators** - How changes affect the ontology's core use cases
3. **System health** - Whether the proposed version maintains essential capabilities

## Key Changes

### 1. Enhanced Prompt Builder (`prompt_builder.py`)

**Added competency validation section template:**
```python
COMPETENCY_CONTEXT_TEMPLATE = """## Competency Question Validation

### Semantic Integrity Assessment
{competency_results}

Competency validation checks whether the ontology maintains semantic integrity and
supports the essential use cases it was designed to handle. Failing competency questions
indicate potential impact on systems that rely on the ontology's semantic guarantees."""
```

**Added method to format competency results:**
- `_format_competency_results()` - Converts competency validation data into human-readable format for the LLM
- Includes summary stats (pass rate, failed count)
- Lists specific failed questions with error details
- Prioritizes critical failures

**Enhanced `build_explanation_prompt()` method:**
- Added `include_competency` parameter (default: True)
- Includes competency section in prompt when available
- Maintains backward compatibility with existing code

### 2. Updated LLM Provider (`llm_provider.py`)

**Enhanced `explain()` method:**
- Added `include_competency` parameter
- Routes parameter through to `_explain_with_llm()`

**Enhanced `_explain_with_llm()` method:**
- Accepts and passes `include_competency` to `build_explanation_prompt()`

### 3. CLI Integration (`cli.py`)

**When competency validation is enabled:**
1. Runs competency question validation on proposed version
2. Collects results using `CompetencyValidator.validate()`
3. Gets summary statistics via `get_summary()`
4. Includes in report_data for LLM:
   ```python
   report_data["competency_results"] = {
       "summary": comp_validator.get_summary(competency_results),
       "details": [r.to_dict() for r in competency_results]
   }
   ```
5. Passes `include_competency=True` to explainer

**Both LLM and fallback paths now include competency data**

### 4. Streamlit App Integration (`streamlit_app.py`)

**Enhanced analysis workflow:**
1. Added import for `CompetencyValidator` and `create_default_competency_questions`
2. During analysis, validates competency questions on proposed version
3. Stores results in session state: `st.session_state.competency_results`
4. Includes competency data in report_data passed to explainer
5. Passes `include_competency` flag based on availability

**Key additions:**
```python
comp_validator = CompetencyValidator()
questions = create_default_competency_questions("http://example.org/")
comp_validator.add_questions(questions)
competency_results = comp_validator.validate(after_graph)

# Store for later use
st.session_state.competency_results = competency_results
st.session_state.comp_validator = comp_validator

# Include in report_data
report_data["competency_results"] = {
    "summary": comp_validator.get_summary(competency_results),
    "details": [r.to_dict() for r in competency_results]
}

# Pass to explainer
explanation = explainer.explain(
    report_data=report_data,
    use_llm=True,
    include_validation=True,
    include_dependencies=False,
    include_competency=bool(st.session_state.get("competency_results"))
)
```

## How It Works Now

### Before (Superficial)
LLM receives:
- List of detected changes
- Change categories and classifications
- Validation status (pass/fail)
- Priority and approval flags

Result: Generic explanation about what changed, without understanding impact on system capabilities

### After (Comprehensive)
LLM receives:
- All above information PLUS:
- **Competency validation results** showing which semantic integrity checks passed/failed
- **Pass rate** indicating overall ontology health
- **Failed question details** showing which use cases are affected

Result: LLM explains not just what changed, but whether the ontology can still support its core use cases

## Example Prompt Section

```
## Competency Question Validation

### Semantic Integrity Assessment
**Overall Result:** 6/8 passed (75.0%)
**⚠️ Warning:** 2 competency checks failed

**Failed Competency Questions:**
- Class hierarchy?: No hierarchy found
- Property domains?: Missing domains

Competency validation checks whether the ontology maintains semantic integrity and
supports the essential use cases it was designed to handle. Failing competency questions
indicate potential impact on systems that rely on the ontology's semantic guarantees.
```

This gives the LLM concrete information about semantic impact, enabling deeper analysis.

## Backward Compatibility

- All changes are backward compatible
- `include_competency` defaults to `True` but is optional
- Existing code without competency data still works
- Template-based fallback still functions if no competency data provided
- CLI works with or without `--validate-competency` flag

## Testing

Comprehensive integration test confirms:
1. ✓ Competency questions are validated during analysis
2. ✓ Results are formatted for LLM consumption  
3. ✓ Prompt builder includes competency section
4. ✓ LLM explainer receives competency data
5. ✓ Fallback template-based explanation works
6. ✓ Response validation ensures safety

## Files Modified

1. `src/semantic_review/explanation/prompt_builder.py`
   - Added `COMPETENCY_CONTEXT_TEMPLATE`
   - Added `_format_competency_results()` method
   - Enhanced `build_explanation_prompt()` with `include_competency` parameter

2. `src/semantic_review/explanation/llm_provider.py`
   - Enhanced `explain()` method with `include_competency` parameter
   - Enhanced `_explain_with_llm()` method to pass parameter through

3. `src/semantic_review/cli.py`
   - Added competency results to report_data for both LLM and fallback paths
   - Passes `include_competency` flag to explainer

4. `app/streamlit_app.py`
   - Added imports for competency validation
   - Added competency validation to analysis workflow
   - Stores competency results in session state
   - Includes competency data in report_data
   - Passes `include_competency` to explainer

## User Impact

### CLI Users
- Run with `--validate-competency --explain` to get comprehensive explanations
- Explanations now include semantic integrity assessment
- Better understanding of impact on dependent systems

### Streamlit App Users
- Competency validation runs automatically with each analysis
- LLM explanations are deeper and more comprehensive
- Can see which semantic capabilities are preserved/broken
- Export includes competency data for documentation

### LLM Providers
- With proper LLM configured in .env, explanations are now much richer
- LLM has explicit information about semantic integrity
- Can make better recommendations about review priorities
- Can highlight semantic compatibility issues

## Next Steps / Future Enhancements

1. **Question Customization** - Allow users to define custom competency questions per ontology
2. **Competency Visualization** - Add charts showing competency pass/fail rates over time
3. **Impact Scoring** - Weight failed competency questions by business criticality
4. **Semantic Diff** - Show which specific triple changes caused competency failures
5. **Migration Planning** - Generate migration guides based on competency impacts
