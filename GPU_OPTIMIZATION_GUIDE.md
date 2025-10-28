# 🚀 GPU Optimization Guide

This guide will help you set up and optimize your deepfake detection training for GPU acceleration.

## 🎯 Quick Setup

### 1. Install CUDA-enabled PyTorch

**Option A: Run the provided script**
```bash
# Windows
install_cuda_pytorch.bat

# Manual installation
pip uninstall torch torchvision torchaudio -y
pip install torch==2.2.2+cu118 torchvision==0.17.2+cu118 torchaudio==2.2.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118
```

### 2. Quick GPU Training

```bash
# Use the optimized quick training script
python quick_train_gpu.py

# Or run the optimized trainer directly
python model_train_gpu_optimized.py \
    --data_dir data/processed_frames \
    --model_name resnet50 \
    --batch_size 0 \
    --use_wandb
```

## 🔧 GPU Optimizations Implemented

### 1. **Automatic Mixed Precision (AMP)**
- Reduces memory usage by ~50%
- Increases training speed by 30-50%
- Maintains numerical stability
- Automatically enabled on CUDA devices

### 2. **Optimized DataLoader Settings**
- `pin_memory=True`: Faster GPU transfers
- `persistent_workers=True`: Reduces worker restart overhead
- `prefetch_factor=2`: Overlaps data loading with training
- Auto-detected optimal `num_workers`

### 3. **Memory Management**
- Automatic batch size detection based on GPU memory
- Gradient checkpointing for large models
- Periodic memory cleanup during training
- Memory usage monitoring and logging

### 4. **Advanced Training Techniques**
- Gradient accumulation for effective larger batch sizes
- OneCycleLR scheduler for faster convergence
- Gradient clipping for training stability
- Label smoothing for better generalization

### 5. **Performance Monitoring**
- Real-time GPU memory usage tracking
- Training time per epoch monitoring
- Automatic performance logging to W&B

## 📊 Performance Comparison

| Setting | CPU Training | Basic GPU | Optimized GPU |
|---------|-------------|-----------|---------------|
| Batch Size | 8-16 | 32 | Auto (64-128) |
| Memory Usage | 4-8GB RAM | 6-8GB VRAM | 4-6GB VRAM |
| Speed per Epoch | 20-30 min | 2-3 min | 1-2 min |
| Mixed Precision | ❌ | ❌ | ✅ |
| Memory Optimization | ❌ | ❌ | ✅ |

## 🎛️ Advanced Configuration

### Model-Specific Optimizations

```bash
# For smaller GPUs (4-6GB VRAM)
python model_train_gpu_optimized.py \
    --model_name efficientnet_b0 \
    --batch_size 32 \
    --gradient_accumulation_steps 2 \
    --gradient_checkpointing

# For larger GPUs (8-12GB VRAM)
python model_train_gpu_optimized.py \
    --model_name resnet101 \
    --batch_size 64 \
    --image_size 256

# For high-end GPUs (16GB+ VRAM)
python model_train_gpu_optimized.py \
    --model_name efficientnet_b2 \
    --batch_size 128 \
    --image_size 384 \
    --cache_in_memory
```

### Memory Optimization Strategies

1. **Automatic Batch Size**: Set `--batch_size 0` for auto-detection
2. **Gradient Checkpointing**: Use `--gradient_checkpointing` for large models
3. **Gradient Accumulation**: Use `--gradient_accumulation_steps N` for effective larger batches
4. **Image Caching**: Use `--cache_in_memory` for small datasets

## 🛠️ Troubleshooting

### CUDA Out of Memory

```bash
# Reduce batch size
--batch_size 16

# Enable gradient checkpointing
--gradient_checkpointing

# Use gradient accumulation
--gradient_accumulation_steps 2

# Reduce image size
--image_size 224
```

### Slow Training

```bash
# Check optimal batch size
--batch_size 0

# Increase workers
--num_workers 8

# Enable memory caching
--cache_in_memory

# Use mixed precision
# (enabled by default, disable with --disable_amp)
```

### Memory Leaks

The optimized trainer includes automatic memory cleanup:
- Periodic `torch.cuda.empty_cache()`
- Garbage collection after each epoch
- Memory usage monitoring

## 📈 Performance Tips

### 1. **Optimal Batch Size**
- Start with auto-detection (`--batch_size 0`)
- Manually tune based on GPU memory and performance
- Larger batches = better GPU utilization, but diminishing returns

### 2. **Data Loading Optimization**
- Use `pin_memory=True` for GPU training
- Set `num_workers` to 2-8 (auto-detected)
- Enable `persistent_workers` for long training

### 3. **Model Selection**
- **ResNet50**: Good balance of speed and accuracy
- **EfficientNet-B0**: Best for limited GPU memory
- **EfficientNet-B2**: Best accuracy with sufficient memory

### 4. **Training Schedule**
- Use OneCycleLR for faster convergence
- Enable mixed precision for speed boost
- Use gradient accumulation for effective larger batches

## 🔍 Monitoring and Debugging

### GPU Utilization

```python
# Check GPU status
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}'); print(f'GPUs: {torch.cuda.device_count()}')"

# Monitor during training
nvidia-smi -l 1
```

### Training Metrics

The optimized trainer logs:
- GPU memory usage (allocated/cached)
- Training time per epoch
- Real-time loss and accuracy
- Learning rate schedule

### W&B Integration

```bash
# Install W&B
pip install wandb

# Login and train with logging
wandb login
python model_train_gpu_optimized.py --use_wandb
```

## 🚨 Common Issues

### 1. **PyTorch CPU-only Installation**
```bash
# Check current installation
python -c "import torch; print(torch.__version__)"

# Reinstall with CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 2. **CUDA Version Mismatch**
- Check CUDA version: `nvcc --version`
- Install matching PyTorch version
- Most common: CUDA 11.8 or 12.1

### 3. **Driver Issues**
- Update NVIDIA drivers
- Install CUDA toolkit
- Restart system after installation

## 🎯 Expected Performance

With the GPU optimizations, you should see:

- **10-20x faster training** compared to CPU
- **50% less memory usage** with mixed precision
- **Automatic scaling** based on GPU capabilities
- **Real-time monitoring** of resource usage
- **Stable training** with gradient clipping and scheduling

## 📚 Additional Resources

- [PyTorch GPU Documentation](https://pytorch.org/docs/stable/notes/cuda.html)
- [NVIDIA Mixed Precision Guide](https://docs.nvidia.com/deeplearning/performance/mixed-precision-training/)
- [Weights & Biases Tutorial](https://docs.wandb.ai/quickstart)