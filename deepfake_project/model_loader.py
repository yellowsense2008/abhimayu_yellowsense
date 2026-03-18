# File: model_loader.py
"""
Model loader utilities for the ensemble deepfake detector.
Provides functions to load three pretrained models (Xception, EfficientNet-B4, DeepFaceLab-like)
and a helper to wrap them into a uniform interface.

Note: certain torch.hub repos or direct weights may need to be downloaded manually if behind firewalls.
"""

import torch
import timm

DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

# -----------------------------
# Model 1: Xception (FaceForensics++ / DFDC style)
# -----------------------------
def load_xception(device=DEVICE):
    try:
        # yandex-research/deepfake-detection provides an xception wrapper on torch.hub
        xception = torch.hub.load('yandex-research/deepfake-detection', 'xception', verbose=False)
        xception.to(device).eval()
        return xception
    except Exception as e:
        print("Warning: failed to load xception via torch.hub:", e)
        return None

# -----------------------------
# Model 2: EfficientNet-B4 (timm)
# -----------------------------
def load_efficientnet_b4(device=DEVICE, weights_path=None):
    # Create model architecture
    model = timm.create_model('tf_efficientnet_b4_ns', pretrained=True)
    # Replace final classifier to output a single logit
    in_feat = model.classifier.in_features if hasattr(model, 'classifier') else model.get_classifier().in_features
    # safe replacement for different timm variants
    try:
        model.classifier = torch.nn.Linear(in_feat, 1)
    except Exception:
        model.fc = torch.nn.Linear(in_feat, 1)

    if weights_path:
        try:
            ckpt = torch.load(weights_path, map_location=device)
            model.load_state_dict(ckpt)
        except Exception as e:
            print("Warning: failed to load EfficientNet weights:", e)

    model.to(device).eval()
    return model

# -----------------------------
# Model 3: DeepFaceLab / small ResNet-like detector
# -----------------------------
def load_deepfacelab_like(device=DEVICE, hub_repo=None):
    # There isn't a single canonical "DeepFaceLab" torch.hub model; many repos provide DFDC-resnet models.
    # Try a couple of common hub sources; if unavailable, return a small resnet provided by timm as fallback.
    try:
        if hub_repo:
            df = torch.hub.load(hub_repo, 'dfdc_resnet', verbose=False)
            df.to(device).eval()
            return df
    except Exception as e:
        print("Info: hub repo load failed:", e)

    # Fallback: lightweight resnet binary classifier (pretrained Imagenet, custom head)
    try:
        m = timm.create_model('resnet34', pretrained=True)
        in_feat = m.get_classifier().in_features if hasattr(m, 'fc') else m.get_classifier().in_features
        m.fc = torch.nn.Linear(in_feat, 1)
        m.to(device).eval()
        return m
    except Exception as e:
        print("Warning: fallback resnet creation failed:", e)
        return None

# -----------------------------
# Unified loader
# -----------------------------
def load_all_models(efficientnet_weights=None, df_hub_repo=None, device=DEVICE):
    x = load_xception(device=device)
    e = load_efficientnet_b4(device=device, weights_path=efficientnet_weights)
    d = load_deepfacelab_like(device=device, hub_repo=df_hub_repo)
    return {
        'xception': x,
        'efficientnet': e,
        'deepfacelab': d,
        'device': device
    }









