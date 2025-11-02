"""Ollama LLM client with retry logic and structured output parsing"""

import json
from typing import Any, Dict, List, Optional
import asyncio
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)
import structlog
import aiohttp

from app.config import settings

logger = structlog.get_logger()


class OllamaError(Exception):
    """Base exception for Ollama client errors"""
    pass


class OllamaTimeoutError(OllamaError):
    """Timeout while waiting for Ollama response"""
    pass


class OllamaClient:
    """Async Ollama client with retry logic and JSON parsing"""
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None
    ):
        self.base_url = base_url or settings.ollama_base_url
        self.model = model or settings.ollama_model
        self.timeout = timeout or settings.ollama_timeout
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session"""
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)),
        reraise=True
    )
    async def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text completion from Ollama.
        
        Args:
            prompt: User prompt
            system: System prompt (optional)
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
            
        Raises:
            OllamaTimeoutError: If request times out
            OllamaError: For other Ollama errors
        """
        session = await self._get_session()
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            }
        }
        
        if system:
            payload["system"] = system
        
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        
        try:
            logger.debug(
                "Sending Ollama request",
                model=self.model,
                prompt_length=len(prompt)
            )
            
            async with session.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                response.raise_for_status()
                result = await response.json()
                
                generated_text = result.get("response", "")
                
                logger.debug(
                    "Ollama response received",
                    model=self.model,
                    response_length=len(generated_text)
                )
                
                return generated_text
                
        except asyncio.TimeoutError as e:
            logger.error("Ollama request timed out", timeout=self.timeout)
            raise OllamaTimeoutError(f"Request timed out after {self.timeout}s") from e
        
        except aiohttp.ClientError as e:
            logger.error("Ollama request failed", error=str(e))
            raise OllamaError(f"Ollama request failed: {str(e)}") from e
    
    async def generate_json(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.3,
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate JSON output from Ollama.
        Uses lower temperature for more deterministic JSON.
        
        Args:
            prompt: User prompt (should request JSON output)
            system: System prompt
            temperature: Sampling temperature (default 0.3 for structured output)
            schema: Optional JSON schema for validation
            
        Returns:
            Parsed JSON dictionary
            
        Raises:
            OllamaError: If JSON parsing fails
        """
        # Enhanced system prompt for JSON
        json_system = (
            "You are a helpful assistant that ALWAYS responds with valid JSON. "
            "Never include explanatory text before or after the JSON. "
            "Output ONLY the JSON object."
        )
        
        if system:
            json_system = f"{system}\n\n{json_system}"
        
        # Add JSON instruction to prompt
        json_prompt = f"{prompt}\n\nRespond with ONLY valid JSON, no other text."
        
        response = await self.generate(
            prompt=json_prompt,
            system=json_system,
            temperature=temperature
        )
        
        # Try to extract JSON from response
        try:
            # First, try direct parsing
            parsed = json.loads(response)
            logger.debug("Successfully parsed JSON response")
            return parsed
            
        except json.JSONDecodeError:
            # Try to find JSON in response (in case of markdown code blocks)
            logger.warning("Failed to parse JSON directly, attempting extraction")
            
            # Remove markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            elif cleaned.startswith("```"):
                cleaned = cleaned[3:]
            
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            
            cleaned = cleaned.strip()
            
            try:
                parsed = json.loads(cleaned)
                logger.debug("Successfully extracted JSON from response")
                return parsed
                
            except json.JSONDecodeError as e:
                logger.error(
                    "Failed to parse JSON",
                    response=response[:200],
                    error=str(e)
                )
                raise OllamaError(f"Failed to parse JSON from LLM response: {str(e)}")
    
    async def generate_with_examples(
        self,
        prompt: str,
        examples: List[Dict[str, str]],
        system: Optional[str] = None,
        temperature: float = 0.7
    ) -> str:
        """
        Generate with few-shot examples.
        
        Args:
            prompt: User prompt
            examples: List of dicts with 'input' and 'output' keys
            system: System prompt
            temperature: Sampling temperature
            
        Returns:
            Generated text
        """
        # Build few-shot prompt
        few_shot_prompt = ""
        
        for i, example in enumerate(examples, 1):
            few_shot_prompt += f"Example {i}:\n"
            few_shot_prompt += f"Input: {example['input']}\n"
            few_shot_prompt += f"Output: {example['output']}\n\n"
        
        few_shot_prompt += f"Now, process this input:\n{prompt}"
        
        return await self.generate(
            prompt=few_shot_prompt,
            system=system,
            temperature=temperature
        )
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7
    ) -> str:
        """
        Chat completion with conversation history.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            
        Returns:
            Assistant response
        """
        session = await self._get_session()
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            }
        }
        
        try:
            async with session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                response.raise_for_status()
                result = await response.json()
                
                return result.get("message", {}).get("content", "")
                
        except asyncio.TimeoutError as e:
            raise OllamaTimeoutError(f"Chat request timed out after {self.timeout}s") from e
        
        except aiohttp.ClientError as e:
            raise OllamaError(f"Chat request failed: {str(e)}") from e
    
    async def health_check(self) -> bool:
        """Check if Ollama is healthy and model is available"""
        session = await self._get_session()
        
        try:
            # Check if server is up
            async with session.get(
                f"{self.base_url}/api/tags",
                timeout=aiohttp.ClientTimeout(total=5)
            ) as response:
                if response.status != 200:
                    return False
                
                data = await response.json()
                models = [m["name"] for m in data.get("models", [])]
                
                # Check if our model is available
                return self.model in models
                
        except Exception as e:
            logger.error("Ollama health check failed", error=str(e))
            return False
    
    async def close(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None


# Global client instance
_llm_client: Optional[OllamaClient] = None


def get_llm_client() -> OllamaClient:
    """Get or create global LLM client instance"""
    global _llm_client
    
    if _llm_client is None:
        _llm_client = OllamaClient()
    
    return _llm_client


async def close_llm_client():
    """Close global LLM client"""
    global _llm_client
    
    if _llm_client:
        await _llm_client.close()
        _llm_client = None

