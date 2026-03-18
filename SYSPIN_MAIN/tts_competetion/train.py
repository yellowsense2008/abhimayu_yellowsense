"""
StyleTTS2 Training Script for Accent & Style Transfer
Supports multi-lingual (English + Gujarati) training
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import torchaudio
import numpy as np
import json
import yaml
from pathlib import Path
from tqdm import tqdm
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TTSDataset(Dataset):
    """Dataset for multi-lingual TTS with accent/style conditioning"""
    
    def __init__(self, filelist_path, config, training=True):
        self.config = config
        self.training = training
        self.sampling_rate = config['data']['sampling_rate']
        self.max_wav_len = config['data']['max_wav_len']
        
        # Load filelist
        self.data = self._load_filelist(filelist_path)
        
        # Create speaker and language mappings
        self.speaker_map = self._create_speaker_map()
        self.language_map = {'english': 0, 'gujarati': 1}
        
        logger.info(f"Loaded {len(self.data)} samples from {filelist_path}")
    
    def _load_filelist(self, filelist_path):
        """Load filelist: audio_path|transcript|speaker_id|language"""
        data = []
        with open(filelist_path, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('|')
                if len(parts) == 4:
                    data.append({
                        'audio_path': parts[0],
                        'transcript': parts[1],
                        'speaker_id': parts[2],
                        'language': parts[3]
                    })
        return data
    
    def _create_speaker_map(self):
        """Create speaker ID mapping"""
        speakers = list(set([item['speaker_id'] for item in self.data]))
        return {spk: idx for idx, spk in enumerate(sorted(speakers))}
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        
        # Load audio
        audio_path = Path(self.config['paths'].get('data_root', './processed_data')) / item['audio_path']
        audio, sr = torchaudio.load(str(audio_path))
        
        # Resample if necessary
        if sr != self.sampling_rate:
            resampler = torchaudio.transforms.Resample(sr, self.sampling_rate)
            audio = resampler(audio)
        
        # Convert to mono if stereo
        if audio.shape[0] > 1:
            audio = torch.mean(audio, dim=0, keepdim=True)
        
        # Trim or pad audio
        audio = audio.squeeze(0)
        if audio.shape[0] > self.max_wav_len:
            audio = audio[:self.max_wav_len]
        
        # Extract mel spectrogram
        mel = self._get_mel(audio)
        
        # Get embeddings
        speaker_id = self.speaker_map[item['speaker_id']]
        language_id = self.language_map[item['language']]
        
        return {
            'audio': audio,
            'mel': mel,
            'transcript': item['transcript'],
            'speaker_id': speaker_id,
            'language_id': language_id,
            'audio_path': str(audio_path)
        }
    
    def _get_mel(self, audio):
        """Extract mel spectrogram"""
        mel_spec_transform = torchaudio.transforms.MelSpectrogram(
            sample_rate=self.sampling_rate,
            n_fft=self.config['data']['filter_length'],
            hop_length=self.config['data']['hop_length'],
            win_length=self.config['data']['win_length'],
            n_mels=self.config['data']['n_mel_channels'],
            f_min=self.config['data']['mel_fmin'],
            f_max=self.config['data']['mel_fmax']
        )
        
        mel = mel_spec_transform(audio)
        mel = torch.log(torch.clamp(mel, min=1e-5))
        
        return mel


class StyleEncoder(nn.Module):
    """Style encoder for accent/prosody extraction"""
    
    def __init__(self, dim=256, num_layers=3):
        super().__init__()
        
        layers = []
        input_dim = 80  # mel channels
        
        for i in range(num_layers):
            layers.extend([
                nn.Conv1d(input_dim, dim, kernel_size=5, padding=2),
                nn.BatchNorm1d(dim),
                nn.ReLU(),
                nn.Dropout(0.1)
            ])
            input_dim = dim
        
        self.convs = nn.Sequential(*layers)
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.fc = nn.Linear(dim, dim)
    
    def forward(self, mel):
        """
        Args:
            mel: (B, n_mels, T)
        Returns:
            style: (B, dim)
        """
        x = self.convs(mel)
        x = self.pool(x).squeeze(-1)
        style = self.fc(x)
        return style


class AccentTransferModule(nn.Module):
    """Module for accent and style transfer"""
    
    def __init__(self, style_dim=256, accent_dim=128, num_accents=4):
        super().__init__()
        
        self.style_dim = style_dim
        self.accent_dim = accent_dim
        
        # Accent embeddings
        self.accent_embedding = nn.Embedding(num_accents, accent_dim)
        
        # Style to accent transformation
        self.style_to_accent = nn.Sequential(
            nn.Linear(style_dim, style_dim),
            nn.ReLU(),
            nn.Linear(style_dim, accent_dim)
        )
        
        # Accent transfer network
        self.transfer_net = nn.Sequential(
            nn.Linear(style_dim + accent_dim, style_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(style_dim, style_dim)
        )
    
    def forward(self, style, source_accent_id=None, target_accent_id=None):
        """
        Transfer style from source accent to target accent
        
        Args:
            style: (B, style_dim) - source style embedding
            source_accent_id: (B,) - source accent IDs
            target_accent_id: (B,) - target accent IDs
        
        Returns:
            transferred_style: (B, style_dim)
        """
        if target_accent_id is not None:
            # Get target accent embedding
            target_accent_emb = self.accent_embedding(target_accent_id)
            
            # Combine style and target accent
            combined = torch.cat([style, target_accent_emb], dim=-1)
            
            # Transfer to target accent
            transferred_style = self.transfer_net(combined)
            
            return transferred_style
        
        return style


class TrainingLoop:
    """Training loop for StyleTTS2 with accent transfer"""
    
    def __init__(self, config_path):
        # Load config
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Setup device
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        # Create directories
        for path_key in ['checkpoint_dir', 'log_dir', 'result_dir']:
            Path(self.config['paths'][path_key]).mkdir(exist_ok=True, parents=True)
        
        # Initialize models (placeholder - would use actual StyleTTS2 models)
        self.style_encoder = StyleEncoder(
            dim=self.config['model']['style_encoder']['dim'],
            num_layers=self.config['model']['style_encoder']['num_layers']
        ).to(self.device)
        
        self.accent_transfer = AccentTransferModule(
            style_dim=self.config['model']['style_encoder']['dim'],
            accent_dim=self.config['model']['accent_embedding_dim']
        ).to(self.device)
        
        # Initialize dataloaders
        self.train_loader = self._create_dataloader(
            self.config['data']['training_files'], 
            training=True
        )
        self.val_loader = self._create_dataloader(
            self.config['data']['validation_files'],
            training=False
        )
        
        # Initialize optimizer
        self.optimizer = torch.optim.AdamW(
            list(self.style_encoder.parameters()) + list(self.accent_transfer.parameters()),
            lr=self.config['train']['learning_rate'],
            betas=self.config['train']['betas'],
            weight_decay=self.config['train']['weight_decay']
        )
        
        self.step = 0
        self.epoch = 0
    
    def _create_dataloader(self, filelist_path, training=True):
        """Create dataloader"""
        dataset = TTSDataset(filelist_path, self.config, training=training)
        
        return DataLoader(
            dataset,
            batch_size=self.config['train']['batch_size'],
            shuffle=training,
            num_workers=4,
            pin_memory=True,
            drop_last=training
        )
    
    def train_step(self, batch):
        """Single training step"""
        self.style_encoder.train()
        self.accent_transfer.train()
        
        # Move batch to device
        mel = batch['mel'].to(self.device)
        speaker_id = batch['speaker_id'].to(self.device)
        language_id = batch['language_id'].to(self.device)
        
        # Extract style
        style = self.style_encoder(mel)
        
        # Accent transfer (if enabled)
        if self.config['accent_transfer']['enabled']:
            # Random accent transfer during training
            if np.random.random() < self.config['accent_transfer']['style_mixing_prob']:
                # Create random target accent
                target_accent = torch.randint(0, 4, (mel.size(0),)).to(self.device)
                transferred_style = self.accent_transfer(style, target_accent_id=target_accent)
            else:
                transferred_style = style
        else:
            transferred_style = style
        
        # Compute loss (placeholder - would use actual StyleTTS2 losses)
        loss = F.mse_loss(transferred_style, style)  # Simplified
        
        # Backward pass
        self.optimizer.zero_grad()
        loss.backward()
        
        # Gradient clipping
        torch.nn.utils.clip_grad_norm_(
            list(self.style_encoder.parameters()) + list(self.accent_transfer.parameters()),
            self.config['train']['grad_clip_thresh']
        )
        
        self.optimizer.step()
        
        return {'loss': loss.item()}
    
    def train(self):
        """Main training loop"""
        logger.info("Starting training...")
        
        max_steps = self.config['train']['max_steps']
        
        while self.step < max_steps:
            for batch in tqdm(self.train_loader, desc=f"Epoch {self.epoch}"):
                metrics = self.train_step(batch)
                
                # Logging
                if self.step % self.config['train']['log_interval'] == 0:
                    logger.info(f"Step {self.step}: Loss = {metrics['loss']:.4f}")
                
                # Validation
                if self.step % self.config['train']['eval_interval'] == 0:
                    self.validate()
                
                # Save checkpoint
                if self.step % self.config['train']['save_interval'] == 0:
                    self.save_checkpoint()
                
                self.step += 1
                
                if self.step >= max_steps:
                    break
            
            self.epoch += 1
        
        logger.info("Training completed!")
    
    def validate(self):
        """Validation loop"""
        self.style_encoder.eval()
        self.accent_transfer.eval()
        
        val_losses = []
        
        with torch.no_grad():
            for batch in tqdm(self.val_loader, desc="Validation"):
                mel = batch['mel'].to(self.device)
                style = self.style_encoder(mel)
                
                # Compute loss
                loss = F.mse_loss(style, style)  # Placeholder
                val_losses.append(loss.item())
        
        avg_val_loss = np.mean(val_losses)
        logger.info(f"Validation Loss: {avg_val_loss:.4f}")
    
    def save_checkpoint(self):
        """Save model checkpoint"""
        checkpoint_path = Path(self.config['paths']['checkpoint_dir']) / f"checkpoint_step_{self.step}.pt"
        
        torch.save({
            'step': self.step,
            'epoch': self.epoch,
            'style_encoder': self.style_encoder.state_dict(),
            'accent_transfer': self.accent_transfer.state_dict(),
            'optimizer': self.optimizer.state_dict(),
            'config': self.config
        }, checkpoint_path)
        
        logger.info(f"Checkpoint saved: {checkpoint_path}")


def main():
    """Main training function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Train StyleTTS2 for Accent Transfer')
    parser.add_argument('--config', type=str, default='styletts2_config.yaml',
                       help='Path to config file')
    parser.add_argument('--resume', type=str, default=None,
                       help='Path to checkpoint to resume from')
    
    args = parser.parse_args()
    
    # Initialize training
    trainer = TrainingLoop(args.config)
    
    # Resume from checkpoint if provided
    if args.resume:
        checkpoint = torch.load(args.resume)
        trainer.style_encoder.load_state_dict(checkpoint['style_encoder'])
        trainer.accent_transfer.load_state_dict(checkpoint['accent_transfer'])
        trainer.optimizer.load_state_dict(checkpoint['optimizer'])
        trainer.step = checkpoint['step']
        trainer.epoch = checkpoint['epoch']
        logger.info(f"Resumed from checkpoint: {args.resume}")
    
    # Start training
    trainer.train()


if __name__ == "__main__":
    main()