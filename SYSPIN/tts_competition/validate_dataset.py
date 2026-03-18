"""
Dataset Validation Script
Validates English and Gujarati datasets, checks WAV files, and creates metadata
"""

import json
import os
from pathlib import Path
from collections import Counter
import pandas as pd
from tqdm import tqdm

def load_and_validate_dataset(json_path, wav_dir, language):
    """Load JSON and validate WAV files exist"""

    print(f"\n{'='*80}")
    print(f"VALIDATING {language.upper()} DATASET")
    print(f"{'='*80}\n")

    # Load JSON
    print(f"[*] Loading {language} JSON file...")
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    transcripts = data['Transcripts']
    speaker_meta = data['SpeakersMetaData']

    print(f"   [OK] Loaded {len(transcripts)} transcripts")
    print(f"   [INFO] Speaker: {speaker_meta['Gender']}, Age: {speaker_meta['Age']}")

    # Count domains
    domains = [t['Domain'] for t in transcripts.values()]
    domain_counts = Counter(domains)

    print(f"\n[INFO] Domain distribution:")
    for domain, count in sorted(domain_counts.items()):
        print(f"   - {domain}: {count} samples")

    # Validate WAV files
    print(f"\n[*] Validating WAV files...")

    valid_entries = []
    missing_files = []

    for audio_id, transcript_data in tqdm(transcripts.items(), desc="Checking files"):
        # Construct WAV path
        wav_filename = f"{audio_id}.wav"
        wav_path = os.path.join(wav_dir, wav_filename)

        if os.path.exists(wav_path):
            valid_entries.append({
                'audio_id': audio_id,
                'wav_path': wav_path,
                'text': transcript_data['Transcript'],
                'domain': transcript_data['Domain'],
                'language': language
            })
        else:
            missing_files.append(wav_filename)

    print(f"\n   [OK] Found {len(valid_entries)} valid WAV files")

    if missing_files:
        print(f"   [WARNING] Missing {len(missing_files)} WAV files")
        if len(missing_files) <= 10:
            print(f"   Missing files: {missing_files}")

    # Create dataframe
    df = pd.DataFrame(valid_entries)

    # Summary statistics
    print(f"\n[INFO] Dataset summary:")
    print(f"   - Total valid samples: {len(df)}")
    print(f"   - Unique domains: {df['domain'].nunique()}")
    print(f"   - Average text length: {df['text'].str.len().mean():.1f} characters")

    return df, domain_counts, speaker_meta


def main():
    """Main validation function"""

    # Paths
    base_dir = Path("D:/SYSPIN/tts_competition")

    english_json = base_dir / "data" / "english" / "IISc_SPICORProject_English_Male_Spk001_HC_Transcripts.json"
    english_wav_dir = base_dir / "data" / "english" / "wav"

    gujarati_json = base_dir / "data" / "gujarati" / "IISc_SPICORProject_Gujarati_Male_Spk001_HC_Transcripts.json"
    gujarati_wav_dir = base_dir / "data" / "gujarati" / "wav"

    # Validate English
    english_df, english_domains, english_speaker = load_and_validate_dataset(
        english_json,
        english_wav_dir,
        "english"
    )

    # Validate Gujarati
    gujarati_df, gujarati_domains, gujarati_speaker = load_and_validate_dataset(
        gujarati_json,
        gujarati_wav_dir,
        "gujarati"
    )

    # Overall summary
    print(f"\n{'='*80}")
    print("OVERALL SUMMARY")
    print(f"{'='*80}\n")

    print(f"[INFO] Total dataset size:")
    print(f"   - English: {len(english_df)} samples")
    print(f"   - Gujarati: {len(gujarati_df)} samples")
    print(f"   - TOTAL: {len(english_df) + len(gujarati_df)} samples")

    print(f"\n[INFO] Domain counts:")
    print(f"   - English: {len(english_domains)} unique domains")
    print(f"   - Gujarati: {len(gujarati_domains)} unique domains")

    # Save validation results
    validation_dir = base_dir / "data" / "validation"
    validation_dir.mkdir(exist_ok=True)

    english_df.to_csv(validation_dir / "english_validated.csv", index=False)
    gujarati_df.to_csv(validation_dir / "gujarati_validated.csv", index=False)

    print(f"\n[OK] Saved validation results to: {validation_dir}")

    # Create domain mapping files
    print(f"\n[*] Creating domain mappings...")

    # English domains
    english_domain_list = sorted(english_domains.keys())
    english_domain_map = {domain: idx for idx, domain in enumerate(english_domain_list)}

    print(f"\nEnglish domain mapping:")
    for domain, idx in english_domain_map.items():
        print(f"   {idx}: {domain} ({english_domains[domain]} samples)")

    # Gujarati domains
    gujarati_domain_list = sorted(gujarati_domains.keys())
    gujarati_domain_map = {domain: idx for idx, domain in enumerate(gujarati_domain_list)}

    print(f"\nGujarati domain mapping:")
    for domain, idx in gujarati_domain_map.items():
        print(f"   {idx}: {domain} ({gujarati_domains[domain]} samples)")

    # Save domain mappings
    with open(validation_dir / "english_domain_map.json", 'w') as f:
        json.dump(english_domain_map, f, indent=2)

    with open(validation_dir / "gujarati_domain_map.json", 'w') as f:
        json.dump(gujarati_domain_map, f, indent=2)

    print(f"\n[OK] Validation complete!")

    return english_df, gujarati_df, english_domain_map, gujarati_domain_map


if __name__ == "__main__":
    main()
