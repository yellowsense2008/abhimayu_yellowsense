"""
==============================================================================
UNDERSTANDING THE HEALTHCARE TTS PROJECT
==============================================================================

This file explains EVERY component of the Healthcare TTS system.
Read this to understand how everything works together.

Author: Healthcare TTS Team
Purpose: LLM Assistant for Pregnant Mothers in Low-Income Communities
==============================================================================
"""

# ==============================================================================
# TABLE OF CONTENTS
# ==============================================================================
"""
1. PROJECT OVERVIEW
2. CONFIGURATION FILES
3. DATA PROCESSING FILES
4. MODEL FILES
5. TRAINING FILES
6. INFERENCE FILES
7. API FILES
8. DOCUMENTATION FILES
9. HOW EVERYTHING WORKS TOGETHER
10. STEP-BY-STEP EXECUTION FLOW
"""

# ==============================================================================
# 1. PROJECT OVERVIEW
# ==============================================================================
"""
WHAT IS THIS PROJECT?
---------------------
A Text-to-Speech (TTS) system that generates natural speech for pregnant mothers.

KEY FEATURES:
- Multi-speaker: 4 different voices (doctors, nurses, counselors)
- Multilingual: English + Gujarati
- Accent transfer: Different accents (Indian English, Native Gujarati)
- Style transfer: 12 healthcare styles (medical, emotional, emergency, etc.)

USE CASE:
An LLM (Large Language Model) assistant generates text advice for pregnant mothers.
This TTS system converts that text into natural-sounding speech with appropriate
voice and tone.

EXAMPLE:
  LLM generates: "Take your prenatal vitamins daily"
  TTS system: Converts to audio in Dr. Sharma's voice with professional tone
  Mother hears: Natural, clear speech from a trusted healthcare provider
"""

# ==============================================================================
# 2. CONFIGURATION FILES
# ==============================================================================

# -----------------------------------------------------------------------------
# FILE: config.yaml
# -----------------------------------------------------------------------------
"""
PURPOSE: Basic configuration for English and Gujarati TTS

WHAT IT CONTAINS:
-----------------
1. Data paths:
   - Where audio files are located (wav_dir)
   - Where transcript files are located (metadata_file)

2. Model architecture settings:
   - vocab_size: How many different characters/phonemes (150 for English, 200 for Gujarati)
   - embedding_dim: Size of embeddings (256)
   - hidden_dim: Size of internal representations (384)
   - num_heads: Number of attention heads (4)
   - num_layers: Number of transformer layers (4)

3. Training settings:
   - batch_size: How many samples per training step (32)
   - learning_rate: How fast the model learns (0.001)
   - num_epochs: How many times to go through dataset (100)

4. Speaker info:
   - ID, name, gender, age, accent

5. Domain info:
   - Different speaking styles (Agriculture, Entertainment, etc.)

EXAMPLE USAGE:
--------------
```python
import yaml
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

print(config['english']['model']['vocab_size'])  # 150
print(config['english']['speakers'][0]['name'])   # "Male"
```

WHY WE NEED IT:
---------------
- Central place for all settings
- Easy to modify without changing code
- Different settings for English vs Gujarati
"""

# -----------------------------------------------------------------------------
# FILE: config_healthcare.yaml
# -----------------------------------------------------------------------------
"""
PURPOSE: Healthcare-specific configuration with 4 speakers and 12 domains

WHAT'S DIFFERENT FROM config.yaml:
-----------------------------------
1. 4 SPEAKERS PER LANGUAGE:
   - Dr. Sharma (Doctor - Professional, reassuring)
   - Nurse Priya (Nurse - Warm, empathetic)
   - Community Worker Raj (CHW - Friendly, encouraging)
   - Counselor Maya (Counselor - Calm, supportive)

2. 12 HEALTHCARE DOMAINS:
   - MEDICAL_ADVICE: "Take this medication twice daily"
   - EMOTIONAL_SUPPORT: "You're doing great, don't worry"
   - NUTRITION: "Eat iron-rich foods like spinach"
   - EXERCISE: "Let's do some gentle stretches"
   - MENTAL_HEALTH: "Take deep breaths, relax"
   - EMERGENCY: "Call your doctor immediately!"
   - EDUCATION: "During pregnancy, your body changes"
   - ENCOURAGEMENT: "You're doing wonderfully!"
   - REMINDERS: "Time for your prenatal vitamin"
   - SYMPTOMS: "How are you feeling today?"
   - BABY_INFO: "Your baby can hear sounds now"
   - POSTPARTUM: "Recovery takes time, rest well"

3. HEALTHCARE-SPECIFIC SETTINGS:
   - Quality threshold: 0.95 (very high quality for healthcare)
   - Temperature: 0.667 (more consistent, less random)
   - Verify audio quality: true

EXAMPLE:
--------
```python
with open('config_healthcare.yaml', 'r') as f:
    config = yaml.safe_load(f)

speakers = config['english']['speakers']
for speaker in speakers:
    print(f"{speaker['name']} - {speaker['role']}")
    # Dr. Sharma - Doctor
    # Nurse Priya - Nurse
    # Community Worker Raj - Community Health Worker
    # Counselor Maya - Mental Health Counselor
```

WHY WE NEED IT:
---------------
- Tailored for healthcare use case
- Multiple speakers for different roles
- Healthcare-specific tones and styles
"""

# ==============================================================================
# 3. DATA PROCESSING FILES
# ==============================================================================

# -----------------------------------------------------------------------------
# FILE: data_loader.py
# -----------------------------------------------------------------------------
"""
PURPOSE: Load and prepare the SPICOR TTS dataset

WHAT IT DOES:
-------------
1. Reads JSON transcript files
2. Matches transcripts with audio files
3. Creates train/validation/test splits
4. Saves metadata as CSV files

KEY CLASSES:
------------

CLASS: SPICORDataLoader
-----------------------
Loads the SPICOR dataset (Indian English and Gujarati speech data)

METHODS:
  __init__(dataset_config):
    - Takes configuration with language, wav_dir, metadata_file
    - Loads JSON transcripts
    - Finds audio files

  _load_metadata():
    - Opens JSON file
    - Extracts transcripts and domains
    - Example: {"filename": {"Transcript": "Hello", "Domain": "AGRI"}}

  _verify_audio_files():
    - Lists all .wav files in wav_dir
    - Counts how many audio files exist

  get_dataframe():
    - Matches transcripts with audio files
    - Loads each audio file to get duration
    - Returns pandas DataFrame with:
      * file_id: Filename
      * audio_path: Full path to audio
      * text: Transcript text
      * domain: Domain category
      * duration: Audio length in seconds
      * language: english or gujarati

FUNCTION: create_train_val_test_split()
----------------------------------------
Splits dataset into training, validation, and test sets

PARAMETERS:
  - df: DataFrame with all data
  - train_ratio: 0.85 (85% for training)
  - val_ratio: 0.10 (10% for validation)
  - test_ratio: 0.05 (5% for testing)
  - output_dir: Where to save CSVs

RETURNS:
  - train_df: Training data (85%)
  - val_df: Validation data (10%)
  - test_df: Test data (5%)

EXAMPLE USAGE:
--------------
```python
from data_loader import SPICORDataLoader, create_train_val_test_split

# Load English dataset
loader = SPICORDataLoader({
    'language': 'english',
    'wav_dir': 'E:/IISc_SPICOR_Data/.../wav',
    'metadata_file': 'path/to/Transcripts.json',
    'sample_rate': 22050
})

# Get dataframe
df = loader.get_dataframe()
print(f"Loaded {len(df)} samples")

# Create splits
train_df, val_df, test_df = create_train_val_test_split(
    df,
    output_dir='data/english'
)

# Results saved as:
# - data/english/train_metadata.csv
# - data/english/val_metadata.csv
# - data/english/test_metadata.csv
```

WHY WE NEED IT:
---------------
- Raw data is in JSON format (not usable for training)
- Need to match audio files with transcripts
- Need to split data properly (train/val/test)
- CSV format is easy to load during training
"""

# -----------------------------------------------------------------------------
# FILE: preprocessor.py
# -----------------------------------------------------------------------------
"""
PURPOSE: Clean and prepare audio and text data for training

WHAT IT DOES:
-------------
1. AUDIO PREPROCESSING:
   - Resample: 48kHz → 22.05kHz (standard TTS rate)
   - Remove silence: Trim quiet parts at start/end
   - Normalize: Adjust volume to consistent level

2. TEXT PREPROCESSING:
   - Clean text: Remove weird characters
   - Normalize: Expand abbreviations (Dr. → Doctor)
   - Validate: Check text length (5-1000 characters)

KEY CLASSES:
------------

CLASS: AudioPreprocessor
------------------------
Processes audio files

METHODS:
  resample_audio(audio_path):
    - Loads audio file
    - Converts from original sample rate to 22050 Hz
    - Returns: audio array, sample rate

  remove_leading_trailing_silence(audio):
    - Detects quiet parts (< 0.01 amplitude)
    - Removes silence from start and end
    - Returns: trimmed audio

  normalize_audio(audio):
    - Finds maximum amplitude
    - Scales audio to [-1, 1] range
    - Returns: normalized audio

  preprocess(audio_path):
    - Runs all steps: load → resample → trim → normalize
    - Returns: clean audio ready for training

CLASS: TextPreprocessor
-----------------------
Processes text transcripts

METHODS:
  clean_english_text(text):
    - Removes extra spaces
    - Keeps only letters, numbers, basic punctuation
    - Example: "Hello!!!  World" → "Hello! World"

  clean_gujarati_text(text):
    - Keeps Gujarati Unicode characters (U+0A80-U+0AFF)
    - Removes non-Gujarati characters
    - Handles Gujarati punctuation

  normalize_text(text):
    - Expands abbreviations: "Dr." → "Doctor"
    - Expands numbers: "123" → "one two three" (optional)

  validate_text(text, min_length=5, max_length=1000):
    - Checks if text is between 5-1000 characters
    - Returns: True if valid, False otherwise

CLASS: DatasetPreprocessor
---------------------------
Processes entire dataset

METHODS:
  preprocess_dataset(max_samples=None):
    - Loops through all samples
    - Preprocesses audio (resample, trim, normalize)
    - Preprocesses text (clean, normalize, validate)
    - Saves cleaned audio files
    - Returns: DataFrame with preprocessed data

  _print_statistics():
    - Shows how many samples processed
    - Shows total duration, average duration
    - Shows text length statistics
    - Shows domain distribution

EXAMPLE USAGE:
--------------
```python
from preprocessor import DatasetPreprocessor
import pandas as pd

# Load raw metadata
train_df = pd.read_csv('data/english/train_metadata.csv')

# Create preprocessor
preprocessor = DatasetPreprocessor(
    language='english',
    metadata_df=train_df,
    output_dir='data/english_preprocessed',
    target_sample_rate=22050
)

# Process first 100 samples
processed_df = preprocessor.preprocess_dataset(max_samples=100)

# Save results
preprocessor.save_processed_metadata('data/english_preprocessed/train_metadata.csv')
```

OUTPUT EXAMPLE:
---------------
📊 PREPROCESSING STATISTICS
================================================================================
✅ Processed Successfully: 98/100
❌ Skipped: 2

📈 Audio Statistics:
   Total duration: 0.27 hours
   Average duration: 9.82 seconds
   Min duration: 2.45 seconds
   Max duration: 18.92 seconds

📝 Text Statistics:
   Average text length: 45 characters
   Min text length: 12 characters
   Max text length: 98 characters

WHY WE NEED IT:
---------------
- Raw audio has inconsistent quality
- Different sample rates need standardization
- Silence at start/end wastes training time
- Text has typos and inconsistent formatting
- Clean data = better model quality
"""

# ==============================================================================
# 4. MODEL FILES
# ==============================================================================

# -----------------------------------------------------------------------------
# FILE: model.py
# -----------------------------------------------------------------------------
"""
PURPOSE: Neural network architecture for TTS with accent and style transfer

THIS IS THE BRAIN OF THE SYSTEM!

ARCHITECTURE OVERVIEW:
----------------------
Input: Text + Speaker ID + Domain ID
  ↓
[Text Embedding + Speaker Embedding + Domain Embedding]
  ↓
FastPitch Encoder (learns text patterns)
  ↓
[Pitch Predictor + Duration Predictor]
  ↓
FastPitch Decoder (refines)
  ↓
Mel-Spectrogram
  ↓
HiFi-GAN Vocoder
  ↓
Audio Waveform

KEY CLASSES:
------------

CLASS: CharacterEmbedding
--------------------------
Converts characters to vectors

INPUT: "Hello" → [72, 101, 108, 108, 111]
OUTPUT: Each number → 256-dimensional vector
EXAMPLE: 'H' (72) → [0.23, -0.45, 0.67, ..., 0.12]

CLASS: PositionalEncoding
--------------------------
Adds position information

WHY: Model needs to know word order
EXAMPLE: "Take vitamins" vs "Vitamins take" (different meanings)
HOW: Adds sine/cosine patterns to embeddings

CLASS: FastPitchEncoder
-----------------------
Multi-head attention layers that learn text patterns

WHAT IT LEARNS:
- Which words relate to each other
- Context ("take vitamins DAILY" - daily modifies take)
- Grammar patterns

ARCHITECTURE:
- 4 transformer layers
- 4 attention heads
- Feed-forward networks
- Layer normalization

CLASS: PitchPredictor
---------------------
Predicts voice pitch (frequency) for each sound

OUTPUT: Pitch contour
EXAMPLE: "Hello?" → pitch goes UP at end (question)
         "Hello." → pitch goes DOWN at end (statement)

CLASS: DurationPredictor
------------------------
Predicts how long each sound should last

OUTPUT: Duration in frames
EXAMPLE: "Goooood" → 'o' has longer duration
         "Good" → 'o' has shorter duration

CLASS: FastPitch (MAIN MODEL)
------------------------------
Complete text-to-mel-spectrogram model with accent and style transfer

INITIALIZATION:
  __init__(config, num_speakers=4, num_domains=12):
    Creates:
    - Text embedding layer
    - Speaker embedding layer (for ACCENT TRANSFER)
    - Domain embedding layer (for STYLE TRANSFER)
    - Input projection (combines all embeddings)
    - Encoder (4 transformer layers)
    - Pitch predictor
    - Duration predictor
    - Decoder (4 transformer layers)
    - Mel projection (final output layer)

FORWARD PASS:
  forward(input_ids, speaker_ids, domain_ids):
    1. Embed text: "Hello" → [256-dim vectors]
    2. Embed speaker: speaker_id=0 (Dr. Sharma) → [256-dim vector]
    3. Embed domain: domain_id=0 (MEDICAL_ADVICE) → [256-dim vector]
    4. Concatenate: [text_emb, speaker_emb, domain_emb] → [768-dim]
    5. Project to hidden: 768 → 384 dimensions
    6. Encode: Learn text patterns
    7. Predict pitch: Frequency contour for each phoneme
    8. Predict duration: Timing for each phoneme
    9. Upsample: Repeat frames based on duration
    10. Decode: Refine representation
    11. Project to mel: Final mel-spectrogram

ACCENT TRANSFER:
  - Speaker embedding controls voice characteristics
  - Example: speaker_id=0 (Dr. Sharma, male) vs speaker_id=1 (Nurse Priya, female)
  - Same text, different speaker = different accent/voice

STYLE TRANSFER:
  - Domain embedding controls speaking style
  - Example: domain_id=0 (MEDICAL_ADVICE, professional) vs domain_id=1 (EMOTIONAL_SUPPORT, empathetic)
  - Same text, same speaker, different domain = different tone

CLASS: HiFiGANVocoder
---------------------
Converts mel-spectrogram to audio waveform

WHAT IT DOES:
  Mel-spectrogram (visual representation) → Audio waveform (actual sound)

ARCHITECTURE:
  1. Conv1d pre-processing (128 → 512 channels)
  2. 4 upsampling layers:
     - 512 → 256 channels, 8x upsampling
     - 256 → 128 channels, 8x upsampling
     - 128 → 64 channels, 2x upsampling
     - 64 → 32 channels, 2x upsampling
  3. Conv1d post-processing (32 → 1 channel)
  4. Tanh activation (output range: [-1, 1])

INPUT: [batch, mel_length, 128]
OUTPUT: [batch, audio_length] where audio_length = mel_length * 256

CLASS: CompleteTTSPipeline
---------------------------
End-to-end pipeline: Text → Audio

COMBINES:
  - FastPitch (text → mel-spectrogram)
  - HiFi-GAN (mel-spectrogram → audio)

METHODS:
  forward(input_ids, speaker_ids, domain_ids):
    1. Generate mel-spectrogram using FastPitch
    2. Convert mel to audio using HiFi-GAN
    3. Return: audio, mel_spec, pitch, duration

  synthesize(text, speaker_id, domain_id):
    - High-level method for easy synthesis
    - Handles text tokenization
    - Returns audio as numpy array

EXAMPLE USAGE:
--------------
```python
from model import FastPitch, HiFiGANVocoder, CompleteTTSPipeline
import torch

# Create model
config = {...}  # From config_healthcare.yaml
fastpitch = FastPitch(config['model'], num_speakers=4, num_domains=12)
vocoder = HiFiGANVocoder(mel_channels=128)
pipeline = CompleteTTSPipeline(fastpitch, vocoder)

# Generate audio
text_ids = torch.randint(0, 150, (1, 20))  # Tokenized text
speaker_id = torch.tensor([0])  # Dr. Sharma
domain_id = torch.tensor([0])   # MEDICAL_ADVICE

audio, mel_spec, pitch, duration = pipeline(text_ids, speaker_id, domain_id)

# audio shape: [1, 22050*duration]
# mel_spec shape: [1, mel_length, 128]
# pitch shape: [1, 20]
# duration shape: [1, 20]
```

WHY WE NEED IT:
---------------
- Neural networks can learn to generate natural speech
- Speaker embeddings enable accent transfer
- Domain embeddings enable style transfer
- HiFi-GAN generates high-quality audio
- End-to-end pipeline is easy to use
"""

# ==============================================================================
# 5. TRAINING FILES
# ==============================================================================

# -----------------------------------------------------------------------------
# FILE: train.py (Basic)
# -----------------------------------------------------------------------------
"""
PURPOSE: Basic training script (simple version)

WHAT IT DOES:
-------------
1. Loads configuration
2. Loads dataset
3. Creates train/val/test splits
4. Initializes FastPitch model
5. Trains for specified epochs
6. Saves model checkpoint

EXAMPLE USAGE:
--------------
```bash
python train.py --language english --epochs 10
```

LIMITATIONS:
------------
- No speaker or domain support
- Simple training loop
- No vocoder training

USE: For quick testing only
"""

# -----------------------------------------------------------------------------
# FILE: train_healthcare.py (Advanced)
# -----------------------------------------------------------------------------
"""
PURPOSE: Complete healthcare TTS training with multi-speaker and multi-domain support

THIS IS THE MAIN TRAINING SCRIPT!

WHAT IT DOES:
-------------
1. LOAD CONFIGURATION:
   - Reads config_healthcare.yaml
   - Gets speaker and domain info

2. LOAD DATASET:
   - Uses SPICORDataLoader
   - Creates HealthcareTTSDataset
   - Wraps in DataLoader for batching

3. INITIALIZE MODEL:
   - Creates FastPitch with speaker/domain embeddings
   - Creates HiFi-GAN vocoder
   - Creates CompleteTTSPipeline
   - Moves to GPU if available

4. TRAINING SETUP:
   - Adam optimizer (lr=0.001)
   - ReduceLROnPlateau scheduler (auto-adjust learning rate)
   - L1 loss for mel-spectrogram
   - MSE loss for pitch and duration

5. TRAINING LOOP:
   For each epoch:
     a. Training phase:
        - Load batch (text, speaker_id, domain_id, targets)
        - Forward pass through model
        - Calculate losses (mel + pitch + duration)
        - Backward pass (compute gradients)
        - Update weights

     b. Validation phase:
        - Evaluate on validation set
        - Calculate validation loss
        - No weight updates

     c. Learning rate scheduling:
        - If val loss doesn't improve, reduce learning rate

     d. Checkpoint saving:
        - Save best model (lowest val loss)
        - Save periodic checkpoints every 10 epochs

KEY CLASSES:
------------

CLASS: HealthcareTTSDataset
---------------------------
PyTorch dataset for loading training samples

METHODS:
  __len__():
    Returns number of samples

  __getitem__(idx):
    Returns one training sample:
    {
      'input_ids': [20] character IDs,
      'mel_spec': [100, 128] target mel-spectrogram,
      'pitch': [20] target pitch values,
      'duration': [20] target durations,
      'speaker_id': 0-3 (which speaker),
      'domain_id': 0-11 (which domain),
      'text': "Take your vitamins",
      'file_id': "sample_0001"
    }

FUNCTION: train_healthcare_tts()
--------------------------------
Main training function

PARAMETERS:
  - language: 'english' or 'gujarati'
  - num_epochs: 100 (default)
  - use_healthcare_config: True (use config_healthcare.yaml)

TRAINING LOOP:
  For epoch in range(num_epochs):
    # TRAINING
    for batch in train_loader:
      1. Get batch data
      2. Forward pass: model(input_ids, speaker_ids, domain_ids)
      3. Calculate loss: mel_loss + 0.1*pitch_loss + 0.1*duration_loss
      4. Backward pass: loss.backward()
      5. Gradient clipping (prevent exploding gradients)
      6. Optimizer step: update weights

    # VALIDATION
    with torch.no_grad():
      for batch in val_loader:
        1. Forward pass (no gradient)
        2. Calculate validation loss

    # CHECKPOINTING
    if val_loss < best_val_loss:
      Save best model

    if epoch % 10 == 0:
      Save periodic checkpoint

EXAMPLE USAGE:
--------------
```bash
# Train English model
python train_healthcare.py --language english --epochs 100

# Train Gujarati model
python train_healthcare.py --language gujarati --epochs 100

# Quick test (10 epochs)
python train_healthcare.py --language english --epochs 10
```

OUTPUT:
-------
================================================================================
🏥 TRAINING HEALTHCARE TTS: ENGLISH
================================================================================
Configuration: config_healthcare.yaml
Use case: LLM Assistant for Pregnant Mothers in Low-Income Communities
Speakers: 4
Domains: 12

📂 Loading english dataset...
   ✅ Train: 21,385 samples
   ✅ Val: 2,515 samples
   ✅ Test: 1,259 samples

🧠 Initializing healthcare TTS model...
   ✅ Model on device: cuda
   ✅ Speakers: 4
   ✅ Domains: 12
   ✅ Parameters: 18,234,567

⏱️  Training for 100 epochs...

================================================================================
Epoch 1/100
================================================================================
Training: 100%|████████| 668/668 [15:23<00:00, loss=2.4532, mel=2.1234]

📊 Training Results:
   Total Loss: 2.4532
   Mel Loss: 2.1234
   Pitch Loss: 0.2145
   Duration Loss: 0.1153

Validation: 100%|████████| 79/79 [01:45<00:00, val_loss=2.3421]

📊 Validation Results:
   Validation Loss: 2.3421

   ✅ Saved best model: models/english_healthcare/best_model.pth

...

================================================================================
Epoch 100/100
================================================================================
...
   Total Loss: 0.1234
   Validation Loss: 0.1156
   ✅ Saved best model: models/english_healthcare/best_model.pth

================================================================================
✅ TRAINING COMPLETE!
================================================================================
Best validation loss: 0.1156
Models saved to: models/english_healthcare

WHY WE NEED IT:
---------------
- Trains the neural network to generate speech
- Supports multi-speaker (accent transfer)
- Supports multi-domain (style transfer)
- Saves checkpoints for later use
- Monitors validation loss to prevent overfitting
"""

# ==============================================================================
# 6. INFERENCE FILES
# ==============================================================================

# -----------------------------------------------------------------------------
# FILE: inference.py (Basic)
# -----------------------------------------------------------------------------
"""
PURPOSE: Basic inference (simple version)

WHAT IT DOES:
-------------
1. Loads trained model
2. Generates mel-spectrogram from text
3. Prints results

LIMITATIONS:
- No vocoder (no audio output)
- No speaker/domain control
- Basic functionality

USE: For quick testing only
"""

# -----------------------------------------------------------------------------
# FILE: inference_healthcare.py (Advanced)
# -----------------------------------------------------------------------------
"""
PURPOSE: Complete healthcare TTS inference system

THIS IS THE MAIN INFERENCE SCRIPT!

WHAT IT DOES:
-------------
1. Loads trained model and vocoder
2. Provides speaker and domain selection
3. Generates high-quality audio
4. Saves audio files
5. Provides CLI interface

KEY CLASS:
----------

CLASS: HealthcareTTSInference
-----------------------------
Main inference system

INITIALIZATION:
  __init__(language='english', model_path=None, config_path='config_healthcare.yaml'):
    1. Load configuration
    2. Create FastPitch model
    3. Create HiFi-GAN vocoder
    4. Create complete pipeline
    5. Load trained weights (if available)
    6. Create speaker/domain lookups

METHODS:
--------

list_speakers():
  Prints all available speakers with their info

  OUTPUT:
  ================================================================================
  AVAILABLE SPEAKERS
  ================================================================================

  0. Dr. Sharma
     Role: Doctor
     Accent: Indian English
     Tone: Professional, reassuring
     Use cases: medical_advice, health_information

  1. Nurse Priya
     Role: Nurse
     Accent: Indian English
     Tone: Warm, empathetic
     Use cases: emotional_support, daily_care
  ...

list_domains():
  Prints all available domains/styles

  OUTPUT:
  ================================================================================
  AVAILABLE DOMAINS/STYLES
  ================================================================================

  0. MEDICAL_ADVICE
     Description: Professional medical information
     Tone: Professional, clear, authoritative
     Examples: Take this medication twice daily, Your blood pressure is normal

  1. EMOTIONAL_SUPPORT
     Description: Empathetic emotional support
     Tone: Warm, empathetic, caring
     Examples: It's okay to feel worried, You're doing great
  ...

synthesize(text, speaker, domain, output_path):
  Generates speech from text

  PARAMETERS:
    - text: "Take your prenatal vitamins daily"
    - speaker: "Dr. Sharma" or 0
    - domain: "MEDICAL_ADVICE" or 0
    - output_path: "output.wav" (optional)

  PROCESS:
    1. Convert speaker name → speaker ID
    2. Convert domain name → domain ID
    3. Tokenize text (convert to character IDs)
    4. Forward pass through model
    5. Post-process audio (normalize, trim silence)
    6. Save to file (if output_path provided)
    7. Return audio as numpy array

  OUTPUT:
    🎤 Synthesizing speech...
       Text: Take your prenatal vitamins daily
       Speaker: Dr. Sharma (ID: 0)
       Domain: MEDICAL_ADVICE (ID: 0)
       ✅ Generated 3.45s of audio
       ✅ Saved audio to output.wav

generate_healthcare_samples():
  Generates sample audio for all healthcare scenarios

  CREATES:
    outputs/healthcare_samples/
      medical_advice/
        dr._sharma_1.wav
        dr._sharma_2.wav
        nurse_priya_1.wav
        ...
      emotional_support/
        dr._sharma_1.wav
        nurse_priya_1.wav
        ...
      nutrition/
        ...
      exercise/
        ...
      (etc for all 12 domains)

EXAMPLE USAGE:
--------------
```bash
# List available speakers
python inference_healthcare.py --list-speakers

# List available domains
python inference_healthcare.py --list-domains

# Generate speech with specific speaker and domain
python inference_healthcare.py \
  --text "Take your prenatal vitamins daily" \
  --speaker "Dr. Sharma" \
  --domain "MEDICAL_ADVICE" \
  --output "medical_advice.wav"

# Generate all healthcare samples
python inference_healthcare.py --generate-samples
```

PROGRAMMATIC USAGE:
-------------------
```python
from inference_healthcare import HealthcareTTSInference

# Initialize
tts = HealthcareTTSInference(language='english')

# Generate speech
audio, sr = tts.synthesize(
    text="Take your prenatal vitamins daily",
    speaker="Dr. Sharma",
    domain="MEDICAL_ADVICE",
    output_path="output.wav"
)

# audio: numpy array of audio samples
# sr: sample rate (22050)

# Play audio (if you have sounddevice)
import sounddevice as sd
sd.play(audio, sr)
sd.wait()
```

WHY WE NEED IT:
---------------
- Easy-to-use interface for generating speech
- Supports all speakers and domains
- CLI for quick testing
- Python API for integration
- Generates sample audio for demos
"""

# ==============================================================================
# 7. API FILES
# ==============================================================================

# -----------------------------------------------------------------------------
# FILE: api_server.py (Basic)
# -----------------------------------------------------------------------------
"""
PURPOSE: Basic REST API (simple version)

ENDPOINTS:
  GET /health
  GET /speakers
  GET /domains
  POST /synthesize

LIMITATIONS:
- Basic functionality
- No healthcare-specific features

USE: For quick testing only
"""

# -----------------------------------------------------------------------------
# FILE: api_healthcare.py (Advanced)
# -----------------------------------------------------------------------------
"""
PURPOSE: Complete healthcare TTS REST API for LLM integration

THIS IS THE PRODUCTION API!

WHAT IT DOES:
-------------
Provides REST API endpoints for:
- Listing speakers and domains
- Synthesizing speech
- Getting use case examples
- Health monitoring

TECHNOLOGY: FastAPI (modern Python web framework)

API ENDPOINTS:
--------------

1. GET /
   Returns: API information

   RESPONSE:
   {
     "service": "Healthcare TTS API",
     "version": "1.0.0",
     "use_case": "LLM Assistant for Pregnant Mothers",
     "languages": ["english", "gujarati"],
     "status": "active",
     "documentation": "/docs"
   }

2. GET /health
   Returns: Health status and model info

   RESPONSE:
   {
     "status": "healthy",
     "timestamp": "2024-12-02T13:30:00",
     "models": {
       "english": {"loaded": true, "speakers": 4, "domains": 12},
       "gujarati": {"loaded": true, "speakers": 4, "domains": 12}
     },
     "device": "cuda"
   }

3. GET /speakers/{language}
   Returns: Available speakers for language

   REQUEST: GET /speakers/english

   RESPONSE:
   {
     "language": "english",
     "speakers": [
       {
         "id": 0,
         "name": "Dr. Sharma",
         "role": "Doctor",
         "gender": "male",
         "age": 44,
         "accent": "Indian English",
         "tone": "Professional, reassuring",
         "use_cases": ["medical_advice", "health_information"]
       },
       ...
     ]
   }

4. GET /domains/{language}
   Returns: Available domains/styles for language

   REQUEST: GET /domains/english

   RESPONSE:
   {
     "language": "english",
     "domains": [
       {
         "id": 0,
         "name": "MEDICAL_ADVICE",
         "description": "Professional medical information",
         "tone": "Professional, clear, authoritative",
         "examples": ["Take this medication twice daily", ...]
       },
       ...
     ]
   }

5. POST /synthesize (MAIN ENDPOINT)
   Generates speech from text

   REQUEST:
   {
     "text": "Take your prenatal vitamins daily",
     "language": "english",
     "speaker": "Dr. Sharma",
     "domain": "MEDICAL_ADVICE",
     "return_format": "audio"
   }

   RESPONSE:
   - If return_format="audio": Returns WAV file (audio/wav)
   - If return_format="base64": Returns JSON with base64-encoded audio

   EXAMPLE (base64):
   {
     "status": "success",
     "language": "english",
     "speaker_id": 0,
     "domain_id": 0,
     "audio_base64": "UklGRiQAAABXQVZFZm10IBAAA...",
     "sample_rate": 22050,
     "duration": 3.45
   }

6. GET /use-cases
   Returns: Example use cases for healthcare TTS

   RESPONSE:
   {
     "use_cases": [
       {
         "name": "Medical Advice",
         "speaker": "Dr. Sharma",
         "domain": "MEDICAL_ADVICE",
         "example": "Take your prenatal vitamins every day with food.",
         "tone": "Professional, clear"
       },
       ...
     ]
   }

7. GET /languages
   Returns: Available languages and their status

   RESPONSE:
   {
     "languages": [
       {
         "code": "english",
         "name": "English",
         "loaded": true,
         "speakers": 4,
         "domains": 12
       },
       ...
     ]
   }

USAGE EXAMPLES:
---------------

PYTHON (requests):
```python
import requests

# Synthesize speech
response = requests.post('http://localhost:7860/synthesize', json={
    'text': 'Take your prenatal vitamins daily',
    'language': 'english',
    'speaker': 'Dr. Sharma',
    'domain': 'MEDICAL_ADVICE',
    'return_format': 'audio'
})

# Save audio
with open('output.wav', 'wb') as f:
    f.write(response.content)
```

POWERSHELL:
```powershell
$body = @{
    text = "Take your prenatal vitamins daily"
    language = "english"
    speaker = "Dr. Sharma"
    domain = "MEDICAL_ADVICE"
    return_format = "audio"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "http://localhost:7860/synthesize" `
  -ContentType "application/json" `
  -Body $body `
  -OutFile "output.wav"
```

CURL (Linux/Mac):
```bash
curl -X POST "http://localhost:7860/synthesize" \
  -H "Content-Type: application/json" \
  -d '{"text":"Take your vitamins","language":"english","speaker":"Dr. Sharma","domain":"MEDICAL_ADVICE"}' \
  --output output.wav
```

JAVASCRIPT (fetch):
```javascript
const response = await fetch('http://localhost:7860/synthesize', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    text: 'Take your prenatal vitamins daily',
    language: 'english',
    speaker: 'Dr. Sharma',
    domain: 'MEDICAL_ADVICE',
    return_format: 'base64'
  })
});

const data = await response.json();
console.log('Audio base64:', data.audio_base64);
```

INTERACTIVE DOCUMENTATION:
--------------------------
Open in browser: http://localhost:7860/docs

This provides:
- Interactive API testing (try endpoints in browser)
- Automatic request/response examples
- Schema documentation
- "Try it out" feature for each endpoint

STARTING THE SERVER:
--------------------
```bash
python api_healthcare.py
```

OUTPUT:
================================================================================
🏥 HEALTHCARE TTS API STARTED
================================================================================
Use case: LLM Assistant for Pregnant Mothers in Low-Income Communities
Languages: english, gujarati
Documentation: http://localhost:7860/docs
================================================================================

INFO:     Uvicorn running on http://0.0.0.0:7860 (Press CTRL+C to quit)

WHY WE NEED IT:
---------------
- LLM integration: Easy for LLM to call API and generate speech
- Standard REST interface: Works with any programming language
- Multiple return formats: Audio file or base64 (for embedding)
- Interactive docs: Easy testing and debugging
- Production-ready: CORS support, error handling, logging
"""

# ==============================================================================
# 8. DOCUMENTATION FILES
# ==============================================================================

# -----------------------------------------------------------------------------
# FILE: README.md
# -----------------------------------------------------------------------------
"""
PURPOSE: General project documentation

CONTAINS:
- Project overview
- Installation instructions
- Basic usage
- API documentation
- Deployment guide
"""

# -----------------------------------------------------------------------------
# FILE: README_HEALTHCARE.md
# -----------------------------------------------------------------------------
"""
PURPOSE: Healthcare-specific documentation

CONTAINS:
- Healthcare use case explanation
- Speaker descriptions (doctors, nurses, etc.)
- Domain descriptions (medical, emotional, etc.)
- Healthcare-specific examples
- LLM integration guide
- Low-resource deployment tips
"""

# -----------------------------------------------------------------------------
# FILE: QUICKSTART.md
# -----------------------------------------------------------------------------
"""
PURPOSE: Quick start guide for beginners

CONTAINS:
- 5-minute setup
- Essential commands
- Common troubleshooting
"""

# -----------------------------------------------------------------------------
# FILE: WORKFLOW.md
# -----------------------------------------------------------------------------
"""
PURPOSE: Complete workflow from start to finish

CONTAINS:
- Phase-by-phase guide
- Data preparation
- Training
- Testing
- Deployment
- Timeline estimates
"""

# -----------------------------------------------------------------------------
# FILE: ARCHITECTURE.md
# -----------------------------------------------------------------------------
"""
PURPOSE: Technical architecture documentation

CONTAINS:
- Model architecture diagrams
- Component specifications
- Mathematical formulations
- Design decisions
"""

# ==============================================================================
# 9. HOW EVERYTHING WORKS TOGETHER
# ==============================================================================
"""
THE COMPLETE PIPELINE:
----------------------

1. DATA PREPARATION
   ├── data_loader.py: Load JSON transcripts + audio files
   ├── preprocessor.py: Clean audio and text
   └── OUTPUT: train_metadata.csv, val_metadata.csv, test_metadata.csv

2. MODEL TRAINING
   ├── model.py: Define neural network architecture
   ├── train_healthcare.py: Train with multi-speaker + multi-domain
   └── OUTPUT: models/english_healthcare/best_model.pth

3. INFERENCE (Two ways)

   A. Command Line:
      ├── inference_healthcare.py: Generate speech from CLI
      └── OUTPUT: audio WAV files

   B. REST API:
      ├── api_healthcare.py: Start web server
      ├── LLM sends request: {"text": "...", "speaker": "...", "domain": "..."}
      └── OUTPUT: Audio file or base64 audio

4. DEPLOYMENT
   ├── Push code to Huggingface Spaces
   ├── Huggingface builds and deploys
   └── OUTPUT: Public API URL (https://username-tts.hf.space)

FLOW DIAGRAM:
-------------

DATA FLOW:
----------
Raw Data (JSON + WAV)
  ↓ [data_loader.py]
Clean Metadata (CSV)
  ↓ [preprocessor.py]
Preprocessed Audio + Text
  ↓ [train_healthcare.py]
Trained Model (.pth)
  ↓ [inference_healthcare.py or api_healthcare.py]
Audio Output (WAV)

INFORMATION FLOW:
-----------------
User/LLM → API Request → Model Inference → Audio Response

Example:
  LLM: "The pregnant mother needs medical advice about vitamins"
    ↓
  LLM generates text: "Take your prenatal vitamins every day with food"
    ↓
  LLM calls API: POST /synthesize
    {
      "text": "Take your prenatal vitamins every day with food",
      "language": "english",
      "speaker": "Dr. Sharma",
      "domain": "MEDICAL_ADVICE"
    }
    ↓
  API processes:
    - Loads FastPitch + HiFi-GAN models
    - Tokenizes text: "Take..." → [45, 12, 89, ...]
    - Adds speaker embedding: Dr. Sharma → [0.23, -0.45, ...]
    - Adds domain embedding: MEDICAL_ADVICE → [0.67, 0.12, ...]
    - Forward pass: Text → Mel-spectrogram
    - Vocoder: Mel-spectrogram → Audio
    - Post-process: Normalize, trim silence
    ↓
  API returns: audio.wav
    ↓
  Mother hears: Clear, professional voice from Dr. Sharma
"""

# ==============================================================================
# 10. STEP-BY-STEP EXECUTION FLOW
# ==============================================================================
"""
COMPLETE WORKFLOW FROM SCRATCH:
--------------------------------

STEP 1: SETUP (30 minutes)
---------------------------
```bash
cd D:\SYSPIN\tts_competition
setup.bat
```

What happens:
1. Creates virtual environment (venv/)
2. Installs PyTorch with CUDA support
3. Installs all dependencies from requirements.txt
4. Verifies installation

STEP 2: DATA PREPARATION (2 hours)
-----------------------------------
```python
from data_loader import SPICORDataLoader, create_train_val_test_split
import yaml

# Load config
with open('config_healthcare.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Load English dataset
loader = SPICORDataLoader({
    'language': 'english',
    'wav_dir': config['english']['data']['wav_dir'],
    'metadata_file': config['english']['data']['metadata_file'],
    'sample_rate': 22050
})

# Get dataframe
df = loader.get_dataframe()

# Create splits
train_df, val_df, test_df = create_train_val_test_split(
    df,
    output_dir='data/english'
)
```

What happens:
1. Reads Transcripts.json (25,159 entries)
2. Matches with audio files in wav/ folder
3. Creates metadata with duration info
4. Splits: 85% train, 10% val, 5% test
5. Saves CSVs in data/english/

Output:
- data/english/train_metadata.csv (21,385 samples)
- data/english/val_metadata.csv (2,515 samples)
- data/english/test_metadata.csv (1,259 samples)

STEP 3: PREPROCESSING (Optional, 4 hours)
------------------------------------------
```python
from preprocessor import DatasetPreprocessor
import pandas as pd

train_df = pd.read_csv('data/english/train_metadata.csv')

preprocessor = DatasetPreprocessor(
    language='english',
    metadata_df=train_df,
    output_dir='data/english_preprocessed',
    target_sample_rate=22050
)

processed_df = preprocessor.preprocess_dataset()
```

What happens:
1. For each audio file:
   - Resample 48kHz → 22.05kHz
   - Remove silence from start/end
   - Normalize volume to [-1, 1]
2. For each text:
   - Remove special characters
   - Normalize spaces
   - Expand abbreviations
   - Validate length
3. Save cleaned audio and metadata

STEP 4: TRAINING (50-60 hours)
-------------------------------
```bash
python train_healthcare.py --language english --epochs 100
```

What happens:
1. Loads config_healthcare.yaml
2. Creates HealthcareTTSDataset
3. Creates DataLoaders (batch_size=32)
4. Initializes FastPitch (10M params) + HiFi-GAN (8M params)
5. Moves to GPU
6. For each epoch (100 times):
   a. Training:
      - For each batch (668 batches):
        * Load text, speaker_id, domain_id, targets
        * Forward pass: generate mel, pitch, duration
        * Calculate loss
        * Backward pass: compute gradients
        * Update weights
   b. Validation:
      - Evaluate on validation set (79 batches)
      - Calculate validation loss
   c. Checkpointing:
      - If best validation loss: save best_model.pth
      - Every 10 epochs: save checkpoint
7. After 100 epochs: training complete

Output:
- models/english_healthcare/best_model.pth
- models/english_healthcare/checkpoint_epoch_10.pth
- models/english_healthcare/checkpoint_epoch_20.pth
- ...

Training time:
- RTX 3090: ~50-60 hours
- A100: ~36-48 hours

STEP 5: INFERENCE TESTING (30 minutes)
---------------------------------------
```bash
# List speakers
python inference_healthcare.py --list-speakers

# List domains
python inference_healthcare.py --list-domains

# Generate speech
python inference_healthcare.py \
  --text "Take your prenatal vitamins daily" \
  --speaker "Dr. Sharma" \
  --domain "MEDICAL_ADVICE" \
  --output "test.wav"

# Generate all samples
python inference_healthcare.py --generate-samples
```

What happens:
1. Loads trained model from best_model.pth
2. Initializes FastPitch + HiFi-GAN
3. Tokenizes input text
4. Forward pass: text → mel → audio
5. Post-processes audio
6. Saves WAV file

Output:
- test.wav (3-5 seconds of audio)
- outputs/healthcare_samples/ (all domain samples)

STEP 6: API SERVER (5 minutes)
-------------------------------
```bash
python api_healthcare.py
```

What happens:
1. Loads both English and Gujarati models
2. Creates FastAPI application
3. Registers all endpoints
4. Starts Uvicorn server on port 7860
5. Ready to accept requests

Testing:
```bash
curl http://localhost:7860/health
```

STEP 7: DEPLOYMENT (30 minutes)
--------------------------------
```bash
cd D:\SYSPIN\tts_competition
git init
git add .
git commit -m "Healthcare TTS system"
git remote add origin https://huggingface.co/spaces/YOUR_USERNAME/healthcare-tts
git push origin main
```

What happens:
1. Huggingface detects push
2. Reads requirements.txt
3. Installs dependencies
4. Starts api_healthcare.py
5. Assigns public URL
6. API is live!

Result:
- Public API: https://YOUR_USERNAME-healthcare-tts.hf.space
- Can be called from anywhere
- Integrated with LLM

STEP 8: LLM INTEGRATION (10 minutes)
-------------------------------------
```python
import requests

def generate_speech_for_mother(advice_text, tone="medical"):
    # Map tone to speaker/domain
    tone_mapping = {
        "medical": ("Dr. Sharma", "MEDICAL_ADVICE"),
        "emotional": ("Nurse Priya", "EMOTIONAL_SUPPORT"),
        "encouraging": ("Community Worker Raj", "ENCOURAGEMENT"),
        "urgent": ("Dr. Sharma", "EMERGENCY")
    }

    speaker, domain = tone_mapping.get(tone, ("Dr. Sharma", "MEDICAL_ADVICE"))

    # Call TTS API
    response = requests.post(
        'https://YOUR_USERNAME-healthcare-tts.hf.space/synthesize',
        json={
            'text': advice_text,
            'language': 'english',
            'speaker': speaker,
            'domain': domain,
            'return_format': 'audio'
        }
    )

    # Save audio
    with open('advice_audio.wav', 'wb') as f:
        f.write(response.content)

    return 'advice_audio.wav'

# Example: LLM generates text, TTS converts to speech
llm_advice = "Take your prenatal vitamins every day with food. They help your baby grow strong."
audio_file = generate_speech_for_mother(llm_advice, tone="medical")

# Play to pregnant mother
play_audio(audio_file)
```

What happens:
1. LLM generates personalized advice text
2. TTS API converts to natural speech
3. Audio played to mother
4. Mother hears advice in trusted doctor's voice

COMPLETE!
"""

# ==============================================================================
# SUMMARY
# ==============================================================================
"""
YOU NOW UNDERSTAND:
-------------------

1. WHY each file exists
2. WHAT each file does
3. HOW files work together
4. WHEN to use each component
5. WHERE data flows
6. HOW TO execute the complete pipeline

KEY TAKEAWAYS:
--------------

1. DATA → MODEL → AUDIO
   - data_loader.py: Prepare data
   - model.py: Define architecture
   - train_healthcare.py: Train model
   - inference_healthcare.py: Generate audio

2. TWO WAYS TO USE:
   - CLI: inference_healthcare.py (for testing)
   - API: api_healthcare.py (for production/LLM integration)

3. THREE KEY FEATURES:
   - Multi-speaker: 4 voices (accent transfer)
   - Multi-domain: 12 styles (style transfer)
   - Multilingual: English + Gujarati

4. ONE GOAL:
   - Help pregnant mothers in low-income communities
   - Through natural, empathetic voice assistance

NEXT STEPS:
-----------
1. Read config_healthcare.yaml to understand settings
2. Run setup.bat to install dependencies
3. Run data preparation scripts
4. Start test training (10 epochs)
5. Test inference
6. Start API server
7. Deploy to Huggingface

YOU'RE READY! 🚀
"""

if __name__ == "__main__":
    print(__doc__)
    print("\n" + "="*80)
    print("📚 HEALTHCARE TTS PROJECT - COMPLETE UNDERSTANDING")
    print("="*80)
    print("\nThis file explains every component of the project.")
    print("Read through the docstrings to understand how everything works.")
    print("\nKey files to understand:")
    print("  1. config_healthcare.yaml - Settings and configuration")
    print("  2. model.py - Neural network architecture")
    print("  3. train_healthcare.py - Training process")
    print("  4. inference_healthcare.py - Speech generation")
    print("  5. api_healthcare.py - REST API for LLM integration")
    print("\nFor detailed workflow, see: WORKFLOW.md")
    print("For architecture details, see: ARCHITECTURE.md")
    print("For healthcare specifics, see: README_HEALTHCARE.md")
    print("\n" + "="*80)
