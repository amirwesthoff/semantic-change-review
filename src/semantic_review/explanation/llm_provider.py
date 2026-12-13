"""LLM provider abstraction and explanation module for Milestone 3."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
import os
import json
from enum import Enum


class LLMProvider(Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OPENAI_COMPATIBLE = "openai_compatible"


class LLMProviderBase(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, model: str, api_key: str):
        """Initialize LLM provider.
        
        Args:
            model: Model name/identifier
            api_key: API key for authentication
        """
        self.model = model
        self.api_key = api_key
    
    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response from prompt.
        
        Args:
            prompt: Input prompt text
            max_tokens: Maximum response tokens
            
        Returns:
            Generated response text
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is available and credentials are valid.
        
        Returns:
            True if available, False otherwise
        """
        pass


class OpenAIProvider(LLMProviderBase):
    """OpenAI GPT provider."""
    
    def __init__(self, model: str = "gpt-3.5-turbo", api_key: Optional[str] = None):
        """Initialize OpenAI provider.
        
        Args:
            model: Model name (default: gpt-3.5-turbo)
            api_key: API key (default: from OPENAI_API_KEY env var)
        """
        api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        super().__init__(model, api_key)
        self._client = None
    
    def _get_client(self):
        """Lazy load OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package required for OpenAI provider")
        return self._client
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using OpenAI API."""
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {e}")
    
    def is_available(self) -> bool:
        """Check if OpenAI API is available."""
        return bool(self.api_key)


class AnthropicProvider(LLMProviderBase):
    """Anthropic Claude provider."""
    
    def __init__(self, model: str = "claude-3-sonnet-20240229", api_key: Optional[str] = None):
        """Initialize Anthropic provider.
        
        Args:
            model: Model name (default: claude-3-sonnet-20240229)
            api_key: API key (default: from ANTHROPIC_API_KEY env var)
        """
        api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        super().__init__(model, api_key)
        self._client = None
    
    def _get_client(self):
        """Lazy load Anthropic client."""
        if self._client is None:
            try:
                from anthropic import Anthropic
                self._client = Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("anthropic package required for Anthropic provider")
        return self._client
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using Anthropic API."""
        try:
            client = self._get_client()
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text.strip()
        except Exception as e:
            raise RuntimeError(f"Anthropic API error: {e}")
    
    def is_available(self) -> bool:
        """Check if Anthropic API is available."""
        return bool(self.api_key)


class OpenAICompatibleProvider(LLMProviderBase):
    """OpenAI-compatible provider (Ollama, local LLMs, etc.)."""
    
    def __init__(
        self,
        model: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        """Initialize OpenAI-compatible provider.
        
        Args:
            model: Model name
            api_key: API key (optional for local deployment)
            base_url: API base URL (default: from OPENAI_COMPATIBLE_BASE_URL or http://localhost:8000/v1)
        """
        api_key = api_key or os.getenv("OPENAI_COMPATIBLE_API_KEY", "")
        super().__init__(model, api_key)
        self.base_url = base_url or os.getenv(
            "OPENAI_COMPATIBLE_BASE_URL",
            "http://localhost:8000/v1"
        )
        self._client = None
    
    def _get_client(self):
        """Lazy load OpenAI client configured for compatible endpoint."""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key or "not-needed",
                    base_url=self.base_url
                )
            except ImportError:
                raise ImportError("openai package required for OpenAI-compatible provider")
        return self._client
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using compatible API."""
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise RuntimeError(f"OpenAI-compatible API error: {e}")
    
    def is_available(self) -> bool:
        """Check if OpenAI-compatible API is available."""
        return True  # Always available for local deployment


@dataclass
class LLMConfig:
    """Configuration for LLM provider."""
    provider: LLMProvider
    model: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 1000
    temperature: float = 0.7
    
    @classmethod
    def from_env(cls) -> Optional["LLMConfig"]:
        """Create config from environment variables.
        
        Environment variables:
        - LLM_PROVIDER: Provider type (openai, anthropic, openai_compatible)
        - LLM_MODEL: Model name
        - OPENAI_API_KEY: OpenAI API key
        - ANTHROPIC_API_KEY: Anthropic API key
        - OPENAI_COMPATIBLE_API_KEY: Compatible provider API key
        - OPENAI_COMPATIBLE_BASE_URL: Compatible provider base URL
        
        Returns:
            LLMConfig if provider is configured, None otherwise
        """
        provider_str = os.getenv("LLM_PROVIDER", "").lower()
        model = os.getenv("LLM_MODEL", "")
        
        if not provider_str or not model:
            return None
        
        try:
            provider = LLMProvider(provider_str)
            return cls(
                provider=provider,
                model=model,
                api_key=os.getenv(f"{provider_str.upper()}_API_KEY"),
                base_url=os.getenv("OPENAI_COMPATIBLE_BASE_URL")
            )
        except ValueError:
            return None


def create_provider(config: LLMConfig) -> LLMProviderBase:
    """Factory function to create LLM provider.
    
    Args:
        config: LLM configuration
        
    Returns:
        Configured LLM provider instance
        
    Raises:
        ValueError: If provider type is unknown
    """
    if config.provider == LLMProvider.OPENAI:
        return OpenAIProvider(config.model, config.api_key)
    elif config.provider == LLMProvider.ANTHROPIC:
        return AnthropicProvider(config.model, config.api_key)
    elif config.provider == LLMProvider.OPENAI_COMPATIBLE:
        return OpenAICompatibleProvider(
            config.model,
            config.api_key,
            config.base_url
        )
    else:
        raise ValueError(f"Unknown LLM provider: {config.provider}")


class LLMExplainer:
    """Generates business-readable explanations using LLM (optional)."""
    
    def __init__(self, provider: Optional[LLMProviderBase] = None):
        """Initialize LLM explainer.
        
        Args:
            provider: LLM provider instance. If None, falls back to template-based explanations.
        """
        self.provider = provider
        self.fallback_enabled = True
        
        # Import locally to avoid circular dependency at module load time
        self._prompt_builder = None
        self._response_validator = None
    
    @property
    def prompt_builder(self):
        """Lazy load PromptBuilder."""
        if self._prompt_builder is None:
            from .prompt_builder import PromptBuilder
            self._prompt_builder = PromptBuilder()
        return self._prompt_builder
    
    @property
    def response_validator(self):
        """Lazy load ResponseValidator."""
        if self._response_validator is None:
            from .prompt_builder import ResponseValidator
            self._response_validator = ResponseValidator()
        return self._response_validator
    
    def explain(
        self,
        report_data: Dict[str, Any],
        use_llm: bool = True,
        include_validation: bool = True,
        include_dependencies: bool = False,
        include_competency: bool = True
    ) -> str:
        """Generate explanation from report data.
        
        Args:
            report_data: Structured report data with changes, validation, classification
            use_llm: If True and provider available, use LLM. Otherwise use templates.
            include_validation: Whether to include validation results in context
            include_dependencies: Whether to include dependency impact analysis
            include_competency: Whether to include competency question results
            
        Returns:
            Business-readable explanation
        """
        if use_llm and self.provider and self.provider.is_available():
            try:
                return self._explain_with_llm(
                    report_data,
                    include_validation,
                    include_dependencies,
                    include_competency
                )
            except Exception as e:
                # Fallback to template if LLM fails
                if self.fallback_enabled:
                    return self._explain_with_template(report_data)
                raise
        else:
            return self._explain_with_template(report_data)
    
    def _explain_with_llm(
        self,
        report_data: Dict[str, Any],
        include_validation: bool,
        include_dependencies: bool,
        include_competency: bool = True
    ) -> str:
        """Generate explanation using LLM.
        
        Args:
            report_data: Structured report data
            include_validation: Whether to include validation results
            include_dependencies: Whether to include dependency impact
            include_competency: Whether to include competency questions
            
        Returns:
            LLM-generated explanation
        """
        prompt = self.prompt_builder.build_explanation_prompt(
            report_data,
            include_validation=include_validation,
            include_dependencies=include_dependencies,
            include_competency=include_competency
        )
        
        response = self.provider.generate(prompt)
        
        # Validate response before returning
        is_valid, error = self.response_validator.validate_response(response)
        if not is_valid:
            if self.fallback_enabled:
                return self._explain_with_template(report_data)
            raise ValueError(f"Invalid LLM response: {error}")
        
        return response
    
    def _explain_with_template(self, report_data: Dict[str, Any]) -> str:
        """Generate explanation using templates (fallback).
        
        Args:
            report_data: Structured report data
            
        Returns:
            Template-based explanation
        """
        lines = []
        
        # Title
        lines.append("## Semantic Change Review Summary\n")
        
        # Changes overview
        changes = report_data.get("changes", [])
        lines.append(f"### Overview\n")
        lines.append(f"This ontology change contains {len(changes)} semantic changes.\n")
        
        # Classify by category
        by_category = {}
        for change in changes:
            cat = change.get("category", "unclassified")
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(change)
        
        if by_category:
            lines.append(f"### Changes by Category\n")
            for cat, items in sorted(by_category.items()):
                lines.append(f"- **{cat.replace('_', ' ').title()}**: {len(items)} changes\n")
        
        # Classification result
        classification_result = report_data.get("classification_result", {})
        classification = classification_result.get("classification", "standard")
        lines.append(f"\n### Classification\n")
        lines.append(f"**Review Level:** {classification.replace('_', ' ').title()}\n")
        
        # Validation status
        val_results = report_data.get("validation_results", {})
        if val_results:
            lines.append(f"\n### Validation Status\n")
            proposed = val_results.get("proposed", {})
            failed_tests = [t for t, r in proposed.items() if r.get("status") == "FAILED"]
            if failed_tests:
                lines.append(f"**Warning:** {len(failed_tests)} validation test(s) failed\n")
            else:
                lines.append(f"All validation tests passed\n")
        
        # Competency Question Validation
        comp_results = report_data.get("competency_results")
        if comp_results:
            lines.append(f"\n### Competency Question Validation\n")
            summary = comp_results.get("summary", {})
            passed = summary.get("passed", 0)
            total = summary.get("total", 0)
            lines.append(f"**Overall Result:** {passed}/{total} passed ({100.0 * passed / total if total > 0 else 0:.1f}%)\n")
            
            if passed == total:
                lines.append(f"\nAll semantic integrity checks passed. The proposed changes maintain complete semantic consistency with the original ontology.\n")
            else:
                failed_count = total - passed
                lines.append(f"\n**Warning:** {failed_count} competency question(s) failed.\n")
                details = comp_results.get("details", [])
                for detail in details:
                    if not detail.get("passed"):
                        lines.append(f"- **{detail.get('question_text', 'Unknown Question')}**: {detail.get('error_message', 'No details available')}\n")
        
        # Recommendations
        lines.append(f"\n### Recommendations\n")
        lines.append(f"1. Review all changes in the {list(by_category.keys())[0] if by_category else 'primary'} category\n")
        lines.append(f"2. Validate changes against SHACL shapes\n")
        lines.append(f"3. Test competency questions with proposed version\n")
        
        return "".join(lines)
