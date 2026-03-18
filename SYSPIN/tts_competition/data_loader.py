"""
SPICOR TTS Dataset Loader
Loads English and Gujarati SPICOR dataset
Handles JSON transcripts and audio files
"""

import json
import os
import numpy as np
import librosa
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple
from tqdm import tqdm


class SPICORDataLoader:
    """Load SPICOR TTS corpus (English + Gujarati)"""

    def __init__(self, dataset_config: Dict):
        self.config = dataset_config
        self.language = dataset_config['language']
        self.wav_dir = Path(dataset_config['wav_dir'])
        self.metadata_file = Path(dataset_config['metadata_file'])
        self.target_sample_rate = dataset_config.get('sample_rate', 22050)

        self.transcripts = {}
        self.audio_files = []

        self._load_metadata()
        self._verify_audio_files()

    def _load_metadata(self):
        """Load transcripts from JSON file"""
        print(f"\n📖 Loading {self.language} metadata...")

        with open(self.metadata_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        transcripts_dict = data.get('Transcripts', {})

        for key, value in transcripts_dict.items():
            self.transcripts[key] = {
                'text': value.get('Transcript', ''),
                'domain': value.get('Domain', 'UNKNOWN')
            }

        print(f"   ✅ Loaded {len(self.transcripts)} transcripts")
        domains = set(t['domain'] for t in self.transcripts.values())
        print(f"   ✅ Domains: {domains}")

    def _verify_audio_files(self):
        """Verify audio files exist"""
        print(f"\n🔍 Verifying audio files in {self.wav_dir}")

        wav_files = sorted(list(self.wav_dir.glob('*.wav')))
        print(f"   ✅ Found {len(wav_files)} WAV files")

        self.audio_files = wav_files

    def get_dataframe(self) -> pd.DataFrame:
        """Create DataFrame with audio paths and transcripts"""
        print(f"\n📊 Creating metadata dataframe...")

        data_list = []

        for wav_file in tqdm(self.audio_files[:50], desc="Processing files"):  # Sample 50 for now
            file_name = wav_file.stem

            transcript_info = None
            for transcript_key, transcript_data in self.transcripts.items():
                if file_name in transcript_key or transcript_key in file_name:
                    transcript_info = transcript_data
                    break

            if transcript_info:
                try:
                    y, sr = librosa.load(str(wav_file), sr=self.target_sample_rate)
                    duration = librosa.get_duration(y=y, sr=sr)

                    data_list.append({
                        'file_id': file_name,
                        'audio_path': str(wav_file),
                        'text': transcript_info['text'],
                        'domain': transcript_info['domain'],
                        'duration': duration,
                        'language': self.language
                    })
                except Exception as e:
                    print(f"   ⚠️  Error loading {wav_file}: {e}")

        df = pd.DataFrame(data_list)
        print(f"\n   ✅ Created dataframe with {len(df)} entries")
        print(f"   ✅ Total duration: {df['duration'].sum() / 3600:.2f} hours")
        print(f"   ✅ Avg duration: {df['duration'].mean():.2f} seconds")

        return df

    def save_metadata_csv(self, output_path: str):
        """Save metadata as CSV"""
        df = self.get_dataframe()
        df.to_csv(output_path, index=False)
        print(f"\n   ✅ Saved metadata to {output_path}")
        return df


def create_train_val_test_split(df: pd.DataFrame, train_ratio=0.85, val_ratio=0.10,
                                 test_ratio=0.05, output_dir=None):
    """Split dataset into train/val/test"""

    df = df.sample(frac=1).reset_index(drop=True)

    n = len(df)
    train_idx = int(n * train_ratio)
    val_idx = int(n * (train_ratio + val_ratio))

    train_df = df[:train_idx]
    val_df = df[train_idx:val_idx]
    test_df = df[val_idx:]

    print(f"\n📈 Dataset split:")
    print(f"   Train: {len(train_df)} ({len(train_df)/len(df)*100:.1f}%) - {train_df['duration'].sum()/3600:.2f}h")
    print(f"   Val:   {len(val_df)} ({len(val_df)/len(df)*100:.1f}%) - {val_df['duration'].sum()/3600:.2f}h")
    print(f"   Test:  {len(test_df)} ({len(test_df)/len(df)*100:.1f}%) - {test_df['duration'].sum()/3600:.2f}h")

    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        train_df.to_csv(output_dir / 'train_metadata.csv', index=False)
        val_df.to_csv(output_dir / 'val_metadata.csv', index=False)
        test_df.to_csv(output_dir / 'test_metadata.csv', index=False)

        print(f"\n   ✅ Saved metadata to {output_dir}")

    return train_df, val_df, test_df
