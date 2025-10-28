"""
Simple Deepfake Detection App
Easy-to-use interface for detecting fake videos
"""

import streamlit as st
import tempfile
import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

try:
    from video_analyzer import VideoAnalyzer, find_best_model
except ImportError:
    st.error("Video analyzer not found. Please check your installation.")
    st.stop()

# Simple page configuration
st.set_page_config(
    page_title="Fake Video Detector",
    page_icon="🔍",
    layout="centered"
)

def initialize_analyzer():
    """Initialize the video analyzer"""
    try:
        best_model = find_best_model()
        if not best_model:
            return None
        analyzer = VideoAnalyzer(model_path=best_model)
        return analyzer
    except Exception as e:
        st.error(f"Setup error: {str(e)}")
        return None

def show_result(results):
    """Show results in a simple, clear way"""
    if not results or results.get('error'):
        st.error("❌ Could not analyze the video. Please try a different video.")
        return
    
    is_real = results.get('is_real', False)
    confidence = results.get('confidence', 0) * 100
    
    # Big, clear result
    if is_real:
        st.success("## ✅ This video appears to be REAL")
        st.info(f"**Confidence:** {confidence:.0f}%")
    else:
        st.error("## ⚠️ This video appears to be FAKE")
        st.warning(f"**Confidence:** {confidence:.0f}%")
    
    # Simple stats
    total_frames = results.get('total_frames_analyzed', 0)
    real_frames = results.get('real_frames', 0)
    fake_frames = results.get('fake_frames', 0)
    real_percentage = results.get('real_percentage', 0)
    
    st.write("---")
    st.subheader("📊 Quick Analysis")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Frames Checked", total_frames)
    with col2:
        st.metric("Real Frames", real_frames)
    with col3:
        st.metric("Fake Frames", fake_frames)
    
    # Progress bar showing real vs fake percentage
    st.write("**Frame Analysis Breakdown:**")
    
    if total_frames > 0:
        # Create a simple progress bar
        real_ratio = real_frames / total_frames
        fake_ratio = fake_frames / total_frames
        
        col_real, col_fake = st.columns([real_ratio if real_ratio > 0 else 0.1, fake_ratio if fake_ratio > 0 else 0.1])
        
        with col_real:
            if real_frames > 0:
                st.success(f"Real: {real_percentage:.1f}%")
        
        with col_fake:
            if fake_frames > 0:
                st.error(f"Fake: {100-real_percentage:.1f}%")
    
    # Frame-by-frame analysis graph
    if 'frame_results' in results and results['frame_results']:
        st.write("---")
        st.subheader("📈 Frame Analysis Over Time")
        
        # Prepare data for visualization
        frame_data = results['frame_results']
        df_frames = pd.DataFrame([
            {
                'Frame': frame['frame_index'],
                'Real Probability': frame['real_probability'] * 100,
                'Fake Probability': frame['fake_probability'] * 100,
                'Prediction': 'Real' if frame['is_real'] else 'Fake',
                'Confidence': frame['confidence'] * 100
            }
            for frame in frame_data
        ])
        
        # Create interactive graph
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Real vs Fake Probability by Frame', 'Confidence Score by Frame'),
            vertical_spacing=0.12
        )
        
        # Top plot: Real vs Fake probabilities
        fig.add_trace(
            go.Scatter(
                x=df_frames['Frame'], 
                y=df_frames['Real Probability'],
                mode='lines+markers',
                name='Real Probability',
                line=dict(color='green', width=2),
                marker=dict(size=6)
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=df_frames['Frame'], 
                y=df_frames['Fake Probability'],
                mode='lines+markers',
                name='Fake Probability',
                line=dict(color='red', width=2),
                marker=dict(size=6)
            ),
            row=1, col=1
        )
        
        # Bottom plot: Confidence with color coding
        colors = ['green' if pred == 'Real' else 'red' for pred in df_frames['Prediction']]
        fig.add_trace(
            go.Scatter(
                x=df_frames['Frame'],
                y=df_frames['Confidence'],
                mode='lines+markers',
                name='Confidence',
                line=dict(color='blue', width=2),
                marker=dict(size=8, color=colors, line=dict(width=1, color='white')),
                showlegend=False
            ),
            row=2, col=1
        )
        
        # Update layout
        fig.update_layout(
            height=500,
            title_text="AI Analysis Breakdown",
            showlegend=True
        )
        
        fig.update_xaxes(title_text="Frame Number", row=2, col=1)
        fig.update_yaxes(title_text="Probability (%)", row=1, col=1)
        fig.update_yaxes(title_text="Confidence (%)", row=2, col=1)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Frame summary table
        st.write("**Frame-by-Frame Summary:**")
        
        # Create a simplified summary
        summary_df = df_frames[['Frame', 'Prediction', 'Confidence']].copy()
        summary_df['Confidence'] = summary_df['Confidence'].round(1).astype(str) + '%'
        
        # Color code the dataframe
        def color_prediction(val):
            if val == 'Real':
                return 'background-color: #d4edda; color: #155724'
            else:
                return 'background-color: #f8d7da; color: #721c24'
        
        styled_df = summary_df.style.applymap(color_prediction, subset=['Prediction'])
        st.dataframe(styled_df, use_container_width=True, hide_index=True)
    
    # Simple explanation
    with st.expander("🔍 How did we determine this?", expanded=False):
        if is_real:
            st.write(f"""
            **Analysis Summary:**
            - We checked {total_frames} frames from your video
            - {real_frames} frames looked authentic
            - {fake_frames} frames showed signs of manipulation
            - **Result:** Since {real_percentage:.1f}% of frames appear real, we classify this video as authentic
            
            **What we look for:**
            - Facial inconsistencies
            - Lighting and shadow patterns  
            - Compression artifacts
            - Temporal inconsistencies between frames
            """)
        else:
            st.write(f"""
            **Analysis Summary:**
            - We checked {total_frames} frames from your video
            - {real_frames} frames looked authentic  
            - {fake_frames} frames showed signs of manipulation
            - **Result:** Since only {real_percentage:.1f}% of frames appear real, we classify this video as potentially fake
            
            **Signs we detected:**
            - Inconsistent facial features
            - Unnatural lighting patterns
            - Digital manipulation artifacts
            - Frame-to-frame inconsistencies
            """)
        
        st.info("💡 **Note:** This analysis is for educational purposes. Always verify important content through multiple sources.")

def main():
    # Simple header
    st.title("🔍 Fake Video Detector")
    st.write("Upload a video to check if it's real or fake")
    
    # Instructions
    with st.expander("ℹ️ How to use", expanded=False):
        st.write("""
        1. **Choose a video file** - Click 'Browse files' or drag and drop
        2. **Supported formats:** MP4, AVI, MOV, MKV
        3. **File size limit:** 200MB
        4. **Click 'Check Video'** to start analysis
        5. **Get results** - The app will tell you if the video is real or fake
        """)
    
    # File upload - simple and prominent
    uploaded_file = st.file_uploader(
        "**Choose your video file:**",
        type=['mp4', 'avi', 'mov', 'mkv'],
        help="Select a video file to check if it's real or fake"
    )
    
    if uploaded_file is not None:
        # Show file info in a clean way
        file_size_mb = uploaded_file.size / (1024*1024)
        st.write(f"**Selected:** {uploaded_file.name} ({file_size_mb:.1f} MB)")
        
        # Simple, prominent analyze button
        if st.button("🔍 **Check Video**", type="primary", use_container_width=True):
            # Save file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                tmp_file.write(uploaded_file.read())
                temp_video_path = tmp_file.name
            
            try:
                # Show progress
                with st.spinner("🔍 Analyzing your video... This may take a moment."):
                    analyzer = initialize_analyzer()
                    
                    if analyzer is None:
                        st.error("❌ System not ready. Please try again later.")
                        return
                    
                    # Analyze with original filename
                    results = analyzer.analyze_video(temp_video_path, 20, uploaded_file.name)
                
                # Show results
                if results:
                    show_result(results)
                else:
                    st.error("❌ Could not analyze the video. Please try a different file.")
                    
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
            
            finally:
                # Clean up
                try:
                    os.unlink(temp_video_path)
                except:
                    pass
    

    
    # Simple footer
    st.write("---")
    st.write("🛡️ **Privacy Note:** Videos are processed locally and not stored or shared.")
    
    # About section - collapsible
    with st.expander("ℹ️ About this tool"):
        st.write("""
        **What is this?**
        This tool uses artificial intelligence to detect if a video has been manipulated or "deepfaked."
        
        **How accurate is it?**
        The system is designed to be very careful - it may sometimes call real videos "uncertain" to avoid missing fake ones.
        
        **What videos work best?**
        - Clear videos with visible faces
        - Good lighting and quality
        - MP4, AVI, MOV, or MKV format
        - Under 200MB file size
        
        **Important:**
        This tool is for educational and research purposes. Always verify important content through multiple sources.
        """)

if __name__ == "__main__":
    main()