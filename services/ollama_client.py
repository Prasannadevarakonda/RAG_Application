"""
Ollama Client Service
Provides interface to Ollama API for LLM-based test case generation and execution
"""

import requests
import json
from typing import Dict, Any, Optional, List
import time


class OllamaClient:
    """
    Client for interacting with Ollama API
    Supports multiple models and provides retry logic
    """
    
    def __init__(self, model: str = "phi3", base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama client
        
        Args:
            model: Model name (llama3, mistral, deepseek-r1, phi3)
            base_url: Ollama API base URL
        """
        self.base_url = base_url
        self.model = model
        self.generate_url = f"{base_url}/api/generate"
        self.chat_url = f"{base_url}/api/chat"
        self.models_url = f"{base_url}/api/tags"
    
    def generate(self, prompt: str, stream: bool = False, temperature: float = 0.7, 
                 max_tokens: int = 1000, timeout: int = 600) -> str:
        """
        Generate text using Ollama (CPU-optimized for Intel UHD)
        
        Args:
            prompt: Input prompt
            stream: Enable streaming (not recommended for structured output)
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate (reduced for CPU performance)
            timeout: Request timeout in seconds (default: 600s / 10 minutes for CPU)
            
        Returns:
            Generated text
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        try:
            response = requests.post(self.generate_url, json=payload, timeout=timeout)
            
            if response.status_code != 200:
                raise Exception(f"Ollama Error [{response.status_code}]: {response.text}")
            
            result = response.json()
            return result.get("response", "")
        
        except requests.exceptions.ConnectionError:
            raise Exception(
                "Cannot connect to Ollama. Make sure Ollama is running:\n"
                "  1. Download from https://ollama.com\n"
                "  2. Run: ollama serve\n"
                "  3. Pull model: ollama pull llama3"
            )
        except requests.exceptions.Timeout:
            raise Exception(
                f"Ollama generation timed out after {timeout}s.\n"
                "CPU-only systems (Intel UHD) are slower. Try:\n"
                "  1. Use phi3 (fastest for CPU)\n"
                "  2. Reduce prompt length\n"
                "  3. Limit parallel workers to 2\n"
                "  4. Close other applications"
            )
        except Exception as e:
            raise Exception(f"Ollama generation failed: {str(e)}")
    
    def chat(self, messages: List[Dict[str, str]], stream: bool = False, 
             temperature: float = 0.7) -> str:
        """
        Chat completion using Ollama
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            stream: Enable streaming
            temperature: Sampling temperature
            
        Returns:
            Assistant's response
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature
            }
        }
        
        try:
            response = requests.post(self.chat_url, json=payload, timeout=120)
            
            if response.status_code != 200:
                raise Exception(f"Ollama Chat Error [{response.status_code}]: {response.text}")
            
            result = response.json()
            return result.get("message", {}).get("content", "")
        
        except Exception as e:
            raise Exception(f"Ollama chat failed: {str(e)}")
    
    def generate_structured(self, prompt: str, format_type: str = "json", 
                          temperature: float = 0.3, max_retries: int = 3, 
                          timeout: int = 90) -> Dict[str, Any]:
        """
        Generate structured output (JSON) with retry logic and increased timeout
        
        Args:
            prompt: Input prompt with JSON format instructions
            format_type: Output format (json, yaml)
            temperature: Lower temperature for structured output
            max_retries: Number of retry attempts if parsing fails
            timeout: Timeout in seconds (default: 90s for CPU-only systems with phi3)
            
        Returns:
            Parsed JSON object or error dict on timeout/failure
        """
        for attempt in range(max_retries):
            try:
                response = self.generate(prompt, temperature=temperature, timeout=timeout)
                
                # Try to extract JSON from response
                json_start = response.find('{')
                json_end = response.rfind('}') + 1
                
                if json_start != -1 and json_end > json_start:
                    json_str = response[json_start:json_end]
                    return json.loads(json_str)
                else:
                    # Try to parse the entire response
                    return json.loads(response)
            
            except json.JSONDecodeError as e:
                if attempt == max_retries - 1:
                    # Last attempt failed, return raw response
                    return {
                        "error": "Failed to parse JSON",
                        "raw_response": response,
                        "parse_error": str(e)
                    }
                # Wait before retry
                time.sleep(1)
        
        return {"error": "Max retries exceeded"}
    
    def list_models(self) -> List[str]:
        """
        List available Ollama models
        
        Returns:
            List of model names
        """
        try:
            response = requests.get(self.models_url, timeout=10)
            if response.status_code == 200:
                models_data = response.json()
                return [model["name"] for model in models_data.get("models", [])]
            return []
        except:
            return []
    
    def check_health(self) -> Dict[str, Any]:
        """
        Check if Ollama is running and accessible
        
        Returns:
            Health status dictionary
        """
        try:
            response = requests.get(self.models_url, timeout=5)
            if response.status_code == 200:
                models = self.list_models()
                model_available = self.model in [m.split(':')[0] for m in models]
                
                return {
                    "status": "healthy",
                    "available_models": models,
                    "current_model": self.model,
                    "model_available": model_available,
                    "message": "Ollama is running" if model_available else f"Model '{self.model}' not found. Run: ollama pull {self.model}"
                }
            else:
                return {
                    "status": "unhealthy",
                    "message": "Ollama API returned error"
                }
        except requests.exceptions.ConnectionError:
            return {
                "status": "offline",
                "message": "Cannot connect to Ollama. Make sure it's running: ollama serve"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Health check failed: {str(e)}"
            }


class ModelRegistry:
    """
    Registry of recommended models for different tasks
    """
    
    MODELS = {
        "test_generation": {
            "recommended": "llama3",
            "alternatives": ["mistral", "deepseek-r1"],
            "description": "Best for generating detailed test cases"
        },
        "fast_execution": {
            "recommended": "mistral",
            "alternatives": ["phi3"],
            "description": "Optimized for speed"
        },
        "reasoning": {
            "recommended": "deepseek-r1",
            "alternatives": ["llama3"],
            "description": "Better reasoning and reduced hallucination"
        },
        "lightweight": {
            "recommended": "phi3",
            "alternatives": ["mistral"],
            "description": "Lightweight local execution"
        }
    }
    
    @classmethod
    def get_model_for_task(cls, task: str) -> str:
        """Get recommended model for a specific task"""
        return cls.MODELS.get(task, {}).get("recommended", "llama3")


# Singleton instance for global access
_ollama_client_instance: Optional[OllamaClient] = None


def get_ollama_client(model: str = "phi3") -> OllamaClient:
    """
    Get singleton Ollama client instance
    
    Args:
        model: Model name to use
        
    Returns:
        OllamaClient instance
    """
    global _ollama_client_instance
    
    if _ollama_client_instance is None or _ollama_client_instance.model != model:
        _ollama_client_instance = OllamaClient(model=model)
    
    return _ollama_client_instance
