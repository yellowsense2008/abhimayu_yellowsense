# Quick Start Guide - Bilingual TTS System

## Windows Setup (5 Minutes)

### Step 1: Navigate to Project
```cmd
cd D:\SYSPIN\tts_competition
```

### Step 2: Create Virtual Environment
```cmd
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies
```cmd
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

### Step 4: Verify Installation
```cmd
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA Available:', torch.cuda.is_available())"
```

Expected output:
```
PyTorch: 2.0.0
CUDA Available: True
```

## Training Your First Model (English)

### Step 1: Verify Data Paths

Open `config.yaml` and confirm these paths are correct:
```yaml
english:
  data:
    wav_dir: "E:\\IISc_SPICOR_Data\\IISc_SPICORProject_English_Male_Spk001_HC\\wav"
    metadata_file: "D:\\SYSPIN\\IISc_SPICORProject_English_Male_Spk001_HC_Transcripts.json"
```

### Step 2: Prepare Dataset
```cmd
python -c "from data_loader import SPICORDataLoader, create_train_val_test_split; import yaml; config = yaml.safe_load(open('config.yaml')); loader = SPICORDataLoader({'language': 'english', 'wav_dir': config['english']['data']['wav_dir'], 'metadata_file': config['english']['data']['metadata_file'], 'sample_rate': 22050}); df = loader.get_dataframe(); create_train_val_test_split(df, output_dir='data/english')"
```

### Step 3: Start Training (Quick Test - 10 epochs)
```cmd
python train.py --language english --epochs 10
```

### Step 4: Full Training (Production - 100 epochs)
```cmd
python train.py --language english --epochs 100
```

**Training Time:**
- Test (10 epochs): ~2-3 hours on RTX 3090
- Full (100 epochs): ~50-60 hours on RTX 3090

## Testing the API

### Step 1: Start API Server
```cmd
python api_server.py
```

Wait for:
```
✅ Loaded english model
INFO:     Uvicorn running on http://0.0.0.0:7860
```

### Step 2: Test in Browser

Open: `http://localhost:7860/docs`

You'll see interactive Swagger UI documentation.

### Step 3: Test with curl (PowerShell)

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:7860/synthesize" `
  -ContentType "application/json" `
  -Body '{"text": "Hello world", "language": "english", "speaker_id": 0, "domain_id": 0}'
```

### Step 4: Test Health Endpoint

```powershell
Invoke-RestMethod -Uri "http://localhost:7860/health"
```

## Common Commands Cheat Sheet

| Task | Command |
|------|---------|
| Activate environment | `venv\Scripts\activate` |
| Deactivate environment | `deactivate` |
| Train English model | `python train.py --language english --epochs 100` |
| Train Gujarati model | `python train.py --language gujarati --epochs 100` |
| Start API server | `python api_server.py` |
| Test inference | `python inference.py` |
| Check GPU | `python -c "import torch; print(torch.cuda.is_available())"` |
| View logs | Check console output |

## Project File Overview

| File | Purpose |
|------|---------|
| `config.yaml` | All configuration (paths, hyperparameters) |
| `requirements.txt` | Python dependencies |
| `data_loader.py` | Load and prepare SPICOR dataset |
| `model.py` | FastPitch neural network architecture |
| `train.py` | Training script |
| `inference.py` | Generate speech from text |
| `api_server.py` | REST API server (FastAPI) |
| `README.md` | Complete documentation |

## Next Steps

1. ✅ **Train English Model** (priority)
   - Start with 10 epochs for testing
   - Then train full 100 epochs
   - Expected: 50-60 hours on RTX 3090

2. ✅ **Train Gujarati Model**
   - Update Gujarati paths in `config.yaml`
   - Run `python train.py --language gujarati --epochs 100`
   - Expected: 30 hours on RTX 3090

3. ✅ **Deploy to Huggingface Spaces**
   - Push code to Huggingface
   - Get public API URL
   - Test from anywhere

4. ✅ **Create Technical Writeup**
   - Architecture explanation
   - Training methodology
   - Results and evaluation
   - Submit as PDF

## Troubleshooting

### Error: "No module named 'torch'"
**Solution:**
```cmd
venv\Scripts\activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Error: "CUDA out of memory"
**Solution:** Edit `config.yaml`:
```yaml
training:
  batch_size: 16  # Reduce from 32 to 16 or 8
```

### Error: "Cannot find JSON file"
**Solution:** Check path in `config.yaml`:
```yaml
metadata_file: "D:\\SYSPIN\\IISc_SPICORProject_English_Male_Spk001_HC_Transcripts.json"
```
Note: Use double backslashes (`\\`)

### Training is slow
**Solution:** Verify GPU is being used:
```cmd
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0))"
```

## Getting Help

- Check `README.md` for detailed documentation
- Visit `/docs` endpoint for API documentation
- Check console logs for error messages
- Verify all paths use double backslashes in `config.yaml`

---

**Ready to start?**

```cmd
cd D:\SYSPIN\tts_competition
venv\Scripts\activate
python train.py --language english --epochs 10
```

Good luck! 🚀
