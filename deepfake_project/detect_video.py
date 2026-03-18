# File: detect_video.py
"""
Video-level detector: sample frames uniformly, run image-level detection, aggregate.
Usage:
    python detect_video.py /path/to/video.mp4 --frames 16
"""

import sys
import argparse
import cv2
import numpy as np
from PIL import Image

from model_loader import load_all_models
from detect_image import get_mtcnn_and_transform
from ensemble import ensemble_predict


def sample_frame_indices(frame_count, n):
    if frame_count <= 0:
        return []
    if n >= frame_count:
        return list(range(frame_count))
    return np.linspace(0, frame_count-1, n, dtype=int).tolist()


def detect_video(video_path, models_dict, sample_frames=16):
    device = models_dict['device']
    mtcnn, transform = get_mtcnn_and_transform(device)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return {'error': 'cannot_open_video'}
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    indices = sample_frame_indices(frame_count, sample_frames)

    scores = []
    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(rgb)
        face = mtcnn(pil)
        if face is None:
            continue
        face_pil = T.ToPILImage()(face.cpu())
        x = transform(face_pil).unsqueeze(0).to(device)
        res = ensemble_predict(x, models_dict)
        scores.append(res['final_score'])

    cap.release()
    if len(scores) == 0:
        return {'error': 'no_faces_detected'}

    final = float(np.mean(scores))
    return {'final_score': final, 'prediction': 'FAKE' if final > 0.5 else 'REAL', 'per_frame_scores': scores}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('video_path')
    parser.add_argument('--frames', type=int, default=16)
    args = parser.parse_args()

    print('Loading models...')
    models = load_all_models()
    print('Running video detector on', args.video_path)
    out = detect_video(args.video_path, models, sample_frames=args.frames)
    print(out)