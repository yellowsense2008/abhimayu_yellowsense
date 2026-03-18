"""
Quick Test Script
Verifies data loading and basic functionality
"""

import yaml
from pathlib import Path
import json

print("="*80)
print("TESTING HEALTHCARE TTS SETUP")
print("="*80)

# Test 1: Check configuration
print("\n[1] Testing Configuration...")
try:
    with open('config_healthcare.yaml', 'r') as f:
        config = yaml.safe_load(f)
    print("    config_healthcare.yaml loaded successfully")

    english_config = config['english']
    print(f"    English configuration found")
    print(f"    Speakers: {len(english_config['speakers'])}")
    print(f"    Domains: {len(english_config['domains'])}")
except Exception as e:
    print(f"    Configuration error: {e}")
    exit(1)

# Test 2: Check data paths
print("\n2  Testing Data Paths...")
wav_dir = Path(english_config['data']['wav_dir'])
metadata_file = Path(english_config['data']['metadata_file'])

if wav_dir.exists():
    wav_files = list(wav_dir.glob('*.wav'))
    print(f"    WAV directory exists: {wav_dir}")
    print(f"    Found {len(wav_files)} WAV files")
else:
    print(f"    WAV directory not found: {wav_dir}")
    exit(1)

if metadata_file.exists():
    print(f"    Metadata file exists: {metadata_file}")
else:
    print(f"    Metadata file not found: {metadata_file}")
    exit(1)

# Test 3: Load metadata
print("\n3  Testing Metadata Loading...")
try:
    with open(metadata_file, 'r', encoding='utf-8') as f:
        metadata = json.load(f)

    transcripts = metadata.get('Transcripts', {})
    print(f"    Loaded metadata file")
    print(f"    Found {len(transcripts)} transcripts")

    # Show first transcript
    first_key = list(transcripts.keys())[0]
    first_transcript = transcripts[first_key]
    print(f"\n    Sample transcript:")
    print(f"      Key: {first_key}")
    print(f"      Text: {first_transcript.get('Transcript', 'N/A')[:50]}...")
    print(f"      Domain: {first_transcript.get('Domain', 'N/A')}")

except Exception as e:
    print(f"    Metadata loading error: {e}")
    exit(1)

# Test 4: Check domains in data
print("\n4  Analyzing Domains in Data...")
domains_in_data = set()
for key, value in transcripts.items():
    domain = value.get('Domain', 'UNKNOWN')
    domains_in_data.add(domain)

print(f"    Unique domains in data: {len(domains_in_data)}")
print(f"    Domains: {', '.join(sorted(domains_in_data))}")

# Test 5: Match with config domains
print("\n5  Matching with Healthcare Domains...")
config_domains = {d['name'] for d in english_config['domains']}
print(f"    Healthcare config domains: {len(config_domains)}")

# Map SPICOR domains to healthcare domains
domain_mapping = {
    'AGRI': 'NUTRITION',  # Agriculture  Nutrition
    'ENTE': 'ENCOURAGEMENT',  # Entertainment  Encouragement
    'FOOD': 'NUTRITION',  # Food  Nutrition
    'HEAL': 'MEDICAL_ADVICE',  # Health  Medical Advice
    'LIBR': 'EDUCATION',  # Library  Education
    'LJSP': 'EDUCATION',  # LJSpeech  Education
    'OTHE': 'EDUCATION',  # Others  Education
    'POLI': 'EDUCATION',  # Politics  Education
    'WEAT': 'EDUCATION',  # Weather  Education
}

print(f"\n    Domain mapping (SPICOR  Healthcare):")
for spicor, healthcare in domain_mapping.items():
    if spicor in domains_in_data:
        print(f"      {spicor:5}  {healthcare}")

# Test 6: Sample matching
print("\n6  Testing Audio-Transcript Matching...")
sample_matches = 0
for wav_file in wav_files[:10]:  # Test first 10
    file_stem = wav_file.stem
    # Try to find matching transcript
    for transcript_key in transcripts.keys():
        if file_stem in transcript_key or transcript_key in file_stem:
            sample_matches += 1
            break

print(f"    Matched {sample_matches}/10 sample files with transcripts")

# Test 7: Dependencies check
print("\n7  Checking Dependencies...")
dependencies = {
    'torch': 'PyTorch',
    'yaml': 'PyYAML',
    'pandas': 'Pandas',
    'numpy': 'NumPy'
}

missing = []
for module, name in dependencies.items():
    try:
        __import__(module)
        print(f"    {name} installed")
    except ImportError:
        print(f"    {name} NOT installed")
        missing.append(name)

if missing:
    print(f"\n     Missing dependencies: {', '.join(missing)}")
    print(f"   Run: pip install -r requirements.txt")
else:
    print(f"\n    All core dependencies installed!")

# Summary
print("\n" + "="*80)
print(" SUMMARY")
print("="*80)
print(f" Configuration: OK")
print(f" Data location: OK ({len(wav_files)} audio files)")
print(f" Metadata: OK ({len(transcripts)} transcripts)")
print(f" Domains: {len(domains_in_data)} unique")
print(f" Audio-transcript matching: {sample_matches}/10 samples")

if missing:
    print(f"\n  Next step: Install missing dependencies")
    print(f"   pip install -r requirements.txt")
else:
    print(f"\n READY TO PROCEED!")
    print(f"\nNext steps:")
    print(f"  1. Run data preparation:")
    print(f"     python -c \"from data_loader import SPICORDataLoader, create_train_val_test_split; import yaml; config=yaml.safe_load(open('config_healthcare.yaml')); loader=SPICORDataLoader({{'language':'english','wav_dir':config['english']['data']['wav_dir'],'metadata_file':config['english']['data']['metadata_file'],'sample_rate':22050}}); df=loader.get_dataframe(); create_train_val_test_split(df, output_dir='data/english')\"")
    print(f"\n  2. Start test training:")
    print(f"     python train_healthcare.py --language english --epochs 10")
    print(f"\n  3. Test API server:")
    print(f"     python api_healthcare.py")

print("\n" + "="*80)
