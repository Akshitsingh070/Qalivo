# Qalivo AI Handwriting Model Architecture Notes

## 1. Technical Evaluation

We evaluated three potential model architectures for realistic line-level handwriting synthesis:

### Option A: Conditional GAN (Selected)
- **Strengths**: Low latency (<150ms per line on consumer GPU), sharp stroke details, explicit writer style vector conditioning.
- **Components**:
  1. **Text Encoder**: 2-layer Bidirectional LSTM producing sequence embeddings from ASCII tokens.
  2. **Style Encoder**: 3-stage CNN extracting pen angle, pressure, curvature from reference line.
  3. **Generator**: Decoder using ConvTranspose2d with residual connections and Tanh output.
  4. **Discriminator**: Text-conditioned PatchGAN discriminator with spectral normalization.

### Option B: Latent Diffusion Models
- **Strengths**: Diverse outputs, strong global coherence.
- **Weaknesses**: Slower multi-step inference, high compute overhead for real-time document preview.

## 2. Dataset Licensing & Privacy Ethics

- Public datasets such as IAM are restricted to non-commercial academic research.
- Qalivo uses a proprietary consenting volunteer dataset (`handwriting-dataset/`).
- Every contributor signs a legally binding consent agreement permitting commercial model training.
- Customer-uploaded PDFs are strictly quarantined and never incorporated into model training.
