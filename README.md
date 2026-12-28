# openmontage-arena

Run [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) style **animated explainer, 2D rigged character, and 3D C++ videos** directly inside **Arena.ai Agent Mode** — **no paid API keys required**.

## 3 Supported Video Modes

| Mode | Guide / Script | Best For |
|---|---|---|
| **A. Explainer / Storybook** | `scripts/arena_compose.py` | Illustrated explainers, Bangla/English stories with voiceover & subtitles |
| **B. 2D Rigged Character** | `scripts/demo_2d_rig.py` | Articulated characters (walk cycle, waving arms, blinking, nodding) |
| **C. 3D Code-to-Video (C++)** | [`docs/CPP_3D_STYLES.md`](docs/CPP_3D_STYLES.md) | Deterministic 3D short films via [petergpt/cpp-3d-styles](https://github.com/petergpt/cpp-3d-styles) |

## Quick Start

```bash
pip install imageio-ffmpeg pillow

# Mode A: Render an explainer / storybook
python3 scripts/arena_compose.py \
  projects/neural-networks-demo/scene_plan.json \
  output/neural_networks_explainer.mp4

# Mode B: Render the 2D rigged character demo
python3 scripts/demo_2d_rig.py
```

See [`ARENA_PROMPT.md`](ARENA_PROMPT.md) for the copy-paste Arena Agent prompt.
