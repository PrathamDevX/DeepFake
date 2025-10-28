#!/usr/bin/env python3
"""
Simple script to analyze the two videos in the video folder
"""

import os
import sys
from pathlib import Path

# Add the app directory to the path
current_dir = Path(__file__).parent
app_dir = current_dir / "app"
sys.path.insert(0, str(app_dir))

try:
    from video_analyzer import VideoAnalyzer, find_best_model
except ImportError as e:
    print(f"❌ Import error: {e}")
    print(f"❌ Make sure you're running this script from the deepfake directory")
    print(f"Current directory: {current_dir}")
    print(f"App directory: {app_dir}")
    print(f"App directory exists: {app_dir.exists()}")
    sys.exit(1)

def main():
    """Main function to analyze both videos"""
    print("🎯 Deepfake Video Analyzer")
    print("=" * 50)
    
    # Find the best model
    model_path = find_best_model()
    if not model_path:
        print("❌ No model found! Please ensure you have a model in the models/ directory")
        return
    
    print(f"📦 Using model: {model_path}")
    
    # Initialize the analyzer
    print("🔄 Loading model...")
    analyzer = VideoAnalyzer(model_path)
    
    if analyzer.model is None:
        print("❌ Failed to load model!")
        return
    
    print("✅ Model loaded successfully!")
    
    # Video directory
    video_dir = Path("video")
    if not video_dir.exists():
        print(f"❌ Video directory not found: {video_dir}")
        return
    
    # Find video files
    video_files = list(video_dir.glob("*.mp4")) + list(video_dir.glob("*.avi")) + list(video_dir.glob("*.mov"))
    
    if not video_files:
        print(f"❌ No video files found in {video_dir}")
        return
    
    print(f"📁 Found {len(video_files)} video file(s)")
    
    # Analyze each video
    results = []
    for video_file in video_files:
        print(f"\n🔍 Analyzing: {video_file.name}")
        print("-" * 30)
        
        # Run analysis
        result = analyzer.analyze_video(str(video_file), num_frames=10, original_filename=video_file.name)
        
        if result['error']:
            print(f"❌ Error: {result['error']}")
        else:
            # Display results
            prediction = "REAL" if result['is_real'] else "FAKE"
            confidence = result['confidence']
            real_percentage = result['real_percentage']
            
            print(f"📊 Result: {prediction}")
            print(f"📈 Confidence: {confidence:.3f}")
            print(f"📋 Real frames: {real_percentage:.1f}%")
            print(f"🎬 Frames analyzed: {result['total_frames_analyzed']}")
            
            if result['is_real']:
                print("✅ This video appears to be AUTHENTIC")
            else:
                print("⚠️  This video appears to be a DEEPFAKE")
        
        results.append({
            'filename': video_file.name,
            'result': result
        })
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 SUMMARY")
    print("=" * 50)
    
    for res in results:
        filename = res['filename']
        result = res['result']
        
        if result['error']:
            print(f"{filename}: ERROR - {result['error']}")
        else:
            prediction = "REAL" if result['is_real'] else "FAKE"
            confidence = result['confidence']
            print(f"{filename}: {prediction} (confidence: {confidence:.3f})")
    
    print("\n🎯 Analysis complete!")

if __name__ == "__main__":
    main()