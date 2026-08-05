# IndexTTS2 — AI Agent Onboarding Instructions

## Project Identity
- **Name**: IndexTTS2 (package: `indextts` v2.0.0)
- **Type**: Research TTS project by Bilibili IndexTTS Team, forked to XucroYuri/index-tts
- **Description**: A Breakthrough in Emotionally Expressive and Duration-Controlled Auto-Regressive Zero-Shot Text-to-Speech
- **Stack**: Python 3.11, PyTorch 2.8, Transformers 4.52.1, ModelScope, Gradio WebUI
- **Remote**: `origin` = XucroYuri/index-tts (fork), upstream = index-tts/index-tts
- **Paper**: [ArXiv 2506.21619](https://arxiv.org/abs/2506.21619)
- **License**: Bilibili-IndexTTS (custom license)

## Quick Reference (after initial setup)

```bash
uv sync                                # Install dependencies (CUDA PyTorch on Linux/Windows)
uv sync --extra webui                  # Install with Gradio WebUI support
uv sync --extra deepspeed              # Install with DeepSpeed support
uv sync --extra accel                  # Install with flash-attn GPT2 acceleration

uv run pytest -m "not gpu"             # Run CPU-only tests
uv run indextts2 --help                # Verify CLI works (v2)
uv run indextts --help                 # Verify CLI works (v1)

python webui.py                        # Launch Gradio WebUI (port 7899)
```

## Onboarding Workflow (for new AI agents)

When you first open this project, follow these phases:

### Phase 1: Deep Exploration
1. Read `pyproject.toml`, `README.md`, `docs/README_zh.md`
2. Check `git remote -v` and `git log -1 --format=%ci`
3. List top-level directory: `ls -la`
4. One-sentence summary: "An emotionally expressive, duration-controlled, auto-regressive zero-shot TTS system using GPT-style transformers with wav2vec-BERT features, VQ-VAE, and BigVGAN vocoding"

### Phase 2: Security Configuration
- `.claude/settings.json` should already exist with `acceptEdits` + Bash whitelist
- Verify: `defaultMode: "acceptEdits"`, deny rules cover rm -rf/sudo/chown

### Phase 3: Build Verification
```bash
uv sync                                # Install all dependencies
uv run pytest -m "not gpu"             # Run CPU tests
uv run indextts2 --help                # CLI smoke test
```

### Phase 4: Push to GitHub
- Use `gh auth status` to verify authentication
- Push via: `git -c credential.helper='!gh auth git-credential' push origin main`

## Key Architecture

```
CLI (indextts / indextts2)
  → indextts/cli.py (v1: 132 lines) / indextts/cli_v2.py (v1,680 lines)
    → indextts/infer.py (v1: 690 lines) / indextts/infer_v2.py (v2: 866 lines)
      → indextts/gpt/         ← Auto-regressive transformer (GPT-2 based)
      → indextts/s2mel/       ← Speech-to-Mel: wav2vec-BERT features → mel spectrograms
      → indextts/vqvae/       ← VQ-VAE for acoustic token quantization
      → indextts/BigVGAN/     ← Neural vocoder: mel spectrograms → waveforms
      → indextts/utils/       ← Frontend, feature extractors, checkpoints, model download

WebUI (python webui.py, 1,249 lines)
  → Gradio interface on port 7899
  → Tabs: v1 inference, v2 inference, model download
  → Supports Chinese + English TTS with emotional control

tts_more/ (runtime packaging)
  → Portable Python distribution, conda bootstrap, launcher scripts
  → PowerShell scripts for Windows portable deployment
  → Worker process for background TTS processing
```

## Critical Files Map

| File | Role |
|------|------|
| `pyproject.toml` (141 lines) | Package config: dependencies, entry points, build system (hatchling), CUDA PyTorch index |
| `indextts/cli_v2.py` (1,680 lines) | Main v2 CLI: download, inference, argument parsing, exit codes |
| `indextts/cli.py` (132 lines) | v1 CLI: model download only |
| `indextts/infer_v2.py` (866 lines) | v2 inference engine: pipeline orchestration |
| `indextts/infer.py` (690 lines) | v1 inference engine |
| `indextts/gpt/model_v2.py` | GPT v2 model: transformer + conformer encoder |
| `indextts/gpt/model.py` | GPT v1 model |
| `indextts/gpt/transformers_gpt2.py` | Custom GPT-2 implementation |
| `indextts/s2mel/wav2vecbert_extract.py` | Wav2Vec-BERT feature extraction |
| `indextts/vqvae/xtts_dvae.py` | XTTS-style discrete VAE |
| `indextts/BigVGAN/bigvgan.py` | BigVGAN vocoder |
| `indextts/utils/front.py` | Text frontend: normalization, G2P, tokenization |
| `indextts/utils/model_download.py` | ModelScope checkpoint download |
| `indextts/utils/feature_extractors.py` | Audio feature extraction (F0, energy, etc.) |
| `indextts/accel/` | Flash-attention GPT-2 acceleration engine |
| `webui.py` (1,249 lines) | Gradio WebUI: v1 + v2 tabs, model management |
| `tests/` | pytest: test_v1.py, test_v2.py, test_tts_more_release_runtime_contract.py |
| `tts_more/` | Portable deployment: launcher, conda bootstrap, PowerShell scripts |

## Development Rules

1. **Python version**: Strictly >=3.11,<3.12. Do not use Python 3.12+ features.
2. **Package manager**: Always use `uv` for dependency management. Run `uv lock` after editing dependencies.
3. **CUDA PyTorch**: On Linux/Windows, PyTorch is installed from the `cu128` index. On macOS, CPU-only PyTorch.
4. **Build isolation**: DeepSpeed needs `no-build-isolation-package = ["deepspeed"]` to build against the CUDA PyTorch in the venv.
5. **GPU tests**: Tests marked `gpu` require GPU + model checkpoints. Use `-m "not gpu"` to skip.
6. **Model files**: Checkpoints are downloaded on demand from ModelScope (`IndexTeam/IndexTTS`). Required files for v2: config.yaml, bpe.model, gpt.pth, s2mel.pth, wav2vec2bert_stats.pt, feat1.pt, feat2.pt.
7. **Entry points**: `indextts` (v1) and `indextts2` (v2) are registered as console scripts in pyproject.toml.
8. **i18n**: Error messages in `tts_more/error-catalog.zh-CN.json`. Chinese localization throughout the WebUI.
9. **Security**: `.claude/settings.json` enforces `acceptEdits` mode. Do not weaken deny rules.
10. **Checkpoints**: `checkpoints/` is gitignored except for `*.yaml` files.

## Avoid

- Modifying `archive/` or `tts_more/` unless explicitly asked
- Hardcoding paths, API keys, or credentials
- Adding dependencies without clear justification and `uv lock`
- Using Python 3.12+ syntax or features
- Pushing directly to `main` without verification
- Using `rm -rf`, `sudo`, `chown` (blocked by deny rules)
