# Quick Start Guide 🚀

This guide helps you get started with the DeepFake Detection System quickly.

## 🏁 Quick Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Quick Training (Small Dataset)**:
   ```bash
   # For FaceForensics++ dataset
   python quick_train.py --dataset faceforensics --dataset_path /path/to/FaceForensics++ --max_videos 50
   
   # For custom dataset (with real/ and fake/ folders)
   python quick_train.py --dataset custom --dataset_path /path/to/your/dataset --max_videos 30
   ```

3. **Start Web App**:
   ```bash
   streamlit run app/streamlit_app.py
   ```

## 📊 Dataset Formats

### FaceForensics++ Structure:
```
FaceForensics++/
├── original_sequences/
│   └── youtube/
│       └── c23/videos/  # or c40
└── manipulated_sequences/
    └── Deepfakes/
        └── c23/videos/  # or c40
```

### Custom Dataset Structure:
```
your_dataset/
├── real/
│   ├── video1.mp4
│   └── video2.mp4
└── fake/
    ├── fake1.mp4
    └── fake2.mp4
```

## 🎯 Quick Commands

| Task | Command |
|------|---------|
| Quick training | `python quick_train.py --dataset faceforensics --dataset_path ./data` |
| Full training | `python model_train.py --config config.py` |
| Evaluate model | `python evaluate.py --model_path models/best_model.pth` |
| Web interface | `streamlit run app/streamlit_app.py` |
| Process videos | `python video_preprocessing.py --input_dir ./videos --output_dir ./processed` |

## 🔧 Configuration

Edit `config.py` to customize:
- Model architecture (ResNet, Xception, EfficientNet)
- Training parameters (batch size, learning rate, epochs)
- Data augmentation settings
- Output paths

## 📱 Web App Features

- **Upload Video**: Drag & drop or browse to upload
- **Real-time Detection**: Get instant predictions
- **Confidence Score**: See how confident the model is
- **Frame Analysis**: View individual frame predictions
- **Batch Processing**: Process multiple videos

## 🧠 Model Options

| Model | Best For | Speed | Accuracy |
|-------|----------|-------|----------|
| ResNet50 | General use | Fast | Good |
| ResNet101 | High accuracy | Medium | Better |
| Xception | Fine details | Slow | Best |
| EfficientNet | Mobile/Edge | Fastest | Good |

## 🎛️ Training Tips

1. **Start Small**: Use `quick_train.py` with 50-100 videos per class
2. **Use GPU**: Ensure CUDA is available for faster training
3. **Monitor Progress**: Check training logs and validation metrics
4. **Data Quality**: Ensure good face detection quality
5. **Augmentation**: Use aggressive augmentation for better generalization

## 🚨 Troubleshooting

### Common Issues:

1. **Out of Memory**: Reduce batch size in config
2. **No Faces Detected**: Check video quality and face detector
3. **Slow Training**: Use smaller model or reduce image size
4. **Import Errors**: Install requirements.txt dependencies

### Performance Tips:

- Use SSD storage for faster data loading
- Increase num_workers in DataLoader
- Use mixed precision training for speed
- Cache processed face crops for repeated experiments

## 📈 Expected Results

With FaceForensics++ (c23):
- **ResNet50**: ~95% accuracy, 0.98 AUC
- **Xception**: ~97% accuracy, 0.99 AUC
- **Training Time**: 2-4 hours (100 videos/class, GPU)

## 🔄 Workflow

1. **Prepare Data** → Use `prepare_dataset.py` or organize manually
2. **Quick Train** → Use `quick_train.py` for initial testing
3. **Full Train** → Use complete pipeline for production model
4. **Evaluate** → Test on held-out data with `evaluate.py`
5. **Deploy** → Launch web app or integrate model

---

**Need help?** Check `TRAINING_GUIDE.md` for detailed instructions or `README.md` for full documentation.