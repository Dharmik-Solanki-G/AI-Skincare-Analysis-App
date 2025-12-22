"""
Visual Annotator - Uses Real MediaPipe Face Mesh
"""

import cv2
import numpy as np
from PIL import Image
import pandas as pd
from typing import Dict, List, Optional, Any
import logging

# Import real MediaPipe face mesh
from core.real_face_mesh import get_face_mesh, MEDIAPIPE_AVAILABLE

class VisualAnnotator:
    """Visual annotation with real MediaPipe face mesh"""
    
    def __init__(self):
        self.max_coordinates = 10
        self.face_mesh = get_face_mesh()
        
        # Color scheme (BGR for OpenCV)
        self.issue_colors = {
            'ACNE': (71, 71, 255),
            'HYPERPIGMENTATION': (0, 140, 255),
            'DARK_SPOTS': (0, 140, 255),
            'LARGE_PORES': (200, 0, 200),
            'DARK_CIRCLES': (255, 100, 0),
            'FINE_LINES': (0, 200, 0),
            'REDNESS': (100, 0, 255),
            'DRYNESS': (203, 192, 255),
            'OILINESS': (0, 215, 255),
        }
        
        # Region positions (normalized 0-1)
        self.region_positions = {
            'FOREHEAD_CENTER': (0.50, 0.15),
            'FOREHEAD_LEFT': (0.35, 0.15),
            'FOREHEAD_RIGHT': (0.65, 0.15),
            'LEFT_CHEEK_UPPER': (0.30, 0.42),
            'LEFT_CHEEK_LOWER': (0.28, 0.58),
            'RIGHT_CHEEK_UPPER': (0.70, 0.42),
            'RIGHT_CHEEK_LOWER': (0.72, 0.58),
            'NOSE_BRIDGE': (0.50, 0.35),
            'NOSE_TIP': (0.50, 0.48),
            'NOSE_SIDES': (0.50, 0.45),
            'NASAL_AREA_LEFT': (0.45, 0.48),
            'NASAL_AREA_RIGHT': (0.55, 0.48),
            'LEFT_EYE_AREA': (0.35, 0.32),
            'RIGHT_EYE_AREA': (0.65, 0.32),
            'CHIN': (0.50, 0.78),
            'LEFT_JAW': (0.25, 0.65),
            'RIGHT_JAW': (0.75, 0.65),
            'UPPER_LIP': (0.50, 0.62),
            'LOWER_LIP': (0.50, 0.68),
        }
        
        logging.info("Visual Annotator initialized with region-based positioning")
    
    def create_annotated_image(self, original_image: Image.Image, 
                              coordinates: List[Dict[str, Any]], 
                              landmark_data: Optional[Dict[str, Any]] = None) -> Image.Image:
        """Create annotated image with problem markers"""
        if not coordinates:
            logging.warning("No coordinates to annotate")
            return original_image
        
        try:
            img_array = np.array(original_image)
            annotated = img_array.copy()
            h, w = annotated.shape[:2]
            
            logging.info(f"Creating annotated image with {len(coordinates)} markers")
            
            for i, coord in enumerate(coordinates[:self.max_coordinates]):
                try:
                    region = str(coord.get('region', '')).upper().strip()
                    if not region:
                        logging.warning(f"Coordinate {i} has no region")
                        continue
                    
                    # Find position - exact match first, then partial
                    pos = self.region_positions.get(region)
                    if not pos:
                        # Try partial match
                        for r_name, r_pos in self.region_positions.items():
                            if region in r_name or r_name in region:
                                pos = r_pos
                                logging.info(f"Matched {region} to {r_name}")
                                break
                    
                    if not pos:
                        logging.warning(f"Unknown region: {region}")
                        continue
                    
                    x = int(pos[0] * w)
                    y = int(pos[1] * h)
                    
                    condition = str(coord.get('condition', 'UNKNOWN'))
                    severity = int(float(coord.get('severity', 3)))
                    color = self.issue_colors.get(condition, (71, 71, 255))
                    
                    # Circle size based on severity
                    radius = 30 + (severity * 8)
                    
                    # Semi-transparent filled circle
                    overlay = annotated.copy()
                    cv2.circle(overlay, (x, y), radius, color, -1)
                    cv2.addWeighted(annotated, 0.6, overlay, 0.4, 0, annotated)
                    
                    # Border
                    cv2.circle(annotated, (x, y), radius, color, 3)
                    
                    # White number circle
                    cv2.circle(annotated, (x, y), 15, (255, 255, 255), -1)
                    cv2.putText(annotated, str(i + 1), (x - 6, y + 6),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
                    
                    # Label
                    label = condition.replace('_', ' ')[:12]
                    label_y = y - radius - 10 if y > radius + 20 else y + radius + 20
                    cv2.putText(annotated, label, (x - 30, label_y),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                    
                    logging.info(f"Drew marker {i+1} at ({x}, {y}) for {condition}")
                    
                except Exception as e:
                    logging.error(f"Annotation error for coord {i}: {e}")
            
            return Image.fromarray(annotated)
            
        except Exception as e:
            logging.error(f"Create annotated error: {e}")
            return original_image
    
    def create_face_mesh_image(self, original_image: Image.Image) -> Image.Image:
        """Create REAL MediaPipe face mesh overlay"""
        return self.face_mesh.draw_mesh(original_image)
    
    def create_legend_dataframe(self, coordinates: List[Dict[str, Any]]) -> pd.DataFrame:
        """Create legend DataFrame"""
        if not coordinates:
            return pd.DataFrame()
        
        data = []
        for i, c in enumerate(coordinates[:self.max_coordinates], 1):
            region = str(c.get('region', 'Unknown')).replace('_', ' ').title()
            condition = str(c.get('condition', 'Unknown')).replace('_', ' ').title()
            severity = int(float(c.get('severity', 3)))
            confidence = float(c.get('confidence', 0.8))
            data.append({
                '#': i,
                'Problem': condition,
                'Location': region,
                'Severity': f"{severity}/5",
                'Confidence': f"{confidence:.0%}"
            })
        
        return pd.DataFrame(data)
