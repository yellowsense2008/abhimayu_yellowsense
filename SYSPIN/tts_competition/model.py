"""
FastPitch TTS Model
Predicts pitch and duration for natural speech synthesis
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


class CharacterEmbedding(nn.Module):
    """Character-level embedding"""
    def __init__(self, vocab_size, embedding_dim):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim)

    def forward(self, input_ids):
        return self.embedding(input_ids)


class PositionalEncoding(nn.Module):
    """Positional encoding for sequence position"""
    def __init__(self, embedding_dim, max_len=5000):
        super().__init__()

        pe = torch.zeros(max_len, embedding_dim)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, embedding_dim, 2).float() *
                            (-torch.tensor(10000.0).log() / embedding_dim))

        pe[:, 0::2] = torch.sin(position * div_term)
        if embedding_dim % 2 == 1:
            pe[:, 1::2] = torch.cos(position * div_term[:-1])
        else:
            pe[:, 1::2] = torch.cos(position * div_term)

        self.register_buffer('pe', pe.unsqueeze(0))

    def forward(self, x):
        return x + self.pe[:, :x.size(1), :]


class FastPitchEncoder(nn.Module):
    """FastPitch Encoder"""
    def __init__(self, hidden_dim, num_layers=4, num_heads=4, dropout=0.1):
        super().__init__()

        self.layers = nn.ModuleList([
            nn.TransformerEncoderLayer(
                d_model=hidden_dim,
                nhead=num_heads,
                dim_feedforward=hidden_dim*4,
                dropout=dropout,
                batch_first=True
            )
            for _ in range(num_layers)
        ])

    def forward(self, x):
        for layer in self.layers:
            x = layer(x)
        return x


class PitchPredictor(nn.Module):
    """Pitch prediction network"""
    def __init__(self, hidden_dim):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, 1)
        )

    def forward(self, x):
        return self.network(x)


class DurationPredictor(nn.Module):
    """Duration prediction network"""
    def __init__(self, hidden_dim):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_dim, 1)
        )

    def forward(self, x):
        durations = self.network(x)
        return torch.relu(durations) + 1  # Ensure positive durations


class FastPitch(nn.Module):
    """
    Complete FastPitch model for TTS with Accent & Style Transfer

    Architecture:
        Input Text + Speaker ID + Domain ID →
        Text Encoder + [Speaker Embedding + Style Embedding] →
        FastPitch Decoder → Mel-Spectrogram
    """
    def __init__(self, config, num_speakers=1, num_domains=9):
        super().__init__()

        self.config = config
        self.num_speakers = num_speakers
        self.num_domains = num_domains

        # Text embeddings
        self.char_embedding = CharacterEmbedding(
            config['vocab_size'],
            config['embedding_dim']
        )
        self.positional_encoding = PositionalEncoding(config['embedding_dim'])

        # ============================================================
        # ACCENT TRANSFER: Speaker embeddings
        # ============================================================
        self.speaker_embedding = nn.Embedding(
            num_speakers,
            config['embedding_dim']
        )

        # ============================================================
        # STYLE TRANSFER: Domain/style embeddings
        # ============================================================
        self.domain_embedding = nn.Embedding(
            num_domains,
            config['embedding_dim']
        )

        # Projection to combine text + speaker + domain
        self.input_projection = nn.Linear(
            config['embedding_dim'] * 3,  # text + speaker + domain
            config['hidden_dim']
        )

        # Main encoder
        self.encoder = FastPitchEncoder(
            hidden_dim=config['hidden_dim'],
            num_layers=config['num_layers'],
            num_heads=config['num_heads'],
            dropout=config['dropout']
        )

        # Pitch and duration predictors
        self.pitch_predictor = PitchPredictor(config['hidden_dim'])
        self.duration_predictor = DurationPredictor(config['hidden_dim'])

        # Decoder
        self.decoder = FastPitchEncoder(
            hidden_dim=config['hidden_dim'],
            num_layers=config['num_layers'],
            num_heads=config['num_heads'],
            dropout=config['dropout']
        )

        # Mel-spectrogram projection
        self.mel_projection = nn.Linear(config['hidden_dim'], config['mel_dim'])

    def forward(self, input_ids, speaker_ids=None, domain_ids=None, input_lengths=None):
        """
        Forward pass with accent and style transfer

        Args:
            input_ids: [batch_size, seq_length] - Character/phoneme IDs
            speaker_ids: [batch_size] - Speaker IDs for accent transfer
            domain_ids: [batch_size] - Domain IDs for style transfer
            input_lengths: [batch_size] - Sequence lengths (optional)

        Returns:
            mel_spec: [batch_size, mel_length, mel_dim]
            pitch: [batch_size, seq_length]
            duration: [batch_size, seq_length]
        """
        batch_size, seq_length = input_ids.shape

        # Default speaker and domain if not provided
        if speaker_ids is None:
            speaker_ids = torch.zeros(batch_size, dtype=torch.long, device=input_ids.device)
        if domain_ids is None:
            domain_ids = torch.zeros(batch_size, dtype=torch.long, device=input_ids.device)

        # ============================================================
        # 1. Text Embedding
        # ============================================================
        text_emb = self.char_embedding(input_ids)  # [B, L, emb_dim]
        text_emb = self.positional_encoding(text_emb)

        # ============================================================
        # 2. Speaker Embedding (for ACCENT TRANSFER)
        # ============================================================
        speaker_emb = self.speaker_embedding(speaker_ids)  # [B, emb_dim]
        speaker_emb = speaker_emb.unsqueeze(1).expand(-1, seq_length, -1)  # [B, L, emb_dim]

        # ============================================================
        # 3. Domain Embedding (for STYLE TRANSFER)
        # ============================================================
        domain_emb = self.domain_embedding(domain_ids)  # [B, emb_dim]
        domain_emb = domain_emb.unsqueeze(1).expand(-1, seq_length, -1)  # [B, L, emb_dim]

        # ============================================================
        # 4. Combine: Text + Speaker + Domain
        # ============================================================
        combined = torch.cat([text_emb, speaker_emb, domain_emb], dim=-1)  # [B, L, emb_dim*3]
        x = self.input_projection(combined)  # [B, L, hidden_dim]

        # ============================================================
        # 5. Encode with Transformer
        # ============================================================
        encoded = self.encoder(x)

        # ============================================================
        # 6. Predict Pitch and Duration
        # ============================================================
        pitch = self.pitch_predictor(encoded).squeeze(-1)
        duration = self.duration_predictor(encoded).squeeze(-1)

        # ============================================================
        # 7. Upsample based on Duration
        # ============================================================
        upsampled = self.upsample(encoded, duration.round().long())

        # ============================================================
        # 8. Decode to Mel-Spectrogram
        # ============================================================
        decoded = self.decoder(upsampled)
        mel_spec = self.mel_projection(decoded)

        return mel_spec, pitch, duration

    def upsample(self, x, durations):
        """Upsample x by repeating based on durations"""
        upsampled_list = []
        for i in range(x.shape[0]):
            upsampled_seq = []
            for j in range(x.shape[1]):
                duration = max(1, int(durations[i, j].item()))
                upsampled_seq.append(x[i, j].unsqueeze(0).repeat(duration, 1))
            upsampled_list.append(torch.cat(upsampled_seq, dim=0))

        # Pad to same length
        max_len = max(u.shape[0] for u in upsampled_list)
        padded = []
        for u in upsampled_list:
            if u.shape[0] < max_len:
                pad = torch.zeros(max_len - u.shape[0], u.shape[1], device=u.device)
                u = torch.cat([u, pad], dim=0)
            padded.append(u)

        return torch.stack(padded)


# ============================================================
# VOCODER: HiFi-GAN (Mel-Spectrogram → Audio)
# ============================================================

class HiFiGANVocoder(nn.Module):
    """
    HiFi-GAN Neural Vocoder
    Converts mel-spectrogram to audio waveform

    For production: Use pretrained HiFi-GAN from NVIDIA
    https://github.com/NVIDIA/HiFi-GAN
    """
    def __init__(self, mel_channels=128, sampling_rate=22050):
        super().__init__()
        self.mel_channels = mel_channels
        self.sampling_rate = sampling_rate

        # Simplified architecture (use pretrained for production)
        self.conv_pre = nn.Conv1d(mel_channels, 512, 7, 1, padding=3)

        # Upsampling layers
        self.ups = nn.ModuleList([
            nn.ConvTranspose1d(512, 256, 16, 8, padding=4),
            nn.ConvTranspose1d(256, 128, 16, 8, padding=4),
            nn.ConvTranspose1d(128, 64, 4, 2, padding=1),
            nn.ConvTranspose1d(64, 32, 4, 2, padding=1),
        ])

        # Final projection to waveform
        self.conv_post = nn.Conv1d(32, 1, 7, 1, padding=3)

    def forward(self, mel):
        """
        Convert mel-spectrogram to audio

        Args:
            mel: [batch_size, mel_length, mel_channels]

        Returns:
            audio: [batch_size, audio_length] waveform
        """
        # Transpose to [B, C, L] for Conv1d
        x = mel.transpose(1, 2)  # [B, mel_channels, mel_length]

        # Pre-conv
        x = self.conv_pre(x)
        x = F.leaky_relu(x, 0.1)

        # Upsample
        for up in self.ups:
            x = F.leaky_relu(x, 0.1)
            x = up(x)

        # Final conv
        x = self.conv_post(x)
        audio = torch.tanh(x)  # [-1, 1] range

        # Remove channel dimension
        audio = audio.squeeze(1)  # [B, audio_length]

        return audio

    @staticmethod
    def load_pretrained(checkpoint_path):
        """
        Load pretrained HiFi-GAN model

        For production, use:
        https://github.com/jik876/hifi-gan
        """
        # TODO: Implement pretrained model loading
        print("⚠️  Using simplified vocoder. For production, use pretrained HiFi-GAN.")
        return HiFiGANVocoder()


# ============================================================
# COMPLETE TTS PIPELINE
# ============================================================

class CompleteTTSPipeline(nn.Module):
    """
    Complete TTS Pipeline: Text → Audio

    Architecture:
        Input Text + Speaker ID + Domain ID →
        FastPitch (→ Mel-Spectrogram) →
        HiFi-GAN (→ Audio Waveform)
    """
    def __init__(self, fastpitch_model, vocoder=None):
        super().__init__()
        self.fastpitch = fastpitch_model
        self.vocoder = vocoder if vocoder else HiFiGANVocoder()

    def forward(self, input_ids, speaker_ids=None, domain_ids=None):
        """
        Generate audio from text

        Args:
            input_ids: [batch_size, seq_length]
            speaker_ids: [batch_size]
            domain_ids: [batch_size]

        Returns:
            audio: [batch_size, audio_length] waveform
            mel_spec: [batch_size, mel_length, mel_dim]
            pitch: [batch_size, seq_length]
            duration: [batch_size, seq_length]
        """
        # Generate mel-spectrogram
        mel_spec, pitch, duration = self.fastpitch(
            input_ids,
            speaker_ids=speaker_ids,
            domain_ids=domain_ids
        )

        # Convert to audio
        audio = self.vocoder(mel_spec)

        return audio, mel_spec, pitch, duration

    def synthesize(self, text, speaker_id=0, domain_id=0, device='cpu'):
        """
        High-level synthesis method

        Args:
            text: Input text string
            speaker_id: Speaker ID (for accent)
            domain_id: Domain ID (for style)
            device: 'cpu' or 'cuda'

        Returns:
            audio: Audio waveform as numpy array
        """
        # TODO: Add text preprocessing/tokenization
        # For now, assume text is already tokenized
        import torch
        import numpy as np

        self.eval()
        with torch.no_grad():
            # Dummy tokenization (replace with real tokenizer)
            input_ids = torch.randint(0, 100, (1, len(text))).to(device)
            speaker_ids = torch.tensor([speaker_id]).to(device)
            domain_ids = torch.tensor([domain_id]).to(device)

            # Generate audio
            audio, mel_spec, pitch, duration = self.forward(
                input_ids,
                speaker_ids=speaker_ids,
                domain_ids=domain_ids
            )

            # Convert to numpy
            audio_np = audio[0].cpu().numpy()

        return audio_np
