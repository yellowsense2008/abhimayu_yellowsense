# File: detect_image.py
"""
Simple image inference CLI that uses face detection (facenet-pytorch MTCNN)
and the ensemble to produce a prediction for a single image.

Usage:
    python detect_image.py /path/to/image.png

It will attempt to detect the largest face, crop/align via MTCNN and run the ensemble.
"""

import sys
from PIL import Image
import torch
import torchvision.transforms as T
from facenet_pytorch import MTCNN

from model_loader import load_all_models
from ensemble import ensemble_predict


MTcnn = None
TRANSFORM = None

def get_mtcnn_and_transform(device):
    global MTcnn, TRANSFORM
    if MTcnn is None:
        MTcnn = MTCNN(image_size=224, margin=20, keep_all=False, device=device)
    if TRANSFORM is None:
        TRANSFORM = T.Compose([
            T.Resize((224,224)),
            T.ToTensor(),
            T.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
        ])
    return MTcnn, TRANSFORM


def detect_image(path, models_dict):
    device = models_dict['device']
    mtcnn, transform = get_mtcnn_and_transform(device)
    img = Image.open(path).convert('RGB')
    face = mtcnn(img)
    if face is None:
        return {'error': 'no_face_detected'}
    # face is a torch.Tensor (C,H,W) on device
    # normalize & ensure shape (1,C,H,W)
    # If MTCNN returns already-preprocessed tensor, it may not be normalized to ImageNet; we will resize+norm using PIL
    # Simpler: convert the cropped face back to PIL and re-run transform
    face_pil = T.ToPILImage()(face.cpu())
    x = transform(face_pil).unsqueeze(0).to(device)
    return ensemble_predict(x, models_dict)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python detect_image.py /path/to/image')
        sys.exit(1)
    img_path = sys.argv[1]
    print('Loading models...')
    models = load_all_models()
    print('Running detection on', img_path)
    out = detect_image(img_path, models)
    print(out)
