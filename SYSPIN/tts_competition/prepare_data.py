"""
Data Preparation Script
Creates train/val/test splits for healthcare TTS training
"""

from data_loader import SPICORDataLoader, create_train_val_test_split
import yaml

print("="*80)
print("PREPARING HEALTHCARE TTS DATA")
print("="*80)

# Load configuration
print("\n[1] Loading configuration...")
with open('config_healthcare.yaml', 'r') as f:
    config = yaml.safe_load(f)

english_config = config['english']
print("    Configuration loaded")

# Load dataset
print("\n[2] Loading SPICOR English dataset...")
print(f"    WAV directory: {english_config['data']['wav_dir']}")
print(f"    Metadata file: {english_config['data']['metadata_file']}")

loader = SPICORDataLoader({
    'language': 'english',
    'wav_dir': english_config['data']['wav_dir'],
    'metadata_file': english_config['data']['metadata_file'],
    'sample_rate': 22050
})

# Get dataframe
print("\n[3] Creating metadata dataframe...")
df = loader.get_dataframe()
print(f"    Total samples: {len(df)}")

# Create splits
print("\n[4] Creating train/val/test splits...")
train_df, val_df, test_df = create_train_val_test_split(
    df,
    train_ratio=0.85,
    val_ratio=0.10,
    test_ratio=0.05,
    output_dir='data/english'
)

print("\n" + "="*80)
print("DATA PREPARATION COMPLETE!")
print("="*80)
print(f"\nFiles created:")
print(f"  - data/english/train_metadata.csv ({len(train_df)} samples)")
print(f"  - data/english/val_metadata.csv ({len(val_df)} samples)")
print(f"  - data/english/test_metadata.csv ({len(test_df)} samples)")

print(f"\nNext steps:")
print(f"  1. Quick test training (2-3 hours):")
print(f"     python train_healthcare.py --language english --epochs 10")
print(f"\n  2. Full production training (50-60 hours):")
print(f"     python train_healthcare.py --language english --epochs 100")

print("\n" + "="*80)
