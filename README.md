# Abhimanyu Yellowsense — Project Portfolio

A collection of AI/ML projects spanning computer vision, document intelligence, speech synthesis, industrial safety, and automotive diagnostics.

---

## Projects

### 1. ABS_DTC_CHECKER
**AI-powered ABS Diagnostic Trouble Code testing system for Stellantis factory operations.**

An interactive demo for testing Anti-lock Braking System (ABS) components using golden signature comparison, real-time anomaly detection with SHAP-based explainability, and multi-role dashboards (Operator, Engineer, Manager).

- **Stack:** React 18, Chart.js, Framer Motion
- **Features:** VIN-based test scenarios, factory integration (MES, SAP, Jira), sensor pattern analysis

---

### 2. AI-Nutrition
**AI-based nutrition analysis system.**

Python-based nutrition analysis using machine learning models.

- **Stack:** Python 3.x

---

### 3. AI_ABS_DTC
**Advanced ABS testing demo with 7 interactive AI modules for Stellantis.**

A full-featured React + TypeScript demo showcasing multiple AI techniques applied to automotive ABS diagnostics.

- **Stack:** React 18, TypeScript, Vite, Zustand, Recharts, Tailwind CSS
- **Modules:**
  - LSTM Gear Sequence Analysis
  - Transformer Multi-Sensor Correlation (12+ sensors)
  - NLP DTC Code Analysis (knowledge graph-based)
  - RL Test Orchestration (37% time reduction)
  - VIN OCR Reader (99.8% accuracy)
  - Compliance & Traceability (blockchain-based)
  - CAN Diagnostics & Calibration

---

### 4. BPCL
**Yellowsense MVP frontend application.**

React-based frontend MVP with data visualization and API integration.

- **Stack:** React 19, Material-UI v7, Recharts, Axios, Vite

---

### 5. BYPASS_SENSOR
**Real-time industrial safety system for detecting sensor bypasses using Fully Homomorphic Encryption (FHE) and ML.**

Monitors 10 industrial safety sensors in real time, detects anomalies on encrypted data (privacy-preserving), and triggers automatic line stops on threat detection.

- **Stack:** FastAPI, TenSEAL (CKKS FHE), scikit-learn (Isolation Forest), SQLite, Socket.io, React, Tailwind CSS
- **Features:** Real-time WebSocket dashboard, incident logging, encrypted ML inference

---

### 6. deepfake_project
**Deepfake detection system using ensemble methods.**

Detects deepfakes in images and videos using an ensemble of deep learning models.

- **Stack:** Python, FastAPI/Flask, OpenCV
- **Features:** Image detection, video detection, ensemble model scoring

---

### 7. etappal_POC
**eTappal Document Classification System POC for Gujarat eSarkar.**

AI-powered bilingual (Gujarati + English) document classification and routing system for government document workflows.

- **Stack:** Gradio, Tesseract OCR (Gujarati + English), PyMuPDF
- **Features:** 5 document categories, smart routing to government officers, 400 DPI processing, 100+ Gujarati keyword classifier

---

### 8. face_liveness
**End-to-end face authentication with passive + active liveness detection.**

Designed for Aadhaar-style biometric authentication. Combines passive (MobileNetV3 + LSTM) and active (blink/mouth challenge) liveness detection.

- **Stack:** Python, FastAPI, MobileNetV3, TSM, MediaPipe, MTCNN, ONNX, PyTorch
- **Features:** EAR-based blink detection, multi-model format support, dummy model for testing

---

### 9. IDP_GOV_MAIN
**Intelligent Document Processing system for Indian government documents.**

Extracts structured data from 14 types of government certificates using a hybrid pipeline of OCR + rule-based extraction + local LLM validation.

- **Stack:** Flask, Surya OCR, Tesseract, Ollama (Mistral 7B), OpenCV, PyMuPDF, SQLAlchemy
- **Supported Documents:** DOB, Experience, Age Relaxation, Professional Registration, ST/OBC/SC certificates, Education, Name Change, Photo ID, Disability, Matriculation
- **Features:** Confidence scoring, fully local processing (no cloud), JSON + CSV output, REST API + Web UI

---

### 10. SYSPIN
**Bilingual Text-to-Speech system with accent & style transfer (English + Gujarati).**

TTS competition implementation supporting English and Gujarati synthesis with speaker accent transfer and style control (formal, casual, expressive).

- **Stack:** Python, FastAPI, FastPitch, PyTorch (CUDA), SPICOR dataset
- **Features:** REST API (`/synthesize`), domain-specific training, Hugging Face Spaces deployment-ready

---

### 11. SYSPIN_MAIN
**TTS competition implementation — variant/continuation of SYSPIN.**

- **Stack:** PyTorch-based TTS training pipeline

---

### 12. TRACK_A
**Fingerprint quality analysis system using MediaPipe for contactless fingerprint capture.**

Real-time 30 FPS WebSocket-based finger detection and quality scoring for contactless fingerprint authentication.

- **Stack:** Python, FastAPI, OpenCV, MediaPipe, WebSocket
- **Features:** Real-time quality scoring, finger detection, React Native frontend integration

---

### 13. TRACK_D
**Anti-spoofing liveness detection for contactless fingerprint systems.**

Detects presentation attacks (photo, screen replay, video replay, fake finger) using 6 real-time detection methods streamed over WebSocket.

- **Stack:** Python, OpenCV, NumPy, MediaPipe, WebSocket, GCP
- **Features:** 6-method anti-spoofing pipeline, confidence scoring, attack type classification, GCP automated deployment

---

## Tech Overview

| Domain | Technologies |
|---|---|
| Computer Vision | OpenCV, MediaPipe, MTCNN |
| Deep Learning | PyTorch, TensorFlow, MobileNetV3, LSTM, Transformer |
| Backend | FastAPI, Flask, Python |
| Frontend | React, TypeScript, Tailwind CSS, Material-UI |
| OCR | Surya OCR, Tesseract (Gujarati + English) |
| LLM | Ollama (Mistral 7B), local inference |
| Real-time | WebSocket, Socket.io |
| Privacy | TenSEAL (Fully Homomorphic Encryption) |
| Speech | FastPitch TTS, PyTorch |
| Automotive | CAN Diagnostics, ABS DTC, Stellantis MES/SAP integration |
