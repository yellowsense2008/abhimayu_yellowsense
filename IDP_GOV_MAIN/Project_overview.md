# Document Extraction System - Project Overview

## Executive Summary

This is a comprehensive document processing system designed for extracting structured data from Indian government documents. It uses a hybrid approach combining rule-based extraction with LLM validation to achieve high accuracy while maintaining efficiency.

## System Architecture

### Core Components

1. **Image Preprocessing Module** (`preprocessing.py`)
   - Rotation correction (0°, 90°, 180°, 270°)
   - Deskewing (tilt correction)
   - Denoising (noise removal)
   - Binarization (black & white conversion)
   - Resolution enhancement (1.5x upscaling + sharpening)
   - Border removal
   
2. **OCR Engine** (`ocr_engine.py`)
   - Primary: Surya OCR (supports 90+ languages)
   - Fallback: Tesseract OCR
   - Outputs: Text + bounding boxes + confidence scores
   
3. **Field Extractor** (`field_extractor.py`)
   - Rule-based extraction using regex patterns
   - Document classification based on keywords
   - Confidence scoring for each field
   - Determines if LLM validation is needed
   
4. **LLM Processor** (`llm_processor.py`)
   - Uses local Ollama (Mistral 7B recommended)
   - Validates and corrects extraction results
   - Handles edge cases and ambiguities
   - Only used when confidence is below threshold
   
5. **Flask Web Application** (`app.py`)
   - RESTful API endpoints
   - Web interface for document upload
   - Real-time processing feedback
   - Download results (JSON/CSV)

### Processing Pipeline

```
Input Document (PDF/Image)
         ↓
   Preprocessing
         ↓
    OCR Extraction
         ↓
  Rule-Based Extraction
    (Classification + Fields)
         ↓
    Confidence Check
         ↓
  [If Low] → LLM Validation
         ↓
   Output (JSON + CSV)
```

## Supported Document Types

The system currently supports 14 types of Indian government documents:

1. **DOB Certificate** - Birth certificates with parent information
2. **Experience Certificate** - Employment verification documents
3. **Age Relaxation** - Age concession certificates
4. **Professional Registration** - Professional license certificates
5. **ST Community** - Scheduled Tribe certificates
6. **OBC Community** - Other Backward Class certificates
7. **SC Community** - Scheduled Caste certificates
8. **Education Certificate** - Degree and diploma certificates
9. **Name Change Certificate** - Gazette notifications for name changes
10. **Photo ID** - PAN, Aadhaar, Passport, etc.
11. **Writing Extremity** - Disability certificates for writing
12. **OBC Community (detailed)** - Extended OBC with NCL status
13. **Disability Certificate** - Medical disability certificates
14. **Matriculation Certificate** - 10th standard certificates

Each document type has:
- Defined fields to extract
- Keywords for classification
- Regex patterns for field extraction

## Technical Specifications

### Languages Supported
- English (primary)
- Hindi
- All major Indian languages (through Surya OCR)

### Input Formats
- PDF (single or multi-page)
- JPEG/JPG
- PNG
- BMP
- TIFF

### Output Formats
- JSON (structured data with metadata)
- CSV (tabular format for databases)

### Performance Characteristics

**Speed (on 16GB RAM, CPU-only):**
- Preprocessing: ~2-5 seconds per page
- OCR: ~5-10 seconds per page
- Rule-based extraction: <1 second
- LLM validation: ~10-30 seconds (if needed)
- **Total: ~15-45 seconds per document**

**Accuracy:**
- Rule-based: 70-85% (good quality documents)
- With LLM: 85-95% (all documents)
- Target: 99% (with human review of low-confidence results)

### Resource Requirements

**Minimum:**
- 16GB RAM
- 4 CPU cores
- 10GB disk space

**Recommended:**
- 32GB RAM
- 8 CPU cores
- GPU (optional, for faster OCR)
- 20GB disk space

## Key Features

### 1. Hybrid Approach
Combines the speed of rule-based extraction with the intelligence of LLMs:
- Fast processing for clear, well-structured documents
- LLM validation for complex or unclear cases
- Configurable confidence threshold

### 2. Multilingual Support
Handles documents in multiple languages:
- English and Hindi (primary)
- Regional languages supported by Surya OCR
- Automatic language detection

### 3. Preprocessing Pipeline
Improves OCR accuracy through:
- Automatic rotation detection
- Skew correction
- Noise removal
- Resolution enhancement

### 4. Confidence Scoring
Every extraction has a confidence score:
- Per-field confidence
- Overall document confidence
- Classification confidence
- Helps identify results needing review

### 5. Privacy & Security
All processing is local:
- No cloud services
- No external API calls (except local Ollama)
- Suitable for confidential documents
- Data stays on your machine

### 6. Extensible Design
Easy to add new document types:
- Define fields
- Add keywords
- Create regex patterns
- No code changes needed

### 7. Web Interface
User-friendly interface:
- Drag & drop upload
- Real-time processing status
- Interactive results display
- One-click downloads

## Workflow Example

### User Journey:
1. User uploads a birth certificate (PDF)
2. System converts PDF to image
3. Preprocessing improves image quality
4. OCR extracts text in English and Hindi
5. Rule-based classifier identifies it as "DOB Certificate"
6. Regex patterns extract: name, father's name, mother's name, DOB
7. Confidence is 85% (above threshold)
8. Results returned without LLM (fast)
9. User downloads JSON and CSV files

### Edge Case Journey:
1. User uploads a damaged/poor quality certificate
2. Preprocessing applies heavy noise reduction
3. OCR extracts partial text
4. Rule-based extraction gets 60% confidence
5. System triggers LLM validation
6. LLM corrects and fills missing fields
7. Final confidence: 88%
8. Results returned with "LLM validated" flag

## API Endpoints

### POST /api/upload
Upload a document file.

**Request:** multipart/form-data with 'file'
**Response:** `{success: true, filename: "...", filepath: "..."}`

### POST /api/process
Process an uploaded document.

**Request:** 
```json
{
  "filepath": "uploads/document.pdf",
  "preprocessing": true,
  "use_llm": true
}
```

**Response:**
```json
{
  "success": true,
  "document_type": "DOB Certificate",
  "fields": {...},
  "confidence": 0.92,
  "output_files": {...}
}
```

### GET /api/download/<filename>
Download result files (JSON or CSV).

### GET /api/health
Check system health and component status.

### GET /api/document-types
Get list of supported document types.

## Configuration Options

### Environment Variables (.env)
- `OLLAMA_URL`: Ollama API endpoint
- `OLLAMA_MODEL`: Model to use
- `CONFIDENCE_THRESHOLD`: Threshold for LLM validation
- `OCR_LANGUAGES`: Languages for OCR
- `FLASK_PORT`: Web server port

### Preprocessing Steps
Can be enabled/disabled individually:
- rotation correction
- border removal
- denoising
- resolution enhancement
- deskewing
- binarization

### LLM Settings
- Model selection (Mistral, Llama, Phi, etc.)
- Temperature (0.0-1.0)
- Max tokens
- Timeout duration

## Deployment Scenarios

### Development
```bash
python app.py
```
Access at http://localhost:5000

### Production (Gunicorn)
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker (Future)
```bash
docker build -t doc-extraction .
docker run -p 5000:5000 doc-extraction
```

## Limitations & Future Enhancements

### Current Limitations
- No GPU acceleration (CPU only)
- No batch processing UI
- Single user (no multi-tenancy)
- No result database storage
- No user authentication

### Planned Enhancements
1. GPU support for faster processing
2. Batch processing interface
3. Result history and search
4. User authentication system
5. Document comparison features
6. Auto-training from corrections
7. Mobile app support
8. API rate limiting
9. Webhook support
10. Export to multiple formats

## Best Practices

### For High Accuracy
1. Scan documents at 300 DPI or higher
2. Use good lighting for photos
3. Ensure documents are flat and straight
4. Enable preprocessing
5. Use LLM validation
6. Review low-confidence results

### For Speed
1. Use high-quality scans (skip preprocessing)
2. Disable LLM for batch processing
3. Use smaller models (llama3.2:3b)
4. Increase confidence threshold
5. Process during off-peak hours

### For Reliability
1. Monitor system resources
2. Implement error handling
3. Keep backups of important results
4. Test with sample documents
5. Validate against ground truth

## Maintenance

### Regular Tasks
- Update Ollama models monthly
- Clear temp folder weekly
- Backup outputs regularly
- Monitor disk usage
- Check logs for errors

### Troubleshooting
- Check Ollama is running
- Verify model is downloaded
- Ensure sufficient RAM
- Review preprocessing quality
- Check regex patterns
- Validate OCR output

## Support & Documentation

- README.md - Installation guide
- This file - System overview
- Code comments - Implementation details
- Test scripts - Verification tools
- Example documents - Test cases

## License & Usage

This system is designed for:
- Internal government use
- Document digitization projects
- Automated data entry
- Document verification systems

Not suitable for:
- Real-time processing (<1 second)
- Mobile devices (resource intensive)
- Cloud deployment (local only)
- Handwritten documents (typed/printed only)