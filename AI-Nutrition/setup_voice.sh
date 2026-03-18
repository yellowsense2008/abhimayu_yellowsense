#!/bin/bash

echo "=========================================="
echo "🎤 NourishAI Voice Assistant Setup"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0.32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Found Python $python_version"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Error installing dependencies"
    exit 1
fi
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "${YELLOW}⚠️  IMPORTANT: Edit .env file and add your API keys${NC}"
    echo ""
    echo "You need:"
    echo "  1. Gemini API Key from https://makersuite.google.com/app/apikey"
    echo "  2. Google Cloud credentials JSON"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

# Check if Google credentials exist
if [ ! -f "google_credentials.json" ]; then
    echo "${YELLOW}⚠️  google_credentials.json not found${NC}"
    echo ""
    echo "Download from Google Cloud Console:"
    echo "  1. Go to https://console.cloud.google.com"
    echo "  2. IAM & Admin → Service Accounts"
    echo "  3. Create service account with TTS/STT roles"
    echo "  4. Download JSON and save as google_credentials.json"
    echo ""
else
    echo "✅ google_credentials.json found"
    echo ""
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p audio_cache
echo "✅ Directories created"
echo ""

# Check if conversation logs exist
if [ ! -f "conversation_logs.csv" ]; then
    echo "📄 Creating conversation_logs.csv..."
    echo "conversation_id,beneficiary_id,beneficiary_name,timestamp,role,message_text,message_audio_url,language,mode,extracted_data" > conversation_logs.csv
    echo "✅ conversation_logs.csv created"
else
    echo "✅ conversation_logs.csv already exists"
fi
echo ""

# Final checks
echo "=========================================="
echo "🔍 Setup Status"
echo "=========================================="
echo ""

all_good=true

if [ -f ".env" ]; then
    if grep -q "your_gemini_api_key_here" .env; then
        echo "${RED}❌ .env needs your Gemini API key${NC}"
        all_good=false
    else
        echo "${GREEN}✅ .env configured${NC}"
    fi
else
    echo "${RED}❌ .env file missing${NC}"
    all_good=false
fi

if [ -f "google_credentials.json" ]; then
    echo "${GREEN}✅ Google credentials found${NC}"
else
    echo "${RED}❌ google_credentials.json missing${NC}"
    all_good=false
fi

if [ -f "beneficiary_data.csv" ]; then
    echo "${GREEN}✅ Beneficiary data found${NC}"
else
    echo "${YELLOW}⚠️  beneficiary_data.csv missing (will need to generate)${NC}"
fi

echo ""
echo "=========================================="

if [ "$all_good" = true ]; then
    echo "${GREEN}🎉 Setup complete! You can now run:${NC}"
    echo ""
    echo "  Terminal 1: python backend_voice.py"
    echo "  Terminal 2: streamlit run dashboard_voice.py"
    echo ""
    echo "Then open: http://localhost:8501"
else
    echo "${YELLOW}⚠️  Setup incomplete. Please:"
    echo ""
    echo "  1. Add Gemini API key to .env"
    echo "  2. Download google_credentials.json"
    echo "  3. Run this script again"
    echo ""
    echo "See VOICE_SETUP.md for detailed instructions"
fi

echo "=========================================="
