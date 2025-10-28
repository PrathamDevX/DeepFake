"""
🔧 Model Loading Utilities
Robust model loading with validation and error handling
"""

import torch
import torch.nn as nn
import os
from typing import Optional, Dict, Any
import json

class ModelLoader:
    """Utility class for loading and validating models"""
    
    @staticmethod
    def validate_model_file(model_path: str) -> bool:
        """Validate if model file exists and is readable"""
        try:
            if not os.path.exists(model_path):
                print(f"❌ Model file not found: {model_path}")
                return False
            
            if not model_path.endswith('.pth'):
                print(f"❌ Invalid model file extension: {model_path}")
                return False
            
            # Try to load the file
            checkpoint = torch.load(model_path, map_location='cpu')
            
            if isinstance(checkpoint, dict):
                print(f"✅ Model file is valid: {model_path}")
                return True
            else:
                print(f"❌ Invalid model format: {model_path}")
                return False
                
        except Exception as e:
            print(f"❌ Error validating model: {e}")
            return False
    
    @staticmethod
    def load_model_checkpoint(model_path: str) -> Optional[Dict[str, Any]]:
        """Load model checkpoint with proper error handling"""
        try:
            if not ModelLoader.validate_model_file(model_path):
                return None
            
            device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            checkpoint = torch.load(model_path, map_location=device)
            
            print(f"✅ Checkpoint loaded successfully from {model_path}")
            return checkpoint
            
        except Exception as e:
            print(f"❌ Error loading checkpoint: {e}")
            return None
    
    @staticmethod
    def extract_state_dict(checkpoint: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract state dict from checkpoint"""
        try:
            # Handle different checkpoint formats
            if 'model_state_dict' in checkpoint:
                state_dict = checkpoint['model_state_dict']
                print("✅ Found 'model_state_dict' in checkpoint")
            elif 'state_dict' in checkpoint:
                state_dict = checkpoint['state_dict']
                print("✅ Found 'state_dict' in checkpoint")
            else:
                # Assume the checkpoint is the state dict itself
                state_dict = checkpoint
                print("✅ Using checkpoint as state dict")
            
            return state_dict
            
        except Exception as e:
            print(f"❌ Error extracting state dict: {e}")
            return None
    
    @staticmethod
    def get_model_info(model_path: str) -> Dict[str, Any]:
        """Get information about the model"""
        info = {
            'path': model_path,
            'exists': False,
            'size_mb': 0,
            'has_training_history': False,
            'checkpoint_keys': [],
            'valid': False
        }
        
        try:
            if os.path.exists(model_path):
                info['exists'] = True
                info['size_mb'] = os.path.getsize(model_path) / (1024 * 1024)
                
                # Check for training history
                history_path = os.path.join(os.path.dirname(model_path), 'training_history.json')
                info['has_training_history'] = os.path.exists(history_path)
                
                # Load and inspect checkpoint
                checkpoint = ModelLoader.load_model_checkpoint(model_path)
                if checkpoint:
                    info['checkpoint_keys'] = list(checkpoint.keys())
                    info['valid'] = True
            
        except Exception as e:
            print(f"❌ Error getting model info: {e}")
        
        return info
    
    @staticmethod
    def list_all_models() -> Dict[str, Dict[str, Any]]:
        """List all available models with their information"""
        models_info = {}
        models_dir = "models"
        
        if not os.path.exists(models_dir):
            print(f"❌ Models directory not found: {models_dir}")
            return models_info
        
        # Walk through models directory
        for root, dirs, files in os.walk(models_dir):
            for file in files:
                if file.endswith('.pth'):
                    model_path = os.path.join(root, file)
                    model_name = os.path.relpath(model_path, models_dir)
                    models_info[model_name] = ModelLoader.get_model_info(model_path)
        
        return models_info
    
    @staticmethod
    def find_production_model() -> Optional[str]:
        """Find the production model (preferred)"""
        models_info = ModelLoader.list_all_models()
        
        # Look for production model first
        for model_name, info in models_info.items():
            if 'production' in model_name.lower() and 'best_model.pth' in model_name and info['valid']:
                return os.path.join("models", model_name)
        
        # Fallback to any best_model.pth
        for model_name, info in models_info.items():
            if 'best_model.pth' in model_name and info['valid']:
                return os.path.join("models", model_name)
        
        # Return any valid model
        for model_name, info in models_info.items():
            if info['valid']:
                return os.path.join("models", model_name)
        
        return None
    
    @staticmethod
    def print_models_summary():
        """Print summary of all available models"""
        models_info = ModelLoader.list_all_models()
        
        if not models_info:
            print("❌ No models found")
            return
        
        print("\n📁 Available Models:")
        print("=" * 60)
        
        for model_name, info in models_info.items():
            status = "✅ VALID" if info['valid'] else "❌ INVALID"
            size = f"{info['size_mb']:.1f} MB" if info['exists'] else "N/A"
            history = "📊" if info['has_training_history'] else "❌"
            
            print(f"{status} {model_name}")
            print(f"   Size: {size} | History: {history}")
            if info['checkpoint_keys']:
                print(f"   Keys: {', '.join(info['checkpoint_keys'])}")
            print()
        
        # Recommend best model
        best_model = ModelLoader.find_production_model()
        if best_model:
            print(f"🎯 Recommended: {best_model}")

def test_model_loading():
    """Test model loading functionality"""
    print("🧪 Testing Model Loading...")
    
    # Print models summary
    ModelLoader.print_models_summary()
    
    # Test loading the best model
    best_model = ModelLoader.find_production_model()
    
    if best_model:
        print(f"\n🔧 Testing model loading: {best_model}")
        
        # Test validation
        is_valid = ModelLoader.validate_model_file(best_model)
        print(f"Validation: {'✅ PASS' if is_valid else '❌ FAIL'}")
        
        # Test checkpoint loading
        checkpoint = ModelLoader.load_model_checkpoint(best_model)
        if checkpoint:
            state_dict = ModelLoader.extract_state_dict(checkpoint)
            print(f"State dict extraction: {'✅ PASS' if state_dict else '❌ FAIL'}")
        
        # Test info gathering
        info = ModelLoader.get_model_info(best_model)
        print(f"Model info: {info}")
        
    else:
        print("❌ No valid models found for testing")

if __name__ == "__main__":
    test_model_loading()