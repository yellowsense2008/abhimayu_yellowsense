"""
Simple Data Preparation (No librosa required)
Creates train/val/test splits without audio duration calculation
"""

import json
import pandas as pd
from pathlib import Path
import yaml

print("="*80)
print("PREPARING HEALTHCARE TTS DATA (SIMPLIFIED)")
print("="*80)

# Load configuration
print("\n[1] Loading configuration...")
from pathlib import Path
script_dir = Path(__file__).parent
with open(script_dir / 'config_healthcare.yaml', 'r') as f:
    config = yaml.safe_load(f)

english_config = config['english']
print("    Configuration loaded")

# Load metadata
print("\n[2] Loading metadata...")
metadata_file = Path(english_config['data']['metadata_file'])
wav_dir = Path(english_config['data']['wav_dir'])

with open(metadata_file, 'r', encoding='utf-8') as f:
    metadata = json.load(f)

transcripts = metadata.get('Transcripts', {})
print(f"    Loaded {len(transcripts)} transcripts")

# Get WAV files
print("\n[3] Finding audio files...")
wav_files = list(wav_dir.glob('*.wav'))
print(f"    Found {len(wav_files)} WAV files")

# Create dataframe
print("\n[4] Creating metadata dataframe...")
data_list = []

for wav_file in wav_files:
    file_stem = wav_file.stem

    # Find matching transcript
    transcript_info = None
    for transcript_key, transcript_data in transcripts.items():
        if file_stem in transcript_key or transcript_key in file_stem:
            transcript_info = transcript_data
            break

    if transcript_info:
        data_list.append({
            'file_id': file_stem,
            'audio_path': str(wav_file),
            'text': transcript_info.get('Transcript', ''),
            'domain': transcript_info.get('Domain', 'UNKNOWN'),
            'duration': 5.0,  # Dummy duration (we'll calculate properly during training)
            'language': 'english'
        })

df = pd.DataFrame(data_list)
print(f"    Created dataframe with {len(df)} entries")

# Create splits
print("\n[5] Creating train/val/test splits...")
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

n = len(df)
train_idx = int(n * 0.85)
val_idx = int(n * 0.95)

train_df = df[:train_idx]
val_df = df[train_idx:val_idx]
test_df = df[val_idx:]

print(f"    Train: {len(train_df)} ({len(train_df)/n*100:.1f}%)")
print(f"    Val:   {len(val_df)} ({len(val_df)/n*100:.1f}%)")
print(f"    Test:  {len(test_df)} ({len(test_df)/n*100:.1f}%)")

# Save splits
output_dir = Path('data/english')
output_dir.mkdir(parents=True, exist_ok=True)

train_df.to_csv(output_dir / 'train_metadata.csv', index=False)
val_df.to_csv(output_dir / 'val_metadata.csv', index=False)
test_df.to_csv(output_dir / 'test_metadata.csv', index=False)

print(f"\n    Saved metadata to {output_dir}")

# Show sample
print("\n[6] Sample data:")
print(train_df.head(3)[['file_id', 'domain', 'text']].to_string())

print("\n" + "="*80)
print("DATA PREPARATION COMPLETE!")
print("="*80)
print(f"\nFiles created:")
print(f"  - data/english/train_metadata.csv ({len(train_df)} samples)")
print(f"  - data/english/val_metadata.csv ({len(val_df)} samples)")
print(f"  - data/english/test_metadata.csv ({len(test_df)} samples)")

print(f"\nNext steps:")
print(f"  1. Start API server (no training needed for demo):")
print(f"     python api_healthcare.py")
print(f"\n  2. For training, you'll need to free up disk space and install librosa")
print(f"     Or train on a machine with more space")

print("\n" + "="*80)
