"""
StyleTTS2 Acoustic Decoder
Transformer decoder that generates mel-spectrograms from text and style embeddings
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import math


class DurationPredictor(nn.Module):
    """
    Duration Predictor

    Predicts the duration (number of frames) for each phoneme/character.
    Uses a simple feed-forward network.
    """

    def __init__(self, hidden_dim, num_layers=2, kernel_size=3, dropout=0.1):
        super().__init__()

        self.layers = nn.ModuleList()

        for _ in range(num_layers):
            self.layers.append(
                nn.Sequential(
                    nn.Conv1d(hidden_dim, hidden_dim, kernel_size, padding=kernel_size // 2),
                    nn.LayerNorm(hidden_dim),
                    nn.ReLU(inplace=True),
                    nn.Dropout(dropout)
                )
            )

        self.projection = nn.Linear(hidden_dim, 1)

    def forward(self, x):
        """
        Args:
            x: [batch_size, seq_len, hidden_dim] - Text embeddings

        Returns:
            durations: [batch_size, seq_len] - Predicted durations (log scale)
        """
        # Transpose for Conv1d: [B, hidden_dim, seq_len]
        x = x.transpose(1, 2)

        # Pass through conv layers
        for layer in self.layers:
            x = layer(x)

        # Transpose back: [B, seq_len, hidden_dim]
        x = x.transpose(1, 2)

        # Project to duration
        durations = self.projection(x).squeeze(-1)  # [B, seq_len]

        return durations


class PitchPredictor(nn.Module):
    """
    Pitch Predictor

    Predicts F0 (fundamental frequency) contour for each frame.
    Similar architecture to duration predictor.
    """

    def __init__(self, hidden_dim, num_layers=2, kernel_size=3, dropout=0.1):
        super().__init__()

        self.layers = nn.ModuleList()

        for _ in range(num_layers):
            self.layers.append(
                nn.Sequential(
                    nn.Conv1d(hidden_dim, hidden_dim, kernel_size, padding=kernel_size // 2),
                    nn.LayerNorm(hidden_dim),
                    nn.ReLU(inplace=True),
                    nn.Dropout(dropout)
                )
            )

        self.projection = nn.Linear(hidden_dim, 1)

    def forward(self, x):
        """
        Args:
            x: [batch_size, seq_len, hidden_dim] - Text embeddings

        Returns:
            pitch: [batch_size, seq_len] - Predicted pitch (log F0)
        """
        # Transpose for Conv1d
        x = x.transpose(1, 2)

        # Pass through conv layers
        for layer in self.layers:
            x = layer(x)

        # Transpose back
        x = x.transpose(1, 2)

        # Project to pitch
        pitch = self.projection(x).squeeze(-1)  # [B, seq_len]

        return pitch


class LengthRegulator(nn.Module):
    """
    Length Regulator

    Expands text embeddings according to predicted durations.
    This creates the alignment between text and mel-spectrogram.
    """

    def __init__(self):
        super().__init__()

    def forward(self, x, durations):
        """
        Args:
            x: [batch_size, text_len, hidden_dim] - Text embeddings
            durations: [batch_size, text_len] - Duration for each token

        Returns:
            expanded: [batch_size, mel_len, hidden_dim] - Expanded embeddings
            mel_lens: [batch_size] - Length of each expanded sequence
        """
        batch_size, text_len, hidden_dim = x.size()

        expanded_list = []
        mel_lens = []

        for i in range(batch_size):
            expanded_seq = []
            for j in range(text_len):
                duration = max(1, int(durations[i, j].item()))
                # Repeat embedding 'duration' times
                repeated = x[i, j].unsqueeze(0).repeat(duration, 1)
                expanded_seq.append(repeated)

            expanded_seq = torch.cat(expanded_seq, dim=0)
            expanded_list.append(expanded_seq)
            mel_lens.append(expanded_seq.size(0))

        # Pad to same length
        max_len = max(mel_lens)
        padded_list = []

        for seq in expanded_list:
            if seq.size(0) < max_len:
                padding = torch.zeros(max_len - seq.size(0), hidden_dim, device=x.device)
                seq = torch.cat([seq, padding], dim=0)
            padded_list.append(seq)

        expanded = torch.stack(padded_list)  # [B, mel_len, hidden_dim]
        mel_lens = torch.tensor(mel_lens, device=x.device)

        return expanded, mel_lens


class AcousticDecoder(nn.Module):
    """
    Acoustic Decoder

    Generates mel-spectrograms from text embeddings + style embeddings.
    Includes duration and pitch prediction for natural prosody.
    """

    def __init__(
        self,
        hidden_dim=512,
        style_dim=256,
        mel_dim=128,
        num_layers=6,
        num_heads=8,
        d_ff=2048,
        dropout=0.1
    ):
        """
        Args:
            hidden_dim: Model hidden dimension
            style_dim: Style embedding dimension
            mel_dim: Number of mel filterbanks
            num_layers: Number of transformer decoder layers
            num_heads: Number of attention heads
            d_ff: Feed-forward dimension
            dropout: Dropout rate
        """
        super().__init__()

        self.hidden_dim = hidden_dim
        self.style_dim = style_dim
        self.mel_dim = mel_dim

        # Duration predictor
        self.duration_predictor = DurationPredictor(hidden_dim, dropout=dropout)

        # Pitch predictor
        self.pitch_predictor = PitchPredictor(hidden_dim, dropout=dropout)

        # Pitch embedding
        self.pitch_embedding = nn.Linear(1, hidden_dim)

        # Style projection
        self.style_proj = nn.Linear(style_dim, hidden_dim)

        # Length regulator
        self.length_regulator = LengthRegulator()

        # Transformer decoder layers
        decoder_layer = nn.TransformerDecoderLayer(
            d_model=hidden_dim,
            nhead=num_heads,
            dim_feedforward=d_ff,
            dropout=dropout,
            batch_first=True,
            activation='gelu'
        )
        self.transformer_decoder = nn.TransformerDecoder(decoder_layer, num_layers=num_layers)

        # Mel-spectrogram projection
        self.mel_projection = nn.Linear(hidden_dim, mel_dim)

    def forward(
        self,
        text_embeddings,
        style_embedding,
        durations=None,
        max_len=None
    ):
        """
        Forward pass

        Args:
            text_embeddings: [batch_size, text_len, hidden_dim] - From text encoder
            style_embedding: [batch_size, style_dim] - From style encoder
            durations: [batch_size, text_len] - Ground truth durations (training only)
            max_len: Maximum mel length (for padding)

        Returns:
            mel_outputs: [batch_size, mel_len, mel_dim] - Predicted mel-spectrograms
            duration_pred: [batch_size, text_len] - Predicted durations
            pitch_pred: [batch_size, text_len] - Predicted pitch
        """
        batch_size, text_len, _ = text_embeddings.size()

        # Predict duration and pitch
        duration_pred = self.duration_predictor(text_embeddings)  # [B, text_len]
        pitch_pred = self.pitch_predictor(text_embeddings)  # [B, text_len]

        # Add pitch information to text embeddings
        pitch_emb = self.pitch_embedding(pitch_pred.unsqueeze(-1))  # [B, text_len, hidden_dim]
        text_embeddings = text_embeddings + pitch_emb

        # Use ground truth durations during training, predictions during inference
        if durations is not None:
            use_durations = durations
        else:
            # Convert log durations to actual durations
            use_durations = torch.exp(duration_pred) - 1
            use_durations = torch.clamp(use_durations, min=0)

        # Expand text embeddings according to durations
        expanded_embeddings, mel_lens = self.length_regulator(text_embeddings, use_durations)
        # [B, mel_len, hidden_dim]

        # Add style information
        style_emb = self.style_proj(style_embedding)  # [B, hidden_dim]
        style_emb = style_emb.unsqueeze(1)  # [B, 1, hidden_dim]

        # Use style as memory for transformer decoder
        memory = style_emb.expand(-1, expanded_embeddings.size(1), -1)  # [B, mel_len, hidden_dim]

        # Pass through transformer decoder
        decoder_output = self.transformer_decoder(
            tgt=expanded_embeddings,
            memory=memory
        )  # [B, mel_len, hidden_dim]

        # Project to mel-spectrogram
        mel_outputs = self.mel_projection(decoder_output)  # [B, mel_len, mel_dim]

        return mel_outputs, duration_pred, pitch_pred


# Test the decoder
if __name__ == "__main__":
    print("="*80)
    print("Testing Acoustic Decoder")
    print("="*80)

    batch_size = 4
    text_len = 50
    hidden_dim = 512
    style_dim = 256
    mel_dim = 128

    # Create model
    decoder = AcousticDecoder(
        hidden_dim=hidden_dim,
        style_dim=style_dim,
        mel_dim=mel_dim,
        num_layers=6,
        num_heads=8
    )

    print(f"Model parameters: {sum(p.numel() for p in decoder.parameters()):,}")

    # Create inputs
    text_embeddings = torch.randn(batch_size, text_len, hidden_dim)
    style_embedding = torch.randn(batch_size, style_dim)
    durations = torch.randint(1, 10, (batch_size, text_len)).float()

    # Forward pass
    mel_outputs, duration_pred, pitch_pred = decoder(
        text_embeddings,
        style_embedding,
        durations=durations
    )

    print(f"\nInput shapes:")
    print(f"  Text embeddings: {text_embeddings.shape}")
    print(f"  Style embedding: {style_embedding.shape}")
    print(f"  Durations: {durations.shape}")

    print(f"\nOutput shapes:")
    print(f"  Mel-spectrogram: {mel_outputs.shape}")
    print(f"  Duration predictions: {duration_pred.shape}")
    print(f"  Pitch predictions: {pitch_pred.shape}")

    # Test inference mode (without ground truth durations)
    print("\n--- Testing Inference Mode ---")
    mel_outputs_inf, duration_pred_inf, pitch_pred_inf = decoder(
        text_embeddings,
        style_embedding,
        durations=None  # No ground truth
    )

    print(f"Inference mel-spectrogram shape: {mel_outputs_inf.shape}")

    print("\n" + "="*80)
    print("Decoder Test Complete!")
    print("="*80)
