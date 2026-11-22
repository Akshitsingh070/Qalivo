"""
Handwriting Generation Neural Network Architecture
Text-conditioned and style-conditioned Generative Adversarial Network (cGAN)
for line-level handwriting synthesis.
"""
import logging
logger = logging.getLogger(__name__)

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    logger.info("PyTorch is not currently installed. Model definitions are in stub mode.")


if TORCH_AVAILABLE:
    class TextEncoder(nn.Module):
        """Encodes text characters into latent linguistic feature vectors."""
        def __init__(self, vocab_size: int = 128, embed_dim: int = 64, hidden_dim: int = 256):
            super().__init__()
            self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
            self.lstm = nn.LSTM(embed_dim, hidden_dim // 2, num_layers=2, batch_first=True, bidirectional=True)
            self.linear = nn.Linear(hidden_dim, hidden_dim)

        def forward(self, x):
            emb = self.embedding(x)
            out, _ = self.lstm(emb)
            return self.linear(out)

    class StyleEncoder(nn.Module):
        """Extracts handwriting stroke, slant, and style features from reference image."""
        def __init__(self, style_dim: int = 256):
            super().__init__()
            self.features = nn.Sequential(
                nn.Conv2d(1, 32, kernel_size=3, stride=2, padding=1),
                nn.LeakyReLU(0.2, inplace=True),
                nn.Conv2d(32, 64, kernel_size=3, stride=2, padding=1),
                nn.BatchNorm2d(64),
                nn.LeakyReLU(0.2, inplace=True),
                nn.Conv2d(64, 128, kernel_size=3, stride=2, padding=1),
                nn.BatchNorm2d(128),
                nn.LeakyReLU(0.2, inplace=True),
                nn.AdaptiveAvgPool2d((4, 4)),
            )
            self.fc = nn.Linear(128 * 4 * 4, style_dim)

        def forward(self, img):
            feat = self.features(img)
            feat = feat.view(feat.size(0), -1)
            return self.fc(feat)

    class HandwritingGenerator(nn.Module):
        """
        Synthesizes a line of handwriting conditioned on text tokens, writer style embedding,
        and latent randomness vector z.
        """
        def __init__(self, vocab_size: int = 128, text_dim: int = 256, style_dim: int = 256, noise_dim: int = 128):
            super().__init__()
            self.text_encoder = TextEncoder(vocab_size=vocab_size, hidden_dim=text_dim)
            self.style_encoder = StyleEncoder(style_dim=style_dim)

            self.fusion_fc = nn.Linear(text_dim + style_dim + noise_dim, 512)

            self.decoder = nn.Sequential(
                nn.ConvTranspose2d(512, 256, kernel_size=(4, 8), stride=(2, 4), padding=(1, 2)),
                nn.BatchNorm2d(256),
                nn.ReLU(inplace=True),
                nn.ConvTranspose2d(256, 128, kernel_size=(4, 8), stride=(2, 4), padding=(1, 2)),
                nn.BatchNorm2d(128),
                nn.ReLU(inplace=True),
                nn.ConvTranspose2d(128, 64, kernel_size=(4, 4), stride=(2, 2), padding=(1, 1)),
                nn.BatchNorm2d(64),
                nn.ReLU(inplace=True),
                nn.ConvTranspose2d(64, 1, kernel_size=(4, 4), stride=(2, 2), padding=(1, 1)),
                nn.Tanh(),  # Normalized output image pixels [-1, 1]
            )

        def forward(self, text_tokens, style_img, noise):
            text_feat = self.text_encoder(text_tokens).mean(dim=1)
            style_feat = self.style_encoder(style_img)
            combined = torch.cat([text_feat, style_feat, noise], dim=1)

            fused = F.relu(self.fusion_fc(combined))
            fused = fused.view(fused.size(0), 512, 1, 1)
            return self.decoder(fused)

        def count_parameters(self) -> int:
            return sum(p.numel() for p in self.parameters() if p.requires_grad)

    class HandwritingDiscriminator(nn.Module):
        """Adversarial discriminator conditioned on text and style."""
        def __init__(self, vocab_size: int = 128):
            super().__init__()
            self.conv = nn.Sequential(
                nn.Conv2d(1, 64, kernel_size=4, stride=2, padding=1),
                nn.LeakyReLU(0.2, inplace=True),
                nn.Conv2d(64, 128, kernel_size=4, stride=2, padding=1),
                nn.BatchNorm2d(128),
                nn.LeakyReLU(0.2, inplace=True),
                nn.Conv2d(128, 256, kernel_size=4, stride=2, padding=1),
                nn.BatchNorm2d(256),
                nn.LeakyReLU(0.2, inplace=True),
                nn.AdaptiveAvgPool2d((4, 4)),
            )
            self.text_embedding = nn.Embedding(vocab_size, 64)
            self.classifier = nn.Sequential(
                nn.Linear(256 * 4 * 4 + 64, 512),
                nn.LeakyReLU(0.2, inplace=True),
                nn.Linear(512, 1),
            )

        def forward(self, img, text_tokens):
            img_feat = self.conv(img).view(img.size(0), -1)
            text_feat = self.text_embedding(text_tokens).mean(dim=1)
            merged = torch.cat([img_feat, text_feat], dim=1)
            return self.classifier(merged)

else:
    class HandwritingGenerator:
        pass
    class HandwritingDiscriminator:
        pass
