# Setup and Demonstration Guide

This guide answers your three main questions:
1. ✅ How to run/demonstrate the PoC (with CLI and Streamlit)
2. ✅ OpenAI setup and verification
3. ✅ How to switch between using LLM and running without

---

## Quick Answer Summary

| Question | Answer |
|----------|--------|
| **Run the PoC?** | Use `semantic-review compare-local` (CLI) or `streamlit run app/streamlit_app.py` (web) |
| **OpenAI API key?** | Likely not set in environment yet - see **OpenAI Setup** section below |
| **Switch LLM on/off?** | Use `--explain` flag on CLI; LLM is optional and auto-falls back to templates |

---

## 🚀 Part 1: Running & Demonstrating the PoC

### Scenario A: CLI (Command Line) - Fastest Way

The CLI is the quickest way to see the system in action:

```powershell
# 1. Navigate to project
cd C:\Users\amirw\Coding\Projects\semantic-change-review

# 2. Activate virtual environment (if needed)
.\venv\Scripts\Activate.ps1

# 3. Run comparison (uses built-in demo scenarios)
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1

# Output will show:
# ✓ 15 semantic changes detected
# ✓ Change classifications (editorial, structural, etc.)
# ✓ Validation results (before/after)
# ✓ Risk assessment
```

**What you'll see**:
```
============================================================
CHANGE SUMMARY
============================================================

id-001: editorial
  Resource: Risk Class
  Details: Added editorial metadata

id-002: structural  
  Resource: Mitigation Property
  Details: Changed cardinality constraint

...

============================================================
Classification: standard
Priority: 5/10
Rationale: Standard changes requiring normal review
============================================================
```

### Scenario B: CLI with Report Generation

Save the analysis to a file for review:

```powershell
# Generate Markdown report
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --output analysis-report.md

# File saved to: analysis-report.md
# Open in: Markdown viewer or any text editor

# Or generate JSON for processing
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --output analysis-report.json
```

### Scenario C: Web Dashboard (Streamlit)

Best for interactive exploration:

```powershell
# 1. Install web dependencies (one-time)
pip install -e ".[web]"

# 2. Start the dashboard
streamlit run app/streamlit_app.py

# Browser automatically opens to: http://localhost:8501
```

**What you'll see**:
- Left sidebar with 4 tabs
- **Tab 1 (Input)**: Select scenario or upload files
- **Tab 2 (Results)**: Interactive table of changes
- **Tab 3 (Evidence)**: Validation & dependency details
- **Tab 4 (Export)**: Download reports

### Scenario D: Comparing Your Own Files

```powershell
# Compare two local directories
semantic-review compare-local `
  C:\path\to\current\ontology `
  C:\path\to\proposed\ontology `
  --output my-analysis.md

# Or compare Git branches/commits
semantic-review compare-git main feature-branch --output analysis.md

# Or validate a single file
semantic-review validate C:\path\to\ontology.ttl
```

---

## 🔐 Part 2: OpenAI API Key Setup

### Step 1: Check Current Status

First, verify if your API key is already set:

```powershell
# Check environment variable
echo $env:OPENAI_API_KEY

# If you see: (empty)
#   → Key is NOT set, follow setup below
# If you see: sk-... (dots for security)
#   → Key IS set, skip to "Verify Setup"
```

### Step 2: Get Your OpenAI API Key

1. Go to: https://platform.openai.com/api-keys
2. Sign in (or create OpenAI account)
3. Click "Create new secret key"
4. Copy the key (looks like: `sk-proj-abc123...`)
5. **Important**: Save it securely - you can't see it again!

### Step 3: Configure the System

**Choose ONE of these methods:**

#### Method A: .env File (Recommended - Persistent)

```powershell
# 1. Copy template
copy .env.example .env

# 2. Edit .env file (open in VS Code or Notepad)
# Change these lines:
#   LLM_PROVIDER=openai
#   LLM_MODEL=gpt-4
#   OPENAI_API_KEY=sk-your-key-here

# 3. Save and close
# That's it! Settings persist across sessions
```

**File location**: `C:\Users\amirw\Coding\Projects\semantic-change-review\.env`

#### Method B: Environment Variable (Temporary - This Session Only)

```powershell
# Set for current PowerShell window only
$env:OPENAI_API_KEY = "sk-proj-your-actual-key-here"
$env:LLM_PROVIDER = "openai"
$env:LLM_MODEL = "gpt-4"

# Verify it was set
echo "API Key: $env:OPENAI_API_KEY"
echo "Provider: $env:LLM_PROVIDER"
```

**Note**: Settings are lost when you close PowerShell. Use Method A for persistence.

#### Method C: Windows Environment Variables (Permanent)

```powershell
# Set permanently in Windows (all PowerShell sessions)
[Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "sk-your-key", "User")
[Environment]::SetEnvironmentVariable("LLM_PROVIDER", "openai", "User")
[Environment]::SetEnvironmentVariable("LLM_MODEL", "gpt-4", "User")

# Close and reopen PowerShell for changes to take effect
# Verify with:
$env:OPENAI_API_KEY
```

**Note**: Changes take effect in NEW PowerShell windows, not current one.

### Step 4: Verify Setup

Run this verification script:

```powershell
python -c "
import os
key = os.getenv('OPENAI_API_KEY', 'NOT SET')
provider = os.getenv('LLM_PROVIDER', 'openai')
model = os.getenv('LLM_MODEL', 'gpt-3.5-turbo')

print('\n=== OpenAI Configuration ===')
if key == 'NOT SET':
    print('❌ API Key: NOT SET')
else:
    print(f'✅ API Key: {key[:7]}...{key[-3:]}')
print(f'Provider: {provider}')
print(f'Model: {model}')
print('\nNote: If key shows NOT SET, follow Setup steps above')
"
```

**Expected output if configured**:
```
=== OpenAI Configuration ===
✅ API Key: sk-proj-...xyz
Provider: openai
Model: gpt-4
```

---

## 🎛️ Part 3: Running WITH and WITHOUT LLM

### Run WITHOUT LLM (Works Immediately - No Setup Needed)

```powershell
# This works fine without any API key configured
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --output report.md

# Output includes:
# ✅ Semantic changes (what changed)
# ✅ Change classification (risk level, priority)
# ✅ Validation results (before/after)
# ✅ Dependency analysis (what's affected)
# 📝 Text explanations (uses template, not LLM)
```

**Explanation style without LLM**:
```
Classification: standard
Priority: 5/10
Rationale: Standard changes require normal review before merge.
Recommendations:
  - Review scope of change with domain expert
  - Validate compatibility with dependent systems
```

### Run WITH LLM (If Configured)

```powershell
# Add --explain flag to use OpenAI
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --explain `
  --output report.md

# Output includes:
# ✅ All of above PLUS
# 🤖 LLM-generated business explanation
```

**Explanation style WITH LLM**:
```
Business Explanation:

The proposed changes introduce more flexible constraints on the Risk Mitigation 
strategy property, changing it from exactly 1 to 0-or-more occurrences. This 
allows risk objects to have multiple mitigation strategies, which may be 
necessary for complex risk scenarios but requires careful coordination with 
downstream systems that expect single-valued relationships.

Key considerations:
1. Systems expecting one mitigation may need updates
2. Query performance may be affected with multiple values
3. Data migration needed for existing records with single values
```

### Automatic Fallback Behavior

If you use `--explain` but LLM is NOT configured:

```powershell
# This still works! Falls back to template explanations
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --explain `
  --output report.md

# Note: Output uses template explanation (not LLM)
# No error or API call made - graceful degradation
```

### In Streamlit Dashboard

The web dashboard also supports both modes:

```powershell
# Start dashboard (works without LLM)
streamlit run app/streamlit_app.py

# 1. Load analysis (Input tab → Select scenario → Analyze)
# 2. Go to Export tab
# 3. If LLM configured: Checkbox "✓ Include LLM Explanations" appears
# 4. If LLM NOT configured: Checkbox is grayed out or hidden
```

---

## 🔄 Switching Between Modes

### Quick Test: Run Without LLM First

```powershell
# 1. Test without any configuration
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1

# See results immediately (no waiting for API)
```

### Then Enable OpenAI

```powershell
# 1. Set API key (pick one method from Part 2 above)

# 2. Run with --explain
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  --explain

# See results + LLM explanation
```

### Switch Between Providers

```powershell
# Using OpenAI (default)
$env:LLM_PROVIDER = "openai"
$env:LLM_MODEL = "gpt-4"
$env:OPENAI_API_KEY = "sk-..."

# Using Anthropic Claude
$env:LLM_PROVIDER = "anthropic"
$env:LLM_MODEL = "claude-3-sonnet-20240229"
$env:ANTHROPIC_API_KEY = "sk-ant-..."

# Using Local Ollama (free, no API key)
$env:LLM_PROVIDER = "openai_compatible"
$env:LLM_MODEL = "llama2"
$env:OPENAI_COMPATIBLE_BASE_URL = "http://localhost:11434/v1"

# Using Groq (free tier available)
$env:LLM_PROVIDER = "openai_compatible"
$env:LLM_MODEL = "mixtral-8x7b-32768"
$env:OPENAI_COMPATIBLE_BASE_URL = "https://api.groq.com/openai/v1"
$env:OPENAI_COMPATIBLE_API_KEY = "gsk_..."
```

---

## 📊 Cost Considerations

### Estimated Costs with OpenAI

| Model | Cost per Analysis | Monthly (10x/week) | Monthly (50x/week) |
|-------|-------------------|-------------------|-------------------|
| GPT-3.5-turbo | $0.001-0.002 | ~$0.05 | ~$0.25 |
| GPT-4 | $0.03-0.06 | ~$1.50 | ~$7.50 |
| GPT-4o | $0.015-0.03 | ~$0.75 | ~$3.75 |

### Reduce Costs

```powershell
# In .env, set:
LLM_MAX_TOKENS=500           # Shorter responses (default: 1000)
LLM_MODEL=gpt-3.5-turbo      # Cheaper model (default: gpt-4)
LLM_TEMPERATURE=0.5          # More focused (default: 0.7)

# Monitor usage: https://platform.openai.com/usage
```

### Free Alternatives

```powershell
# 1. Ollama (completely free, runs locally)
#    - Download: https://ollama.ai
#    - Run: ollama serve
#    - Use: Models run on your computer, zero cost

# 2. Groq (free tier, 15 requests/min)
#    - Sign up: https://console.groq.com
#    - Generous free tier for testing

# 3. No LLM (graceful degradation)
#    - Just don't set LLM_PROVIDER
#    - Works fine with template explanations
```

---

## 🧪 Testing Your Setup

### Quick Test Script

Save this as `test_setup.ps1`:

```powershell
Write-Host "`n=== Semantic Change Review Setup Test ===" -ForegroundColor Cyan

# Test 1: Python installation
Write-Host "`n1. Python Installation:" -ForegroundColor Green
python --version

# Test 2: Package installation
Write-Host "`n2. semantic-review Package:" -ForegroundColor Green
semantic-review --version

# Test 3: CLI basic functionality
Write-Host "`n3. CLI Basic Test:" -ForegroundColor Green
semantic-review validate .\examples\risk-management\current\ontology.ttl

# Test 4: OpenAI Setup (if applicable)
Write-Host "`n4. OpenAI Configuration:" -ForegroundColor Green
python -c "
import os
key = os.getenv('OPENAI_API_KEY', '')
if key:
    print(f'API Key: {key[:7]}...{key[-3:]}')
else:
    print('API Key: NOT SET (this is OK - LLM is optional)')
print(f'Provider: {os.getenv(\"LLM_PROVIDER\", \"not set\")}')
"

# Test 5: Run demo analysis
Write-Host "`n5. Demo Analysis:" -ForegroundColor Green
semantic-review compare-local `
  .\examples\risk-management\current `
  .\examples\risk-management\scenarios\scenario-1 `
  2>&1 | Select-Object -First 20

Write-Host "`n✅ Setup test complete!" -ForegroundColor Green
```

Run it:
```powershell
.\test_setup.ps1
```

---

## 🆘 Troubleshooting

### "semantic-review: command not found"

```powershell
# Solution: Activate virtual environment
.\venv\Scripts\Activate.ps1

# Then try again
semantic-review --version
```

### "API Key error" or "Invalid API key"

```powershell
# 1. Verify key is set
echo $env:OPENAI_API_KEY
# Should show: sk-... (not empty)

# 2. Check for spaces or special characters
# - Don't wrap key in quotes
# - Don't include "sk-" twice

# 3. Get new key if unsure:
# - https://platform.openai.com/api-keys
# - Create new secret key
# - Copy and paste exactly
```

### "Module not found: openai"

```powershell
# Solution: Install OpenAI package
pip install openai

# Or reinstall everything
pip install -e ".[web]"
```

### LLM explains aren't being generated

```powershell
# 1. Verify --explain flag is used
semantic-review compare-local .\current .\proposed --explain

# 2. Verify LLM_PROVIDER is set
python -c "import os; print(os.getenv('LLM_PROVIDER'))"
# Should print: openai (or other provider)

# 3. Check API key
echo $env:OPENAI_API_KEY
# Should show: sk-...

# 4. If all configured but still not working:
#    System falls back to template explanations (this is intentional)
```

---

## 📚 Next Steps

1. ✅ **Try without LLM first** - Run one of the demo scenarios
2. ✅ **Set up OpenAI** (optional) - Follow Part 2 above
3. ✅ **Run with --explain** (optional) - See LLM explanations
4. ✅ **Explore web dashboard** - Run Streamlit for interactive UI
5. ✅ **Test with your data** - Compare your own ontologies

---

## ✨ Key Takeaways

| Feature | Works Without LLM | Works With LLM | Recommendation |
|---------|------------------|----------------|-----------------|
| Detect changes | ✅ Yes | ✅ Yes | Always works |
| Validate syntax | ✅ Yes | ✅ Yes | Always works |
| Classify risk | ✅ Yes | ✅ Yes | Always works |
| Generate explanation | ✅ Yes (template) | ✅ Yes (LLM) | LLM is optional |
| Run from CLI | ✅ Yes | ✅ Yes | Always works |
| Run web dashboard | ✅ Yes | ✅ Yes | Always works |

**Bottom line**: The system works great without OpenAI configured. LLM is completely optional and adds business-friendly explanations when available.

---

**Last Updated**: 2026-12-13  
**Questions?** See README.md LLM Configuration section or troubleshooting above.
