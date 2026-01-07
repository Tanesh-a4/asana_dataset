"""
LLM client for generating realistic text content.

Supports both OpenAI and Anthropic APIs with rate limiting and caching.
"""

import time
import hashlib
import json
import asyncio
from pathlib import Path
from typing import Optional, List, Dict, Any
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class LLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    def __init__(
        self,
        api_key: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 1000,
        rate_limit_rpm: int = 60,
        cache_dir: Optional[Path] = None
    ):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.rate_limit_rpm = rate_limit_rpm
        self.min_request_interval = 60.0 / rate_limit_rpm
        self.last_request_time = 0.0
        self.cache_dir = cache_dir
        
        if cache_dir:
            cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_key(self, prompt: str, system: str = "") -> str:
        """Generate cache key for a prompt."""
        content = f"{self.model}:{system}:{prompt}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _get_cached(self, cache_key: str) -> Optional[str]:
        """Get cached response if available."""
        if not self.cache_dir:
            return None
        
        cache_file = self.cache_dir / f"{cache_key}.json"
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                return data.get('response')
            except Exception:
                return None
        return None
    
    def _save_cache(self, cache_key: str, response: str):
        """Save response to cache."""
        if not self.cache_dir:
            return
        
        cache_file = self.cache_dir / f"{cache_key}.json"
        try:
            with open(cache_file, 'w') as f:
                json.dump({'response': response}, f)
        except Exception as e:
            logger.warning(f"Failed to cache response: {e}")
    
    def _wait_for_rate_limit(self):
        """Wait if necessary to respect rate limits."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        self.last_request_time = time.time()
    
    @abstractmethod
    def generate(self, prompt: str, system: str = "") -> str:
        """Generate text from a prompt."""
        pass
    
    @abstractmethod
    def generate_batch(self, prompts: List[str], system: str = "") -> List[str]:
        """Generate text for multiple prompts."""
        pass


class OpenAIClient(LLMClient):
    """OpenAI API client."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("openai package required. Install with: pip install openai")
    
    def generate(self, prompt: str, system: str = "") -> str:
        """Generate text using OpenAI API."""
        # Check cache
        cache_key = self._get_cache_key(prompt, system)
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        # Rate limiting
        self._wait_for_rate_limit()
        
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            result = response.choices[0].message.content.strip()
            self._save_cache(cache_key, result)
            return result
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return ""
    
    def generate_batch(self, prompts: List[str], system: str = "") -> List[str]:
        """Generate text for multiple prompts sequentially."""
        return [self.generate(prompt, system) for prompt in prompts]


class AnthropicClient(LLMClient):
    """Anthropic API client."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        try:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=self.api_key)
        except ImportError:
            raise ImportError("anthropic package required. Install with: pip install anthropic")
    
    def generate(self, prompt: str, system: str = "") -> str:
        """Generate text using Anthropic API."""
        # Check cache
        cache_key = self._get_cache_key(prompt, system)
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        # Rate limiting
        self._wait_for_rate_limit()
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system if system else "You are a helpful assistant.",
                messages=[{"role": "user", "content": prompt}]
            )
            result = response.content[0].text.strip()
            self._save_cache(cache_key, result)
            return result
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return ""
    
    def generate_batch(self, prompts: List[str], system: str = "") -> List[str]:
        """Generate text for multiple prompts sequentially."""
        return [self.generate(prompt, system) for prompt in prompts]


class MockLLMClient(LLMClient):
    """Mock LLM client for testing without API calls."""
    
    def __init__(self, **kwargs):
        # Set defaults for mock
        kwargs.setdefault('api_key', 'mock')
        kwargs.setdefault('model', 'mock')
        super().__init__(**kwargs)
        
        # Pre-defined responses for different content types
        self.task_names = [
            "Implement user authentication flow",
            "Fix pagination bug in dashboard",
            "Update API documentation",
            "Review pull request #142",
            "Set up CI/CD pipeline",
            "Optimize database queries",
            "Design new landing page",
            "Create marketing email template",
            "Conduct user interviews",
            "Prepare quarterly report",
        ]
        
        self.descriptions = [
            "This task involves implementing the core functionality as outlined in the spec.",
            "Need to investigate and fix the reported issue. See ticket for details.",
            "Update documentation to reflect recent changes to the API.",
            "",  # Empty description
            "Follow the standard process and ensure all tests pass.",
        ]
        
        self.comments = [
            "I'll take a look at this today.",
            "Can we schedule a sync to discuss?",
            "Done! Ready for review.",
            "I found an edge case we need to handle.",
            "Great work on this! 🎉",
            "Moving this to the next sprint.",
        ]
        
        self._name_index = 0
        self._desc_index = 0
        self._comment_index = 0
    
    def generate(self, prompt: str, system: str = "") -> str:
        """Generate mock text based on prompt content."""
        prompt_lower = prompt.lower()
        
        if "task name" in prompt_lower or "task title" in prompt_lower:
            result = self.task_names[self._name_index % len(self.task_names)]
            self._name_index += 1
            return result
        elif "description" in prompt_lower:
            result = self.descriptions[self._desc_index % len(self.descriptions)]
            self._desc_index += 1
            return result
        elif "comment" in prompt_lower:
            result = self.comments[self._comment_index % len(self.comments)]
            self._comment_index += 1
            return result
        else:
            return "Generated content for: " + prompt[:50]
    
    def generate_batch(self, prompts: List[str], system: str = "") -> List[str]:
        """Generate mock text for multiple prompts."""
        return [self.generate(prompt, system) for prompt in prompts]


# Global client instance
_llm_client: Optional[LLMClient] = None


def get_llm_client(
    provider: str = "openai",
    api_key: str = "",
    model: str = "",
    temperature: float = 0.7,
    max_tokens: int = 1000,
    rate_limit_rpm: int = 60,
    cache_dir: Optional[Path] = None,
    use_mock: bool = False
) -> LLMClient:
    """
    Get or create an LLM client.
    
    Args:
        provider: "openai", "anthropic", or "mock"
        api_key: API key for the provider
        model: Model name
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response
        rate_limit_rpm: Rate limit (requests per minute)
        cache_dir: Directory for caching responses
        use_mock: If True, use mock client regardless of provider
        
    Returns:
        LLM client instance
    """
    global _llm_client
    
    if use_mock or not api_key:
        return MockLLMClient(
            api_key="mock",
            model="mock",
            temperature=temperature,
            max_tokens=max_tokens,
            rate_limit_rpm=rate_limit_rpm,
            cache_dir=cache_dir
        )
    
    if provider.lower() == "openai":
        return OpenAIClient(
            api_key=api_key,
            model=model or "gpt-4o-mini",
            temperature=temperature,
            max_tokens=max_tokens,
            rate_limit_rpm=rate_limit_rpm,
            cache_dir=cache_dir
        )
    elif provider.lower() == "anthropic":
        return AnthropicClient(
            api_key=api_key,
            model=model or "claude-3-haiku-20240307",
            temperature=temperature,
            max_tokens=max_tokens,
            rate_limit_rpm=rate_limit_rpm,
            cache_dir=cache_dir
        )
    else:
        raise ValueError(f"Unknown provider: {provider}")


def initialize_llm_client(settings) -> LLMClient:
    """Initialize LLM client from settings."""
    global _llm_client
    
    _llm_client = get_llm_client(
        provider=settings.llm_provider,
        api_key=settings.get_llm_api_key(),
        model=settings.get_llm_model(),
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
        rate_limit_rpm=settings.llm_rate_limit_rpm,
        cache_dir=settings.cache_dir / "llm_cache"
    )
    
    return _llm_client
