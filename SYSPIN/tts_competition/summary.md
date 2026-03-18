# StyleTTS2 Bilingual Voice Cloning System - Complete Design Summary

**Last Updated:** December 2, 2025 - Evening Session
**Project:** Voice Tech for All - Bilingual TTS with Voice Cloning
**Languages:** English + Gujarati
**Architecture:** StyleTTS2 with Full Diffusion Model
**Status:** Dataset explored, design finalized, ready to start implementation

---

## 0. DATASET EXPLORATION FINDINGS (NEW - Dec 2 Evening)

### 0.1 Actual Dataset Statistics

**English Dataset:**
- ✅ **Samples found:** 25,158 (expected 25,159 - 1 missing, acceptable)
- ✅ **Audio files:** 25,158 WAV files in `data/english/wav/`
- ⚠️ **IMPORTANT:** Audio is 44.1kHz, NOT 48kHz as documented!
  - Format: 44.1kHz, 16-bit, mono PCM
  - This is BETTER for us (easier downsampling to 22.05kHz)
- ✅ **Metadata:** Well-formed JSON with all transcripts
- ✅ **File naming:** `IISc_SPICORProject_EN_M_{DOMAIN}_{ID}.wav`

**Gujarati Dataset:**
- ✅ **Samples found:** 7,834 (expected 7,835 - 1 missing, acceptable)
- ✅ **Audio files:** 7,834 WAV files in `data/gujarati/wav/`
- ✅ **Format:** 44.1kHz, 16-bit, mono PCM (same as English)
- ✅ **Metadata:** Well-formed JSON with Gujarati script transcripts
- ✅ **File naming:** `IISc_SPICORProject_GUJ_M_{DOMAIN}_{ID}.wav`

### 0.2 Data Quality Observations

**English Text Issues:**
```
✅ Generally clean transcripts
⚠️ Mixed case: "According to Doctor..." vs "and that i was..."
⚠️ Abbreviations: "M L A", "B F S I", "B J P" (need expansion)
⚠️ Inconsistent capitalization
✅ Punctuation present but inconsistent
✅ Domain info available for each sample
```

**Sample English transcripts:**
```
"and that i was reserved for vengeance the laughter died away when..."
"According to Doctor Shahnaz Teing, Head of department Gynecology..."
"The President's trip to Dallas called into play many standard..."
```

**Gujarati Text Issues:**
```
✅ Clean Gujarati Unicode script
⚠️ Special number format: {100}{એકસો} (digit + verbal form)
⚠️ Need to decide: keep digit, keep verbal, or both?
✅ Full domain names vs English abbreviated codes
✅ Proper Unicode encoding (UTF-8)
```

### 0.3 File Organization

**Current structure:**
```
data/
├── english/
│   ├── wav/                    # 25,158 WAV files ✅
│   ├── IISc_SPICORProject_English_Male_Spk001_HC_Transcripts.json (5.5MB)
│   └── IISc_SPICORProject_English_Male_Spk001_HC_readme.txt
└── gujarati/
    ├── wav/                    # 7,834 WAV files ✅
    ├── IISc_SPICORProject_Gujarati_Male_Spk001_HC_Transcripts.json (3.7MB)
    └── IISc_SPICORProject_Gujarati_Male_Spk001_HC_readme.txt
```

### 0.4 OPEN QUESTIONS - TO DISCUSS TOMORROW MORNING

#### Question 1: Audio Sample Rate ✅ DECIDED
**Finding:** Files are 44.1kHz (not 48kHz as documented)

**Options:**
- **A) Resample to 22.05kHz** ⭐ RECOMMENDED
  - Standard for TTS
  - Exact half of 44.1kHz (clean downsampling)
  - Used by most TTS models
- **B) Resample to 24kHz**
  - Higher quality
  - Used by newer models
  - Not exact divisor of 44.1kHz

**FINAL DECISION:** ✅ **22.05kHz** - Exact half of 44.1kHz for clean downsampling, standard for TTS models

---

#### Question 2: Text Normalization Strategy ✅ DECIDED
**Finding:** Mixed case, abbreviations, inconsistent formatting

**Options:**
- **A) Full normalization (both languages)** ⭐ RECOMMENDED
  - Lowercase everything
  - Expand abbreviations
  - Normalize numbers
  - Clean punctuation
  - Pros: Cleaner training, fewer variations
  - Cons: More preprocessing work

- **B) Keep as-is**
  - Let model learn variations
  - Pros: Less work
  - Cons: Harder training, more data needed

- **C) Normalize English only**
  - English: full normalization
  - Gujarati: keep original
  - Pros: Safer for Gujarati
  - Cons: Inconsistent approach

**FINAL DECISION:** ✅ **Full normalization for both languages** - Lowercase, expand abbreviations, normalize numbers, clean punctuation for cleaner training

---

#### Question 3: Phonemization Testing ⏸️ DEFERRED
**Issue:** Need to verify espeak-ng works for both languages

**Actions required:**
1. Test English phonemization:
   ```bash
   echo "Hello world" | phonemize -l en-us
   # Expected: həloʊ wɜːld
   ```

2. Test Gujarati phonemization:
   ```bash
   echo "નમસ્તે" | phonemize -l gu
   # Need to verify output quality
   ```

**Fallback options if Gujarati fails:**
- **A) Character-level encoding** (simpler, may work) ⭐ LIKELY FALLBACK
- **B) Custom G2P rules for Gujarati**
- **C) Hybrid: phonemes for English, characters for Gujarati**

**DECISION:** ⏸️ **Test during preprocessing implementation** - espeak-ng not installed on Windows yet. Will use character-level encoding for Gujarati as fallback if needed.

---

#### Question 4: Gujarati Number Format ✅ DECIDED
**Finding:** Many transcripts have `{100}{એકસો}` (digit + verbal)

**Options:**
- **A) Keep only verbal form** (એકસો)
  - More natural speech
  - Consistent with audio
  - Pros: Natural, matches what's spoken
  - Cons: Need to parse and remove digits

- **B) Keep only digit** (100)
  - Simpler preprocessing
  - Pros: Easy to implement
  - Cons: Doesn't match spoken audio

- **C) Expand both to verbal**
  - Most accurate
  - Pros: Best quality
  - Cons: Most work

**FINAL DECISION:** ✅ **Keep only verbal form** (એકસો) - Matches what's actually spoken in the audio, more natural for speech synthesis

---

#### Question 5: Domain Embeddings Strategy ✅ DECIDED
**Finding:** English 9 domains, Gujarati 19 domains

**Options:**
- **A) Use domain embeddings** ⭐ RECOMMENDED
  - Add domain_id as input
  - Learn style variations per domain
  - Helps with single-speaker limitation (pseudo-speakers)
  - Pros: Richer model, style transfer capability
  - Cons: Slightly more complex

- **B) Skip domain embeddings**
  - Simpler model
  - Pros: Less complexity
  - Cons: Miss style variation signal

- **C) Train with domains, inference without**
  - Use during training
  - Ignore during inference (use average)
  - Pros: Training benefit without inference complexity
  - Cons: May not help with voice cloning

**FINAL DECISION:** ✅ **Use domain embeddings** - Will help with single-speaker limitation by creating pseudo-speakers from different domains, adds style transfer capability

---

### 0.5 Updated Implementation Plan

**TONIGHT - COMPLETED ✅**
- ✅ Dataset exploration
- ✅ Data quality analysis
- ✅ Identified issues and questions
- ✅ Updated SUMMARY.md with findings

**TOMORROW MORNING - START HERE 👈**
1. **Resolve open questions (30 min)**
   - Decide on sample rate
   - Decide on normalization strategy
   - Test phonemization
   - Decide on number format
   - Decide on domain embeddings

2. **Update SUMMARY.md with decisions (15 min)**
   - Lock in final preprocessing specs
   - Update configs with actual values

3. **Start Phase 1: Project Setup (2 hours)**
   - Create directory structure
   - Install dependencies
   - Download pretrained vocoder
   - Set up configs

4. **Start Phase 2: Preprocessing (afternoon)**
   - Implement audio processor
   - Implement text processor
   - Test on small subset

**GOAL FOR TOMORROW:** Complete setup + start preprocessing

---

## 1. DESIGN DECISIONS (FINALIZED)

### 1.1 Project Structure
**DECISION:** Option B - Shared codebase with separate data/model directories

```
styletts2_tts/
├── data/
│   ├── english/
│   │   ├── raw/              # Original SYSPIN data
│   │   ├── processed/        # Preprocessed audio + mels
│   │   ├── phonemes/         # Phonemized text
│   │   └── metadata/         # train.json, val.json, test.json
│   └── gujarati/
│       ├── raw/
│       ├── processed/
│       ├── phonemes/
│       └── metadata/
├── src/
│   ├── models/
│   │   ├── text_encoder.py        # Phoneme-based transformer encoder
│   │   ├── style_encoder.py       # Speaker embedding from audio
│   │   ├── diffusion_decoder.py   # Denoising diffusion model
│   │   ├── duration_predictor.py  # Phoneme duration prediction
│   │   ├── vocoder.py             # HiFi-GAN wrapper
│   │   └── styletts2.py           # Main model combining all
│   ├── preprocessing/
│   │   ├── audio_processor.py     # Audio → mel-spectrogram
│   │   ├── text_processor.py      # Text → phonemes
│   │   └── dataset.py             # PyTorch Dataset class
│   ├── training/
│   │   ├── train.py               # Main training script
│   │   ├── trainer.py             # Training loop logic
│   │   └── losses.py              # Loss functions
│   └── utils/
│       ├── audio.py               # Audio utilities
│       ├── phonemizer.py          # Phoneme conversion
│       └── metrics.py             # Evaluation metrics
├── configs/
│   ├── english_config.yaml        # English training config
│   └── gujarati_config.yaml       # Gujarati training config
├── checkpoints/
│   ├── english/                   # English model checkpoints
│   └── gujarati/                  # Gujarati model checkpoints
├── pretrained/
│   └── hifigan/                   # Pretrained HiFi-GAN vocoder
├── api_server.py                  # FastAPI REST API
├── requirements.txt
├── setup.py
└── README.md
```

### 1.2 Architecture Components

#### A. Text Encoder
- **Type:** Phoneme-based Transformer Encoder
- **Input:** Phoneme sequence (IPA format)
- **Output:** Phoneme features [batch, phoneme_len, hidden_dim]
- **Architecture:**
  - Phoneme embedding (vocab_size → embedding_dim)
  - Positional encoding
  - 6-layer Transformer encoder
  - hidden_dim: 256
  - num_heads: 4
  - FFN dim: 1024
- **Phonemizers:**
  - English: espeak-ng (en-us)
  - Gujarati: espeak-ng (gu) or custom G2P

#### B. Style Encoder
- **Type:** Reference Encoder (trained from scratch)
- **Input:** Mel-spectrogram from reference audio
- **Output:** Speaker embedding [batch, style_dim]
- **Architecture:**
  - 6 Conv2D layers with stride 2
  - Filter sizes: [32, 32, 64, 64, 128, 128]
  - GRU layer (128 hidden units)
  - Global temporal pooling
  - Linear projection → style_dim (256)
- **Challenge:** Single speaker per language in training
- **Solution:**
  1. Train with data augmentation (pitch shift, speed variation)
  2. Use domain embeddings as pseudo-speakers
  3. Accept that voice cloning will be limited initially

#### C. Duration Predictor
- **Type:** 3-layer MLP with layer norm
- **Input:** Phoneme features
- **Output:** Duration per phoneme
- **Architecture:**
  - Linear(256 → 256) + ReLU + LayerNorm + Dropout(0.1)
  - Linear(256 → 256) + ReLU + LayerNorm + Dropout(0.1)
  - Linear(256 → 1) + Softplus
- **Loss:** MSE on log-domain durations

#### D. Diffusion Decoder
- **Type:** Denoising Diffusion Probabilistic Model (DDPM)
- **Input:**
  - Noisy mel-spectrogram
  - Phoneme features (upsampled by duration)
  - Style embedding
  - Timestep embedding
- **Output:** Predicted noise
- **Architecture:**
  - Noise level embedding (timestep)
  - Style embedding conditioning
  - U-Net style architecture:
    - Encoder: 4 downsampling blocks
    - Bottleneck: Self-attention + FFN
    - Decoder: 4 upsampling blocks
    - Skip connections between encoder/decoder
  - Each block: Conv1D → GroupNorm → SiLU → Conv1D
- **Diffusion Parameters:**
  - Training steps: 1000
  - Inference steps: 50 (DDIM sampling)
  - Beta schedule: Linear (1e-4 to 0.02)
  - Noise schedule: Cosine (better quality)

#### E. Vocoder
- **Type:** Pretrained HiFi-GAN V1
- **Source:** https://github.com/jik876/hifi-gan
- **Input:** Mel-spectrogram [batch, mel_len, 80]
- **Output:** Audio waveform [batch, audio_len]
- **Config:** LJ Speech pretrained (22.05kHz)
- **Fine-tuning:** Optional on SYSPIN data (adds 20 hours)

### 1.3 Model Strategy
- **DECISION:** Two separate models (English and Gujarati)
- **Rationale:**
  - Different phoneme sets
  - Different vocab sizes
  - Easier to debug and optimize independently
  - Simpler training pipeline
- **Inference:** Load appropriate model based on `lang` parameter

### 1.4 Evaluation Metrics
- **Objective:**
  1. **MOS (Mean Opinion Score):** Human evaluation (1-5 scale)
  2. **Speaker Similarity:** Cosine similarity of speaker embeddings
  3. **WER (Word Error Rate):** ASR evaluation of generated audio
  4. **MCD (Mel Cepstral Distortion):** Spectral similarity
  5. **PESQ:** Perceptual audio quality
  6. **STOI:** Speech intelligibility
- **Implementation:** Use objective metrics during training, MOS for final eval

### 1.5 API Behavior
- **Supported languages:** english, gujarati (trained)
- **Unsupported languages:** bhojpuri, bengali, hindi, kannada, etc.
  - **Fallback:** Use English model
  - **Response header:** Include warning message
- **Caching:** Cache speaker embeddings for repeated reference audio (MD5 hash)

### 1.6 GPU & Training
- **Hardware:** A100 (40GB) on Colab or GCP
- **Training time per language:**
  - Text Encoder: 40-60 hours
  - Style Encoder: 20-30 hours (can train jointly)
  - Diffusion Decoder: 60-80 hours
  - **Total per language:** 80-100 hours
- **Batch sizes:**
  - A100 (40GB): batch_size 16-24
  - Mixed precision: FP16 training
- **Checkpointing:** Save every 10k steps, keep best 3

---

## 2. DATA SPECIFICATIONS (UPDATED WITH ACTUAL VALUES)

### 2.1 English Dataset (SYSPIN)
- **Source:** IISc SPICOR English Male
- **Duration:** 47 hours 52 minutes
- **Samples:** 25,158 utterances (1 missing from expected 25,159) ✅
- **Speaker:** 1 male (Age 44, Maithili native)
- **Domains:** 9 (AGRI, ENTE, FOOD, HEAL, LIBR, LJSP, OTHE, POLI, WEAT)
- **Format:** ⚠️ 44.1kHz, 16-bit, mono (NOT 48kHz as documented!)
- **Location:** `data/english/wav/` ✅
- **Split:** 85% train, 10% val, 5% test

### 2.2 Gujarati Dataset (SYSPIN)
- **Source:** IISc SPICOR Gujarati Male
- **Duration:** 23 hours 38 minutes
- **Samples:** 7,834 utterances (1 missing from expected 7,835) ✅
- **Speaker:** 1 male (Age 23, Gujarati native)
- **Domains:** 19 (AGRI, CONV, ENTE, FINA, HEAL, SCIE, etc.)
- **Format:** ⚠️ 44.1kHz, 16-bit, mono (NOT 48kHz as documented!)
- **Location:** `data/gujarati/wav/` ✅
- **Split:** 85% train, 10% val, 5% test

### 2.3 Preprocessing Pipeline

**Step 1: Audio Processing**
```python
Input: WAV file (44.1kHz, 16-bit) ⚠️ UPDATED!
↓
1. Resample 44.1kHz → 22.05kHz (exact 2x downsampling)
2. Normalize to [-1, 1]
3. Trim silence (threshold: -40dB)
4. Extract mel-spectrogram:
   - n_fft: 1024
   - hop_length: 256
   - win_length: 1024
   - n_mels: 80
   - fmin: 0, fmax: 8000
↓
Output: mel.npy [mel_len, 80]
```

**Step 2: Text Processing**
```python
Input: Text transcript
↓
1. Lowercase (for English)
2. Normalize (unicode, punctuation)
3. Phonemize using espeak-ng:
   - English: en-us
   - Gujarati: gu (or custom G2P)
4. Convert to IPA symbols
5. Build phoneme vocabulary
↓
Output: phonemes.txt (space-separated)
```

**Step 3: Duration Extraction**
```python
Method: Montreal Forced Aligner (MFA)
↓
1. Force-align audio to phonemes
2. Extract duration per phoneme
3. Validate alignment quality
↓
Output: durations.npy [num_phonemes]
```

### 2.4 Metadata Format (JSON)
```json
{
  "train": [
    {
      "audio_path": "data/english/processed/audio_001.wav",
      "mel_path": "data/english/processed/mel_001.npy",
      "text": "Hello world",
      "phonemes": "h ə l oʊ w ɜː l d",
      "phoneme_ids": [23, 14, 45, 67, 89, 12, 34, 56],
      "durations": [8, 6, 7, 10, 8, 9, 7, 11],
      "duration_total": 66,
      "mel_length": 132,
      "speaker_id": 0,
      "domain": "LIBR"
    },
    ...
  ],
  "val": [...],
  "test": [...]
}
```

---

## 3. TRAINING CONFIGURATION

### 3.1 English Config (configs/english_config.yaml)
```yaml
language: english
sample_rate: 22050

# Data paths
data:
  raw_dir: data/english/raw
  processed_dir: data/english/processed
  metadata_path: data/english/metadata/metadata.json

# Model architecture
model:
  text_encoder:
    vocab_size: 100  # Phoneme vocabulary
    embedding_dim: 256
    hidden_dim: 256
    num_layers: 6
    num_heads: 4
    dropout: 0.1

  style_encoder:
    mel_channels: 80
    ref_enc_filters: [32, 32, 64, 64, 128, 128]
    ref_enc_gru_size: 128
    style_dim: 256

  duration_predictor:
    hidden_dim: 256
    num_layers: 3
    dropout: 0.1

  diffusion:
    mel_channels: 80
    hidden_dim: 256
    num_layers: 20
    num_heads: 4
    diffusion_steps: 1000
    inference_steps: 50
    beta_start: 0.0001
    beta_end: 0.02
    noise_schedule: cosine

# Training
training:
  batch_size: 16
  learning_rate: 0.0001
  warmup_steps: 4000
  max_steps: 500000
  gradient_clip: 1.0
  mixed_precision: true

  optimizer:
    type: AdamW
    betas: [0.9, 0.98]
    eps: 1e-9
    weight_decay: 0.01

  scheduler:
    type: NoamLR
    warmup_steps: 4000

  loss_weights:
    diffusion: 1.0
    duration: 0.1

  checkpoint:
    save_interval: 10000
    keep_best: 3

# Audio processing
audio:
  sample_rate: 22050
  n_fft: 1024
  hop_length: 256
  win_length: 1024
  n_mels: 80
  fmin: 0
  fmax: 8000

# Paths
paths:
  checkpoint_dir: checkpoints/english
  log_dir: logs/english
  vocoder_path: pretrained/hifigan/generator_v1
```

### 3.2 Gujarati Config
- Same structure as English
- Different vocab_size (phoneme set varies)
- Adjust batch_size if needed (smaller dataset)
- Different checkpoint_dir and log_dir

---

## 4. IMPLEMENTATION PLAN

### Phase 1: Setup & Environment (Day 1)

**1.1 Create project structure**
```bash
mkdir -p styletts2_tts/{data,src,configs,checkpoints,pretrained,logs}
mkdir -p styletts2_tts/data/{english,gujarati}
mkdir -p styletts2_tts/src/{models,preprocessing,training,utils}
cd styletts2_tts
```

**1.2 Install dependencies**
```txt
# requirements.txt
torch>=2.0.0
torchaudio>=2.0.0
numpy>=1.24.0
librosa>=0.10.0
scipy>=1.10.0
phonemizer>=3.2.0
fastapi>=0.100.0
uvicorn>=0.23.0
python-multipart>=0.0.6
pydantic>=2.0.0
pyyaml>=6.0
tensorboard>=2.13.0
matplotlib>=3.7.0
soundfile>=0.12.0
einops>=0.6.0
tqdm>=4.65.0
transformers>=4.30.0
accelerate>=0.20.0
```

**1.3 Download pretrained vocoder**
```bash
# Download HiFi-GAN V1
wget https://drive.google.com/uc?id=1-eEYTB5Av9jNql0WGBlRoi-WH2J7bp5Y
unzip generator_v1 -d pretrained/hifigan/
```

### Phase 2: Data Preprocessing (Days 2-4)

**2.1 Install phonemizer**
```bash
# Install espeak-ng
sudo apt-get install espeak-ng

# Test phonemization
echo "Hello world" | phonemize -l en-us
echo "નમસ્તે" | phonemize -l gu
```

**2.2 Preprocessing scripts**
- `src/preprocessing/audio_processor.py`: Audio → mel
- `src/preprocessing/text_processor.py`: Text → phonemes
- `src/preprocessing/prepare_data.py`: Main preprocessing script

**2.3 Run preprocessing**
```bash
# English
python src/preprocessing/prepare_data.py \
  --language english \
  --raw_dir data/english/raw \
  --output_dir data/english/processed

# Gujarati
python src/preprocessing/prepare_data.py \
  --language gujarati \
  --raw_dir data/gujarati/raw \
  --output_dir data/gujarati/processed
```

### Phase 3: Model Implementation (Days 5-7)

**3.1 Core model files**
- `src/models/text_encoder.py`: Phoneme → features
- `src/models/style_encoder.py`: Audio → speaker embedding
- `src/models/duration_predictor.py`: Features → durations
- `src/models/diffusion_decoder.py`: Diffusion model
- `src/models/vocoder.py`: HiFi-GAN wrapper
- `src/models/styletts2.py`: Complete pipeline

**3.2 Training utilities**
- `src/training/trainer.py`: Training loop
- `src/training/losses.py`: Loss functions
- `src/preprocessing/dataset.py`: PyTorch Dataset

### Phase 4: Training (Days 8-20)

**4.1 Train English model**
```bash
python src/training/train.py \
  --config configs/english_config.yaml \
  --output_dir checkpoints/english \
  --num_gpus 1
```
- Expected time: 80-100 hours on A100
- Monitor: tensorboard --logdir logs/english

**4.2 Train Gujarati model**
```bash
python src/training/train.py \
  --config configs/gujarati_config.yaml \
  --output_dir checkpoints/gujarati \
  --num_gpus 1
```
- Expected time: 60-80 hours on A100

### Phase 5: API Server (Days 21-22)

**5.1 API implementation (api_server.py)**
```python
from fastapi import FastAPI, UploadFile, Query
from src.models.styletts2 import StyleTTS2
import torch

app = FastAPI()

# Load models
english_model = StyleTTS2.load_checkpoint('checkpoints/english/best.pt')
gujarati_model = StyleTTS2.load_checkpoint('checkpoints/gujarati/best.pt')

MODELS = {
    'english': english_model,
    'gujarati': gujarati_model
}

@app.get("/Get_Inference")
async def get_inference(
    text: str = Query(...),
    lang: str = Query(...),
    speaker_wav: UploadFile = File(...)
):
    # Select model (fallback to english)
    model = MODELS.get(lang, MODELS['english'])

    # Extract speaker embedding
    wav_data = await speaker_wav.read()
    speaker_emb = model.extract_speaker_embedding(wav_data)

    # Generate audio
    audio = model.synthesize(text, speaker_emb)

    # Return WAV
    return StreamingResponse(audio_to_wav_bytes(audio))
```

**5.2 Test locally**
```bash
python api_server.py
# Test at http://localhost:7860/docs
```

### Phase 6: Deployment (Days 23-24)

**6.1 Huggingface Spaces**
- Create app.py with Gradio interface
- Push to HF Spaces
- Configure secrets (if needed)

**6.2 Test production API**
```bash
curl -X GET "https://your-space.hf.space/Get_Inference" \
  -F "text=Hello world" \
  -F "lang=english" \
  -F "speaker_wav=@reference.wav"
```

---

## 5. FILE-BY-FILE CODE STRUCTURE

### 5.1 src/models/text_encoder.py
```python
class PhonemeEmbedding(nn.Module):
    """Phoneme to embedding"""

class PositionalEncoding(nn.Module):
    """Sinusoidal position encoding"""

class TransformerEncoderLayer(nn.Module):
    """Single transformer layer"""

class PhonemeEncoder(nn.Module):
    """Complete phoneme encoder"""
    def __init__(self, vocab_size, embedding_dim, hidden_dim,
                 num_layers, num_heads, dropout):
        # Stack of transformer layers

    def forward(self, phoneme_ids, phoneme_lengths):
        # phoneme_ids: [batch, max_len]
        # Returns: [batch, max_len, hidden_dim]
```

### 5.2 src/models/style_encoder.py
```python
class ReferenceEncoder(nn.Module):
    """Extract speaker embedding from mel-spectrogram"""
    def __init__(self, mel_channels, ref_enc_filters,
                 ref_enc_gru_size, style_dim):
        self.convs = nn.ModuleList([
            # 6 Conv2D layers
        ])
        self.gru = nn.GRU(...)
        self.projection = nn.Linear(ref_enc_gru_size, style_dim)

    def forward(self, mel):
        # mel: [batch, mel_len, mel_channels]
        # Returns: [batch, style_dim]
```

### 5.3 src/models/duration_predictor.py
```python
class DurationPredictor(nn.Module):
    """Predict phoneme durations"""
    def __init__(self, hidden_dim, num_layers, dropout):
        self.layers = nn.Sequential([
            # 3-layer MLP
        ])

    def forward(self, phoneme_features):
        # Returns: [batch, phoneme_len] (durations)
```

### 5.4 src/models/diffusion_decoder.py
```python
class DiffusionDecoder(nn.Module):
    """DDPM for mel-spectrogram generation"""
    def __init__(self, mel_channels, hidden_dim, num_layers,
                 diffusion_steps, beta_start, beta_end):
        self.timestep_embedding = ...
        self.style_projection = ...
        self.unet = UNetDecoder(...)

    def forward(self, noisy_mel, phoneme_features, style_emb, timestep):
        # Returns: predicted_noise

    @torch.no_grad()
    def sample(self, phoneme_features, style_emb, num_steps=50):
        # DDIM sampling
        # Returns: generated mel
```

### 5.5 src/models/styletts2.py
```python
class StyleTTS2(nn.Module):
    """Complete StyleTTS2 model"""
    def __init__(self, config):
        self.text_encoder = PhonemeEncoder(...)
        self.style_encoder = ReferenceEncoder(...)
        self.duration_predictor = DurationPredictor(...)
        self.diffusion = DiffusionDecoder(...)

    def forward(self, phoneme_ids, mel_target, ref_mel, durations=None):
        # Training forward pass
        # Returns: losses

    @torch.no_grad()
    def synthesize(self, text, ref_audio):
        # Inference
        # 1. Text → phonemes
        # 2. Phonemes → features
        # 3. Ref audio → style embedding
        # 4. Predict durations
        # 5. Upsample features by duration
        # 6. Diffusion sampling → mel
        # Returns: mel-spectrogram
```

### 5.6 src/training/train.py
```python
def main():
    # 1. Load config
    config = load_yaml(args.config)

    # 2. Setup distributed training
    accelerator = Accelerator(mixed_precision='fp16')

    # 3. Create dataset and dataloader
    dataset = TTSDataset(config)
    dataloader = DataLoader(dataset, ...)

    # 4. Initialize model
    model = StyleTTS2(config)

    # 5. Optimizer and scheduler
    optimizer = AdamW(model.parameters(), ...)
    scheduler = NoamLR(optimizer, ...)

    # 6. Training loop
    for step in range(max_steps):
        batch = next(dataloader)

        # Forward
        losses = model(batch)
        loss = losses['total']

        # Backward
        accelerator.backward(loss)
        optimizer.step()
        scheduler.step()

        # Logging
        if step % log_interval == 0:
            log_metrics(losses)

        # Checkpointing
        if step % save_interval == 0:
            save_checkpoint(model, optimizer, step)
```

---

## 6. TRAINING COMMANDS

### 6.1 Setup on Colab/GCP
```bash
# Clone repo
git clone https://huggingface.co/your-username/styletts2-bilingual
cd styletts2-bilingual

# Install dependencies
pip install -r requirements.txt

# Download data
# (Upload SYSPIN data to Google Drive, mount and copy)

# Run preprocessing
bash scripts/preprocess_all.sh
```

### 6.2 Training Commands
```bash
# English (in tmux/screen session)
accelerate launch --mixed_precision fp16 \
  src/training/train.py \
  --config configs/english_config.yaml

# Gujarati (after English completes)
accelerate launch --mixed_precision fp16 \
  src/training/train.py \
  --config configs/gujarati_config.yaml
```

### 6.3 Monitoring
```bash
# TensorBoard
tensorboard --logdir logs/ --port 6006

# Watch GPU
watch -n 1 nvidia-smi
```

---

## 7. EVALUATION PLAN

### 7.1 Automatic Metrics
```python
# scripts/evaluate.py
from src.utils.metrics import compute_metrics

# Load test set
test_data = load_test_set()

# Generate audio for all test samples
for sample in test_data:
    generated = model.synthesize(sample['text'], sample['ref_audio'])
    metrics = compute_metrics(generated, sample['target'])

# Report
print(f"MCD: {metrics['mcd']:.2f}")
print(f"Speaker Similarity: {metrics['similarity']:.3f}")
print(f"WER: {metrics['wer']:.2f}%")
```

### 7.2 Subjective Evaluation
- Generate 50 samples (25 English, 25 Gujarati)
- Different reference speakers
- Ask 10 evaluators to rate (1-5) on:
  - Naturalness
  - Speaker similarity
  - Intelligibility
- Compute MOS scores

---

## 8. DEPLOYMENT CHECKLIST

- [ ] Models trained and validated
- [ ] API server tested locally
- [ ] Huggingface repo created
- [ ] All code pushed to repo
- [ ] Pretrained vocoder included
- [ ] requirements.txt complete
- [ ] README.md with usage instructions
- [ ] API documentation (Swagger UI)
- [ ] Model checkpoints uploaded
- [ ] Test audio samples included
- [ ] Deployment on HF Spaces
- [ ] Public API URL tested
- [ ] Rate limiting configured
- [ ] Error handling tested

---

## 9. POTENTIAL ISSUES & SOLUTIONS

### Issue 1: Single-speaker training data
**Problem:** Hard to learn voice cloning with 1 speaker per language
**Solution:**
- Heavy data augmentation (pitch, speed, noise)
- Use domain as pseudo-speaker
- Fine-tune style encoder later with multi-speaker data

### Issue 2: Gujarati phonemization
**Problem:** espeak-ng may not be accurate for Gujarati
**Solution:**
- Test espeak-ng quality
- If poor, create custom G2P rules
- Or use character-level as fallback

### Issue 3: Long training time
**Problem:** 100+ hours per language
**Solution:**
- Use mixed precision (FP16)
- Gradient accumulation if needed
- Multi-GPU if available
- Start with English, parallelize later

### Issue 4: Inference speed too slow
**Problem:** Diffusion needs 50 steps
**Solution:**
- Use DDIM (faster sampling)
- Reduce to 20-30 steps
- Or switch to distilled model later

### Issue 5: Out of memory
**Problem:** A100 40GB may not be enough
**Solution:**
- Reduce batch size
- Use gradient checkpointing
- Reduce model size (layers/hidden_dim)

---

## 10. TIMELINE (REALISTIC)

**Week 1: Setup & Preprocessing**
- Day 1: Project setup, dependencies
- Day 2-3: Audio preprocessing
- Day 4: Text preprocessing & phonemization
- Day 5: Dataset creation & validation
- Day 6-7: Small-scale training test

**Week 2: Implementation**
- Day 8-9: Model implementation
- Day 10-11: Training pipeline
- Day 12-13: Debug and fix issues
- Day 14: Integration testing

**Week 3-4: Training English**
- Day 15-21: English model training (80-100 hrs)
- Day 22: Evaluation and validation

**Week 5: Training Gujarati**
- Day 23-28: Gujarati model training (60-80 hrs)
- Day 29: Evaluation

**Week 6: Deployment**
- Day 30-31: API server implementation
- Day 32: Testing and bug fixes
- Day 33-34: Huggingface deployment
- Day 35: Final testing and documentation

**TOTAL: ~5-6 weeks**

---

## 11. SUCCESS CRITERIA

### Minimum Viable Product (MVP)
- [ ] English model generates intelligible speech
- [ ] Gujarati model generates intelligible speech
- [ ] API accepts speaker_wav and returns audio
- [ ] Deployed on Huggingface Spaces
- [ ] Basic voice similarity (>0.5 cosine similarity)

### Target Quality
- [ ] MOS > 3.5 for both languages
- [ ] Speaker similarity > 0.7
- [ ] WER < 15%
- [ ] Inference < 5s per sentence
- [ ] Handles unseen speakers reasonably

### Stretch Goals
- [ ] MOS > 4.0
- [ ] Real-time inference (< 1s)
- [ ] Multi-speaker fine-tuning
- [ ] Cross-lingual voice cloning (English voice → Gujarati)

---

## 12. QUICK REFERENCE

### Key Hyperparameters
- Learning rate: 1e-4
- Batch size: 16 (A100)
- Training steps: 500k
- Warmup steps: 4k
- Diffusion steps: 1000 (training), 50 (inference)
- Gradient clip: 1.0
- Weight decay: 0.01

### Important Paths
- English data: `data/english/processed/`
- Gujarati data: `data/gujarati/processed/`
- English checkpoint: `checkpoints/english/best.pt`
- Gujarati checkpoint: `checkpoints/gujarati/best.pt`
- Vocoder: `pretrained/hifigan/generator_v1`
- API: `api_server.py`

### Common Commands
```bash
# Preprocess
python src/preprocessing/prepare_data.py --language english

# Train
accelerate launch src/training/train.py --config configs/english_config.yaml

# Inference
python src/inference/synthesize.py \
  --text "Hello world" \
  --ref_audio reference.wav \
  --checkpoint checkpoints/english/best.pt \
  --output output.wav

# Start API
python api_server.py

# Deploy
git push hf main
```

---

## 13. QUICK START FOR TOMORROW MORNING ☀️

**👉 READ THIS FIRST WHEN YOU START TOMORROW**

### What We Did Tonight (Dec 2 Evening):
✅ Explored the complete dataset (English + Gujarati)
✅ Found all 25,158 English + 7,834 Gujarati audio files
✅ Discovered actual format: 44.1kHz (not 48kHz!)
✅ Identified text normalization issues
✅ Created comprehensive design in SUMMARY.md
✅ Ready to start implementation

### 5 Questions to Decide First Thing Tomorrow:

1. **Sample Rate:** 22.05kHz or 24kHz? → Recommend 22.05kHz
2. **Text Normalization:** Full, partial, or none? → Recommend full
3. **Phonemization:** Test espeak-ng for both languages
4. **Gujarati Numbers:** {100}{એકસો} → Keep verbal only?
5. **Domain Embeddings:** Use or skip? → Recommend use

### Action Plan for Tomorrow:

**Morning (3 hours):**
```bash
# 1. Open SUMMARY.md and make decisions (30 min)
# 2. Test phonemization (15 min)
   echo "Hello world" | phonemize -l en-us
   echo "નમસ્તે" | phonemize -l gu

# 3. Create project structure (30 min)
   mkdir -p styletts2_tts/{src,configs,checkpoints,pretrained}
   # ... (see Section 4.1 for full structure)

# 4. Install dependencies (1 hour)
   pip install -r requirements.txt
   # Download HiFi-GAN vocoder

# 5. Set up configs (30 min)
   # Create english_config.yaml
   # Create gujarati_config.yaml
```

**Afternoon (4 hours):**
```bash
# Start implementing preprocessing scripts
# Test on 10 samples first
# Then run full preprocessing overnight
```

### Files in This Directory:
- ✅ `SUMMARY.md` ← YOU ARE HERE (complete blueprint)
- ✅ `data/english/` ← 25,158 audio files + JSON
- ✅ `data/gujarati/` ← 7,834 audio files + JSON
- 📝 `api_server.py` ← Old API (will replace)
- 📋 Next: Create `styletts2_tts/` directory

### Key Findings to Remember:
- 🔴 Audio is 44.1kHz, NOT 48kHz
- 🟡 Text has mixed case and abbreviations
- 🟢 Gujarati has special {number}{verbal} format
- 🔵 Only 1 speaker per language (challenge for voice cloning)
- 🟣 Will use pretrained style encoder to help

### Goal for Tomorrow:
✅ Resolve 5 questions
✅ Complete project setup
✅ Start preprocessing scripts
✅ Test on small data subset

**When you wake up, open this file and start from Section 0.4 (Open Questions)**

---

## END OF SUMMARY

**This document contains all design decisions and implementation details.**
**Dataset explored ✅ | Design complete ✅ | Ready to code ✅**

**Tomorrow: Decide questions → Set up project → Start coding! 🚀**

**Last updated: Dec 2, 2025 @ 11:00 PM**
**Next session: Dec 3, 2025 Morning**
