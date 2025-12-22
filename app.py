"""
SkinAI Analyzer - World's Most Advanced AI-Powered Skincare Analysis System
Complete rebuild with modular architecture and surgical precision
"""

import streamlit as st
import logging
from typing import Dict, Any, Optional
import os

# Import our custom modules
from config.settings import Config, UIConfig
from core.mediapipe_analyzer import MediaPipeFaceAnalyzer
from core.image_processor import ImageProcessor
from core.ai_engine import AIEngine
from visualization.annotator import VisualAnnotator
from visualization.ui_components import UIComponents
from utils.coordinate_parser import CoordinateParser
from utils.formatters import TextFormatter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SkinAIAnalyzer:
    """Main SkinAI Analyzer application class"""
    
    def __init__(self):
        self.config = Config()
        self.ui_config = UIConfig()
        
        # Initialize components
        self.mediapipe_analyzer = MediaPipeFaceAnalyzer()
        self.image_processor = ImageProcessor()
        self.ai_engine = AIEngine()
        self.visual_annotator = VisualAnnotator()
        self.ui_components = UIComponents()
        self.coordinate_parser = CoordinateParser()
        self.text_formatter = TextFormatter()
        
        logger.info("SkinAI Analyzer initialized successfully")
    
    def run(self):
        """Run the main application"""
        # Page configuration
        st.set_page_config(
            page_title=Config.APP_TITLE,
            page_icon=Config.APP_ICON,
            layout=Config.PAGE_LAYOUT,
            initial_sidebar_state="expanded"
        )
        
        # Load custom CSS
        self._load_custom_css()
        
        # Render header
        self.ui_components.render_header()
        
        # Render user profile form
        user_context = self.ui_components.render_user_profile_form()
        
        # Display Ollama status in sidebar
        with st.sidebar:
            st.markdown("---")
            st.markdown("### 🤖 AI Engine Status")
            
            ollama_status = self.ai_engine.validate_api_key()
            if ollama_status:
                st.success("✅ Ollama Running")
                try:
                    available_models = self.ai_engine.ollama_engine.list_available_models()
                    if available_models:
                        st.info(f"📦 Available Models: {len(available_models)}")
                        with st.expander("View Models"):
                            for model in available_models:
                                st.text(f"• {model}")
                    else:
                        st.warning("⚠️ No models downloaded")
                        st.info("Download: `ollama pull minicpm-v:8b`")
                except:
                    pass
            else:
                st.error("❌ Ollama Not Running")
                st.info("Start: `ollama serve`")
                st.info("Download model: `ollama pull minicpm-v:8b`")
            
            st.caption(f"Primary Model: {self.config.OLLAMA_PRIMARY_MODEL}")
        
        # Main content
        st.markdown("## 📸 Upload Your Photo")
        st.markdown("**Please upload a clear, well-lit facial photo for ultra-detailed analysis**")
        
        uploaded_file = st.file_uploader(
            "Choose a facial photo",
            type=['jpg', 'jpeg', 'png', 'webp'],
            help="For best results: Use natural lighting, face the camera directly, remove glasses if possible"
        )
        
        if uploaded_file is not None:
            # Process uploaded image
            self._process_uploaded_image(uploaded_file, user_context)
    
    def _load_custom_css(self):
        """Load custom CSS for professional styling"""
        st.markdown(f"""
        <style>
        .main {{
            padding-top: 1rem;
            background-color: {self.ui_config.BG_PRIMARY};
            color: {self.ui_config.TEXT_PRIMARY} !important;
        }}
        .stApp {{
            background: linear-gradient(135deg, {self.ui_config.BG_GRADIENT_START} 0%, {self.ui_config.BG_GRADIENT_END} 100%);
            color: {self.ui_config.TEXT_PRIMARY} !important;
        }}
        .header-container {{
            background: linear-gradient(90deg, {self.ui_config.PRIMARY_COLOR} 0%, {self.ui_config.SECONDARY_COLOR} 100%);
            padding: {self.ui_config.PADDING_LARGE};
            border-radius: {self.ui_config.BORDER_RADIUS};
            color: {self.ui_config.TEXT_WHITE} !important;
            text-align: center;
            margin-bottom: {self.ui_config.MARGIN_LARGE};
            box-shadow: {self.ui_config.HEADER_SHADOW};
        }}
        .mediapipe-badge {{
            background: linear-gradient(45deg, {self.ui_config.WARNING_COLOR}, {self.ui_config.SUCCESS_COLOR});
            color: {self.ui_config.TEXT_WHITE} !important;
            padding: {self.ui_config.PADDING_SMALL} {self.ui_config.PADDING_MEDIUM};
            border-radius: 20px;
            font-weight: bold;
            display: inline-block;
            margin: {self.ui_config.MARGIN_SMALL};
        }}
        .analysis-card {{
            background: {self.ui_config.BG_PRIMARY} !important;
            padding: 1.5rem;
            border-radius: {self.ui_config.BORDER_RADIUS};
            box-shadow: {self.ui_config.SHADOW};
            margin-bottom: {self.ui_config.MARGIN_MEDIUM};
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 1px solid #e0e0e0;
        }}
        
        /* FIXED: All Streamlit components visibility */
        .stSelectbox > div > div > div {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 2px solid #ccc !important;
        }}
        .stMultiSelect > div > div > div {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 2px solid #ccc !important;
        }}
        .stSlider > div > div > div > div {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
        }}
        .stTextInput > div > div > input {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 2px solid #ccc !important;
        }}
        .stTextArea > div > div > textarea {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 2px solid #ccc !important;
        }}
        
        /* FIXED: Sidebar visibility */
        .css-1d391kg {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
        }}
        .sidebar-section {{
            background: {self.ui_config.BG_PRIMARY} !important;
            padding: {self.ui_config.PADDING_MEDIUM};
            border-radius: 10px;
            margin-bottom: {self.ui_config.MARGIN_MEDIUM};
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 1px solid #e0e0e0;
        }}
        
        /* FIXED: Expander visibility */
        .streamlit-expanderHeader {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 1px solid #e0e0e0 !important;
        }}
        .streamlit-expanderContent {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 1px solid #e0e0e0 !important;
        }}
        
        /* FIXED: DataFrame visibility */
        .stDataFrame {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
        }}
        .stDataFrame table {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
        }}
        .stDataFrame th {{
            background-color: {self.ui_config.BG_SECONDARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 1px solid #dee2e6 !important;
        }}
        .stDataFrame td {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 1px solid #dee2e6 !important;
        }}
        
        /* FIXED: Metric visibility */
        .metric-container {{
            background-color: {self.ui_config.BG_PRIMARY} !important;
            color: {self.ui_config.TEXT_PRIMARY} !important;
            border: 1px solid #e0e0e0;
            padding: {self.ui_config.PADDING_MEDIUM};
            border-radius: 8px;
        }}
        
        /* === DARK MODE OVERRIDE === */
        .stApp {{
            background: #1a1a2e !important;
        }}
        .main {{
            background-color: #16213e !important;
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: #ffffff !important;
        }}
        p, span, label, div {{
            color: #e0e0e0 !important;
        }}
        .stMarkdown {{
            color: #ffffff !important;
        }}
        .stMarkdown p {{
            color: #e0e0e0 !important;
        }}
        .stMarkdown li {{
            color: #e0e0e0 !important;
        }}
        .stDataFrame {{
            background-color: #1f1f3d !important;
        }}
        .stDataFrame th {{
            background-color: #2d2d5a !important;
            color: #ffffff !important;
        }}
        .stDataFrame td {{
            background-color: #1f1f3d !important;
            color: #e0e0e0 !important;
        }}
        code {{
            background-color: #2d2d2d !important;
            color: #00ff00 !important;
        }}
        pre {{
            background-color: #2d2d2d !important;
            color: #00ff00 !important;
        }}
        .stCode {{
            background-color: #2d2d2d !important;
        }}
        .stCode code {{
            color: #00ff00 !important;
        }}
        /* Sidebar dark mode */
        section[data-testid="stSidebar"] {{
            background-color: #0f0f23 !important;
        }}
        section[data-testid="stSidebar"] * {{
            color: #ffffff !important;
        }}
        section[data-testid="stSidebar"] .stSelectbox label {{
            color: #ffffff !important;
        }}
        section[data-testid="stSidebar"] .stMultiSelect label {{
            color: #ffffff !important;
        }}
        section[data-testid="stSidebar"] .stSlider label {{
            color: #ffffff !important;
        }}
        section[data-testid="stSidebar"] h3 {{
            color: #00ff00 !important;
        }}
        </style>
        """, unsafe_allow_html=True)
    
    def _process_uploaded_image(self, uploaded_file, user_context: Dict[str, Any]):
        """Process uploaded image and run analysis"""
        try:
            from PIL import Image
            
            # Load image
            image = Image.open(uploaded_file)
            
            # Display original image
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### Original Image")
                st.image(image, width=400)
            
            # Analysis button
            if st.button("🔬 Start Ultra-Detailed Analysis", type="primary", use_container_width=True):
                # Check Ollama availability
                if not self.ai_engine.validate_api_key():
                    st.error("❌ Ollama not running! Please start Ollama service")
                    st.info("**Steps to fix:**")
                    st.code("1. Start Ollama: ollama serve", language="bash")
                    st.code("2. Download model: ollama pull minicpm-v:8b", language="bash")
                    st.info("After starting Ollama, refresh this page and try again.")
                    return
                
                # Run analysis
                self._run_analysis(image, user_context)
    
        except Exception as e:
            st.error(f"❌ Image processing error: {str(e)}")
            logger.error(f"Image processing error: {str(e)}")
    
    def _run_analysis(self, image, user_context: Dict[str, Any]):
        """Run complete analysis pipeline"""
        try:
            # Progress tracking
            progress_bar, status_text = self.ui_components.render_progress_tracker(0, "Starting analysis...")
            
            def progress_callback(percentage: int, message: str):
                progress_bar.progress(percentage / 100)
                status_text.text(f"⚡ {message}")
            
            # Step 1: Image validation and preprocessing
            progress_callback(10, "Validating and preprocessing image...")
            validation_result = self.image_processor.validate_image(image)
            processed_image = self.image_processor.optimize_for_analysis(image)
            
            if not validation_result['valid']:
                st.error("❌ Image validation failed!")
                for error in validation_result['errors']:
                    st.error(f"• {error}")
                return
            
            # Show validation warnings if any
            if validation_result['warnings']:
                for warning in validation_result['warnings']:
                    st.warning(f"⚠️ {warning}")
            
            # Step 2: MediaPipe landmark detection
            progress_callback(20, "Detecting facial landmarks with MediaPipe...")
            landmark_data = self.mediapipe_analyzer.detect_face_landmarks(processed_image)
            
            if landmark_data:
                st.success(f"✅ Face detected with {landmark_data['total_landmarks']}/478 landmarks")
            else:
                st.warning("⚠️ No face detected. Analysis will use fallback methods.")
            
            # Step 3: AI Analysis
            progress_callback(30, "Running AI analysis...")
            analysis_results = self.ai_engine.analyze_image(
                processed_image, landmark_data, self._format_user_context(user_context), progress_callback
            )
            
            # Step 4: Display results
            progress_callback(90, "Formatting results...")
            self._display_analysis_results(analysis_results, processed_image)
            
            # Clear progress
            progress_bar.empty()
            status_text.empty()
            
            st.success("🎉 Analysis complete!")
            
        except Exception as e:
            st.error(f"❌ Analysis failed: {str(e)}")
            logger.error(f"Analysis error: {str(e)}")
    
    def _display_analysis_results(self, analysis_results: Dict[str, Any], original_image):
        """Display analysis results with 3 images and full text output"""
        try:
            # Display metrics
            self.ui_components.render_metrics(analysis_results)
            
            # === 3 IMAGES: Original, Annotated, Face Mesh ===
            st.markdown("---")
            st.markdown("## 📸 Analysis Images")
            
            col1, col2, col3 = st.columns(3)
            
            # Image 1: Original
            with col1:
                st.markdown("### 1️⃣ Original")
                st.image(original_image, width=400)
            
            # Image 2: Annotated with problem markers
            with col2:
                st.markdown("### 2️⃣ Problems Found")
                if analysis_results.get('coordinates'):
                    annotated_image = self.visual_annotator.create_annotated_image(
                        original_image, analysis_results['coordinates']
                    )
                    st.image(annotated_image, width=400)
                else:
                    st.image(original_image, width=400)
                    st.info("No problems detected")
            
            # Image 3: Face mesh overlay
            with col3:
                st.markdown("### 3️⃣ Face Mesh")
                mesh_image = self.visual_annotator.create_face_mesh_image(original_image)
                st.image(mesh_image, width=400)
            
            # === DIAGNOSTIC OUTPUT (MiniCPM-V) ===
            st.markdown("---")
            st.markdown("## 🔬 Diagnostic Results")
            
            if 'diagnostic' in analysis_results:
                st.markdown("### Stage 1: Problem Detection (MiniCPM-V)")
                diagnostic_text = analysis_results['diagnostic']
                
                # Display raw diagnostic in code block
                st.code(diagnostic_text, language=None)
                
                # Create table from coordinates
                if analysis_results.get('coordinates'):
                    st.markdown("### Detected Problems:")
                    legend_df = self.visual_annotator.create_legend_dataframe(analysis_results['coordinates'])
                    if not legend_df.empty:
                        st.dataframe(legend_df, use_container_width=True, hide_index=True)
            
            # === TREATMENT PLAN (DeepSeek R1) ===
            st.markdown("---")
            st.markdown("## 💊 Treatment Plan")
            
            if 'treatment' in analysis_results and analysis_results['treatment']:
                st.markdown("### Stage 2: Recommendations (DeepSeek R1)")
                treatment_text = analysis_results['treatment']
                
                # Clean DeepSeek thinking tags
                if '<think>' in treatment_text:
                    treatment_text = treatment_text.split('</think>')[-1].strip()
                
                # Display treatment plan
                st.markdown(treatment_text)
            else:
                st.warning("Treatment plan not available")
            
        except Exception as e:
            st.error(f"❌ Display error: {str(e)}")
            logger.error(f"Results display error: {str(e)}")
            
            # Emergency fallback - show raw data
            st.markdown("### Emergency Fallback - Raw Data:")
            if 'diagnostic' in analysis_results:
                st.text("Diagnostic:")
                st.text(analysis_results['diagnostic'])
            if 'treatment' in analysis_results:
                st.text("Treatment:")
                st.text(analysis_results['treatment'][:2000])
    
    def _format_user_context(self, user_context: Dict[str, Any]) -> str:
        """Format user context for AI analysis"""
        context_parts = [
            "PERSONAL PROFILE:",
            f"- Age: {user_context.get('age_range', 'Not specified')}",
            f"- Gender: {user_context.get('gender', 'Not specified')}",
            f"- Ethnicity: {', '.join(user_context.get('ethnicity', ['Not specified']))}",
            f"- Skin Type: {', '.join(user_context.get('skin_type', ['Not specified']))}",
            "",
            "CURRENT CONCERNS:",
            f"- Primary Issues: {', '.join(user_context.get('primary_concerns', ['None']))}",
            f"- Duration: {user_context.get('concern_duration', 'Not specified')}",
            "",
            "LIFESTYLE:",
            f"- Sleep Quality: {user_context.get('sleep_quality', 'Not specified')}/10",
            f"- Stress Level: {user_context.get('stress_level', 'Not specified')}/10",
            f"- Water Intake: {user_context.get('water_intake', 'Not specified')} glasses/day",
            f"- Exercise: {user_context.get('exercise_frequency', 'Not specified')}",
            f"- Climate: {user_context.get('climate', 'Not specified')}",
            f"- Sun Exposure: {user_context.get('sun_exposure', 'Not specified')}",
            "",
            "CURRENT ROUTINE:",
            f"- Current Products: {user_context.get('current_products', 'None specified')}",
            f"- Budget: {user_context.get('budget', 'Not specified')}"
        ]
        
        return "\n".join(context_parts)

def main():
    """Main application entry point"""
    try:
        # Initialize and run the application
        app = SkinAIAnalyzer()
        app.run()
        
    except Exception as e:
        st.error(f"❌ Application error: {str(e)}")
        logger.error(f"Application error: {str(e)}")

if __name__ == "__main__":
    main()
