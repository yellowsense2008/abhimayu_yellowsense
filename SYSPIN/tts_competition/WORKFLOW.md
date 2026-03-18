# Complete TTS Project Workflow - Windows Guide

## 🎯 PROJECT OVERVIEW

**Bilingual Text-to-Speech System (English + Gujarati)**
- Separate FastPitch models for each language
- Single FastAPI REST API
- Support for accent & style transfer
- Deployment ready for Huggingface Spaces

---

## 🚀 COMPLETE WORKFLOW (STEP BY STEP)

### **PHASE 1: SETUP (30 minutes)**

#### Step 1.1: Navigate to project
```cmd
cd D:\SYSPIN\tts_competition
```

#### Step 1.2: Setup environment (Automated)
```cmd
setup.bat
```

**OR Manual Setup:**
```cmd
python -m venv venv
venv\Scripts\activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

#### Step 1.3: Verify Installation
```cmd
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA:', torch.cuda.is_available())"
```

Expected output:
```
PyTorch: 2.0.0
CUDA: True
```

#### Step 1.4: Update config.yaml
Edit `config.yaml` and verify/update these paths:
```yaml
english:
  data:
    wav_dir: "E:\\IISc_SPICOR_Data\\IISc_SPICORProject_English_Male_Spk001_HC\\wav"
    metadata_file: "D:\\SYSPIN\\IISc_SPICORProject_English_Male_Spk001_HC_Transcripts.json"

gujarati:
  data:
    wav_dir: "path\\to\\your\\gujarati\\wav\\files"
    metadata_file: "path\\to\\your\\gujarati\\Transcripts.json"
```

**IMPORTANT:** Use double backslashes (`\\`) in Windows paths!

---

### **PHASE 2: DATA PREPARATION (2 hours)**

#### Step 2.1: Load English Metadata

Create and run `prepare_data.py`:

```python
# prepare_data.py
from data_loader import SPICORDataLoader, create_train_val_test_split
import yaml

# Load config
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Load English dataset
print("\n📂 Loading English dataset...")
loader = SPICORDataLoader({
    'language': 'english',
    'wav_dir': config['english']['data']['wav_dir'],
    'metadata_file': config['english']['data']['metadata_file'],
    'sample_rate': 22050
})

# Get dataframe
df = loader.get_dataframe()
print(f"✅ Loaded {len(df)} samples")

# Create splits
print("\n📊 Creating train/val/test splits...")
train_df, val_df, test_df = create_train_val_test_split(
    df,
    train_ratio=0.85,
    val_ratio=0.10,
    test_ratio=0.05,
    output_dir='data/english'
)

print("\n✅ English data preparation complete!")
```

Run it:
```cmd
python prepare_data.py
```

#### Step 2.2: Preprocess English Audio (Optional but Recommended)

Create `run_preprocessing.py`:

```python
# run_preprocessing.py
from preprocessor import DatasetPreprocessor
import pandas as pd

# Load metadata
print("Loading English training metadata...")
train_df = pd.read_csv('data/english/train_metadata.csv')

# Create preprocessor
preprocessor = DatasetPreprocessor(
    language='english',
    metadata_df=train_df,
    output_dir='data/english_preprocessed',
    target_sample_rate=22050
)

# Process dataset (start with 100 samples for testing)
print("\nPreprocessing audio files...")
processed_df = preprocessor.preprocess_dataset(max_samples=100)

# Save processed metadata
if len(processed_df) > 0:
    preprocessor.save_processed_metadata('data/english_preprocessed/train_metadata.csv')
    print("\n✅ Preprocessing complete!")
else:
    print("❌ No samples processed!")
```

Run it:
```cmd
python run_preprocessing.py
```

**What this does:**
- Resamples audio from 48kHz → 22.05kHz
- Removes leading/trailing silence
- Normalizes audio amplitude
- Cleans text (removes special characters)
- Validates data quality

---

### **PHASE 3: TRAINING (48+ hours)**

#### Step 3.1: Quick Test Training (10 epochs, ~2-3 hours)

```cmd
python train.py --language english --epochs 10
```

This verifies everything works before committing to full training.

#### Step 3.2: Full English Model Training (100 epochs, 50-60 hours)

```cmd
python train.py --language english --epochs 100
```

**Expected output:**
```
================================================================================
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
   Loss: 2.4532

   Epoch 2/100
   Loss: 2.1234
   ...
```

**Training Time Estimates:**
- RTX 3090: ~50-60 hours
- A100: ~36-48 hours

**Monitor Training:**
```cmd
# In another terminal, monitor GPU usage:
nvidia-smi -l 1
```

#### Step 3.3: Train Gujarati Model (After English is done)

Update `config.yaml` with Gujarati data paths, then:

```cmd
python train.py --language gujarati --epochs 100
```

**Training time:** ~24-30 hours

---

### **PHASE 4: TESTING (1 hour)**

#### Step 4.1: Test Inference

```cmd
python inference.py
```

#### Step 4.2: Generate Custom Speech

Create `test_synthesis.py`:

```python
# test_synthesis.py
from inference import synthesize_speech

# Test English
print("Testing English synthesis...")
mel_spec = synthesize_speech(
    text="Hello world, this is a test of the English text-to-speech system.",
    language='english',
    speaker_id=0,
    domain_id=0
)

# Test different domains
domains = {
    0: "Agriculture",
    1: "Entertainment",
    2: "Food",
    3: "Health",
    4: "Library"
}

for domain_id, domain_name in domains.items():
    print(f"\nTesting domain: {domain_name}")
    mel_spec = synthesize_speech(
        text=f"This is a test in the {domain_name} domain.",
        language='english',
        speaker_id=0,
        domain_id=domain_id
    )

print("\n✅ All tests complete!")
```

Run it:
```cmd
python test_synthesis.py
```

---

### **PHASE 5: API DEPLOYMENT (1 hour)**

#### Step 5.1: Start API Server

```cmd
python api_server.py
```

Expected output:
```
✅ Loaded english model
✅ Loaded gujarati model
INFO:     Uvicorn running on http://0.0.0.0:7860 (Press CTRL+C to quit)
```

#### Step 5.2: Test API (In PowerShell)

```powershell
# Open PowerShell and run:
.\test_api.ps1
```

This will test all API endpoints automatically.

**OR test manually:**

```powershell
# Health check
Invoke-RestMethod -Uri "http://localhost:7860/health"

# Synthesize English
$body = @{
    text = "Hello world"
    language = "english"
    speaker_id = 0
    domain_id = 0
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "http://localhost:7860/synthesize" `
  -ContentType "application/json" -Body $body
```

#### Step 5.3: Interactive API Documentation

Open browser:
```
http://localhost:7860/docs
```

This provides Swagger UI for interactive testing.

---

### **PHASE 6: HUGGINGFACE DEPLOYMENT (30 minutes)**

#### Step 6.1: Create app.py for Huggingface Spaces

```python
# app.py
import gradio as gr
import requests
from api_server import app
import uvicorn
import threading

# Start FastAPI in background
def start_api():
    uvicorn.run(app, host="0.0.0.0", port=7860)

api_thread = threading.Thread(target=start_api, daemon=True)
api_thread.start()

# Gradio interface
def synthesize_speech(text, language, speaker_id, domain_id):
    try:
        response = requests.post(
            "http://localhost:7860/synthesize",
            json={
                "text": text,
                "language": language,
                "speaker_id": int(speaker_id),
                "domain_id": int(domain_id)
            }
        )
        return response.json()
    except Exception as e:
        return {"error": str(e)}

# Create Gradio UI
demo = gr.Interface(
    fn=synthesize_speech,
    inputs=[
        gr.Textbox(label="Text", placeholder="Enter text to synthesize"),
        gr.Dropdown(["english", "gujarati"], label="Language", value="english"),
        gr.Number(label="Speaker ID", value=0),
        gr.Number(label="Domain ID", value=0)
    ],
    outputs=gr.JSON(label="Response"),
    title="Bilingual TTS: English + Gujarati",
    description="Text-to-Speech with Accent & Style Transfer"
)

if __name__ == "__main__":
    demo.launch(server_port=7860)
```

#### Step 6.2: Initialize Git Repository

```cmd
cd D:\SYSPIN\tts_competition
git init
git add .
git commit -m "Initial commit: Bilingual TTS system"
```

#### Step 6.3: Create Huggingface Space

1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Choose:
   - Name: `tts-bilingual-en-gu`
   - License: `CC-BY-4.0`
   - SDK: `Gradio`

#### Step 6.4: Push to Huggingface

```cmd
git remote add origin https://huggingface.co/spaces/YOUR_USERNAME/tts-bilingual-en-gu
git branch -M main
git push -u origin main
```

#### Step 6.5: Get Public API URL

After deployment, your API will be at:
```
https://YOUR_USERNAME-tts-bilingual-en-gu.hf.space
```

---

## 📊 FILE OVERVIEW

| File | Purpose | When to Use |
|------|---------|-------------|
| `config.yaml` | Configuration (paths, hyperparameters) | Edit first before anything |
| `data_loader.py` | Load SPICOR JSON metadata | Phase 2 (data prep) |
| `preprocessor.py` | Audio/text preprocessing | Phase 2 (optional but recommended) |
| `model.py` | FastPitch architecture | Used by train.py |
| `train.py` | Training script | Phase 3 (training) |
| `inference.py` | Generate speech | Phase 4 (testing) |
| `api_server.py` | REST API server | Phase 5 (deployment) |
| `setup.bat` | Automated setup | Phase 1 (setup) |
| `test_api.ps1` | API testing | Phase 5 (testing API) |

---

## ⏱️ TIME ESTIMATES

| Phase | Task | Time |
|-------|------|------|
| 1 | Setup environment | 30 min |
| 2 | Data preparation | 2 hours |
| 3 | Training (English) | 50-60 hours |
| 3 | Training (Gujarati) | 24-30 hours |
| 4 | Testing | 1 hour |
| 5 | API deployment | 1 hour |
| 6 | Huggingface deployment | 30 min |
| **Total** | **~78-94 hours** |

**Note:** Training can run unattended. Total calendar time depends on your GPU.

---

## 🎯 YOUR IMMEDIATE NEXT STEPS

### Right Now (Today):

1. **Run setup.bat** to install dependencies
   ```cmd
   cd D:\SYSPIN\tts_competition
   setup.bat
   ```

2. **Verify data paths** in `config.yaml`
   - Check that English paths are correct
   - Use double backslashes (`\\`)

3. **Prepare data** (creates train/val/test splits)
   ```cmd
   python prepare_data.py
   ```

4. **Start test training** (10 epochs to verify)
   ```cmd
   python train.py --language english --epochs 10
   ```

### After Test Training Succeeds:

5. **Start full training** (leave running for 50-60 hours)
   ```cmd
   python train.py --language english --epochs 100
   ```

6. **While training runs**: Prepare Gujarati data and documentation

### After Training Completes:

7. **Test inference**
8. **Start API server**
9. **Deploy to Huggingface**
10. **Submit!**

---

## 🆘 TROUBLESHOOTING

### "Cannot find JSON file"
**Fix:** Check path in `config.yaml` uses double backslashes:
```yaml
metadata_file: "D:\\SYSPIN\\file.json"  # Correct
metadata_file: "D:\SYSPIN\file.json"    # Wrong
```

### "CUDA out of memory"
**Fix:** Reduce batch size in `config.yaml`:
```yaml
training:
  batch_size: 16  # or 8
```

### "No module named 'torch'"
**Fix:** Activate virtual environment:
```cmd
venv\Scripts\activate
```

### Training is slow
**Fix:** Verify GPU is being used:
```cmd
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0))"
```

---

## ✅ COMPLETION CHECKLIST

- [ ] Environment setup complete
- [ ] Data paths verified in config.yaml
- [ ] English data prepared (train/val/test CSVs exist)
- [ ] Test training (10 epochs) successful
- [ ] Full English training (100 epochs) complete
- [ ] Model file exists: `models/english_fastpitch.pth`
- [ ] Inference working
- [ ] API server running locally
- [ ] API tests passing
- [ ] Code on Huggingface Spaces
- [ ] Public API URL working
- [ ] Documentation complete
- [ ] **SUBMISSION READY!** 🎉

---

**Start with:** `setup.bat` then follow Phase 1-6 in order!

Good luck! 🚀
