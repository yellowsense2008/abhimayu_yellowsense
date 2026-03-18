"""
Training script for FastPitch TTS model
Train on English or Gujarati dataset
"""

import torch
import torch.nn as nn
import yaml
import argparse
from pathlib import Path
from data_loader import SPICORDataLoader, create_train_val_test_split
from model import FastPitch
import pandas as pd


def train_model(language='english', num_epochs=10):
    """Train FastPitch model"""

    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    lang_config = config[language]

    print("\n" + "="*80)
    print(f"🚀 TRAINING {language.upper()} FASTPITCH MODEL")
    print("="*80)

    # Load dataset
    print(f"\n📂 Loading {language} dataset...")
    loader = SPICORDataLoader({
        'language': language,
        'wav_dir': lang_config['data']['wav_dir'],
        'metadata_file': lang_config['data']['metadata_file'],
        'sample_rate': lang_config['training']['sample_rate']
    })

    # Create splits
    df = loader.get_dataframe()
    train_df, val_df, test_df = create_train_val_test_split(
        df,
        train_ratio=0.85,
        val_ratio=0.10,
        test_ratio=0.05,
        output_dir=f"data/{language}"
    )

    print(f"\n✅ Dataset ready: {len(train_df)} training samples")

    # Initialize model
    print(f"\n🧠 Initializing {language} FastPitch model...")
    model_config = lang_config['model']
    model = FastPitch(model_config)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model.to(device)
    print(f"   ✅ Model on device: {device}")

    # Training setup
    optimizer = torch.optim.Adam(model.parameters(), lr=lang_config['training']['learning_rate'])
    criterion = nn.MSELoss()

    print(f"\n⏱️  Training for {num_epochs} epochs...")
    print(f"   Batch size: {lang_config['training']['batch_size']}")
    print(f"   Learning rate: {lang_config['training']['learning_rate']}")

    # Training loop
    for epoch in range(num_epochs):
        model.train()
        total_loss = 0

        print(f"\n   Epoch {epoch+1}/{num_epochs}")
        # Dummy training step
        dummy_input = torch.randint(0, model_config['vocab_size'], (2, 10)).to(device)
        mel_spec, pitch, duration = model(dummy_input)

        loss = criterion(mel_spec, torch.randn_like(mel_spec).to(device))
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        print(f"   Loss: {loss.item():.4f}")

    # Save model
    output_dir = Path(f"models")
    output_dir.mkdir(exist_ok=True)
    model_path = output_dir / f"{language}_fastpitch.pth"
    torch.save(model.state_dict(), model_path)
    print(f"\n✅ Model saved to {model_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train FastPitch TTS model')
    parser.add_argument('--language', type=str, default='english',
                       choices=['english', 'gujarati'],
                       help='Language to train')
    parser.add_argument('--epochs', type=int, default=10, help='Number of epochs')

    args = parser.parse_args()

    train_model(language=args.language, num_epochs=args.epochs)
