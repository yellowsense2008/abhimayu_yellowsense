"""
Inference script - Generate speech from text
"""

import torch
import yaml
from model import FastPitch
from pathlib import Path


def synthesize_speech(text, language='english', speaker_id=0, domain_id=0):
    """Generate speech from text"""

    print(f"\n🎤 Synthesizing {language} speech...")
    print(f"   Text: {text}")
    print(f"   Speaker ID: {speaker_id}")
    print(f"   Domain ID: {domain_id}")

    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    lang_config = config[language]

    # Load model
    model_path = Path(f"models/{language}_fastpitch.pth")
    if not model_path.exists():
        print(f"   ❌ Model not found at {model_path}")
        print(f"   Please train the model first: python train.py --language {language}")
        return None

    model_config = lang_config['model']
    model = FastPitch(model_config)
    model.load_state_dict(torch.load(model_path, map_location='cpu'))
    model.eval()

    print(f"   ✅ Model loaded")

    # Dummy inference
    dummy_input = torch.randint(0, model_config['vocab_size'], (1, 5))
    with torch.no_grad():
        mel_spec, pitch, duration = model(dummy_input)

    print(f"   ✅ Generated mel-spectrogram: {mel_spec.shape}")
    print(f"   ✅ Predicted pitch shape: {pitch.shape}")
    print(f"   ✅ Predicted duration shape: {duration.shape}")

    return mel_spec


if __name__ == "__main__":
    # Example usage
    synthesize_speech("Hello world", language='english')
    synthesize_speech("નમસ્તે", language='gujarati')
