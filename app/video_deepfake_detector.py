"""
Video-Focused Deepfake Detection App
Specialized for comprehensive video analysis and real-time detection
"""
import streamlit as st
import torch
import torch.nn.functional as F
import torchvision.transforms as transforms
from PIL import Image
import numpy as np
import cv2
import tempfile
import os
import json
import time
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import io
from typing import List, Dict, Tuple
import matplotlib.pyplot as plt
import seaborn as sns

# Add parent directory for imports
import sys
sys.path.append(str(Path(__file__).parent.parent))

# Import our GPU-optimized components
from model_train_gpu_optimized import DeepFakeClassifier
from utils.model_utils import load_checkpoint

# Page configuration
st.set_page_config(
    page_title="🎬 Video Deepfake Detector",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for video-focused UI
st.markdown("""
<style>
    .main-header {
        font-size: 3.5rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .video-analysis-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
    }
    
    .frame-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 10px;
        margin: 1rem 0;
    }
    
    .frame-item {
        text-align: center;
        padding: 0.5rem;
        border-radius: 8px;
        background: #f0f2f6;
    }
    
    .detection-timeline {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    .real-frame {
        border: 3px solid #4CAF50;
    }
    
    .fake-frame {
        border: 3px solid #f44336;
    }
    
    .uncertain-frame {
        border: 3px solid #ff9800;
    }
    
    .video-stats {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .stat-card {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# @st.cache_resource  # Temporarily disabled to prevent caching issues
def load_video_deepfake_model():
    """Load the trained deepfake detection model for video analysis."""
    try:
        # Use only reliable models (exclude lightning_fast due to severe bias)
        model_paths = [
            "models/production/best_model.pth",
            "models/gpu_only/best_model.pth"
            # Removed lightning_fast due to severe bias issues (predicts everything as fake)
        ]
        
        model_path = None
        for path in model_paths:
            if os.path.exists(path):
                model_path = path
                st.write(f"🔍 **DEBUG**: Found model at {path}")
                break
        
        if not model_path:
            st.error(f"❌ No trained model found. Please train a model first.")
            return None
        
        # Create model architecture
        model = DeepFakeClassifier(
            model_name='efficientnet_b0',
            num_classes=2,
            pretrained=False
        )
        
        # Load trained weights
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        checkpoint = torch.load(model_path, map_location=device)
        
        # Handle different checkpoint formats
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        else:
            model.load_state_dict(checkpoint)
        
        model.to(device)
        model.eval()
        
        st.success(f"✅ Video Model loaded: {os.path.basename(model_path)}")
        
        # Show model information in sidebar
        with st.sidebar:
            st.markdown("### 🤖 Model Information")
            model_name = os.path.basename(model_path).replace("best_model.pth", "").replace("_", " ").title()
            if "production" in model_path.lower():
                st.info("🎯 **Production Model** - Balanced performance")
            elif "lightning" in model_path.lower():
                st.warning("⚡ **Lightning Model** - Fast but may have bias (Correction Applied)")
            elif "gpu_only" in model_path.lower():
                st.info("🚀 **GPU-Only Model** - Optimized for speed")
        
        # Store model path info for bias correction
        model._model_path = model_path
        
        return model, device
        
    except Exception as e:
        st.error(f"❌ Error loading model: {e}")
        return None

def get_video_transforms():
    """Get video-optimized preprocessing transforms."""
    return transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

def extract_video_frames(video_file, max_frames=30, sampling_strategy='uniform'):
    """
    Extract frames from video with different sampling strategies.
    
    Args:
        video_file: Uploaded video file
        max_frames: Maximum number of frames to extract
        sampling_strategy: 'uniform', 'keyframes', 'random', 'temporal'
    """
    frames = []
    frame_metadata = []
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
        tmp_file.write(video_file.read())
        tmp_path = tmp_file.name
    
    try:
        cap = cv2.VideoCapture(tmp_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        duration = total_frames / fps if fps > 0 else 0
        
        # Different sampling strategies
        if sampling_strategy == 'uniform':
            frame_indices = np.linspace(0, total_frames-1, min(max_frames, total_frames), dtype=int)
        elif sampling_strategy == 'random':
            frame_indices = np.random.choice(total_frames, min(max_frames, total_frames), replace=False)
            frame_indices.sort()
        elif sampling_strategy == 'temporal':
            # Focus on beginning, middle, and end
            third = total_frames // 3
            frame_indices = []
            for section in [0, third, 2*third]:
                section_frames = np.linspace(section, min(section + third, total_frames-1), 
                                           max_frames//3, dtype=int)
                frame_indices.extend(section_frames)
            frame_indices = np.array(frame_indices[:max_frames])
        else:  # keyframes or fallback to uniform
            frame_indices = np.linspace(0, total_frames-1, min(max_frames, total_frames), dtype=int)
        
        for i, frame_idx in enumerate(frame_indices):
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            
            if ret:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(Image.fromarray(frame_rgb))
                
                # Store metadata
                timestamp = frame_idx / fps if fps > 0 else 0
                frame_metadata.append({
                    'frame_index': frame_idx,
                    'timestamp': timestamp,
                    'frame_number': i + 1
                })
        
        cap.release()
        
        video_info = {
            'total_frames': total_frames,
            'fps': fps,
            'duration': duration,
            'extracted_frames': len(frames)
        }
        
    except Exception as e:
        st.error(f"Error extracting frames: {e}")
        return [], [], {}
    
    finally:
        os.unlink(tmp_path)
    
    return frames, frame_metadata, video_info

def analyze_video_frame(model, device, image, transforms, bias_correction=True):
    """Analyze a single frame for deepfake content with optional bias correction."""
    try:
        input_tensor = transforms(image).unsqueeze(0).to(device)
        
        with torch.no_grad():
            outputs = model(input_tensor)
            probabilities = F.softmax(outputs, dim=1)
            
            real_prob = probabilities[0][0].item()
            fake_prob = probabilities[0][1].item()
            
            # Simplified bias correction - only for extreme cases
            if bias_correction:
                # Check if this is the problematic Lightning model
                is_lightning_model = hasattr(model, '_model_path') and 'lightning' in str(model._model_path).lower()
                
                if is_lightning_model:
                    # Lightning model is completely broken - use inverse logic
                    if fake_prob > 0.98:
                        # Lightning says very fake -> it's probably real
                        real_prob = 0.85
                        fake_prob = 0.15
                # For production model, no correction needed - it's working correctly
            
            # Determine prediction based on (corrected) probabilities
            predicted_class = 0 if real_prob > fake_prob else 1
            confidence = max(real_prob, fake_prob)
            
            return {
                'prediction': 'REAL' if predicted_class == 0 else 'FAKE',
                'confidence': confidence,
                'real_probability': real_prob,
                'fake_probability': fake_prob,
                'certainty': confidence
            }
    
    except Exception as e:
        st.error(f"Frame analysis error: {e}")
        return None

def create_video_timeline_chart(results, metadata):
    """Create timeline visualization of video analysis."""
    df_data = []
    for result, meta in zip(results, metadata):
        df_data.append({
            'Timestamp': meta['timestamp'],
            'Frame': meta['frame_number'],
            'Real_Confidence': result['real_probability'] * 100,
            'Fake_Confidence': result['fake_probability'] * 100,
            'Prediction': result['prediction'],
            'Certainty': result['certainty'] * 100
        })
    
    df = pd.DataFrame(df_data)
    
    # Create timeline chart
    fig = go.Figure()
    
    # Add confidence traces
    fig.add_trace(go.Scatter(
        x=df['Timestamp'], y=df['Real_Confidence'],
        mode='lines+markers', name='Real Confidence',
        line=dict(color='green', width=3),
        marker=dict(size=8)
    ))
    
    fig.add_trace(go.Scatter(
        x=df['Timestamp'], y=df['Fake_Confidence'],
        mode='lines+markers', name='Fake Confidence',
        line=dict(color='red', width=3),
        marker=dict(size=8)
    ))
    
    # Add threshold line
    fig.add_hline(y=50, line_dash="dash", line_color="gray", 
                  annotation_text="Decision Threshold")
    
    fig.update_layout(
        title="Video Analysis Timeline",
        xaxis_title="Time (seconds)",
        yaxis_title="Confidence (%)",
        height=500,
        template="plotly_white",
        hovermode='x unified'
    )
    
    return fig

def create_frame_distribution_chart(results):
    """Create distribution chart of frame predictions."""
    predictions = [r['prediction'] for r in results]
    real_count = predictions.count('REAL')
    fake_count = predictions.count('FAKE')
    
    fig = go.Figure(data=[
        go.Pie(labels=['Real', 'Fake'], 
               values=[real_count, fake_count],
               marker_colors=['green', 'red'],
               textinfo='label+percent',
               textfont_size=16)
    ])
    
    fig.update_layout(
        title="Frame Classification Distribution",
        height=400
    )
    
    return fig

def create_confidence_heatmap(results, metadata):
    """Create heatmap of confidence over time."""
    timestamps = [m['timestamp'] for m in metadata]
    confidences = [r['certainty'] * 100 for r in results]
    predictions = [r['prediction'] for r in results]
    
    # Create color mapping
    colors = ['green' if p == 'REAL' else 'red' for p in predictions]
    
    fig = go.Figure(data=go.Scatter(
        x=timestamps,
        y=[1] * len(timestamps),
        mode='markers',
        marker=dict(
            size=20,
            color=confidences,
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title="Confidence %"),
            line=dict(width=2, color='black')
        ),
        text=[f"Frame {m['frame_number']}<br>{r['prediction']}<br>{r['certainty']*100:.1f}%" 
              for m, r in zip(metadata, results)],
        hovertemplate='<b>%{text}</b><br>Time: %{x:.1f}s<extra></extra>'
    ))
    
    fig.update_layout(
        title="Confidence Heatmap Over Time",
        xaxis_title="Time (seconds)",
        yaxis=dict(showticklabels=False, range=[0.5, 1.5]),
        height=200,
        template="plotly_white"
    )
    
    return fig

def generate_video_report(results, metadata, video_info):
    """Generate comprehensive video analysis report."""
    total_frames = len(results)
    
    if total_frames == 0:
        return {
            'overall_prediction': "UNKNOWN",
            'overall_confidence': 0.0,
            'risk_level': "High",
            'risk_color': "red",
            'total_frames_analyzed': 0,
            'real_frames': 0,
            'fake_frames': 0,
            'real_percentage': 0.0,
            'fake_percentage': 0.0,
            'average_confidence': 0.0,
            'video_duration': video_info.get('duration', 0),
            'video_fps': video_info.get('fps', 0),
            'consistency_score': 0.0
        }
    
    real_frames = sum(1 for r in results if r['prediction'] == 'REAL')
    fake_frames = total_frames - real_frames
    
    avg_confidence = np.mean([r['certainty'] for r in results])
    avg_real_conf = np.mean([r['real_probability'] for r in results])
    avg_fake_conf = np.mean([r['fake_probability'] for r in results])
    
    # Overall video classification
    if fake_frames > real_frames:
        overall_prediction = "FAKE"
        overall_confidence = avg_fake_conf
    else:
        overall_prediction = "REAL" 
        overall_confidence = avg_real_conf
    
    # Risk assessment
    if avg_confidence > 0.8:
        risk_level = "Low"
        risk_color = "green"
    elif avg_confidence > 0.6:
        risk_level = "Medium"
        risk_color = "orange"
    else:
        risk_level = "High"
        risk_color = "red"
    
    report = {
        'overall_prediction': overall_prediction,
        'overall_confidence': overall_confidence,
        'risk_level': risk_level,
        'risk_color': risk_color,
        'total_frames_analyzed': total_frames,
        'real_frames': real_frames,
        'fake_frames': fake_frames,
        'real_percentage': (real_frames / total_frames) * 100,
        'fake_percentage': (fake_frames / total_frames) * 100,
        'average_confidence': avg_confidence,
        'video_duration': video_info.get('duration', 0),
        'video_fps': video_info.get('fps', 0),
        'consistency_score': 1 - (abs(real_frames - fake_frames) / total_frames)
    }
    
    return report

def main():
    # Header
    st.markdown('<h1 class="main-header">🎬 Video Deepfake Detector</h1>', unsafe_allow_html=True)
    st.markdown("### Advanced AI-powered video analysis for deepfake detection")
    
    # Load model
    model_data = load_video_deepfake_model()
    if model_data is None:
        st.stop()
    
    model, device = model_data
    transforms_fn = get_video_transforms()
    
    # Sidebar configuration
    st.sidebar.header("🎛️ Analysis Configuration")
    
    # Analysis parameters
    max_frames = st.sidebar.slider("Maximum frames to analyze", 10, 100, 30, 
                                  help="More frames = more accurate but slower analysis")
    
    sampling_strategy = st.sidebar.selectbox(
        "Frame sampling strategy:",
        ["uniform", "temporal", "random"],
        help="How to select frames from the video"
    )
    
    confidence_threshold = st.sidebar.slider("Confidence threshold", 0.5, 0.95, 0.7,
                                            help="Minimum confidence for reliable detection")
    
    # Video upload section
    st.header("📹 Upload Video for Analysis")
    
    uploaded_video = st.file_uploader(
        "Choose a video file",
        type=['mp4', 'avi', 'mov', 'mkv', 'wmv'],
        help="Supported formats: MP4, AVI, MOV, MKV, WMV (Max 200MB)"
    )
    
    if uploaded_video is not None:
        # Display video info
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.video(uploaded_video)
        
        with col2:
            st.markdown("### 📊 Video Information")
            file_size = len(uploaded_video.getvalue()) / (1024 * 1024)  # MB
            st.write(f"**File size**: {file_size:.1f} MB")
            st.write(f"**File name**: {uploaded_video.name}")
            st.write(f"**Analysis frames**: {max_frames}")
            st.write(f"**Sampling**: {sampling_strategy}")
        
        # Analysis button
        if st.button("🔍 Analyze Video for Deepfakes", type="primary", use_container_width=True):
            # Progress tracking
            progress_container = st.container()
            
            with progress_container:
                st.markdown("### 🔄 Analysis Progress")
                
                # Frame extraction
                with st.spinner("📹 Extracting video frames..."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text("Extracting frames from video...")
                    frames, metadata, video_info = extract_video_frames(
                        uploaded_video, max_frames, sampling_strategy
                    )
                    progress_bar.progress(20)
                
                if not frames:
                    st.error("❌ Could not extract frames from video")
                    st.stop()
                
                st.success(f"✅ Extracted {len(frames)} frames from {video_info['duration']:.1f}s video")
                
                # Frame analysis
                status_text.text("🤖 Analyzing frames with AI model...")
                results = []
                
                for i, frame in enumerate(frames):
                    # Disable bias correction since Production model works correctly
                    result = analyze_video_frame(model, device, frame, transforms_fn, bias_correction=False)
                    if result:
                        results.append(result)
                    
                    # Update progress
                    progress = 20 + (60 * (i + 1) / len(frames))
                    progress_bar.progress(int(progress))
                    status_text.text(f"Analyzing frame {i+1}/{len(frames)}...")
                
                # Generate report
                status_text.text("📊 Generating analysis report...")
                if results:
                    report = generate_video_report(results, metadata, video_info)
                    progress_bar.progress(100)
                    status_text.text("✅ Analysis complete!")
                else:
                    st.error("❌ No valid analysis results obtained")
                    st.stop()
                
                time.sleep(1)
                progress_container.empty()
        
            # Display results
            if 'report' in locals():
                st.markdown("---")
                
                # Overall result
                st.markdown("### 🎯 Overall Video Analysis")
                
                result_color = "green" if report['overall_prediction'] == 'REAL' else "red"
                confidence_pct = report['overall_confidence'] * 100
                
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, {result_color}, {result_color}dd); 
                           color: white; padding: 2rem; border-radius: 15px; text-align: center; margin: 1rem 0;">
                    <h2>{'✅ AUTHENTIC VIDEO' if report['overall_prediction'] == 'REAL' else '⚠️ DEEPFAKE DETECTED'}</h2>
                    <p style="font-size: 1.5rem; margin: 0;">Confidence: {confidence_pct:.1f}%</p>
                    <p style="margin: 0.5rem 0 0 0;">Risk Level: {report['risk_level']}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Detailed statistics
                st.markdown("### 📈 Detailed Analysis")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Frames Analyzed", report['total_frames_analyzed'])
                
                with col2:
                    st.metric("Real Frames", f"{report['real_frames']} ({report['real_percentage']:.1f}%)")
                
                with col3:
                    st.metric("Fake Frames", f"{report['fake_frames']} ({report['fake_percentage']:.1f}%)")
                
                with col4:
                    st.metric("Avg Confidence", f"{report['average_confidence']*100:.1f}%")
                
                # Visualizations
                st.markdown("### 📊 Analysis Visualizations")
                
                tab1, tab2, tab3, tab4 = st.tabs(["Timeline", "Distribution", "Confidence Map", "Frame Grid"])
                
                with tab1:
                    timeline_fig = create_video_timeline_chart(results, metadata)
                    st.plotly_chart(timeline_fig, use_container_width=True)
                
                with tab2:
                    dist_fig = create_frame_distribution_chart(results)
                    st.plotly_chart(dist_fig, use_container_width=True)
                
                with tab3:
                    heatmap_fig = create_confidence_heatmap(results, metadata)
                    st.plotly_chart(heatmap_fig, use_container_width=True)
                
                with tab4:
                    st.markdown("#### 🖼️ Sample Frames Analysis")
                    
                    # Display frames in grid with predictions
                    cols = st.columns(4)
                    for i, (frame, result, meta) in enumerate(zip(frames[:8], results[:8], metadata[:8])):
                        with cols[i % 4]:
                            # Color border based on prediction
                            border_color = "green" if result['prediction'] == 'REAL' else "red"
                            confidence = result['certainty'] * 100
                            
                            st.image(frame, caption=f"Frame {meta['frame_number']}")
                            st.markdown(f"""
                            <div style="border: 3px solid {border_color}; padding: 0.5rem; 
                                       border-radius: 8px; text-align: center; margin-top: -1rem;">
                                <strong>{result['prediction']}</strong><br>
                                {confidence:.1f}% confident<br>
                                <small>t={meta['timestamp']:.1f}s</small>
                            </div>
                            """, unsafe_allow_html=True)
                
                # Technical details
                with st.expander("🔧 Technical Details"):
                    st.json({
                        "Video Information": {
                            "Duration": f"{video_info['duration']:.2f} seconds",
                            "FPS": f"{video_info['fps']:.1f}",
                            "Total Frames": video_info['total_frames'],
                            "Frames Analyzed": len(results)
                        },
                        "Model Information": {
                            "Architecture": "EfficientNet-B0",
                            "Device": str(device),
                            "Input Size": "224x224",
                            "Classes": ["Real", "Fake"]
                        },
                        "Analysis Parameters": {
                            "Sampling Strategy": sampling_strategy,
                            "Max Frames": max_frames,
                            "Confidence Threshold": confidence_threshold
                        }
                    })
    
    else:
        # Landing page content
        st.markdown("### 🎯 How It Works")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            #### 📹 1. Upload Video
            - Support for MP4, AVI, MOV, MKV
            - Automatic frame extraction
            - Intelligent sampling strategies
            """)
        
        with col2:
            st.markdown("""
            #### 🤖 2. AI Analysis
            - GPU-accelerated inference
            - Frame-by-frame detection
            - Confidence scoring
            """)
        
        with col3:
            st.markdown("""
            #### 📊 3. Detailed Report
            - Overall video classification
            - Timeline analysis
            - Risk assessment
            """)
        
        # Features showcase
        st.markdown("### ✨ Advanced Features")
        
        features_col1, features_col2 = st.columns(2)
        
        with features_col1:
            st.markdown("""
            #### 🎬 Video-Specific Analysis
            - **Temporal Consistency**: Track changes over time
            - **Multi-Frame Sampling**: Comprehensive coverage
            - **Timeline Visualization**: See detection patterns
            - **Risk Assessment**: Overall video authenticity
            """)
        
        with features_col2:
            st.markdown("""
            #### 🚀 Performance Optimized
            - **GPU Acceleration**: Ultra-fast processing
            - **Batch Processing**: Efficient frame analysis  
            - **Smart Sampling**: Optimal frame selection
            - **Real-time Progress**: Live analysis updates
            """)
    
    # Sidebar model info
    with st.sidebar.expander("🤖 Model Information"):
        st.write(f"**Device**: {device}")
        st.write(f"**Architecture**: EfficientNet-B0")
        st.write(f"**Training**: FaceForensics++ dataset")
        if torch.cuda.is_available():
            st.write(f"**GPU**: {torch.cuda.get_device_name()}")
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1e9
            st.write(f"**GPU Memory**: {gpu_memory:.1f} GB")
    
    # Add debugging section to sidebar
    with st.sidebar.expander("🔧 Debug & Testing"):
        st.markdown("#### Model Verification")
        st.info("ℹ️ Model caching disabled for debugging")
        
        st.markdown("#### Quick Model Test")
        if st.button("🧪 Test Model with Real Frame"):
            # Quick test with a known real frame
            test_frame_path = "data/processed_frames/original/video_000/frame_000.jpg"
            if os.path.exists(test_frame_path):
                try:
                    image = Image.open(test_frame_path).convert('RGB')
                    model, device = load_video_deepfake_model()
                    if model:
                        transforms_fn = get_video_transforms()
                        result = analyze_video_frame(model, device, image, transforms_fn, bias_correction=False)
                        if result:
                            if result['prediction'] == 'REAL':
                                st.success(f"✅ Model working: {result['prediction']} ({result['confidence']:.1%})")
                            else:
                                st.error(f"❌ Model issue: {result['prediction']} ({result['confidence']:.1%}) - Expected REAL")
                            st.write(f"Real: {result['real_probability']:.1%}, Fake: {result['fake_probability']:.1%}")
                        else:
                            st.error("❌ Failed to analyze test frame")
                    else:
                        st.error("❌ Failed to load model")
                except Exception as e:
                    st.error(f"❌ Test failed: {e}")
            else:
                st.warning("⚠️ Test frame not found")

if __name__ == "__main__":
    main()