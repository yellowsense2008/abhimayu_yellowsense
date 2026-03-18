"""
StyleTTS2 Style Reference Encoder
Extracts style embeddings from mel-spectrograms using CNN layers
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


class ReferenceEncoder(nn.Module):
    """
    Reference Encoder (Style Extractor)

    Extracts a fixed-length style embedding from a variable-length mel-spectrogram.
    Uses CNN layers followed by GRU and global pooling.

    Architecture inspired by GST (Global Style Tokens) from Tacotron 2
    """

    def __init__(
        self,
        mel_channels=128,
        ref_enc_filters=[32, 32, 64, 64, 128, 128],
        ref_enc_size=[3, 3],
        ref_enc_strides=[2, 2],
        ref_enc_pad=[1, 1],
        ref_enc_gru_size=128,
        style_dim=256
    ):
        """
        Args:
            mel_channels: Number of mel filterbanks
            ref_enc_filters: Number of filters for each conv layer
            ref_enc_size: Convolution kernel size [height, width]
            ref_enc_strides: Convolution stride [height, width]
            ref_enc_pad: Convolution padding [height, width]
            ref_enc_gru_size: GRU hidden size
            style_dim: Output style embedding dimension
        """
        super().__init__()

        self.mel_channels = mel_channels
        self.style_dim = style_dim

        # Convolutional layers
        conv_layers = []
        in_channels = 1  # Mel-spectrogram has 1 channel

        for out_channels in ref_enc_filters:
            conv_layers.append(
                nn.Conv2d(
                    in_channels,
                    out_channels,
                    kernel_size=ref_enc_size,
                    stride=ref_enc_strides,
                    padding=ref_enc_pad
                )
            )
            conv_layers.append(nn.BatchNorm2d(out_channels))
            conv_layers.append(nn.ReLU(inplace=True))
            in_channels = out_channels

        self.conv_layers = nn.Sequential(*conv_layers)

        # Calculate the output size after convolutions
        # After each conv: size = (size + 2*pad - kernel_size) / stride + 1
        # With our parameters: size is roughly halved each time
        self.post_conv_channels = ref_enc_filters[-1]

        # GRU layer (processes temporal sequence)
        self.gru = nn.GRU(
            input_size=self.post_conv_channels,
            hidden_size=ref_enc_gru_size,
            num_layers=1,
            batch_first=True,
            bidirectional=False
        )

        # Projection to style embedding
        self.projection = nn.Linear(ref_enc_gru_size, style_dim)

    def forward(self, mel):
        """
        Extract style embedding from mel-spectrogram

        Args:
            mel: [batch_size, mel_channels, mel_length] - Mel-spectrogram

        Returns:
            style_embedding: [batch_size, style_dim] - Style vector
        """
        batch_size = mel.size(0)

        # Add channel dimension: [B, 1, mel_channels, mel_length]
        x = mel.unsqueeze(1)

        # Pass through CNN layers
        x = self.conv_layers(x)  # [B, filters[-1], reduced_mels, reduced_length]

        # Reshape for GRU: [B, reduced_length, filters[-1] * reduced_mels]
        B, C, H, W = x.size()
        x = x.permute(0, 3, 1, 2)  # [B, W, C, H]
        x = x.reshape(B, W, C * H)  # [B, reduced_length, C*H]

        # Pass through GRU
        self.gru.flatten_parameters()
        gru_out, _ = self.gru(x)  # [B, reduced_length, gru_size]

        # Global average pooling over time
        pooled = torch.mean(gru_out, dim=1)  # [B, gru_size]

        # Project to style embedding
        style_embedding = self.projection(pooled)  # [B, style_dim]

        return style_embedding


class MultiScaleReferenceEncoder(nn.Module):
    """
    Multi-Scale Reference Encoder

    Extracts style at multiple temporal resolutions for richer representation.
    This is an enhanced version that processes the mel-spectrogram at different scales.
    """

    def __init__(
        self,
        mel_channels=128,
        style_dim=256,
        num_scales=3
    ):
        """
        Args:
            mel_channels: Number of mel filterbanks
            style_dim: Output style embedding dimension
            num_scales: Number of different temporal scales to process
        """
        super().__init__()

        self.num_scales = num_scales
        self.style_dim = style_dim

        # Create reference encoders for each scale
        self.encoders = nn.ModuleList([
            ReferenceEncoder(
                mel_channels=mel_channels,
                style_dim=style_dim // num_scales
            )
            for _ in range(num_scales)
            ])

        # Combine multi-scale features
        self.combination = nn.Sequential(
            nn.Linear(style_dim, style_dim),
            nn.ReLU(inplace=True),
            nn.Linear(style_dim, style_dim)
        )

    def downsample_mel(self, mel, scale):
        """Downsample mel-spectrogram to different temporal resolution"""
        if scale == 1:
            return mel

        # Average pooling along time dimension
        kernel_size = scale
        pooled = F.avg_pool1d(mel, kernel_size=kernel_size, stride=kernel_size)
        return pooled

    def forward(self, mel):
        """
        Extract multi-scale style embedding

        Args:
            mel: [batch_size, mel_channels, mel_length]

        Returns:
            style_embedding: [batch_size, style_dim]
        """
        style_vectors = []

        # Extract style at different scales
        for i, encoder in enumerate(self.encoders):
            scale = 2 ** i  # 1, 2, 4, 8, ...
            downsampled_mel = self.downsample_mel(mel, scale)
            style_vec = encoder(downsampled_mel)
            style_vectors.append(style_vec)

        # Concatenate multi-scale features
        combined = torch.cat(style_vectors, dim=-1)  # [B, style_dim]

        # Final combination layer
        style_embedding = self.combination(combined)

        return style_embedding


class StyleTokenLayer(nn.Module):
    """
    Style Token Layer (Global Style Tokens - GST)

    Uses attention over learned style tokens to create style embedding.
    This is an alternative to the reference encoder that uses learned tokens.
    """

    def __init__(
        self,
        num_tokens=10,
        token_dim=256,
        num_heads=4
    ):
        """
        Args:
            num_tokens: Number of learnable style tokens
            token_dim: Dimension of each token
            num_heads: Number of attention heads
        """
        super().__init__()

        self.num_tokens = num_tokens
        self.token_dim = token_dim

        # Learnable style tokens
        self.tokens = nn.Parameter(torch.randn(num_tokens, token_dim))

        # Multi-head attention
        self.attention = nn.MultiheadAttention(
            embed_dim=token_dim,
            num_heads=num_heads,
            batch_first=True
        )

    def forward(self, reference_embedding):
        """
        Compute style embedding using attention over style tokens

        Args:
            reference_embedding: [batch_size, token_dim] - Output from reference encoder

        Returns:
            style_embedding: [batch_size, token_dim] - Attended style embedding
        """
        batch_size = reference_embedding.size(0)

        # Expand tokens for batch
        tokens = self.tokens.unsqueeze(0).expand(batch_size, -1, -1)  # [B, num_tokens, token_dim]

        # Use reference as query, tokens as key and value
        query = reference_embedding.unsqueeze(1)  # [B, 1, token_dim]

        # Attention
        style_embedding, attn_weights = self.attention(
            query,
            tokens,
            tokens
        )  # [B, 1, token_dim]

        style_embedding = style_embedding.squeeze(1)  # [B, token_dim]

        return style_embedding


# Test the models
if __name__ == "__main__":
    batch_size = 4
    mel_channels = 128
    mel_length = 200
    style_dim = 256

    # Create mel-spectrogram
    mel = torch.randn(batch_size, mel_channels, mel_length)

    print("="*80)
    print("Testing Reference Encoder")
    print("="*80)

    # Test Reference Encoder
    ref_encoder = ReferenceEncoder(mel_channels=mel_channels, style_dim=style_dim)
    style_emb = ref_encoder(mel)

    print(f"Input mel shape: {mel.shape}")
    print(f"Output style embedding shape: {style_emb.shape}")
    print(f"Model parameters: {sum(p.numel() for p in ref_encoder.parameters()):,}")

    print("\n" + "="*80)
    print("Testing Multi-Scale Reference Encoder")
    print("="*80)

    # Test Multi-Scale Reference Encoder
    multi_encoder = MultiScaleReferenceEncoder(
        mel_channels=mel_channels,
        style_dim=style_dim,
        num_scales=3
    )
    multi_style_emb = multi_encoder(mel)

    print(f"Input mel shape: {mel.shape}")
    print(f"Output multi-scale style embedding shape: {multi_style_emb.shape}")
    print(f"Model parameters: {sum(p.numel() for p in multi_encoder.parameters()):,}")

    print("\n" + "="*80)
    print("Testing Style Token Layer")
    print("="*80)

    # Test Style Token Layer
    token_layer = StyleTokenLayer(num_tokens=10, token_dim=style_dim)
    ref_emb = torch.randn(batch_size, style_dim)
    token_style_emb = token_layer(ref_emb)

    print(f"Input reference embedding shape: {ref_emb.shape}")
    print(f"Output token style embedding shape: {token_style_emb.shape}")
    print(f"Model parameters: {sum(p.numel() for p in token_layer.parameters()):,}")
