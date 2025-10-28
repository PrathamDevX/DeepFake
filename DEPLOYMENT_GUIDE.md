# 🚀 Deepfake Detection App Deployment Guide

## 📋 Overview
Production-ready web application for AI-powered deepfake detection using GPU-optimized models.

## ✨ Features
- **Real-time Detection**: Upload images or videos for instant analysis
- **GPU Optimized**: Ultra-fast inference using CUDA acceleration
- **Modern UI**: Clean, responsive web interface with confidence visualizations
- **Multiple Formats**: Support for JPG, PNG, MP4, AVI, MOV files
- **Frame Analysis**: Video analysis with frame-by-frame breakdown
- **Production Ready**: Comprehensive error handling and monitoring

## 🎯 Quick Start

### Option 1: One-Click Launch (Windows)
```bash
# Simply double-click or run:
deploy_app.bat
```

### Option 2: One-Click Launch (Linux/Mac)
```bash
chmod +x deploy_app.sh
./deploy_app.sh
```

### Option 3: Manual Launch
```bash
# Activate environment
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements_app.txt

# Start app
streamlit run app/deepfake_detector_app.py --server.port 8501
```

## 🌐 Access Your App
Once started, open your browser to:
- **Local**: http://localhost:8501
- **Network**: http://YOUR_IP:8501 (for remote access)

## 📊 System Requirements

### Minimum Requirements
- **OS**: Windows 10+, Linux, macOS
- **Python**: 3.8 - 3.12
- **RAM**: 8GB+
- **Storage**: 2GB free space

### Recommended (GPU Acceleration)
- **GPU**: NVIDIA GTX 1060+ or RTX series
- **CUDA**: 11.8 or compatible
- **VRAM**: 4GB+ GPU memory
- **RAM**: 16GB+ system memory

## 🏭 Production Deployment

### Local Production
```bash
# High-performance local deployment
streamlit run app/deepfake_detector_app.py \
  --server.port 8501 \
  --server.maxUploadSize 100 \
  --server.enableCORS false \
  --server.enableXsrfProtection true
```

### Cloud Deployment Options

#### 1. Heroku (CPU Only)
```bash
# Add Procfile
echo "web: streamlit run app/deepfake_detector_app.py --server.port \$PORT" > Procfile

# Deploy
git init
git add .
git commit -m "Initial commit"
heroku create your-app-name
git push heroku main
```

#### 2. AWS EC2 (GPU Enabled)
```bash
# Launch GPU instance (p3.2xlarge recommended)
# Install CUDA toolkit
# Clone repository and run deployment
```

#### 3. Google Cloud Run (CPU)
```dockerfile
# Dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements_app.txt
EXPOSE 8080
CMD streamlit run app/deepfake_detector_app.py --server.port 8080
```

#### 4. Docker Deployment
```bash
# Build image
docker build -t deepfake-detector .

# Run container
docker run -p 8501:8501 \
  --gpus all \  # For GPU support
  deepfake-detector
```

## 🎮 Usage Guide

### Image Detection
1. **Upload**: Select "📷 Upload Image" mode
2. **Choose File**: Upload JPG, PNG, or JPEG image
3. **Analyze**: Click "🔍 Analyze Image" button
4. **Results**: View prediction, confidence, and visualization

### Video Detection
1. **Upload**: Select "🎥 Upload Video" mode  
2. **Choose File**: Upload MP4, AVI, or MOV video
3. **Configure**: Set max frames to analyze (5-20)
4. **Analyze**: Click "🔍 Analyze Video" button
5. **Results**: View overall prediction and frame-by-frame analysis

## 📈 Performance Optimization

### GPU Optimization
- **CUDA Memory**: Automatically managed with memory caching
- **Batch Processing**: Optimized for single-image inference
- **Mixed Precision**: Enabled for faster processing

### CPU Fallback
- Automatic fallback to CPU if GPU unavailable
- Performance: ~2-5 seconds per image (CPU vs <1s GPU)

## 🔧 Troubleshooting

### Common Issues

#### Model Not Found
```
❌ No trained model found. Please train a model first.
```
**Solution**: Ensure you have a trained model in `models/production/best_model.pth` or `models/lightning_fast/best_model.pth`

#### GPU Not Detected
```
⚠️ GPU not available - using CPU
```
**Solution**: 
- Install CUDA toolkit
- Install PyTorch with CUDA support: `pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118`

#### Upload Size Limit
```
File size exceeds limit
```
**Solution**: Use `--server.maxUploadSize 100` flag or compress files

#### Port Already in Use
```
Port 8501 is already in use
```
**Solution**: Use different port: `--server.port 8502`

### Performance Issues

#### Slow Processing
- **Check GPU**: Ensure CUDA is available and working
- **Reduce Video Frames**: Lower max frames for video analysis
- **Image Size**: Resize large images before upload

#### Memory Errors
- **Reduce Batch Size**: Videos with many frames
- **Clear Cache**: Restart app to clear GPU memory
- **System Memory**: Ensure adequate RAM available

## 📊 Model Information

### Current Models
- **Architecture**: EfficientNet-B0
- **Training Data**: FaceForensics++ dataset
- **Classes**: Real vs Fake detection
- **Accuracy**: Production-grade performance
- **Input Size**: 224x224 RGB images

### Model Paths
- **Primary**: `models/production/best_model.pth`
- **Fallback**: `models/lightning_fast/best_model.pth`

## 🛡️ Security Considerations

### File Upload Security
- **File Type Validation**: Only specified formats allowed
- **Size Limits**: Configurable upload size limits
- **Temporary Files**: Automatically cleaned after processing

### Network Security
- **CORS**: Configurable for production environments
- **XSRF Protection**: Enabled by default
- **Local Access**: Default configuration for localhost only

## 📱 Mobile Support
- **Responsive Design**: Works on mobile devices
- **Touch Friendly**: Optimized for touch interactions
- **Camera Upload**: Mobile browsers support camera capture

## 🔮 Future Enhancements
- **Real-time Camera**: Live camera feed detection
- **Batch Processing**: Multiple file uploads
- **API Endpoints**: REST API for integration
- **Advanced Analytics**: Detailed detection metrics
- **User Authentication**: Multi-user support

## 📞 Support
For issues or questions:
1. Check this documentation
2. Review error messages in terminal
3. Ensure all requirements are installed
4. Verify GPU/CUDA setup if using GPU acceleration

## 🏆 Production Checklist
- ✅ Model trained and saved
- ✅ Dependencies installed
- ✅ GPU acceleration (optional but recommended)
- ✅ Port 8501 available
- ✅ Sufficient disk space
- ✅ Network access configured
- ✅ Error handling tested
- ✅ Performance benchmarked

Your deepfake detection app is now ready for production deployment! 🚀