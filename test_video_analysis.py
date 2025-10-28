"""
🧪 Test Video Analysis System
Comprehensive testing of the new video analysis implementation
"""

import os
import sys
import torch
from app.video_analyzer import VideoAnalyzer, find_best_model
from app.model_utils import ModelLoader

def test_system_requirements():
    """Test system requirements and dependencies"""
    print("Testing System Requirements...")
    
    # Test PyTorch
    try:
        print(f"PyTorch version: {torch.__version__}")
        print(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"GPU: {torch.cuda.get_device_name()}")
    except Exception as e:
        print(f"PyTorch error: {e}")
        return False
    
    # Test required modules
    required_modules = ['cv2', 'PIL', 'numpy', 'streamlit']
    for module in required_modules:
        try:
            __import__(module)
            print(f"{module} imported successfully")
        except ImportError as e:
            print(f"Missing module {module}: {e}")
            return False
    
    return True

def test_model_availability():
    """Test model availability and loading"""
    print("\n📁 Testing Model Availability...")
    
    # Check models directory
    if not os.path.exists("models"):
        print("❌ Models directory not found")
        return False
    
    # List all models
    ModelLoader.print_models_summary()
    
    # Find best model
    best_model = find_best_model()
    if not best_model:
        print("❌ No valid model found")
        return False
    
    print(f"✅ Best model found: {best_model}")
    
    # Test model loading
    try:
        analyzer = VideoAnalyzer(best_model)
        if analyzer.model is not None:
            print("✅ Model loaded successfully")
            return True
        else:
            print("❌ Model loading failed")
            return False
    except Exception as e:
        print(f"❌ Model loading error: {e}")
        return False

def test_video_processing():
    """Test video processing capabilities"""
    print("\n🎬 Testing Video Processing...")
    
    # Find test videos
    test_dirs = ["test_dataset/real", "test_dataset/fake", "video"]
    test_video = None
    
    for test_dir in test_dirs:
        if os.path.exists(test_dir):
            for file in os.listdir(test_dir):
                if file.lower().endswith(('.mp4', '.avi', '.mov')):
                    test_video = os.path.join(test_dir, file)
                    break
            if test_video:
                break
    
    if not test_video:
        print("❌ No test video found")
        print("📝 Create test videos in:")
        print("   - test_dataset/real/")
        print("   - test_dataset/fake/")
        print("   - video/")
        return False
    
    print(f"✅ Test video found: {test_video}")
    
    # Test video analysis
    try:
        best_model = find_best_model()
        analyzer = VideoAnalyzer(best_model)
        
        print("🔍 Analyzing test video...")
        result = analyzer.analyze_video(test_video, num_frames=5)
        
        if result['error']:
            print(f"❌ Video analysis failed: {result['error']}")
            return False
        
        print("✅ Video analysis successful!")
        print(f"   Result: {'REAL' if result['is_real'] else 'FAKE'}")
        print(f"   Confidence: {result['confidence']:.3f}")
        print(f"   Real percentage: {result['real_percentage']:.1f}%")
        print(f"   Frames analyzed: {result['total_frames_analyzed']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Video processing error: {e}")
        return False

def test_streamlit_app():
    """Test if Streamlit app can be imported"""
    print("\n🌐 Testing Streamlit App...")
    
    try:
        # Test import
        import app.streamlit_app
        print("✅ Streamlit app imports successfully")
        
        # Check if we can find models in the app context
        from app.video_analyzer import get_available_models
        models = get_available_models()
        
        if models:
            print(f"✅ App can find {len(models)} model(s)")
            return True
        else:
            print("❌ App cannot find any models")
            return False
            
    except Exception as e:
        print(f"❌ Streamlit app error: {e}")
        return False

def create_launch_script():
    """Create a launch script for the app"""
    print("\nCreating Launch Script...")
    
    script_content = '''@echo off
echo Starting Video Deepfake Detector...
echo.

cd /d "C:\\dev\\deepfake"

echo Activating virtual environment...
call .venv\\Scripts\\activate

echo Starting Streamlit app...
streamlit run app/streamlit_app.py --server.port 8501 --server.maxUploadSize 200

pause
'''
    
    try:
        with open("launch_video_analyzer.bat", "w", encoding='utf-8') as f:
            f.write(script_content)
        
        print("Launch script created: launch_video_analyzer.bat")
        return True
        
    except Exception as e:
        print(f"Error creating launch script: {e}")
        return False

def run_comprehensive_test():
    """Run comprehensive system test"""
    print("COMPREHENSIVE VIDEO ANALYSIS SYSTEM TEST")
    print("=" * 60)
    
    tests = [
        ("System Requirements", test_system_requirements),
        ("Model Availability", test_model_availability),
        ("Video Processing", test_video_processing),
        ("Streamlit App", test_streamlit_app),
        ("Launch Script", create_launch_script)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"FAIL {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print(f"\n{'='*20} SUMMARY {'='*20}")
    
    passed = 0
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\nALL TESTS PASSED!")
        print("Your video analysis system is ready to use!")
        print("\nTo start the app:")
        print("   1. Double-click: launch_video_analyzer.bat")
        print("   2. Or run: streamlit run app/streamlit_app.py")
    else:
        print(f"\n{len(results) - passed} test(s) failed")
        print("Please fix the issues before using the system")
    
    return passed == len(results)

if __name__ == "__main__":
    run_comprehensive_test()