# File: app.py
"""
Simple Streamlit UI for the deepfake ensemble detector.
Run with: streamlit run app.py
"""

import streamlit as st
import tempfile
import os
from pathlib import Path

from model_loader import load_all_models
from detect_image import detect_image
from detect_video import detect_video

st.set_page_config(page_title='Deepfake Detector (Ensemble Prototype)', layout='centered')
st.title('Deepfake Detector — Ensemble Prototype')
st.write('Upload an image or video; the ensemble will output a probability that the media is fake.')

@st.cache_resource
def load_models_cached():
    return load_all_models()

models = load_models_cached()

uploaded = st.file_uploader('Upload image or video', type=['png','jpg','jpeg','mp4','mov','avi'])

if uploaded is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(uploaded.read())
    tfile.flush()
    tmp_path = tfile.name
    ext = Path(tmp_path).suffix.lower()

    if ext in ['.png', '.jpg', '.jpeg']:
        st.image(tmp_path, caption='Uploaded image', use_column_width=True)
        with st.spinner('Running image detector...'):
            out = detect_image(tmp_path, models)
        st.write(out)

    else:
        st.video(tmp_path)
        with st.spinner('Running video detector (sampling frames)...'):
            out = detect_video(tmp_path, models, sample_frames=16)
        st.write(out)

    # cleanup
    try:
        os.unlink(tmp_path)
    except Exception:
        pass

