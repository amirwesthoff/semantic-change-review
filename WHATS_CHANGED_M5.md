# What Changed in Milestone 5 - User-Visible Changes

## The Enhancement

The LLM explanations are now **much deeper and more comprehensive** because they include semantic integrity information from competency question validation.

## What You Should See Now

### In the Results Tab (After Running Analysis)

Previously: Just showed detected changes summary
Now: **Still shows changes summary BUT NOW INCLUDES competency validation**

The analysis automatically:
1. Detects semantic changes (as before)
2. **Validates competency questions** (NEW)
   - 8 questions checking semantic health
   - Shows pass rate and failed questions
   - Stored for use in LLM explanations

### In the Export Tab (New LLM Explanation Behavior)

When you check "Generate explanation using LLM":

**Before (Superficial):**
```
## Semantic Change Review Summary
### Overview
This ontology change contains 215 semantic changes.
### Changes by Category
- **Additive**: 3 changes
- **Removal**: 205 changes
### Recommendations
1. Review all changes...
```

**After (Comprehensive - What LLM NOW Receives):**
```
## Detected Changes (215 changes)
...

## Classification Summary
...

## Competency Question Validation

### Semantic Integrity Assessment
**Overall Result:** 6/8 passed (75.0%)
**⚠️ Warning:** 2 competency checks failed

**Failed Competency Questions:**
- Class hierarchy?: No hierarchy found
- Property domains?: Missing domains
...
```

## How to Use

### Standard Workflow (No Changes)
1. Use Input tab to select files
2. Click "Run analysis"
3. View results - now includes competency validation

### LLM Explanation (Enhanced)
1. Go to Export tab
2. Check "Generate explanation using LLM"
3. **LLM will now see competency validation results**
4. Explanation will be much deeper, discussing semantic impact

### CLI Usage (Optional)
```bash
python -m semantic_review.cli compare-local before/ after/ \
  --validate-competency --explain
```

## What Competency Questions Check

The system validates that your ontology:
1. ✓ Defines at least one class
2. ✓ Defines at least one property  
3. ✓ Establishes class hierarchies
4. ✓ Assigns properties to domain classes
5. ✓ Defines property ranges
6. ✓ Documents classes with definitions
7. ✓ Has no orphaned classes
8. ✓ Has no circular inheritance

## Example: Scenario-1 Test

When you run analysis on scenario-1:
- **Before enhancement**: 215 changes detected, superficial explanation
- **After enhancement**: 215 changes detected + **8/8 competency checks passed**, LLM now understands semantic integrity is maintained

## Why This Matters

Competency questions answer: **"Can the ontology still support its core use cases?"**

- If pass rate is 100% ✓ → Changes preserve all semantic guarantees
- If pass rate drops 10-20% ⚠️ → Some semantic capabilities affected  
- If pass rate drops 50%+ 🔴 → Major semantic integrity issues

The LLM now explicitly knows this and can explain the **semantic impact** of changes, not just list what changed.

## Technical Details (If Interested)

What changed under the hood:
- Prompt builder now includes competency section in LLM prompts
- Streamlit app validates competency questions during analysis
- Results included in report_data passed to LLM
- LLM now receives complete semantic health picture

See: `USING_COMPETENCY_QUESTIONS.md` for more details.

## Troubleshooting

### "I don't see any change"
1. The app was **restarted successfully** - cache cleared
2. Run analysis again - competency validation runs automatically
3. When you check "Generate LLM explanation", it will include competency data

### "Still showing old explanation"
- Streamlit caches results - try:
  1. Click "Run analysis" again (top right)
  2. Wait for analysis to complete
  3. Check "Generate explanation using LLM" again

### "No competency results showing"
- For CLI: Use `--validate-competency` flag
- For Streamlit: Results are automatic - runs with every analysis

## Next Steps

Try this to see the enhancement in action:
1. Use Input tab with scenario-1 (examples/risk-management/scenarios/scenario-1)
2. Run analysis
3. Go to Export tab
4. Check "Generate explanation using LLM"
5. **Compare to before** - explanation should now discuss semantic integrity!

The competency section will show:
- Overall pass rate
- Which questions failed (if any)
- What it means for the ontology's capabilities
