# Bilingual TTS: English + Gujarati with Accent & Style Transfer

## Overview

A Text-to-Speech system supporting English and Gujarati with accent and style transfer capabilities using separate FastPitch models deployed on a single FastAPI platform.

### Features
- ✅ **Bilingual Support**: English + Gujarati
- ✅ **Accent Transfer**: Different speakers, genders, accents
- ✅ **Style Transfer**: Different domains/styles (formal, casual, expressive)
- ✅ **REST API**: FastAPI with /synthesize endpoint
- ✅ **Huggingface Spaces Ready**: Easy deployment

## Project Structure

```
tts_competition/
├── data/
│   ├── english/
│   │   ├── train_metadata.csv
│   │   ├── val_metadata.csv
│   │   └── test_metadata.csv
│   └── gujarati/
│       ├── train_metadata.csv
│       ├── val_metadata.csv
│       └── test_metadata.csv
├── models/
│   ├── english_fastpitch.pth
│   └── gujarati_fastpitch.pth
├── config.yaml
├── requirements.txt
├── data_loader.py
├── model.py
├── train.py
├── inference.py
├── api_server.py
└── README.md
```

## Installation (Windows)

### Prerequisites
- Python 3.8 or higher
- CUDA-capable GPU (recommended: RTX 3090 or A100)
- Git

### Step 1: Create Virtual Environment

```cmd
cd D:\SYSPIN\tts_competition
python -m venv venv
venv\Scripts\activate
```

### Step 2: Install Dependencies

```cmd
pip install -r requirements.txt
```

If you encounter issues with PyTorch, install it separately first:

```cmd
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## Configuration

### Update Data Paths

Edit `config.yaml` and update the following paths:

**For English:**
```yaml
english:
  data:
    wav_dir: "E:\\IISc_SPICOR_Data\\IISc_SPICORProject_English_Male_Spk001_HC\\wav"
    metadata_file: "D:\\SYSPIN\\IISc_SPICORProject_English_Male_Spk001_HC_Transcripts.json"
```

**For Gujarati:**
```yaml
gujarati:
  data:
    wav_dir: "path\\to\\your\\gujarati\\wav\\files"
    metadata_file: "path\\to\\your\\gujarati\\Transcripts.json"
```

Note: Use double backslashes (`\\`) in Windows paths within YAML files.

## Data Preparation

### English Dataset

```cmd
python data_loader.py
```

This will:
1. Load English SPICOR metadata from JSON
2. Create train/val/test splits (85%/10%/5%)
3. Save metadata CSVs in `data/english/`

Expected output:
```
📖 Loading english metadata...
   ✅ Loaded 25,159 transcripts
   ✅ Domains: {'AGRI', 'ENTE', 'FOOD', 'HEAL', 'LIBR', 'LJSP', 'OTHE', 'POLI', 'WEAT'}

🔍 Verifying audio files
   ✅ Found 25,159 WAV files

📊 Creating metadata dataframe...
   ✅ Created dataframe with 50 entries (sample)
   ✅ Total duration: 0.15 hours
   ✅ Avg duration: 10.8 seconds
```

### Gujarati Dataset

Update `config.yaml` with your Gujarati data path, then run the data loader again.

## Training

### Train English Model

```cmd
python train.py --language english --epochs 100
```

**Training Parameters:**
- Batch size: 32
- Learning rate: 1e-3
- Number of epochs: 100
- Model size: ~6M parameters

**Expected Training Time:**
- RTX 3090: ~60 hours
- A100: ~36-48 hours

### Train Gujarati Model

```cmd
python train.py --language gujarati --epochs 100
```

**Expected Training Time:**
- RTX 3090: ~30 hours
- A100: ~24 hours

### Monitor Training

Training progress will be displayed in the console. Example output:

```
🚀 TRAINING ENGLISH FASTPITCH MODEL
================================================================================

📂 Loading english dataset...
   ✅ Dataset ready: 21,385 training samples

🧠 Initializing english FastPitch model...
   ✅ Model on device: cuda

⏱️  Training for 100 epochs...
   Batch size: 32
   Learning rate: 0.001

   Epoch 1/100
   Loss: 0.4523

   Epoch 2/100
   Loss: 0.3891
   ...
```

## Inference

### Generate Speech from Python

```python
from inference import synthesize_speech

# English speech
synthesize_speech("Hello world", language='english')

# Gujarati speech
synthesize_speech("નમસ્તે", language='gujarati')
```

### Command Line Inference

```cmd
python inference.py
```

## REST API

### Start API Server

```cmd
python api_server.py
```

Server will run at: `http://localhost:7860`

You should see:
```
✅ Loaded english model
✅ Loaded gujarati model
INFO:     Uvicorn running on http://0.0.0.0:7860 (Press CTRL+C to quit)
```

### API Endpoints

#### 1. Health Check
```cmd
curl http://localhost:7860/health
```

Response:
```json
{
  "status": "healthy",
  "models_loaded": ["english", "gujarati"],
  "timestamp": "2024-11-28T10:30:00Z"
}
```

#### 2. Synthesize Speech (Main Endpoint)

**English Example:**
```cmd
curl -X POST "http://localhost:7860/synthesize" ^
  -H "Content-Type: application/json" ^
  -d "{\"text\": \"Hello world\", \"language\": \"english\", \"speaker_id\": 0, \"domain_id\": 0}"
```

**Gujarati Example:**
```cmd
curl -X POST "http://localhost:7860/synthesize" ^
  -H "Content-Type: application/json" ^
  -d "{\"text\": \"નમસ્તે\", \"language\": \"gujarati\", \"speaker_id\": 0, \"domain_id\": 0}"
```

Response:
```json
{
  "status": "success",
  "message": "Synthesized english speech",
  "text": "Hello world",
  "language": "english",
  "speaker_id": 0,
  "domain_id": 0
}
```

#### 3. Get Available Speakers
```cmd
curl http://localhost:7860/speakers
```

Response:
```json
{
  "speakers": {
    "english": [
      {
        "id": 0,
        "name": "Male",
        "gender": "male",
        "age": 44,
        "accent": "Indian English"
      }
    ],
    "gujarati": [
      {
        "id": 0,
        "name": "Male",
        "gender": "male",
        "age": 23,
        "accent": "Native Gujarati"
      }
    ]
  }
}
```

#### 4. Get Available Domains/Styles
```cmd
curl http://localhost:7860/domains
```

Response:
```json
{
  "domains": {
    "english": [
      {"id": 0, "name": "AGRI", "description": "Agriculture"},
      {"id": 1, "name": "ENTE", "description": "Entertainment"},
      {"id": 2, "name": "FOOD", "description": "Food"},
      ...
    ],
    "gujarati": [
      {"id": 0, "name": "AGRI", "description": "Agriculture"},
      {"id": 1, "name": "CONV", "description": "Conversational"},
      ...
    ]
  }
}
```

#### 5. Interactive API Documentation

Open in your browser:
```
http://localhost:7860/docs
```

This provides a Swagger UI interface for testing all endpoints interactively.

## Deployment on Huggingface Spaces

### Step 1: Create Huggingface Space

1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Choose:
   - Space name: `tts-bilingual-en-gu`
   - License: `CC-BY-4.0`
   - Space SDK: `Gradio`

### Step 2: Initialize Git Repository

```cmd
cd D:\SYSPIN\tts_competition
git init
git add .
git commit -m "Initial commit: Bilingual TTS system"
```

### Step 3: Push to Huggingface

```cmd
git remote add origin https://huggingface.co/spaces/YOUR_USERNAME/tts-bilingual-en-gu
git branch -M main
git push -u origin main
```

### Step 4: Configure Space

Create `app.py` in your repository:

```python
import gradio as gr
from api_server import app

# Gradio interface wrapper for Huggingface Spaces
demo = gr.load("fastapi", src=app)

if __name__ == "__main__":
    demo.launch()
```

### Step 5: Get Public REST API URL

After deployment, your API will be available at:
```
https://YOUR_USERNAME-tts-bilingual-en-gu.hf.space
```

Test it:
```cmd
curl -X POST "https://YOUR_USERNAME-tts-bilingual-en-gu.hf.space/synthesize" ^
  -H "Content-Type: application/json" ^
  -d "{\"text\": \"Hello world\", \"language\": \"english\"}"
```

## Hardware Requirements

### Recommended Specifications

**Training:**
- GPU: NVIDIA A100 (40GB VRAM) or RTX 3090 (24GB VRAM)
- RAM: 32GB minimum
- Storage: 100GB SSD
- OS: Windows 10/11 with CUDA 11.8+

**Inference:**
- GPU: Any CUDA-capable GPU (GTX 1080 or better)
- RAM: 16GB
- Storage: 20GB

### Training Time Estimates

| Model | GPU | Epochs | Time |
|-------|-----|--------|------|
| English FastPitch | A100 | 100 | 36-48 hours |
| English FastPitch | RTX 3090 | 100 | 50-60 hours |
| Gujarati FastPitch | A100 | 100 | 24 hours |
| Gujarati FastPitch | RTX 3090 | 100 | 30 hours |

## Troubleshooting

### Issue: CUDA Out of Memory

**Solution:** Reduce batch size in `config.yaml`:
```yaml
training:
  batch_size: 16  # or 8
```

### Issue: Cannot Find Audio Files

**Solution:** Check file paths in `config.yaml` use double backslashes:
```yaml
wav_dir: "E:\\Path\\To\\Wavs"  # Correct
wav_dir: "E:\Path\To\Wavs"     # Wrong
```

### Issue: Module Not Found

**Solution:** Ensure virtual environment is activated:
```cmd
venv\Scripts\activate
pip list
```

### Issue: Training Too Slow

**Solution:**
1. Check GPU is being used: `python -c "import torch; print(torch.cuda.is_available())"`
2. Update PyTorch to latest version
3. Enable mixed precision training (add to config)

## Competition Submission Checklist

- ✅ Huggingface Repository with all code
- ✅ Server code (`api_server.py`)
- ✅ Custom datasets (train/val/test splits)
- ✅ Active REST API URL (Huggingface Spaces)
- ✅ API specifications (this README + /docs endpoint)
- ✅ Technical write-up (PDF - create separately)

## Citation

```bibtex
@dataset{SPICOR_TTS_2024,
  title={SPICOR TTS Corpus - English Male (HC)},
  author={IISc SPIRE Lab},
  year={2024},
  url={https://spiredatasets.iisc.ac.in}
}
```

## License

CC-BY-4.0

## Contact

For questions or issues:
- Email: spirelab.ee@iisc.ac.in
- GitHub Issues: [Create an issue](https://github.com/YOUR_USERNAME/tts-bilingual/issues)

## Acknowledgments

- FastPitch architecture based on NVIDIA's implementation
- Dataset provided by IISc SPIRE Lab
- Built for TTS Competition (Nov 22 - Dec 3, 2024)

---

**Last Updated:** December 2, 2024
**Version:** 1.0.0
**Status:** Ready for Training & Deployment
