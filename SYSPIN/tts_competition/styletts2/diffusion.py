"""
StyleTTS2 Diffusion Model
Denoising diffusion probabilistic model for style generation
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import math


class SinusoidalPositionEmbedding(nn.Module):
    """Sinusoidal embedding for diffusion timesteps"""

    def __init__(self, dim):
        super().__init__()
        self.dim = dim

    def forward(self, timesteps):
        """
        Args:
            timesteps: [batch_size] - Diffusion timesteps (0 to T)

        Returns:
            embeddings: [batch_size, dim] - Time embeddings
        """
        device = timesteps.device
        half_dim = self.dim // 2
        embeddings = math.log(10000) / (half_dim - 1)
        embeddings = torch.exp(torch.arange(half_dim, device=device) * -embeddings)
        embeddings = timesteps[:, None] * embeddings[None, :]
        embeddings = torch.cat([torch.sin(embeddings), torch.cos(embeddings)], dim=-1)
        return embeddings


class ResidualBlock(nn.Module):
    """Residual block with time conditioning"""

    def __init__(self, hidden_dim, time_dim, dropout=0.1):
        super().__init__()

        self.time_mlp = nn.Sequential(
            nn.SiLU(),
            nn.Linear(time_dim, hidden_dim)
        )

        self.block1 = nn.Sequential(
            nn.GroupNorm(8, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, hidden_dim)
        )

        self.block2 = nn.Sequential(
            nn.GroupNorm(8, hidden_dim),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim)
        )

    def forward(self, x, time_emb):
        """
        Args:
            x: [batch_size, hidden_dim]
            time_emb: [batch_size, time_dim]

        Returns:
            [batch_size, hidden_dim]
        """
        h = self.block1(x)

        # Add time conditioning
        h = h + self.time_mlp(time_emb)

        h = self.block2(h)

        return x + h  # Residual connection


class StyleDiffusionModel(nn.Module):
    """
    Diffusion Model for Style Generation

    Learns to denoise style embeddings through a diffusion process.
    This allows the model to generate diverse and natural styles.

    The diffusion process:
    1. Forward: Gradually add noise to style embeddings
    2. Reverse: Learn to denoise and generate styles

    This is the key innovation in StyleTTS2!
    """

    def __init__(
        self,
        style_dim=256,
        hidden_dim=512,
        num_layers=4,
        num_timesteps=50,
        dropout=0.1
    ):
        """
        Args:
            style_dim: Dimension of style embeddings
            hidden_dim: Hidden dimension of the network
            num_layers: Number of residual blocks
            num_timesteps: Number of diffusion timesteps
            dropout: Dropout rate
        """
        super().__init__()

        self.style_dim = style_dim
        self.hidden_dim = hidden_dim
        self.num_timesteps = num_timesteps

        # Time embedding
        time_dim = hidden_dim
        self.time_embedding = SinusoidalPositionEmbedding(time_dim)

        # Input projection
        self.input_proj = nn.Linear(style_dim, hidden_dim)

        # Residual blocks
        self.res_blocks = nn.ModuleList([
            ResidualBlock(hidden_dim, time_dim, dropout)
            for _ in range(num_layers)
        ])

        # Output projection
        self.output_proj = nn.Sequential(
            nn.GroupNorm(8, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, style_dim)
        )

        # Diffusion schedule (beta schedule)
        self.register_buffer('betas', self._cosine_beta_schedule(num_timesteps))
        self.register_buffer('alphas', 1.0 - self.betas)
        self.register_buffer('alphas_cumprod', torch.cumprod(self.alphas, dim=0))
        self.register_buffer('sqrt_alphas_cumprod', torch.sqrt(self.alphas_cumprod))
        self.register_buffer('sqrt_one_minus_alphas_cumprod',
                            torch.sqrt(1.0 - self.alphas_cumprod))

    def _cosine_beta_schedule(self, timesteps, s=0.008):
        """
        Cosine schedule for beta values (noise schedule)
        Better than linear schedule for diffusion models
        """
        steps = timesteps + 1
        x = torch.linspace(0, timesteps, steps)
        alphas_cumprod = torch.cos(((x / timesteps) + s) / (1 + s) * math.pi * 0.5) ** 2
        alphas_cumprod = alphas_cumprod / alphas_cumprod[0]
        betas = 1 - (alphas_cumprod[1:] / alphas_cumprod[:-1])
        return torch.clip(betas, 0.0001, 0.9999)

    def q_sample(self, x_0, t, noise=None):
        """
        Forward diffusion process: Add noise to style embedding

        Args:
            x_0: [batch_size, style_dim] - Clean style embedding
            t: [batch_size] - Timestep indices
            noise: [batch_size, style_dim] - Optional noise (generated if None)

        Returns:
            x_t: [batch_size, style_dim] - Noisy style embedding at timestep t
            noise: [batch_size, style_dim] - The noise that was added
        """
        if noise is None:
            noise = torch.randn_like(x_0)

        sqrt_alphas_cumprod_t = self.sqrt_alphas_cumprod[t]
        sqrt_one_minus_alphas_cumprod_t = self.sqrt_one_minus_alphas_cumprod[t]

        # Reshape for broadcasting
        sqrt_alphas_cumprod_t = sqrt_alphas_cumprod_t.view(-1, 1)
        sqrt_one_minus_alphas_cumprod_t = sqrt_one_minus_alphas_cumprod_t.view(-1, 1)

        # Add noise according to schedule
        x_t = sqrt_alphas_cumprod_t * x_0 + sqrt_one_minus_alphas_cumprod_t * noise

        return x_t, noise

    def predict_noise(self, x_t, t):
        """
        Predict the noise that was added at timestep t

        Args:
            x_t: [batch_size, style_dim] - Noisy style embedding
            t: [batch_size] - Timestep indices

        Returns:
            noise_pred: [batch_size, style_dim] - Predicted noise
        """
        # Get time embedding
        time_emb = self.time_embedding(t)

        # Project input
        h = self.input_proj(x_t)

        # Pass through residual blocks
        for block in self.res_blocks:
            h = block(h, time_emb)

        # Project to output
        noise_pred = self.output_proj(h)

        return noise_pred

    def p_sample(self, x_t, t):
        """
        Reverse diffusion step: Remove noise from x_t to get x_{t-1}

        Args:
            x_t: [batch_size, style_dim] - Noisy style at timestep t
            t: [batch_size] - Timestep indices

        Returns:
            x_{t-1}: [batch_size, style_dim] - Less noisy style
        """
        # Predict noise
        noise_pred = self.predict_noise(x_t, t)

        # Get alpha values for this timestep
        alphas_t = self.alphas[t].view(-1, 1)
        alphas_cumprod_t = self.alphas_cumprod[t].view(-1, 1)
        sqrt_one_minus_alphas_cumprod_t = self.sqrt_one_minus_alphas_cumprod[t].view(-1, 1)

        # Compute x_{t-1}
        mean = (x_t - (1 - alphas_t) / sqrt_one_minus_alphas_cumprod_t * noise_pred) / torch.sqrt(alphas_t)

        # Add noise for t > 0
        if t[0] > 0:
            noise = torch.randn_like(x_t)
            std = torch.sqrt(self.betas[t]).view(-1, 1)
            x_prev = mean + std * noise
        else:
            x_prev = mean

        return x_prev

    @torch.no_grad()
    def sample(self, batch_size, device='cpu'):
        """
        Generate style embeddings from noise using reverse diffusion

        Args:
            batch_size: Number of samples to generate
            device: Device to generate on

        Returns:
            style_embeddings: [batch_size, style_dim] - Generated styles
        """
        # Start from pure noise
        x = torch.randn(batch_size, self.style_dim, device=device)

        # Gradually denoise
        for t_idx in reversed(range(self.num_timesteps)):
            t = torch.full((batch_size,), t_idx, device=device, dtype=torch.long)
            x = self.p_sample(x, t)

        return x

    def forward(self, x_0):
        """
        Training forward pass: Add noise and predict it

        Args:
            x_0: [batch_size, style_dim] - Clean style embeddings

        Returns:
            loss: Diffusion loss (MSE between predicted and actual noise)
        """
        batch_size = x_0.size(0)
        device = x_0.device

        # Sample random timesteps
        t = torch.randint(0, self.num_timesteps, (batch_size,), device=device).long()

        # Add noise
        x_t, noise = self.q_sample(x_0, t)

        # Predict noise
        noise_pred = self.predict_noise(x_t, t)

        # Compute loss (MSE between predicted and actual noise)
        loss = F.mse_loss(noise_pred, noise)

        return loss


# Test the diffusion model
if __name__ == "__main__":
    print("="*80)
    print("Testing Style Diffusion Model")
    print("="*80)

    batch_size = 8
    style_dim = 256

    # Create model
    diffusion = StyleDiffusionModel(
        style_dim=style_dim,
        hidden_dim=512,
        num_layers=4,
        num_timesteps=50
    )

    print(f"Model parameters: {sum(p.numel() for p in diffusion.parameters()):,}")

    # Test training (forward pass with noise prediction)
    print("\n--- Testing Training ---")
    clean_styles = torch.randn(batch_size, style_dim)
    loss = diffusion(clean_styles)
    print(f"Input clean styles shape: {clean_styles.shape}")
    print(f"Diffusion loss: {loss.item():.4f}")

    # Test sampling (generate new styles)
    print("\n--- Testing Sampling ---")
    diffusion.eval()
    generated_styles = diffusion.sample(batch_size=4, device='cpu')
    print(f"Generated styles shape: {generated_styles.shape}")

    # Test forward diffusion (q_sample)
    print("\n--- Testing Forward Diffusion ---")
    t = torch.tensor([0, 10, 25, 49])
    for timestep in t:
        x_t, noise = diffusion.q_sample(clean_styles[:1], torch.tensor([timestep]))
        print(f"Timestep {timestep}: noise level = {noise.abs().mean():.4f}, "
              f"signal level = {x_t.abs().mean():.4f}")

    print("\n" + "="*80)
    print("Diffusion Model Test Complete!")
    print("="*80)
