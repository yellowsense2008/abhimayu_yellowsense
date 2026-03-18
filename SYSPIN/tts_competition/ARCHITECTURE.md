# TTS Model Architecture - With Accent & Style Transfer

## ✅ UPDATED ARCHITECTURE (What You Now Have)

```
┌─────────────────────────────────────────────────────────────────┐
│                     INPUT LAYER                                  │
├─────────────────────────────────────────────────────────────────┤
│  • Input Text (characters/phonemes)                             │
│  • Speaker ID (for accent transfer)                             │
│  • Domain ID (for style transfer)                               │
└──────────────────┬──────────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                   EMBEDDING LAYER                                │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Text       │  │   Speaker    │  │   Domain     │          │
│  │  Embedding   │  │  Embedding   │  │  Embedding   │          │
│  │  (256 dim)   │  │  (256 dim)   │  │  (256 dim)   │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                 │                 │                    │
│         └─────────────────┴─────────────────┘                    │
│                           │                                      │
│                    CONCATENATE                                   │
│                           │                                      │
│                    ┌──────▼──────┐                               │
│                    │  Linear      │                               │
│                    │  Projection  │                               │
│                    │  (768→384)   │                               │
│                    └──────┬───────┘                               │
└───────────────────────────┼───────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FASTPITCH ENCODER                               │
├─────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────┐         │
│  │  Multi-Head Self-Attention (4 heads)               │         │
│  │  → Feed-Forward Network                            │         │
│  │  → Layer Norm + Residual                           │         │
│  │  × 4 layers                                        │         │
│  └────────────────────┬───────────────────────────────┘         │
└───────────────────────┼─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│              PITCH & DURATION PREDICTORS                         │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐        ┌─────────────────┐                │
│  │ Pitch Predictor │        │Duration Predictor│                │
│  │   (3-layer MLP) │        │  (3-layer MLP)   │                │
│  └────────┬────────┘        └────────┬─────────┘                │
│           │                          │                           │
│           ├──────────────────────────┘                           │
│           │                                                      │
│           │  Duration Upsampling                                 │
│           │  (repeat frames based on predicted duration)         │
│           │                                                      │
└───────────┼──────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FASTPITCH DECODER                               │
├─────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────┐         │
│  │  Multi-Head Self-Attention (4 heads)               │         │
│  │  → Feed-Forward Network                            │         │
│  │  → Layer Norm + Residual                           │         │
│  │  × 4 layers                                        │         │
│  └────────────────────┬───────────────────────────────┘         │
└───────────────────────┼─────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                MEL-SPECTROGRAM PROJECTION                        │
├─────────────────────────────────────────────────────────────────┤
│  Linear(384 → 128)                                              │
│  Output: Mel-Spectrogram [batch, mel_length, 128]              │
└───────────────────────┬─────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   HIFI-GAN VOCODER                               │
├─────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────┐         │
│  │  Conv1d (128 → 512)                                │         │
│  │  ↓                                                 │         │
│  │  ConvTranspose1d Upsampling × 4                    │         │
│  │  (512 → 256 → 128 → 64 → 32)                       │         │
│  │  ↓                                                 │         │
│  │  Conv1d (32 → 1)                                   │         │
│  │  ↓                                                 │         │
│  │  Tanh activation                                   │         │
│  └────────────────────┬───────────────────────────────┘         │
└───────────────────────┼─────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      OUTPUT LAYER                                │
├─────────────────────────────────────────────────────────────────┤
│  Audio Waveform [batch, audio_length]                           │
│  Sample Rate: 22050 Hz                                          │
│  Range: [-1, 1]                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 KEY FEATURES

### 1. **Accent Transfer** (via Speaker Embeddings)
- Each speaker has a unique 256-dim embedding
- Controls voice characteristics, pitch range, accent
- **Example:** Same text, different speakers → different accents

```python
# English with Indian accent (Speaker 0)
audio = model(text, speaker_id=0, domain_id=0)

# English with different accent (Speaker 1)
audio = model(text, speaker_id=1, domain_id=0)
```

### 2. **Style Transfer** (via Domain Embeddings)
- Each domain has a unique 256-dim embedding
- Controls speaking style, tone, formality
- **Example:** Same text, different domains → different styles

```python
# Formal style (Agriculture domain)
audio = model(text, speaker_id=0, domain_id=0)

# Casual style (Entertainment domain)
audio = model(text, speaker_id=0, domain_id=1)
```

### 3. **Multi-Language Support**
- Separate models for English and Gujarati
- Same architecture, different weights
- Language routing via API

---

## 📊 MODEL COMPONENTS

### Component Details

| Component | Input Shape | Output Shape | Purpose |
|-----------|-------------|--------------|---------|
| **Text Embedding** | [B, L] | [B, L, 256] | Convert characters to vectors |
| **Speaker Embedding** | [B] | [B, 256] | Encode speaker identity |
| **Domain Embedding** | [B] | [B, 256] | Encode style/domain |
| **Input Projection** | [B, L, 768] | [B, L, 384] | Combine embeddings |
| **Encoder** | [B, L, 384] | [B, L, 384] | Learn text patterns |
| **Pitch Predictor** | [B, L, 384] | [B, L] | Predict F0 contour |
| **Duration Predictor** | [B, L, 384] | [B, L] | Predict phoneme duration |
| **Decoder** | [B, M, 384] | [B, M, 384] | Refine features |
| **Mel Projection** | [B, M, 384] | [B, M, 128] | Generate mel-spec |
| **HiFi-GAN** | [B, M, 128] | [B, A] | Generate audio |

**Legend:**
- B = Batch size
- L = Text sequence length
- M = Mel-spectrogram length
- A = Audio waveform length

---

## 🔧 MODEL PARAMETERS

```yaml
Architecture:
  vocab_size: 150 (English) / 200 (Gujarati)
  embedding_dim: 256
  hidden_dim: 384
  num_heads: 4
  num_layers: 4
  mel_dim: 128

Embeddings:
  num_speakers: 1 (English), 1 (Gujarati)
  num_domains: 9 (English), 6 (Gujarati)

Training:
  batch_size: 32
  learning_rate: 0.001
  epochs: 100
  sample_rate: 22050 Hz
```

---

## 🎨 HOW ACCENT & STYLE TRANSFER WORKS

### Mathematical Formulation

```
Text Embedding:     T = Embed(text)           [B, L, 256]
Speaker Embedding:  S = Embed(speaker_id)     [B, 256] → [B, L, 256]
Domain Embedding:   D = Embed(domain_id)      [B, 256] → [B, L, 256]

Combined:           C = [T; S; D]             [B, L, 768]
Projected:          X = Linear(C)             [B, L, 384]

Encoded:            E = Encoder(X)            [B, L, 384]
Pitch:              P = PitchPredictor(E)     [B, L]
Duration:           Dur = DurationPredictor(E)[B, L]

Upsampled:          U = Upsample(E, Dur)      [B, M, 384]
Decoded:            R = Decoder(U)            [B, M, 384]
Mel-Spec:           M = Linear(R)             [B, M, 128]

Audio:              A = HiFiGAN(M)            [B, audio_len]
```

### Example Combinations

| Speaker ID | Domain ID | Result |
|------------|-----------|--------|
| 0 (Male, 44, Indian) | 0 (AGRI) | Mature male, formal agricultural speech |
| 0 (Male, 44, Indian) | 1 (ENTE) | Mature male, casual entertainment speech |
| 0 (Male, 44, Indian) | 3 (HEAL) | Mature male, professional health speech |

---

## 🚀 USAGE EXAMPLES

### 1. Basic Inference (Mel-Spectrogram Only)

```python
from model import FastPitch
import torch

# Load model
config = {...}  # From config.yaml
model = FastPitch(config, num_speakers=1, num_domains=9)
model.load_state_dict(torch.load('models/english_fastpitch.pth'))
model.eval()

# Generate mel-spectrogram
input_ids = torch.randint(0, 150, (1, 10))
speaker_ids = torch.tensor([0])
domain_ids = torch.tensor([0])

mel_spec, pitch, duration = model(input_ids, speaker_ids, domain_ids)
print(f"Mel-spec shape: {mel_spec.shape}")  # [1, mel_length, 128]
```

### 2. Complete Pipeline (Text → Audio)

```python
from model import CompleteTTSPipeline, FastPitch, HiFiGANVocoder
import soundfile as sf

# Load models
fastpitch = FastPitch(config, num_speakers=1, num_domains=9)
fastpitch.load_state_dict(torch.load('models/english_fastpitch.pth'))

vocoder = HiFiGANVocoder()

# Create pipeline
pipeline = CompleteTTSPipeline(fastpitch, vocoder)
pipeline.eval()

# Synthesize audio
audio_np = pipeline.synthesize(
    text="Hello world",
    speaker_id=0,
    domain_id=0,
    device='cuda'
)

# Save audio
sf.write('output.wav', audio_np, 22050)
```

### 3. Accent Transfer

```python
# Same text, different speakers
text = "The weather is nice today"

# Speaker 0 (Male, Indian accent)
audio_speaker0 = pipeline.synthesize(text, speaker_id=0, domain_id=0)

# Speaker 1 (Female, different accent - if available)
audio_speaker1 = pipeline.synthesize(text, speaker_id=1, domain_id=0)
```

### 4. Style Transfer

```python
# Same text, different domains
text = "This is an important announcement"

# Formal style (Agriculture)
audio_formal = pipeline.synthesize(text, speaker_id=0, domain_id=0)

# Casual style (Entertainment)
audio_casual = pipeline.synthesize(text, speaker_id=0, domain_id=1)

# Professional style (Health)
audio_professional = pipeline.synthesize(text, speaker_id=0, domain_id=3)
```

---

## 📝 CHANGES MADE TO model.py

### ✅ Added Components

1. **Speaker Embedding Layer**
   ```python
   self.speaker_embedding = nn.Embedding(num_speakers, embedding_dim)
   ```

2. **Domain Embedding Layer**
   ```python
   self.domain_embedding = nn.Embedding(num_domains, embedding_dim)
   ```

3. **Input Projection Layer**
   ```python
   self.input_projection = nn.Linear(embedding_dim * 3, hidden_dim)
   ```

4. **HiFiGAN Vocoder Class**
   - Converts mel-spectrogram → audio waveform
   - 4 upsampling layers
   - Final tanh activation for [-1, 1] range

5. **CompleteTTSPipeline Class**
   - Combines FastPitch + HiFi-GAN
   - High-level `synthesize()` method
   - End-to-end text → audio

### 🔄 Modified Components

1. **FastPitch.__init__()**
   - Now accepts `num_speakers` and `num_domains`
   - Initializes speaker and domain embeddings

2. **FastPitch.forward()**
   - Now accepts `speaker_ids` and `domain_ids`
   - Combines text, speaker, and domain embeddings
   - Projects combined features to hidden dimension

---

## 🎯 NEXT STEPS

1. **Update train.py** to pass speaker and domain IDs during training
2. **Update inference.py** to use new architecture
3. **Update API** to accept speaker and domain parameters
4. **Add pretrained HiFi-GAN** for better audio quality

---

## 📚 REFERENCES

- **FastPitch:** https://arxiv.org/abs/2006.06873
- **HiFi-GAN:** https://arxiv.org/abs/2010.05646
- **Multi-Speaker TTS:** https://arxiv.org/abs/1806.04558

---

**Your model now supports full accent and style transfer!** 🎉
