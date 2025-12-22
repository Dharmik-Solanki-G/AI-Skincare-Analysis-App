"""
Ollama Model configurations for SkinAI Analyzer
"""

from typing import Dict, Any

class OllamaModelConfig:
    """Ollama model configuration and management"""
    
    # Available Ollama vision models with their specifications
    MODELS = {
        'minicpm-v:8b': {
            'name': 'MiniCPM-V 2.6',
            'provider': 'OpenBMB',
            'max_tokens': 16000,
            'temperature': 0.3,
            'timeout': 180,
            'supports_vision': True,
            'supports_high_res': True,
            'max_resolution': 1800000,  # 1.8M pixels
            'cost_per_1k_tokens': 0.0,  # Free - local
            'description': 'State-of-the-art OCR and detail detection for dermatology',
            'strengths': ['OCR', 'Detail Detection', 'Low Hallucination', 'High Resolution'],
            'use_case': 'Best for detailed skin analysis, texture detection, pore analysis'
        },
        'qwen2.5-vl:7b': {
            'name': 'Qwen 2.5 VL 7B',
            'provider': 'Alibaba Cloud',
            'max_tokens': 16000,
            'temperature': 0.3,
            'timeout': 180,
            'supports_vision': True,
            'supports_high_res': True,
            'max_resolution': 2000000,  # Dynamic resolution
            'cost_per_1k_tokens': 0.0,
            'description': 'Medical fine-tuned with structured output capabilities',
            'strengths': ['Medical Training', 'Structured Output', 'Localization', 'JSON'],
            'use_case': 'Best for medical imaging, structured reports, precise localization'
        },
        'llama3.2-vision:11b': {
            'name': 'Llama 3.2 Vision 11B',
            'provider': 'Meta',
            'max_tokens': 16000,
            'temperature': 0.3,
            'timeout': 180,
            'supports_vision': True,
            'supports_high_res': True,
            'cost_per_1k_tokens': 0.0,
            'description': 'Strong reasoning with excellent vision capabilities',
            'strengths': ['Medical Benchmarks', 'Reasoning', 'Document Analysis', 'Official Support'],
            'use_case': 'Best for complex diagnostic logic and reasoning'
        },
        'llava-llama3:8b': {
            'name': 'LLaVA-Llama3 8B',
            'provider': 'LLaVA',
            'max_tokens': 8000,
            'temperature': 0.2,
            'timeout': 120,
            'supports_vision': True,
            'cost_per_1k_tokens': 0.0,
            'description': 'Reliable general-purpose vision-language model',
            'strengths': ['Fast Inference', 'Conversational', 'Structured Extraction', 'Mature'],
            'use_case': 'Best for interactive analysis and fast responses'
        }
    }
    
    @classmethod
    def get_model_config(cls, model_name: str) -> Dict[str, Any]:
        """Get configuration for a specific model"""
        return cls.MODELS.get(model_name, cls.MODELS['minicpm-v:8b'])
    
    @classmethod
    def get_available_models(cls) -> list:
        """Get list of available model names"""
        return list(cls.MODELS.keys())
    
    @classmethod
    def get_model_info(cls, model_name: str) -> Dict[str, Any]:
        """Get detailed information about a model"""
        config = cls.get_model_config(model_name)
        return {
            'name': config['name'],
            'provider': config['provider'],
            'description': config['description'],
            'supports_vision': config['supports_vision'],
            'max_tokens': config['max_tokens'],
            'cost_per_1k_tokens': config['cost_per_1k_tokens'],
            'strengths': config.get('strengths', []),
            'use_case': config.get('use_case', '')
        }
    
    @classmethod
    def validate_model(cls, model_name: str) -> bool:
        """Validate if model is available"""
        return model_name in cls.MODELS
    
    @classmethod
    def get_optimal_model_for_task(cls, task_type: str = 'dermatology') -> str:
        """Get the best model for a specific task"""
        if task_type == 'dermatology' or task_type == 'analysis':
            # For detailed skin analysis, prefer MiniCPM-V for OCR and detail detection
            return 'minicpm-v:8b'
        elif task_type == 'medical' or task_type == 'structured':
            # For medical imaging with structured output, prefer Qwen
            return 'qwen2.5-vl:7b'
        elif task_type == 'reasoning':
            # For complex reasoning, prefer Llama 3.2 Vision
            return 'llama3.2-vision:11b'
        elif task_type == 'interactive':
            # For fast interactive responses, prefer LLaVA
            return 'llava-llama3:8b'
        else:
            # Default to best overall performer
            return 'minicpm-v:8b'
    
    @classmethod
    def get_model_by_size(cls, max_size_gb: int = 10) -> str:
        """Get best model within size constraints"""
        # Approximate model sizes
        model_sizes = {
            'minicpm-v:8b': 8,
            'qwen2.5-vl:7b': 5,
            'llama3.2-vision:11b': 7,
            'llava-llama3:8b': 5
        }
        
        # Filter models by size and return best performer
        valid_models = [m for m, s in model_sizes.items() if s <= max_size_gb]
        if 'minicpm-v:8b' in valid_models:
            return 'minicpm-v:8b'
        elif valid_models:
            return valid_models[0]
        else:
            return 'minicpm-v:8b'  # Default
