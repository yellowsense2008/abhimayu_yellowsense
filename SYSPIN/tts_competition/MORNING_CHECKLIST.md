# Morning Checklist - Dec 3, 2025 ☀️

**Start here! Quick 5-minute read before diving into SUMMARY.md**

---

## ✅ What We Accomplished Yesterday (Dec 2)

1. ✅ Explored complete dataset
   - Found 25,158 English + 7,834 Gujarati audio files
   - All files present and accessible

2. ✅ Discovered critical info
   - Audio is **44.1kHz** (not 48kHz as documented)
   - Text has normalization issues
   - Gujarati has special number format

3. ✅ Created complete design
   - Full StyleTTS2 architecture specified
   - Training strategy planned
   - Deployment plan ready

4. ✅ Ready to start coding
   - All decisions documented in SUMMARY.md
   - Project structure designed
   - Just need to resolve 5 questions

---

## 🎯 Your Mission Today

### Phase 1: Make Decisions (30 minutes)
Open `SUMMARY.md` Section 0.4 and decide:

1. **Q1: Sample Rate**
   - [ ] 22.05kHz ⭐ (recommended)
   - [ ] 24kHz

2. **Q2: Text Normalization**
   - [ ] Full normalization ⭐ (recommended)
   - [ ] Keep as-is
   - [ ] English only

3. **Q3: Phonemization**
   - [ ] Test espeak-ng for both languages
   ```bash
   echo "Hello world" | phonemize -l en-us
   echo "નમસ્તે" | phonemize -l gu
   ```

4. **Q4: Gujarati Numbers**
   - [ ] Keep verbal only ⭐ (recommended)
   - [ ] Keep digit only
   - [ ] Expand both

5. **Q5: Domain Embeddings**
   - [ ] Use domain embeddings ⭐ (recommended)
   - [ ] Skip them
   - [ ] Train with, inference without

**Action:** Update SUMMARY.md Section 0.4 with your final decisions ✍️

---

### Phase 2: Project Setup (2 hours)

```bash
# 1. Create directory structure
mkdir -p styletts2_tts/{src,configs,checkpoints,pretrained,logs}
mkdir -p styletts2_tts/src/{models,preprocessing,training,utils}
mkdir -p styletts2_tts/data/{english,gujarati}

# 2. Create requirements.txt
cd styletts2_tts
# (Copy from SUMMARY.md Section 4)

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download HiFi-GAN vocoder
# (Instructions in SUMMARY.md Section 4.1)

# 5. Create config files
# Create configs/english_config.yaml
# Create configs/gujarati_config.yaml
```

---

### Phase 3: Start Preprocessing (Afternoon)

```bash
# Implement these files:
# 1. src/preprocessing/audio_processor.py
# 2. src/preprocessing/text_processor.py
# 3. src/preprocessing/prepare_data.py

# Test on 10 samples first
python src/preprocessing/prepare_data.py --language english --max_samples 10

# If successful, run full preprocessing overnight
```

---

## 📁 Files Reference

| File | Status | Purpose |
|------|--------|---------|
| `SUMMARY.md` | ✅ Complete | Full design blueprint (1200+ lines) |
| `MORNING_CHECKLIST.md` | ✅ You're here | Quick start guide |
| `data/english/` | ✅ Has data | 25,158 audio files + JSON |
| `data/gujarati/` | ✅ Has data | 7,834 audio files + JSON |
| `styletts2_tts/` | 📝 Create today | New project directory |

---

## 🎯 Success Criteria for Today

By end of day, you should have:
- ✅ All 5 questions decided
- ✅ Project structure created
- ✅ Dependencies installed
- ✅ Configs written
- ✅ Preprocessing scripts implemented
- ✅ Successfully processed 10 test samples

**If you achieve this, you're on track! 🚀**

---

## 🆘 If You Get Stuck

1. **Check SUMMARY.md** - Section with detailed info:
   - Architecture: Section 1
   - Data specs: Section 2
   - Training: Section 3
   - Implementation: Section 4-6

2. **Key reminders:**
   - Audio is 44.1kHz (not 48kHz)
   - We're using phoneme-based encoding
   - Train from scratch (no pretrained text encoder)
   - Pretrained HiFi-GAN vocoder
   - Two separate models (English + Gujarati)

3. **Common issues:**
   - Phonemizer not working? Install espeak-ng first
   - Out of memory? Reduce batch size
   - Unicode errors? Always use UTF-8 encoding

---

## 📋 Quick Commands

```bash
# Navigate to project
cd D:\SYSPIN\tts_competition

# Open summary
cat SUMMARY.md | less

# Count audio files
find data/english/wav -name "*.wav" | wc -l
find data/gujarati/wav -name "*.wav" | wc -l

# Test phonemization
echo "Hello world" | phonemize -l en-us

# Check GPU
nvidia-smi
```

---

## 💡 Pro Tips

1. **Work in small iterations**
   - Test with 10 samples first
   - Then 100 samples
   - Then full dataset

2. **Save checkpoints often**
   - Git commit after each milestone
   - Keep backups of working code

3. **Monitor progress**
   - Use tqdm for progress bars
   - Log everything to tensorboard
   - Check GPU usage regularly

4. **Ask questions early**
   - If something is unclear, clarify before coding
   - Better to discuss now than debug later

---

## 🎬 Ready? Let's Go!

**Step 1:** Make a coffee ☕
**Step 2:** Open SUMMARY.md Section 0.4
**Step 3:** Make your 5 decisions
**Step 4:** Start Phase 1 (Setup)

**You got this! 💪**

---

**Current Time:** Dec 2, 2025 @ 11:00 PM
**Next Action:** Wake up → Read this → Open SUMMARY.md → Start!
**Estimated Time:** 6-8 hours for full day's work
**Expected Result:** Project set up + preprocessing started

Good night! See you in the morning! 😴
