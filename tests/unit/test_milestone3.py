"""Tests for Milestone 3: LLM Explanation components."""

import pytest
from unittest.mock import Mock, MagicMock, patch
import os

from semantic_review.explanation import (
    LLMExplainer,
    LLMProvider,
    OpenAIProvider,
    AnthropicProvider,
    OpenAICompatibleProvider,
    LLMConfig,
    create_provider,
    PromptBuilder,
    ResponseValidator,
)


def _has_openai_installed():
    """Check if openai package is installed."""
    try:
        import openai
        return True
    except ImportError:
        return False


def _has_anthropic_installed():
    """Check if anthropic package is installed."""
    try:
        import anthropic
        return True
    except ImportError:
        return False


# ============================================================================
# LLM PROVIDER TESTS
# ============================================================================


class TestOpenAIProvider:
    """Test OpenAI provider implementation."""
    
    def test_init_with_explicit_key(self):
        """Test initialization with explicit API key."""
        provider = OpenAIProvider(
            model="gpt-4",
            api_key="test-key-123"
        )
        assert provider.model == "gpt-4"
        assert provider.api_key == "test-key-123"
    
    def test_init_with_env_key(self, monkeypatch):
        """Test initialization with environment variable."""
        monkeypatch.setenv("OPENAI_API_KEY", "env-key-456")
        provider = OpenAIProvider(model="gpt-3.5-turbo")
        assert provider.api_key == "env-key-456"
    
    def test_is_available_with_key(self):
        """Test availability check when key exists."""
        provider = OpenAIProvider(api_key="test-key")
        assert provider.is_available() is True
    
    def test_is_available_without_key(self):
        """Test availability check when no key."""
        provider = OpenAIProvider(api_key="")
        assert provider.is_available() is False
    
    @pytest.mark.skipif(not _has_openai_installed(), reason="openai not installed")
    @patch("openai.OpenAI")
    def test_generate_success(self, mock_openai):
        """Test successful response generation."""
        # Setup mock
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Test response"
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        provider = OpenAIProvider(api_key="test-key")
        result = provider.generate("Test prompt")
        
        assert result == "Test response"
        mock_client.chat.completions.create.assert_called_once()
    
    @pytest.mark.skipif(not _has_openai_installed(), reason="openai not installed")
    @patch("openai.OpenAI")
    def test_generate_error_handling(self, mock_openai):
        """Test error handling in generate."""
        mock_openai.side_effect = ImportError("openai not installed")
        
        provider = OpenAIProvider(api_key="test-key")
        with pytest.raises(ImportError):
            provider.generate("Test prompt")


class TestAnthropicProvider:
    """Test Anthropic provider implementation."""
    
    def test_init_with_explicit_key(self):
        """Test initialization with explicit API key."""
        provider = AnthropicProvider(
            model="claude-3-opus",
            api_key="test-key-789"
        )
        assert provider.model == "claude-3-opus"
        assert provider.api_key == "test-key-789"
    
    def test_is_available(self):
        """Test availability check."""
        provider = AnthropicProvider(api_key="test-key")
        assert provider.is_available() is True
    
    @pytest.mark.skipif(not _has_anthropic_installed(), reason="anthropic not installed")
    @patch("anthropic.Anthropic")
    def test_generate_success(self, mock_anthropic):
        """Test successful response generation."""
        # Setup mock
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content[0].text = "Claude response"
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client
        
        provider = AnthropicProvider(api_key="test-key")
        result = provider.generate("Test prompt")
        
        assert result == "Claude response"
        mock_client.messages.create.assert_called_once()


class TestOpenAICompatibleProvider:
    """Test OpenAI-compatible provider implementation."""
    
    def test_init_default_url(self, monkeypatch):
        """Test initialization with default URL."""
        monkeypatch.delenv("OPENAI_COMPATIBLE_BASE_URL", raising=False)
        provider = OpenAICompatibleProvider(model="mistral")
        assert provider.base_url == "http://localhost:8000/v1"
    
    def test_init_custom_url(self):
        """Test initialization with custom URL."""
        provider = OpenAICompatibleProvider(
            model="mistral",
            base_url="http://localhost:11434/v1"
        )
        assert provider.base_url == "http://localhost:11434/v1"
    
    def test_is_available_always_true(self):
        """Test that compatible provider is always available."""
        provider = OpenAICompatibleProvider(
            model="mistral",
            api_key=""
        )
        assert provider.is_available() is True


class TestLLMConfig:
    """Test LLM configuration."""
    
    def test_config_creation(self):
        """Test creating LLM config manually."""
        config = LLMConfig(
            provider=LLMProvider.OPENAI,
            model="gpt-4",
            api_key="test-key",
            max_tokens=2000,
            temperature=0.5
        )
        assert config.provider == LLMProvider.OPENAI
        assert config.model == "gpt-4"
        assert config.max_tokens == 2000
    
    def test_from_env_no_config(self, monkeypatch):
        """Test loading config from env when not configured."""
        monkeypatch.delenv("LLM_PROVIDER", raising=False)
        monkeypatch.delenv("LLM_MODEL", raising=False)
        config = LLMConfig.from_env()
        assert config is None
    
    def test_from_env_with_openai(self, monkeypatch):
        """Test loading config from env for OpenAI."""
        monkeypatch.setenv("LLM_PROVIDER", "openai")
        monkeypatch.setenv("LLM_MODEL", "gpt-4")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        
        config = LLMConfig.from_env()
        
        assert config is not None
        assert config.provider == LLMProvider.OPENAI
        assert config.model == "gpt-4"
        assert config.api_key == "sk-test"
    
    def test_from_env_with_anthropic(self, monkeypatch):
        """Test loading config from env for Anthropic."""
        monkeypatch.setenv("LLM_PROVIDER", "anthropic")
        monkeypatch.setenv("LLM_MODEL", "claude-3-sonnet")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "ak-test")
        
        config = LLMConfig.from_env()
        
        assert config is not None
        assert config.provider == LLMProvider.ANTHROPIC
        assert config.model == "claude-3-sonnet"


class TestCreateProvider:
    """Test provider factory function."""
    
    def test_create_openai_provider(self):
        """Test creating OpenAI provider."""
        config = LLMConfig(
            provider=LLMProvider.OPENAI,
            model="gpt-4",
            api_key="test-key"
        )
        provider = create_provider(config)
        assert isinstance(provider, OpenAIProvider)
        assert provider.model == "gpt-4"
    
    def test_create_anthropic_provider(self):
        """Test creating Anthropic provider."""
        config = LLMConfig(
            provider=LLMProvider.ANTHROPIC,
            model="claude-3",
            api_key="test-key"
        )
        provider = create_provider(config)
        assert isinstance(provider, AnthropicProvider)
    
    def test_create_compatible_provider(self):
        """Test creating OpenAI-compatible provider."""
        config = LLMConfig(
            provider=LLMProvider.OPENAI_COMPATIBLE,
            model="mistral",
            base_url="http://localhost:8000/v1"
        )
        provider = create_provider(config)
        assert isinstance(provider, OpenAICompatibleProvider)
    
    def test_create_unknown_provider(self):
        """Test error with unknown provider."""
        with pytest.raises(ValueError):
            create_provider(LLMConfig(
                provider="unknown",
                model="test"
            ))


# ============================================================================
# PROMPT BUILDER TESTS
# ============================================================================


class TestPromptBuilder:
    """Test prompt construction."""
    
    def test_format_changes_empty(self):
        """Test formatting empty change list."""
        builder = PromptBuilder()
        result = builder._format_changes([])
        assert "No changes detected" in result
    
    def test_format_changes_single(self):
        """Test formatting single change."""
        builder = PromptBuilder()
        changes = [
            {
                "id": "change-001",
                "category": "editorial",
                "technical_explanation": "Updated comment"
            }
        ]
        result = builder._format_changes(changes)
        assert "change-001" in result
        assert "Editorial" in result  # Capitalized in output
    
    def test_format_changes_grouped_by_category(self):
        """Test that changes are grouped by category."""
        builder = PromptBuilder()
        changes = [
            {"id": "c1", "category": "editorial", "technical_explanation": "Edit 1"},
            {"id": "c2", "category": "editorial", "technical_explanation": "Edit 2"},
            {"id": "c3", "category": "structural", "technical_explanation": "Struct 1"},
        ]
        result = builder._format_changes(changes)
        
        assert "Editorial" in result
        assert "Structural" in result
        # Should show category counts
        assert "(2)" in result  # 2 editorial changes
    
    def test_build_explanation_prompt_basic(self):
        """Test building basic explanation prompt."""
        builder = PromptBuilder()
        report_data = {
            "changes": [
                {"id": "c1", "category": "editorial", "technical_explanation": "Edit"}
            ],
            "classification_result": {
                "classification": "low_risk",
                "priority": 2,
                "requires_approval": False
            },
            "validation_results": {}
        }
        
        prompt = builder.build_explanation_prompt(report_data)
        
        # Check for key content (allowing for case variations)
        assert len(prompt) > 300
        assert "low risk" in prompt.lower() or "low-risk" in prompt.lower()
        assert "2" in prompt  # Priority
        assert "Editorial" in prompt
    
    def test_build_prompt_with_validation(self):
        """Test prompt building with validation results."""
        builder = PromptBuilder()
        report_data = {
            "changes": [
                {"id": "c1", "category": "structural", "technical_explanation": "Change"}
            ],
            "classification_result": {
                "classification": "standard",
                "priority": 5,
                "requires_approval": False
            },
            "validation_results": {
                "current": {"syntax": {"status": "PASSED"}},
                "proposed": {"syntax": {"status": "FAILED"}}
            }
        }
        
        prompt = builder.build_explanation_prompt(
            report_data,
            include_validation=True
        )
        
        assert "Validation" in prompt or "PASSED" in prompt or "FAILED" in prompt
    
    def test_build_prompt_with_dependencies(self):
        """Test prompt building with dependency impact."""
        builder = PromptBuilder()
        report_data = {
            "changes": [
                {"id": "c1", "category": "structural", "technical_explanation": "Change"}
            ],
            "classification_result": {
                "classification": "specialist",
                "priority": 7,
                "requires_approval": False
            },
            "validation_results": {},
            "dependency_impact": {
                "concept-a": {"concept-b", "concept-c"},
                "concept-d": {"concept-e"}
            }
        }
        
        prompt = builder.build_explanation_prompt(
            report_data,
            include_dependencies=True
        )
        
        # Should mention dependency information
        assert len(prompt) > 500  # Should be substantial


# ============================================================================
# RESPONSE VALIDATOR TESTS
# ============================================================================


class TestResponseValidator:
    """Test response validation."""
    
    def test_validate_valid_response(self):
        """Test validation of valid response."""
        response = "This is a valid, properly formatted response with sufficient content length."
        is_valid, error = ResponseValidator.validate_response(response)
        assert is_valid is True
        assert error is None
    
    def test_validate_empty_response(self):
        """Test validation of empty response."""
        is_valid, error = ResponseValidator.validate_response("")
        assert is_valid is False
        assert "Empty response" in error
    
    def test_validate_too_short(self):
        """Test validation of too-short response."""
        is_valid, error = ResponseValidator.validate_response("Too short")
        assert is_valid is False
        assert "too short" in error.lower()
    
    def test_validate_too_long(self):
        """Test validation of too-long response."""
        response = "x" * 15000
        is_valid, error = ResponseValidator.validate_response(response)
        assert is_valid is False
        assert "too long" in error.lower()
    
    def test_validate_dangerous_patterns(self):
        """Test detection of dangerous patterns."""
        dangerous_responses = [
            "SELECT * FROM users; DELETE FROM database; This is bad response text with more content",
            "Here's my API key: sk-1234567890 and credentials that should not be shared here",
            "SYSTEM(rm -rf /) dangerous command pattern here with extra content",
            "eval(malicious_code) this response is long enough now with more content",
        ]
        
        for response in dangerous_responses:
            is_valid, error = ResponseValidator.validate_response(response)
            assert is_valid is False, f"Should reject: {response}"
            assert "dangerous" in error.lower() or "pattern" in error.lower()
    
    def test_validate_hallucination_indicators(self):
        """Test detection of potential hallucinations."""
        response = "I found that my api key is sk-test123 in your data."
        is_valid, error = ResponseValidator.validate_response(response)
        assert is_valid is False
        assert "hallucination" in error.lower()
    
    def test_extract_summary_sections(self):
        """Test extracting structured sections from response."""
        response = """## Summary
This is the summary paragraph with key findings.

## Impact
This describes the impact of changes.

## Recommendations
- Do this first
- Then do that"""
        
        sections = ResponseValidator.extract_summary_sections(response)
        
        assert "summary" in sections
        assert "impact" in sections
        assert "recommendations" in sections
        assert "This is the summary" in sections["summary"]
        assert "impact of changes" in sections["impact"]


# ============================================================================
# LLM EXPLAINER TESTS
# ============================================================================


class TestLLMExplainer:
    """Test main LLM explainer class."""
    
    def test_init_without_provider(self):
        """Test initialization without provider."""
        explainer = LLMExplainer()
        assert explainer.provider is None
        assert explainer.fallback_enabled is True
    
    def test_init_with_provider(self):
        """Test initialization with provider."""
        mock_provider = Mock(spec=OpenAIProvider)
        explainer = LLMExplainer(provider=mock_provider)
        assert explainer.provider == mock_provider
    
    def test_explain_with_unavailable_provider_uses_fallback(self):
        """Test that unavailable provider triggers fallback."""
        mock_provider = Mock()
        mock_provider.is_available.return_value = False
        
        explainer = LLMExplainer(provider=mock_provider)
        
        report_data = {
            "changes": [{"id": "c1", "category": "editorial"}],
            "classification_result": {"classification": "low_risk", "priority": 1}
        }
        
        result = explainer.explain(report_data, use_llm=True)
        
        # Should get template result
        assert len(result) > 0
        assert "Semantic Change Review" in result or "Editorial" in result
    
    def test_explain_with_use_llm_false_uses_fallback(self):
        """Test that use_llm=False uses fallback."""
        mock_provider = Mock()
        mock_provider.is_available.return_value = True
        
        explainer = LLMExplainer(provider=mock_provider)
        
        report_data = {
            "changes": [{"id": "c1", "category": "structural"}],
            "classification_result": {"classification": "standard", "priority": 5}
        }
        
        result = explainer.explain(report_data, use_llm=False)
        
        # Should use template
        assert len(result) > 0
        mock_provider.generate.assert_not_called()
    
    def test_explain_with_valid_llm_provider(self):
        """Test successful explanation with LLM provider."""
        mock_provider = Mock()
        mock_provider.is_available.return_value = True
        mock_provider.generate.return_value = "Generated explanation text that is long enough to pass validation."
        
        explainer = LLMExplainer(provider=mock_provider)
        
        report_data = {
            "changes": [{"id": "c1", "category": "removal"}],
            "classification_result": {"classification": "blocked", "priority": 10}
        }
        
        result = explainer.explain(report_data, use_llm=True)
        
        assert "Generated explanation" in result
        mock_provider.generate.assert_called_once()
    
    def test_explain_fallback_on_llm_error(self):
        """Test that LLM errors trigger fallback."""
        mock_provider = Mock()
        mock_provider.is_available.return_value = True
        mock_provider.generate.side_effect = RuntimeError("API error")
        
        explainer = LLMExplainer(provider=mock_provider)
        
        report_data = {
            "changes": [{"id": "c1", "category": "additive"}],
            "classification_result": {"classification": "standard", "priority": 3}
        }
        
        result = explainer.explain(report_data, use_llm=True)
        
        # Should get fallback result despite error
        assert len(result) > 0
    
    def test_explain_no_fallback_raises_error(self):
        """Test that errors are raised when fallback disabled."""
        mock_provider = Mock()
        mock_provider.is_available.return_value = True
        mock_provider.generate.side_effect = RuntimeError("API error")
        
        explainer = LLMExplainer(provider=mock_provider)
        explainer.fallback_enabled = False
        
        report_data = {
            "changes": [],
            "classification_result": {"classification": "low_risk", "priority": 1}
        }
        
        with pytest.raises(RuntimeError):
            explainer.explain(report_data, use_llm=True)
    
    def test_template_explanation_includes_key_info(self):
        """Test that template explanations include key information."""
        explainer = LLMExplainer()
        
        report_data = {
            "changes": [
                {"id": "c1", "category": "editorial"},
                {"id": "c2", "category": "structural"},
            ],
            "classification_result": {
                "classification": "specialist",
                "priority": 7,
                "requires_approval": True
            }
        }
        
        result = explainer._explain_with_template(report_data)
        
        assert "2" in result  # Number of changes
        assert "Specialist" in result  # Classification
        assert "Editorial" in result  # Category
        assert "Structural" in result  # Category


# ============================================================================
# INTEGRATION TESTS
# ============================================================================


class TestM3Integration:
    """Integration tests for M3 components."""
    
    def test_full_explanation_pipeline_with_fallback(self):
        """Test complete pipeline with fallback (no LLM)."""
        explainer = LLMExplainer()
        
        report_data = {
            "changes": [
                {
                    "id": "change-001",
                    "category": "structural",
                    "technical_explanation": "Removed property",
                    "affected_resource_label": "Person/name"
                },
                {
                    "id": "change-002",
                    "category": "additive",
                    "technical_explanation": "Added new class",
                    "affected_resource_label": "Organization"
                }
            ],
            "classification_result": {
                "classification": "specialist",
                "priority": 7,
                "requires_approval": True,
                "rationale": "Contains structural changes"
            },
            "validation_results": {
                "current": {"syntax": {"status": "PASSED"}},
                "proposed": {"syntax": {"status": "PASSED"}}
            }
        }
        
        explanation = explainer.explain(report_data, use_llm=False)
        
        # Verify explanation contains expected elements
        assert len(explanation) > 100
        assert "2" in explanation  # 2 changes
        assert "Specialist" in explanation
        assert "Structural" in explanation
        assert "Additive" in explanation
    
    def test_config_loading_and_provider_creation(self, monkeypatch):
        """Test loading config and creating provider."""
        monkeypatch.setenv("LLM_PROVIDER", "openai")
        monkeypatch.setenv("LLM_MODEL", "gpt-3.5-turbo")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test123")
        
        config = LLMConfig.from_env()
        
        assert config is not None
        provider = create_provider(config)
        
        assert isinstance(provider, OpenAIProvider)
        assert provider.model == "gpt-3.5-turbo"
    
    def test_prompt_builder_integration(self):
        """Test prompt builder with real report data."""
        builder = PromptBuilder()
        
        report_data = {
            "changes": [
                {
                    "id": "c1",
                    "category": "potentially_breaking",
                    "technical_explanation": "Changed cardinality of property",
                    "affected_resource_label": "Class/property"
                }
            ],
            "classification_result": {
                "classification": "blocked",
                "priority": 9,
                "requires_approval": True
            },
            "validation_results": {
                "current": {"shacl": {"status": "PASSED"}},
                "proposed": {"shacl": {"status": "FAILED"}}
            },
            "dependency_impact": {
                "concept-a": {"concept-b", "concept-c"}
            }
        }
        
        prompt = builder.build_explanation_prompt(
            report_data,
            include_validation=True,
            include_dependencies=True
        )
        
        # Verify prompt quality
        assert len(prompt) > 500
        assert "potentially breaking" in prompt.lower() or "breaking" in prompt.lower()
        assert "FAILED" in prompt
        assert builder.SYSTEM_PROMPT in prompt
