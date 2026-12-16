# DDPM from Near Scratch - Image Generation on CIFAR-10

A Denoising Diffusion Probabilistic Model built with PyTorch. The forward noising process, the noise schedules, the U-Net (time embedding, residual blocks with time conditioning, self-attention), the training objective and the DDPM / DDIM samplers are all written by hand (no `diffusers` pipeline). FID, Inception Score, precision and recall are also written by hand.

Everything is in one notebook: `DDPM_CIFAR10.ipynb` (already run, all outputs and "What I see" notes are inside).

## What is in the notebook
1. Data preparation: CIFAR-10, scaled to [-1, 1], 5,000 images held out only for FID / IS, DataLoader, cached beta / alpha / alpha-bar tensors
2. EDA: sample grids, pixel histograms, channel statistics, class balance, near-duplicate check, forward process check
3. Modeling: sinusoidal time embedding, residual block with time conditioning, full U-Net (self-attention at 16x16 and 8x8)
4. Metrics: FID, Inception Score, precision and recall, with a sanity check
5. Training: mixed precision, gradient clipping, EMA, checkpoints with FID / IS and fixed-noise sample grids
6. Baselines at the same budget (30 epochs, batch 64): DDPM linear / no attention, Autoencoder, VAE, DCGAN
7. DDPM (1000 steps) against DDIM (10 to 250 steps)
8. Final comparison table and side-by-side sample grid, training stability, results against the brief

## Results (30 epochs, 45,000 training images, 5,000 generated images per model)
| Model | FID | IS | Precision | Recall | Params (M) | Train min |
|---|---|---|---|---|---|---|
| Autoencoder | 172.8 | 2.48 | 0.36 | 0.00 | 2.37 | 2.5 |
| VAE | 151.9 | 2.20 | 0.66 | 0.00 | 2.89 | 5.1 |
| DCGAN | 51.2 | 4.18 | 0.69 | 0.24 | 1.73 | 10.3 |
| DDPM (linear, no attention) | 41.4 | 4.86 | 0.70 | 0.35 | 6.14 | 62.0 |
| DDPM (cosine + attention + EMA) | 63.6 | 4.70 | 0.66 | 0.42 | 6.80 | 76.2 |

Diffusion models use DDIM with 100 steps here. Sampling study of the main model (1,000 images): DDIM 10 / 20 / 50 / 100 / 250 steps give FID 96.5 / 86.0 / 81.8 / 81.1 / 81.2, full DDPM (1000 steps) gives FID 55.3.

## Honest notes
- **The FID is far above the 3 to 10 of the brief (paper: 3.17).** This is a short run (about 21,000 steps) of a 6.8 million parameter model on a 6 GB laptop GPU. The FID also uses the `torchvision` Inception weights (as in the sample code), so it cannot be compared directly with published numbers. A real held-out set scores a FID of about 10 here.
- Matches the brief: Diffusion > VAE > Autoencoder, DCGAN competitive in FID but less diverse, smoother training of the diffusion loss than the GAN losses, visual progression from blobs to shapes.
- Does not match: DDIM was clearly worse than 1000-step DDPM for the cosine model, and the simple linear model had a better FID than the cosine + attention model under DDIM sampling. The 1000-step sampler was not run for the linear model.
- The sample code's `cosine_beta_schedule` (`betas = 1 - alphas_cumprod`) is wrong: it returns 1,001 values and loses all signal by about step 150. This project uses `betas = 1 - alpha_bar_t / alpha_bar_(t-1)`; the notebook shows both curves.
- Not done (optional in the brief): CelebA 64x64, classifier-free guidance, latent diffusion.
- CIFAR-10 was taken from Hugging Face (`uoft-cs/cifar10`), because the official server was too slow.

## How to run
```
pip install -r requirements.txt
jupyter notebook DDPM_CIFAR10.ipynb
```
The notebook downloads CIFAR-10 on the first run and trains on the GPU (the whole notebook takes about 3.5 hours on an RTX 4050 laptop GPU). Set the environment variable `QUICK_RUN=1` for a 2-epoch test of the whole pipeline. Trained models are saved in `models/` and a re-run resumes from them. `data/` and `models/` are not part of the repository (large files).

## Files
- `DDPM_CIFAR10.ipynb` - the notebook with outputs
- `charts/` - all figures, `reports/` - result tables (csv / json)
- `requirements.txt`, `.gitignore`
