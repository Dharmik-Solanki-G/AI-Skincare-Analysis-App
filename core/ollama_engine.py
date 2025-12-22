"""
Ollama Engine for SkinAI Analyzer
Handles local Ollama LLM interactions for skincare analysis
"""

import requests
import json
import logging
import base64
from typing import Dict, Any, Optional, List
from io import BytesIO
from PIL import Image

logger = logging.getLogger(__name__)

class OllamaEngine:
    """Local Ollama LLM engine for skincare analysis"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama engine
        
        Args:
            base_url: Ollama API base URL (default: http://localhost:11434)
        """
        self.base_url = base_url
        self.api_generate = f"{base_url}/api/generate"
        self.api_chat = f"{base_url}/api/chat"
        self.api_tags = f"{base_url}/api/tags"
        
        logger.info(f"Ollama Engine initialized with base URL: {base_url}")
    
    def check_ollama_running(self) -> bool:
        """
        Check if Ollama service is running
        
        Returns:
            True if Ollama is running, False otherwise
        """
        try:
            response = requests.get(self.api_tags, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama service check failed: {str(e)}")
            return False
    
    def check_ollama_status(self) -> bool:
        """Check if Ollama is running (alias for compatibility)"""
        return self.check_ollama_running()
    
    def list_available_models(self) -> List[str]:
        """
        List all available Ollama models
        
        Returns:
            List of model names
        """
        try:
            response = requests.get(self.api_tags, timeout=5)
            if response.status_code == 200:
                data = response.json()
                models = [model['name'] for model in data.get('models', [])]
                logger.info(f"Available Ollama models: {models}")
                return models
            return []
        except Exception as e:
            logger.error(f"Failed to list Ollama models: {str(e)}")
            return []
    
    def check_model_availability(self, model_name: str) -> bool:
        """
        Check if a specific model is available
        
        Args:
            model_name: Name of the model to check
            
        Returns:
            True if model is available, False otherwise
        """
        available_models = self.list_available_models()
        # Check for exact match or partial match (e.g., "minicpm-v:8b" matches "minicpm-v")
        return any(model_name in model or model in model_name for model in available_models)
    
    def analyze_image(self, 
                     model: str,
                     prompt: str,
                     image_base64: str,
                     temperature: float = 0.1,
                     max_tokens: int = 8000) -> str:
        """
        Analyze image using local Ollama vision model
        
        Args:
            model: Model name (e.g., "minicpm-v:8b")
            prompt: Analysis prompt
            image_base64: Base64 encoded image
            temperature: Sampling temperature (default: 0.1)
            max_tokens: Maximum tokens to generate (default: 8000)
            
        Returns:
            Analysis text from the model
        """
        try:
            logger.info(f"Starting Ollama analysis with model: {model}")
            
            # Prepare request payload with enhanced parameters
            payload = {
                "model": model,
                "prompt": prompt,
                "images": [image_base64],
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_ctx": 8192,  # Context window
                    "stop": []  # No stop sequences - let it complete fully
                }
            }
            
            # Make request to Ollama
            logger.info("Sending request to Ollama API...")
            logger.info(f"Prompt length: {len(prompt)} characters")
            logger.info(f"Max tokens: {max_tokens}")
            
            response = requests.post(
                self.api_generate,
                json=payload,
                timeout=300  # 5 minute timeout for analysis
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Extract response text
            analysis_text = result.get('response', '')
            
            if not analysis_text:
                raise Exception("Empty response from Ollama")
            
            # Log response details
            logger.info(f"Ollama analysis completed successfully")
            logger.info(f"Response length: {len(analysis_text)} characters")
            logger.info(f"Response preview: {analysis_text[:200]}...")
            
            return analysis_text
            
        except requests.exceptions.Timeout:
            logger.error("Ollama request timeout")
            raise Exception("Analysis timeout - please try again")
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama service")
            raise Exception("Cannot connect to Ollama - is it running? (Run: ollama serve)")
        except Exception as e:
            logger.error(f"Ollama analysis error: {str(e)}")
            raise Exception(f"Ollama analysis failed: {str(e)}")
    
    def analyze_image_streaming(self,
                                model: str,
                                prompt: str,
                                image_base64: str,
                                temperature: float = 0.1,
                                max_tokens: int = 8000,
                                callback=None) -> str:
        """
        Analyze image with streaming response (for progress updates)
        
        Args:
            model: Model name
            prompt: Analysis prompt
            image_base64: Base64 encoded image
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            callback: Optional callback function for streaming chunks
            
        Returns:
            Complete analysis text
        """
        try:
            logger.info(f"Starting streaming Ollama analysis with model: {model}")
            
            payload = {
                "model": model,
                "prompt": prompt,
                "images": [image_base64],
                "stream": True,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(
                self.api_generate,
                json=payload,
                stream=True,
                timeout=300
            )
            
            response.raise_for_status()
            
            # Collect streaming response
            full_response = ""
            for line in response.iter_lines():
                if line:
                    chunk = json.loads(line)
                    if 'response' in chunk:
                        full_response += chunk['response']
                        if callback:
                            callback(chunk['response'])
            
            logger.info(f"Streaming analysis completed. Total length: {len(full_response)} characters")
            return full_response
            
        except Exception as e:
            logger.error(f"Streaming analysis error: {str(e)}")
            raise Exception(f"Streaming analysis failed: {str(e)}")
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a specific model
        
        Args:
            model_name: Name of the model
            
        Returns:
            Model information dictionary or None
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/show",
                json={"name": model_name},
                timeout=5
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Failed to get model info: {str(e)}")
            return None
    
    def analyze_text(self, 
                     model: str,
                     prompt: str,
                     temperature: float = 0.3,
                     max_tokens: int = 16000) -> str:
        """
        Analyze text using local Ollama text model (no image)
        Used for Stage 2 of two-stage analysis with text-only models like Llama 3.1
        
        Args:
            model: Model name (e.g., "llama3.1:8b")
            prompt: Analysis prompt
            temperature: Sampling temperature (default: 0.3)
            max_tokens: Maximum tokens to generate (default: 16000)
            
        Returns:
            Analysis text from the model
        """
        try:
            logger.info(f"Starting text-only analysis with model: {model}")
            
            # Prepare request payload (no images)
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_ctx": 8192,
                    "stop": []
                }
            }
            
            # Make request to Ollama
            logger.info("Sending text-only request to Ollama API...")
            logger.info(f"Prompt length: {len(prompt)} characters")
            logger.info(f"Max tokens: {max_tokens}")
            
            response = requests.post(
                self.api_generate,
                json=payload,
                timeout=600  # 10 minutes for long-form analysis
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Extract response text
            analysis_text = result.get('response', '')
            
            if not analysis_text:
                raise Exception("Empty response from Ollama")
            
            # Log response details
            logger.info(f"Text analysis completed successfully")
            logger.info(f"Response length: {len(analysis_text)} characters")
            logger.info(f"Response preview: {analysis_text[:200]}...")
            
            return analysis_text
            
        except requests.exceptions.Timeout:
            logger.error("Ollama request timeout")
            raise Exception("Analysis timeout - please try again")
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama service")
            raise Exception("Cannot connect to Ollama - is it running? (Run: ollama serve)")
        except Exception as e:
            logger.error(f"Text analysis error: {str(e)}")
            raise Exception(f"Text analysis failed: {str(e)}")
