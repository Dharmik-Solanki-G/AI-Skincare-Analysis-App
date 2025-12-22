"""
Test script for SkinAI Analyzer system
"""

import sys
import os
sys.path.append('.')

def test_imports():
    """Test all module imports"""
    try:
        from config.settings import Config, UIConfig, FacialRegions
        print("✅ Config imports successful")
        
        from core.mediapipe_analyzer import MediaPipeFaceAnalyzer
        print("✅ MediaPipe analyzer import successful")
        
        from core.image_processor import ImageProcessor
        print("✅ Image processor import successful")
        
        from core.ai_engine import AIEngine
        print("✅ AI engine import successful")
        
        from visualization.annotator import VisualAnnotator
        print("✅ Visual annotator import successful")
        
        from visualization.ui_components import UIComponents
        print("✅ UI components import successful")
        
        from utils.coordinate_parser import CoordinateParser
        print("✅ Coordinate parser import successful")
        
        from utils.formatters import TextFormatter
        print("✅ Text formatter import successful")
        
        from app import SkinAIAnalyzer
        print("✅ Main app import successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Import error: {str(e)}")
        return False

def test_initialization():
    """Test component initialization"""
    try:
        from app import SkinAIAnalyzer
        
        app = SkinAIAnalyzer()
        print("✅ SkinAI Analyzer initialization successful")
        
        # Test individual components
        print(f"✅ MediaPipe available: {app.mediapipe_analyzer.available}")
        print(f"✅ API key configured: {app.ai_engine.validate_api_key()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Initialization error: {str(e)}")
        return False

def test_configuration():
    """Test configuration system"""
    try:
        from config.settings import Config, FacialRegions
        
        print(f"✅ Primary model: {Config.PRIMARY_MODEL}")
        print(f"✅ Facial regions: {len(FacialRegions.REGIONS)}")
        print(f"✅ Issue mappings: {len(FacialRegions.ISSUE_REGION_MAPPING)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 Testing SkinAI Analyzer System")
    print("=" * 50)
    
    # Test imports
    print("\n📦 Testing imports...")
    imports_ok = test_imports()
    
    # Test initialization
    print("\n🚀 Testing initialization...")
    init_ok = test_initialization()
    
    # Test configuration
    print("\n⚙️ Testing configuration...")
    config_ok = test_configuration()
    
    # Summary
    print("\n" + "=" * 50)
    if imports_ok and init_ok and config_ok:
        print("🎉 All tests passed! System is ready to run.")
        print("\nTo start the application, run:")
        print("streamlit run app.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
