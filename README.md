# openmontage-arena

Run [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) style **animated explainer videos** directly inside **Arena.ai Agent Mode** — **no paid API keys required**.

## How It Works

Arena Agent maps OpenMontage's stages to its built-in tools:

| Stage | Arena Tool / Script |
|---|---|
| Research | `web_search` / `fetch_page` |
| Scene Plan | `projects/<slug>/scene_plan.json` |
| Visuals | `generate_image` (or `image_search`) |
| Voiceover | `add_voice` + `generate_speech` |
| Compose & Subtitles | `scripts/arena_compose.py` (FFmpeg + Pillow) |
| Preview | `present_file` |

## Quick Start

```bash
pip install imageio-ffmpeg pillow
python3 scripts/arena_compose.py \
  projects/neural-networks-demo/scene_plan.json \
  output/neural_networks_explainer.mp4
```

See [`ARENA_PROMPT.md`](ARENA_PROMPT.md) for the copy-paste Arena Agent prompt.
