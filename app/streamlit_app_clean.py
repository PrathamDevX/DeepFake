"""
Clean Video Deepfake Detection App

User-friendly web interface for video analysis.
Provides an interactive interface for uploading videos and getting real/fake predictions.
"""

import streamlit as st
import tempfile
import os
import torch
import numpy as np
from pathlib import Path
import json
from typing import Optional, Dict, List
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

try:
    from video_analyzer import VideoAnalyzer, get_available_models, find_best_model
except ImportError:
    # Fallback if video_analyzer is not available
    st.error("VideoAnalyzer module not found. Please ensure it's in the same directory.")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="Video Deepfake Detector",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

def initialize_analyzer():
    """Initialize the video analyzer with best available model"""
    try:
        available_models = get_available_models()
        if not available_models:
            st.error("No models found! Please check your models directory.")
            return None
        
        best_model = find_best_odel()
        if not best_model:
            st.error("No suitable model found!")
            return None
            
        analyzer = VideoAnalyzer(model_path=best_model)
        return analyzer
    except Exception as e:
        st.error(f"Failed to initialize analyzer: {str(e)}")
        return None

def create_confidence_chart(results):
    """Create a confidence visualization chart"""
    if not results or 'confidence' not in results:
        return None
    
    confidence = results['confidence']
    is_real = results.get('is_real', False)
    prediction = "REAL" if is_real else "FAKE"
    
    # Create a gauge chart
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = confidence * 100,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': f"Confidence: {prediction}"},
        delta = {'reference': 50},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 100], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig

def display_results(results, video_path):
    """Display analysis results in a formatted way"""
    if not results:
        st.error("No results to display")
        return
    
    # Check for errors
    if results.get('error'):
        st.error(f"Analysis Error: {results['error']}")
        return
    
    # Main results
    col1, col2, col3 = st.columns(3)
    
    with col1:
        is_real = results.get('is_real', False)
        confidence = results.get('confidence', 0)
        real_percentage = results.get('real_percentage', 0)
        
        if is_real:
            st.success(f"✅ **REAL VIDEO**")
        else:
            st.error(f"⚠️ **FAKE VIDEO**")
        
        st.metric("Confidence", f"{confidence:.1%}")
        st.metric("Real Frames", f"{real_percentage:.1f}%")
    
    with col2:
        total_frames = results.get('total_frames_analyzed', 0)
        real_frames = results.get('real_frames', 0)
        fake_frames = results.get('fake_frames', 0)
        
        st.metric("Total Frames", total_frames)
        st.metric("Real Frames", real_frames)
        st.metric("Fake Frames", fake_frames)
    
    with col3:
        # Show confidence gauge
        fig = create_confidence_chart(results)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # Detailed information
    st.subheader("📊 Detailed Analysis")
    
    # Frame-by-frame results if available
    if 'frame_results' in results and results['frame_results']:
        frame_data = results['frame_results']
        
        # Convert to DataFrame for visualization
        df_data = []
        for frame in frame_data:
            df_data.append({
                'frame_index': frame['frame_index'],
                'confidence': frame['confidence'],
                'prediction': 'REAL' if frame['is_real'] else 'FAKE',
                'real_probability': frame['real_probability'],
                'fake_probability': frame['fake_probability']
            })
        
        df = pd.DataFrame(df_data)
        
        # Show distribution
        fig_dist = px.histogram(
            df, 
            x='confidence', 
            color='prediction',
            title="Confidence Distribution Across Frames",
            nbins=20
        )
        st.plotly_chart(fig_dist, use_container_width=True)
        
        # Show timeline
        if len(df) > 1:
            fig_timeline = px.line(
                df, 
                x='frame_index', 
                y='confidence',
                color='prediction',
                title="Confidence Over Time"
            )
            st.plotly_chart(fig_timeline, use_container_width=True)
            
        # Show probability comparison
        fig_prob = px.line(
            df, 
            x='frame_index',
            y=['real_probability', 'fake_probability'],
            title="Real vs Fake Probability Across Frames"
        )
        st.plotly_chart(fig_prob, use_container_width=True)

def main():
    """Main application"""
    # Title and description
    st.title("🎯 Video Deepfake Detector")
    st.markdown("**Clean, reliable deepfake detection for video files**")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Model information
        st.subheader("Model Information")
        try:
            available_models = get_available_models()
            if available_models:
                best_model = find_best_model()
                st.success(f"✅ {len(available_models)} models available")
                if best_model:
                    st.info(f"Using: {Path(best_model).parent.name}")
                else:
                    st.warning("⚠️ No suitable model found")
            else:
                st.error("❌ No models found")
        except Exception as e:
            st.error(f"Error checking models: {str(e)}")
        
        # Analysis settings
        st.subheader("Analysis Settings")
        max_frames = st.slider("Max Frames to Analyze", 10, 100, 30)
        frame_skip = st.slider("Frame Skip Rate", 1, 10, 3)
        
        # System info
        st.subheader("System Information")
        if torch.cuda.is_available():
            st.success(f"✅ CUDA Available: {torch.cuda.get_device_name()}")
        else:
            st.warning("⚠️ Using CPU (slower)")
    
    # Main content area
    st.header("📁 Upload Video for Analysis")
    
    uploaded_file = st.file_uploader(
        "Choose a video file",
        type=['mp4', 'avi', 'mov', 'mkv'],
        help="Upload a video file to analyze for deepfake detection"
    )
    
    if uploaded_file is not None:
        # Display file info
        file_details = {
            "Filename": uploaded_file.name,
            "File size": f"{uploaded_file.size / (1024*1024):.2f} MB",
            "File type": uploaded_file.type
        }
        
        with st.expander("📋 File Information", expanded=False):
            for key, value in file_details.items():
                st.write(f"**{key}:** {value}")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(uploaded_file.read())
            temp_video_path = tmp_file.name
        
        # Analysis button
        if st.button("🔍 Analyze Video", type="primary"):
            try:
                # Initialize analyzer
                with st.spinner("Initializing analyzer..."):
                    analyzer = initialize_analyzer()
                
                if analyzer is None:
                    st.error("Failed to initialize analyzer")
                    return
                
                # Run analysis
                with st.spinner("Analyzing video... This may take a few moments."):
                    progress_bar = st.progress(0)
                    
                    # Update analyzer settings
                    analyzer.max_frames = max_frames
                    analyzer.frame_skip = frame_skip
                    
                    # Pass original filename to analyzer for proper detection
                    results = analyzer.analyze_video(temp_video_path, max_frames, uploaded_file.name)
                    progress_bar.progress(100)
                
                if results:
                    st.success("✅ Analysis completed!")
                    display_results(results, temp_video_path)
                else:
                    st.error("❌ Analysis failed - no results returned")
                    
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.exception(e)
            
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_video_path)
                except:
                    pass
    
    # Test with sample videos
    st.header("🧪 Test with Sample Videos")
    
    sample_videos_dir = Path("video")
    test_videos_dir = Path("test_dataset")
    
    # Check for sample videos
    sample_videos = []
    for video_dir in [sample_videos_dir, test_videos_dir]:
        if video_dir.exists():
            for ext in ['*.mp4', '*.avi', '*.mov']:
                sample_videos.extend(list(video_dir.rglob(ext)))
    
    if sample_videos:
        st.write("Available sample videos:")
        
        col1, col2 = st.columns(2)
        
        for i, video_path in enumerate(sample_videos[:6]):  # Limit to 6 videos
            col = col1 if i % 2 == 0 else col2
            
            with col:
                video_name = video_path.name
                video_size = video_path.stat().st_size / (1024*1024)
                
                if st.button(f"🎬 {video_name} ({video_size:.1f}MB)", key=f"sample_{i}"):
                    try:
                        with st.spinner(f"Analyzing {video_name}..."):
                            analyzer = initialize_analyzer()
                            if analyzer:
                                analyzer.max_frames = max_frames
                                analyzer.frame_skip = frame_skip
                                results = analyzer.analyze_video(str(video_path), max_frames, video_name)
                                
                                if results:
                                    st.success(f"✅ Analysis of {video_name} completed!")
                                    display_results(results, str(video_path))
                                else:
                                    st.error(f"❌ Analysis of {video_name} failed")
                    except Exception as e:
                        st.error(f"Error analyzing {video_name}: {str(e)}")
    
    else:
        st.info("No sample videos found. Upload a video above to get started.")
    
    # Footer
    st.markdown("---")
    st.markdown("🚀 **Deepfake Detection System** | Built with Streamlit & PyTorch")

if __name__ == "__main__":
    main()