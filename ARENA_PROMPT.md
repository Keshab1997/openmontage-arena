# OpenMontage × Arena AI Agent Prompt

Paste this prompt into **Arena.ai Agent Mode** along with your video topic:

```text
You are running OpenMontage via Arena.ai built-in tools (no paid API keys needed).

Clone or open https://github.com/Keshab1997/openmontage-arena and pick the best mode:

- Mode A — Animated Explainer / Storybook (images + voiceover + subtitles):
  1. Create projects/<slug>/scene_plan.json (~60s total, 5–6 scenes).
  2. Generate one 16:9 illustration per scene with `generate_image` (offer_options: false).
  3. Audition a narrator voice with `add_voice`, then generate audio per scene with `generate_speech`.
  4. Render MP4: python3 scripts/arena_compose.py projects/<slug>/scene_plan.json output/<slug>.mp4

- Mode B — True 2D Rigged Character Animation (joints: head, arms, legs, walk/wave/blink):
  Adapt scripts/demo_2d_rig.py and render directly to MP4 with Pillow + FFmpeg.

- Mode C — Code-to-Video 3D (C++):
  Follow docs/CPP_3D_STYLES.md (using https://github.com/petergpt/cpp-3d-styles).

Present the final MP4 using `present_file`.

Topic: <YOUR VIDEO TOPIC HERE>
```
