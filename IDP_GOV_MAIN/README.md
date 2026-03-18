# Document Extraction System

AI-Powered document processing system for Indian government documents using hybrid approach (Rule-based + LLM).

## 🎯 Features

- **Multi-stage Processing Pipeline**
  - Image Preprocessing (Deskew, Denoise, Binarize, etc.)
  - Multilingual OCR using Surya OCR
  - Rule-based field extraction with confidence scoring
  - LLM validation and correction (Ollama + Mistral 7B)

- **14 Document Types Supported**
  1. DOB Certificate
  2. Experience Certificate
  3. Age Relaxation
  4. Professional Registration
  5. ST Community Certificate
  6. OBC Community Certificate
  7. SC Community Certificate
  8. Education Certificate
  9. Name Change Certificate
  10. Photo ID
  11. Writing Extremity
  12. OBC Community (detailed)
  13. Disability Certificate
  14. Matriculation Certificate

- **Input Formats**
  - PDF (single/multi-page)
  - Images (JPG, PNG, BMP, TIFF)

- **Output Formats**
  - JSON (structured data)
  - CSV (tabular format)

## 📋 Requirements

### System Requirements
- **RAM**: 16GB minimum (for LLM)
- **Python**: 3.8 or higher
- **OS**: Linux, Windows, macOS

### Software Dependencies
- Ollama (for local LLM)
- Python packages (see requirements.txt)

## 🚀 Installation

### Step 1: Clone/Download the Project

```bash
cd document-extraction-system
```

### Step 2: Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- OpenCV (image preprocessing)
- Surya OCR (multilingual OCR)
- PyMuPDF (PDF handling)
- Other utilities

### Step 4: Install and Setup Ollama

#### On Linux:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

#### On macOS:
```bash
brew install ollama
```

#### On Windows:
Download from: https://ollama.com/download

### Step 5: Start Ollama Service

```bash
ollama serve
```

Keep this running in a separate terminal.

### Step 6: Download LLM Model

```bash
# Recommended: Mistral 7B (4-bit quantized)
ollama pull mistral:7b-instruct-q4_K_M

# Alternative options:
# ollama pull llama3.2:3b-instruct-q4_K_M    (Lighter, faster)
# ollama pull phi3:mini                       (Smaller model)
```

### Step 7: Verify Installation

```bash
# Test OCR engine
python ocr_engine.py

# Test preprocessing
python preprocessing.py

# Test LLM processor
python llm_processor.py
```

## 🎮 Usage

### Option 1: Web Interface (Recommended)

1. Start the Flask application:
```bash
python app.py
```

2. Open browser and go to:
```
http://localhost:5000
```

3. Upload a document (PDF or image)

4. Configure options:
   - ✅ Apply Image Preprocessing
   - ✅ Use LLM Validation

5. Click "Process Document"

6. Download results (JSON/CSV)

### Option 2: Command Line

```python
from app import doc_processor

# Process a single image
result = doc_processor.process_image(
    'path/to/document.jpg',
    use_preprocessing=True,
    use_llm=True
)

print(result)

# Process a PDF
result = doc_processor.process_pdf(
    'path/to/document.pdf',
    use_preprocessing=True,
    use_llm=True
)

print(result)
```

### Option 3: API Endpoints

```bash
# Upload file
curl -X POST -F "file=@document.jpg" http://localhost:5000/api/upload

# Process document
curl -X POST -H "Content-Type: application/json" \
  -d '{"filepath": "uploads/document.jpg", "preprocessing": true, "use_llm": true}' \
  http://localhost:5000/api/process

# Download results
curl http://localhost:5000/api/download/document.csv -o output.csv
```

## 🏗️ Architecture

```
Document Upload
    ↓
┌─────────────────────────────────────┐
│  STAGE 1: Preprocessing             │
│  - Convert PDF to images            │
│  - Rotation correction              │
│  - Border removal                   │
│  - Denoising                        │
│  - Resolution enhancement           │
│  - Deskewing                        │
│  - Binarization                     │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  STAGE 2: OCR Extraction            │
│  - Surya OCR (multilingual)         │
│  - Text + bounding boxes            │
│  - Confidence scoring               │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│  STAGE 3: Rule-Based Extraction     │
│  - Document classification          │
│  - Regex pattern matching           │
│  - Field extraction                 │
│  - Confidence calculation           │
└─────────────────────────────────────┘
    ↓
    Decision: Confidence < threshold?
    ↓                              ↓
   YES                            NO
    ↓                              ↓
┌─────────────────────┐    Use rule-based results
│  STAGE 4: LLM       │            ↓
│  - Validation       │    ┌─────────────────┐
│  - Correction       │    │  STAGE 5:       │
│  - Classification   │ →  │  Output         │
└─────────────────────┘    │  - JSON         │
                           │  - CSV          │
                           └─────────────────┘
```

## 📁 Project Structure

```
document-extraction-system/
├── app.py                  # Main Flask application
├── preprocessing.py        # Image preprocessing module
├── ocr_engine.py          # Surya OCR wrapper
├── field_extractor.py     # Rule-based extraction
├── llm_processor.py       # Ollama LLM integration
├── document_types.py      # Document definitions & patterns
├── utils.py               # Utility functions
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── templates/
│   └── index.html        # Web interface
│
├── uploads/              # Uploaded files
├── outputs/              # Processed results
└── temp/                 # Temporary files
```

## ⚙️ Configuration

### Adjusting Confidence Threshold

In `field_extractor.py`:
```python
self.confidence_threshold = 0.6  # Send to LLM if below this
```

### Changing LLM Model

In `llm_processor.py`:
```python
model_name = "mistral:7b-instruct-q4_K_M"  # Change to your model
```

### Preprocessing Steps

In `app.py`, modify preprocessing steps:
```python
preprocessor.preprocess(
    image_path,
    steps=['rotate', 'border', 'denoise', 'enhance', 'deskew', 'binarize']
)
```

### OCR Languages

In `ocr_engine.py`:
```python
ocr_engine.extract_text(image, languages=['en', 'hi'])  # Add more languages
```

## 🐛 Troubleshooting

### Issue: "Ollama not available"
**Solution**: Make sure Ollama service is running
```bash
ollama serve
```

### Issue: "Surya OCR import error"
**Solution**: Install Surya OCR
```bash
pip install surya-ocr --break-system-packages
```

### Issue: "Out of memory"
**Solution**: 
1. Use a smaller LLM model (llama3.2:3b)
2. Reduce image resolution in preprocessing
3. Close other applications

### Issue: "LLM too slow"
**Solution**:
1. Use quantized models (q4_K_M variants)
2. Increase confidence threshold to reduce LLM usage
3. Disable LLM validation for batch processing

### Issue: "Low extraction accuracy"
**Solution**:
1. Enable preprocessing
2. Improve document quality (scan at higher DPI)
3. Fine-tune regex patterns in document_types.py
4. Enable LLM validation

## 📊 Performance Tips

1. **For Speed**: 
   - Disable preprocessing for high-quality scans
   - Use smaller LLM models
   - Increase confidence threshold

2. **For Accuracy**:
   - Enable all preprocessing steps
   - Use larger LLM models (if RAM allows)
   - Decrease confidence threshold
   - Scan documents at 300 DPI or higher

3. **For Low RAM Systems**:
   - Use llama3.2:3b or phi3:mini
   - Process documents one at a time
   - Consider using only rule-based extraction

## 🔒 Security Notes

- All processing is done locally (no cloud)
- Files are stored temporarily and can be deleted
- No data is sent to external services
- Suitable for confidential government documents

## 📝 Adding New Document Types

1. Edit `document_types.py`
2. Add new entry to `DOCUMENT_TYPES` dict
3. Define fields, keywords, and regex patterns
4. Restart application

Example:
```python
"New Document Type": {
    "fields": ["field1", "field2"],
    "keywords": ["keyword1", "keyword2"],
    "patterns": {
        "field1": [r"pattern1", r"pattern2"],
        "field2": [r"pattern3"]
    }
}
```

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review logs in console
3. Verify all dependencies are installed
4. Ensure Ollama is running

## 📄 License

This project is for educational and internal use.

## 🙏 Acknowledgments

- Surya OCR for multilingual OCR
- Ollama for local LLM inference
- OpenCV for image processing
- Flask for web framework