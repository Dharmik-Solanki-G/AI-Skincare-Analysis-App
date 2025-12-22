"""
Coordinate Parser - FIXED to handle all possible MiniCPM-V output formats
"""

import re
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class CoordinateParser:
    """Parses coordinates from AI analysis - handles ALL formats"""
    
    def __init__(self):
        # Text confidence to numeric mapping  
        self.confidence_map = {
            'HIGH': 0.9, 'MEDIUM': 0.7, 'LOW': 0.5,
            'VERY_HIGH': 0.95, 'VERY_LOW': 0.3,
            'H': 0.9, 'M': 0.7, 'L': 0.5
        }
    
    def parse_coordinates_from_analysis(self, analysis_text: str, landmark_data: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Parse coordinates from AI analysis - supports ALL formats"""
        try:
            coordinates = []
            logger.info(f"Parsing analysis text: {analysis_text[:200]}...")
            
            # Clean the text
            clean_text = analysis_text.upper().strip()
            
            # Pattern 1: [REGION, CONDITION, SEVERITY, NUMERIC] - 0.85 format
            pattern1 = r'\[\s*([A-Z_]+)\s*,\s*([A-Z_]+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\]'
            for m in re.finditer(pattern1, clean_text):
                region, condition, severity, confidence = m.groups()
                try:
                    conf_val = float(confidence)
                    if conf_val > 1:  # Might be percentage
                        conf_val = conf_val / 100
                    coordinates.append({
                        'region': region, 'condition': condition,
                        'severity': int(severity), 'confidence': conf_val
                    })
                    logger.info(f"Pattern1 match: {region}, {condition}")
                except:
                    pass
            
            # Pattern 2: [REGION, CONDITION, SEVERITY, TEXT] - HIGH/MEDIUM format
            pattern2 = r'\[\s*([A-Z_]+)\s*,\s*([A-Z_]+)\s*,\s*(\d+)\s*,\s*([A-Z_]+)\s*\]'
            for m in re.finditer(pattern2, clean_text):
                region, condition, severity, conf_text = m.groups()
                # Skip if already matched by pattern1
                if not any(c['region'] == region and c['condition'] == condition for c in coordinates):
                    conf_val = self.confidence_map.get(conf_text, 0.7)
                    coordinates.append({
                        'region': region, 'condition': condition,
                        'severity': int(severity), 'confidence': conf_val
                    })
                    logger.info(f"Pattern2 match: {region}, {condition}")
            
            # Pattern 3: [REGION, CONDITION, SEVERITY] - no confidence
            pattern3 = r'\[\s*([A-Z_]+)\s*,\s*([A-Z_]+)\s*,\s*(\d+)\s*\]'
            for m in re.finditer(pattern3, clean_text):
                region, condition, severity = m.groups()
                if not any(c['region'] == region and c['condition'] == condition for c in coordinates):
                    coordinates.append({
                        'region': region, 'condition': condition,
                        'severity': int(severity), 'confidence': 0.8
                    })
                    logger.info(f"Pattern3 match: {region}, {condition}")
            
            # Pattern 4: Line-based parsing - REGION: CONDITION at SEVERITY
            lines = analysis_text.split('\n')
            for line in lines:
                # Format: FOREHEAD_CENTER: OILINESS severity 3
                line_pattern = r'([A-Z_]+)\s*:\s*([A-Z_]+)\s*(?:severity\s*)?(\d+)?'
                m = re.search(line_pattern, line.upper())
                if m:
                    region, condition = m.group(1), m.group(2)
                    severity = int(m.group(3)) if m.group(3) else 3
                    if not any(c['region'] == region and c['condition'] == condition for c in coordinates):
                        coordinates.append({
                            'region': region, 'condition': condition,
                            'severity': severity, 'confidence': 0.7
                        })
                        logger.info(f"Line pattern match: {region}, {condition}")
            
            logger.info(f"Extracted {len(coordinates)} coordinates from analysis")
            return coordinates
            
        except Exception as e:
            logger.error(f"Coordinate extraction error: {e}")
            return []
