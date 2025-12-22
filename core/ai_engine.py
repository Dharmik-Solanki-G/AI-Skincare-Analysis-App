"""
AI Engine for SkinAI Analyzer
Handles two-stage analysis: Diagnostic + Treatment
"""

import logging
import base64
from typing import Dict, Any, List, Optional
from PIL import Image

from config.settings import Config
from config.models import OllamaModelConfig
from core.ollama_engine import OllamaEngine
from core.image_processor import ImageProcessor

logger = logging.getLogger(__name__)

class AIEngine:
    """AI analysis engine with two-stage diagnostic system"""
    
    def __init__(self):
        self.ollama_engine = OllamaEngine()
        self.image_processor = ImageProcessor()
        self.models = [Config.OLLAMA_PRIMARY_MODEL] + Config.OLLAMA_BACKUP_MODELS
        
        logging.info(f"AI Engine initialized with Ollama (models: {self.models})")
    
    def validate_api_key(self) -> bool:
        """Validate Ollama is running"""
        return self.ollama_engine.check_ollama_status()
    
    def analyze_image(self, image, landmark_data: Optional[Dict[str, Any]], 
                     user_context: Dict[str, Any], progress_callback=None) -> Dict[str, Any]:
        """
        Two-stage analysis: Diagnostic + Treatment
        
        Stage 1: MiniCPM-V detects problems with exact coordinates
        Stage 2: DeepSeek R1 generates treatment recommendations
        """
        try:
            # STAGE 1: DIAGNOSTIC
            if progress_callback:
                progress_callback(30, "Stage 1: Detecting skin problems...")
            
            # Convert image to base64
            img_base64 = self.image_processor.convert_to_base64(image)
            if not img_base64:
                raise Exception("Image conversion failed")
            
            # Import diagnostic prompt
            from prompts.diagnostic_prompt import get_diagnostic_prompt
            diagnostic_prompt = get_diagnostic_prompt()
            
            logging.info("Stage 1: Running diagnostic with MiniCPM-V...")
            diagnostic_results = self.ollama_engine.analyze_image(
                model='minicpm-v:8b',
                prompt=diagnostic_prompt,
                image_base64=img_base64,
                temperature=0.2,
                max_tokens=1000
            )
            
            logging.info(f"Stage 1 complete. Diagnostic: {diagnostic_results[:200]}...")
            
            # STAGE 2: TREATMENT
            if progress_callback:
                progress_callback(60, "Stage 2: Generating treatment plan...")
            
            # Import treatment prompt
            from prompts.treatment_prompt import get_treatment_prompt
            treatment_prompt = get_treatment_prompt(diagnostic_results)
            
            logging.info("Stage 2: Generating treatment plan with DeepSeek R1...")
            treatment_plan = self.ollama_engine.analyze_text(
                model='deepseek-r1:8b',
                prompt=treatment_prompt,
                temperature=0.3,
                max_tokens=8000
            )
            
            logging.info(f"Stage 2 complete. Treatment plan: {len(treatment_plan)} characters")
            
            # Clean DeepSeek output (remove thinking tags)
            if '<think>' in treatment_plan and '</think>' in treatment_plan:
                # Extract content after </think>
                parts = treatment_plan.split('</think>')
                if len(parts) > 1:
                    treatment_plan = parts[-1].strip()
                    logging.info(f"Cleaned DeepSeek output: {len(treatment_plan)} characters")
            
            # Combine results
            full_analysis = f"""DIAGNOSTIC RESULTS:
{diagnostic_results}

---

TREATMENT PLAN:
{treatment_plan}
"""
            
            # Extract coordinates from diagnostic results
            coordinates = self._extract_coordinates(diagnostic_results, landmark_data)
            
            logging.info(f"Two-stage analysis successful. {len(coordinates)} problems detected")
            
            return {
                'analysis': full_analysis,
                'diagnostic': diagnostic_results,
                'treatment': treatment_plan,
                'coordinates': coordinates,
                'total_coordinates': len(coordinates),
                'landmark_data': landmark_data,
                'model_used': 'minicpm-v:8b + deepseek-r1:8b'
            }
            
        except Exception as e:
            logging.error(f"Analysis error: {str(e)}")
            raise Exception(f"Analysis failed: {str(e)}")
    
    def _extract_coordinates(self, analysis_text: str, landmark_data: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract landmark-based coordinates from AI analysis"""
        try:
            from utils.coordinate_parser import CoordinateParser
            
            parser = CoordinateParser()
            coordinates = parser.parse_coordinates_from_analysis(analysis_text, landmark_data)
            
            logging.info(f"Extracted {len(coordinates)} landmark coordinates from analysis")
            return coordinates
            
        except Exception as e:
            logging.error(f"Landmark coordinate extraction error: {e}")
            return []
