"""
Configuration package for SkinAI Analyzer
"""

from .settings import Config, UIConfig, FacialRegions, AnalysisConfig
from .models import OllamaModelConfig

__all__ = ['Config', 'UIConfig', 'FacialRegions', 'AnalysisConfig', 'OllamaModelConfig']
