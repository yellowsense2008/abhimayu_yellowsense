"""
Preprocessing Pipeline for TTS Data
Handles audio resampling, normalization, silence removal
Also handles text cleaning for English and Gujarati
"""

import librosa
import soundfile as sf
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Tuple, List
import re
from tqdm import tqdm


class AudioPreprocessor:
    """Audio preprocessing - resample, normalize, remove silence"""

    def __init__(self, target_sample_rate: int = 22050,
                 target_duration: int = None,
                 remove_silence: bool = True,
                 silence_threshold: float = 0.01):
        """
        Args:
            target_sample_rate: Target sample rate (22050 Hz standard for TTS)
            target_duration: Max duration in seconds (None = no limit)
            remove_silence: Remove leading/trailing silence
            silence_threshold: Amplitude threshold for silence detection
        """
        self.target_sample_rate = target_sample_rate
        self.target_duration = target_duration
        self.remove_silence = remove_silence
        self.silence_threshold = silence_threshold

    def resample_audio(self, audio_path: str) -> Tuple[np.ndarray, int]:
        """
        Load and resample audio from 48kHz → 22.05kHz

        Args:
            audio_path: Path to audio file

        Returns:
            audio: Resampled audio array
            sr: Sample rate (22050)
        """
        try:
            # Load at original sample rate first
            y, sr = librosa.load(audio_path, sr=None)

            # Resample to target
            if sr != self.target_sample_rate:
                y = librosa.resample(y, orig_sr=sr, target_sr=self.target_sample_rate)

            return y, self.target_sample_rate

        except Exception as e:
            print(f"❌ Error loading {audio_path}: {e}")
            return None, None

    def remove_leading_trailing_silence(self, audio: np.ndarray) -> np.ndarray:
        """
        Remove leading and trailing silence from audio

        Args:
            audio: Audio array

        Returns:
            Trimmed audio
        """
        # Use librosa's built-in silence detection
        trimmed, _ = librosa.effects.trim(audio, top_db=20)
        return trimmed

    def normalize_audio(self, audio: np.ndarray) -> np.ndarray:
        """
        Normalize audio to [-1, 1] range

        Args:
            audio: Audio array

        Returns:
            Normalized audio
        """
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val
        return audio

    def preprocess(self, audio_path: str) -> Tuple[np.ndarray, int]:
        """
        Complete preprocessing pipeline

        Args:
            audio_path: Path to audio file

        Returns:
            Preprocessed audio, sample rate
        """
        # Load and resample
        audio, sr = self.resample_audio(audio_path)
        if audio is None:
            return None, None

        # Remove silence
        if self.remove_silence:
            audio = self.remove_leading_trailing_silence(audio)

        # Normalize
        audio = self.normalize_audio(audio)

        # Limit duration
        if self.target_duration:
            max_samples = int(self.target_duration * sr)
            if len(audio) > max_samples:
                audio = audio[:max_samples]

        return audio, sr

    def save_preprocessed_audio(self, audio: np.ndarray, sr: int, output_path: str):
        """
        Save preprocessed audio

        Args:
            audio: Audio array
            sr: Sample rate
            output_path: Output file path
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        sf.write(output_path, audio, sr)


class TextPreprocessor:
    """Text preprocessing for English and Gujarati"""

    def __init__(self, language: str = 'english'):
        """
        Args:
            language: 'english' or 'gujarati'
        """
        self.language = language.lower()

    def clean_english_text(self, text: str) -> str:
        """
        Clean English text

        Args:
            text: Raw text

        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        # Remove special characters but keep basic punctuation
        # Keep: letters, numbers, spaces, and punctuation: . , ! ? : ; ' "
        text = re.sub(r'[^a-zA-Z0-9\s\.\,\!\?\:\;\'"\-]', '', text)

        # Normalize quotes
        text = text.replace('"', '"').replace('"', '"')

        # Remove extra spaces again
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        return text

    def clean_gujarati_text(self, text: str) -> str:
        """
        Clean Gujarati text

        Args:
            text: Raw text (Unicode Gujarati characters)

        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        # Gujarati Unicode range: U+0A80 to U+0AFF
        # Keep Gujarati characters, spaces, and basic punctuation
        text = re.sub(r'[^\u0A80-\u0AFF\s\।\.।,]', '', text)

        # Replace Gujarati-specific punctuation variations
        text = text.replace('।', '।')  # Gujarati full stop

        # Remove extra spaces again
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        return text

    def clean_text(self, text: str) -> str:
        """
        Clean text based on language

        Args:
            text: Raw text

        Returns:
            Cleaned text
        """
        if self.language == 'english':
            return self.clean_english_text(text)
        elif self.language == 'gujarati':
            return self.clean_gujarati_text(text)
        else:
            raise ValueError(f"Unsupported language: {self.language}")

    def normalize_text(self, text: str) -> str:
        """
        Additional normalization

        Args:
            text: Text to normalize

        Returns:
            Normalized text
        """
        if self.language == 'english':
            # Expand common abbreviations
            text = re.sub(r'\bDr\.', 'Doctor', text)
            text = re.sub(r'\bMr\.', 'Mister', text)
            text = re.sub(r'\bMrs\.', 'Misses', text)
            text = re.sub(r'\bMs\.', 'Miss', text)
            text = re.sub(r'\bProf\.', 'Professor', text)

            # Convert numbers to words (optional)
            # text = self._convert_numbers_to_words(text)

        return text

    def get_text_length(self, text: str) -> int:
        """
        Get text length in characters

        Args:
            text: Input text

        Returns:
            Number of characters
        """
        return len(text)

    def validate_text(self, text: str, min_length: int = 5, max_length: int = 1000) -> bool:
        """
        Validate text length

        Args:
            text: Input text
            min_length: Minimum characters
            max_length: Maximum characters

        Returns:
            True if valid, False otherwise
        """
        text_length = self.get_text_length(text)
        return min_length <= text_length <= max_length


class DatasetPreprocessor:
    """Preprocess entire dataset"""

    def __init__(self, language: str, metadata_df: pd.DataFrame,
                 output_dir: str, target_sample_rate: int = 22050):
        """
        Args:
            language: 'english' or 'gujarati'
            metadata_df: DataFrame with audio_path and text
            output_dir: Where to save preprocessed audio
            target_sample_rate: Target sample rate
        """
        self.language = language
        self.metadata_df = metadata_df
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.audio_preprocessor = AudioPreprocessor(target_sample_rate=target_sample_rate)
        self.text_preprocessor = TextPreprocessor(language=language)

        self.valid_samples = []
        self.skipped_samples = []

    def preprocess_dataset(self, max_samples: int = None) -> pd.DataFrame:
        """
        Preprocess entire dataset

        Args:
            max_samples: Limit number of samples (None = all)

        Returns:
            Updated metadata DataFrame
        """
        print(f"\n{'='*80}")
        print(f"🔄 PREPROCESSING {self.language.upper()} DATASET")
        print(f"{'='*80}")

        df = self.metadata_df.copy()
        if max_samples:
            df = df.head(max_samples)

        processed_data = []

        for idx, row in tqdm(df.iterrows(), total=len(df), desc="Processing"):
            audio_path = row['audio_path']
            text = row['text']

            # Preprocess audio
            audio, sr = self.audio_preprocessor.preprocess(audio_path)
            if audio is None:
                self.skipped_samples.append({
                    'reason': 'Audio load error',
                    'file': audio_path
                })
                continue

            # Get audio duration
            duration = librosa.get_duration(y=audio, sr=sr)

            # Preprocess text
            clean_text = self.text_preprocessor.clean_text(text)
            normalized_text = self.text_preprocessor.normalize_text(clean_text)

            # Validate text
            if not self.text_preprocessor.validate_text(normalized_text):
                self.skipped_samples.append({
                    'reason': 'Invalid text length',
                    'file': audio_path,
                    'length': len(normalized_text)
                })
                continue

            # Save preprocessed audio
            file_id = Path(audio_path).stem
            output_path = self.output_dir / f"{file_id}_preprocessed.wav"
            self.audio_preprocessor.save_preprocessed_audio(audio, sr, str(output_path))

            # Add to results
            processed_data.append({
                'file_id': row.get('file_id', file_id),
                'audio_path': str(output_path),  # Updated path
                'original_audio_path': audio_path,
                'text': normalized_text,
                'domain': row.get('domain', 'UNKNOWN'),
                'duration': duration,
                'language': self.language,
                'text_length': len(normalized_text)
            })

            self.valid_samples.append(processed_data[-1])

        # Create processed DataFrame
        processed_df = pd.DataFrame(processed_data)

        # Print statistics
        self._print_statistics(df, processed_df)

        return processed_df

    def _print_statistics(self, original_df: pd.DataFrame, processed_df: pd.DataFrame):
        """Print preprocessing statistics"""
        print(f"\n{'='*80}")
        print(f"📊 PREPROCESSING STATISTICS")
        print(f"{'='*80}")

        print(f"\n✅ Processed Successfully: {len(processed_df)}/{len(original_df)}")
        print(f"❌ Skipped: {len(self.skipped_samples)}")

        if len(processed_df) > 0:
            print(f"\n📈 Audio Statistics:")
            print(f"   Total duration: {processed_df['duration'].sum() / 3600:.2f} hours")
            print(f"   Average duration: {processed_df['duration'].mean():.2f} seconds")
            print(f"   Min duration: {processed_df['duration'].min():.2f} seconds")
            print(f"   Max duration: {processed_df['duration'].max():.2f} seconds")

            print(f"\n📝 Text Statistics:")
            print(f"   Average text length: {processed_df['text_length'].mean():.0f} characters")
            print(f"   Min text length: {processed_df['text_length'].min()} characters")
            print(f"   Max text length: {processed_df['text_length'].max()} characters")

            if 'domain' in processed_df.columns:
                print(f"\n🏷️  Domain Distribution:")
                for domain, count in processed_df['domain'].value_counts().items():
                    print(f"   {domain}: {count} samples")

        if self.skipped_samples:
            print(f"\n⚠️  Skipped Samples Reasons:")
            skip_reasons = {}
            for skip in self.skipped_samples:
                reason = skip['reason']
                skip_reasons[reason] = skip_reasons.get(reason, 0) + 1
            for reason, count in skip_reasons.items():
                print(f"   {reason}: {count}")

    def save_processed_metadata(self, output_path: str) -> pd.DataFrame:
        """
        Save processed metadata

        Args:
            output_path: Where to save CSV

        Returns:
            Processed DataFrame
        """
        if not self.valid_samples:
            print("❌ No valid samples to save!")
            return None

        df = pd.DataFrame(self.valid_samples)
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        df.to_csv(output_path, index=False)
        print(f"\n✅ Saved processed metadata to {output_path}")

        return df


# Example usage
if __name__ == "__main__":
    import yaml

    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    # Example: Preprocess English dataset
    print("Loading English metadata...")
    english_metadata = pd.read_csv('data/english/train_metadata.csv')

    print(f"Original metadata shape: {english_metadata.shape}")
    print(f"Sample:\n{english_metadata.head()}")

    # Create preprocessor
    preprocessor = DatasetPreprocessor(
        language='english',
        metadata_df=english_metadata,
        output_dir='data/english_preprocessed',
        target_sample_rate=22050
    )

    # Process dataset
    processed_df = preprocessor.preprocess_dataset(max_samples=10)  # Test with 10 samples

    # Save processed metadata
    if len(processed_df) > 0:
        preprocessor.save_processed_metadata('data/english_preprocessed/processed_metadata.csv')
        print("\n✅ Preprocessing complete!")
    else:
        print("❌ No samples processed!")
