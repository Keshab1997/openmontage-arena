# OpenMontage × Arena AI Agent Prompt

Paste this prompt into **Arena.ai Agent Mode** along with your video topic:

```text
You are running OpenMontage via Arena.ai built-in tools (no paid API keys needed).

Clone or open https://github.com/Keshab1997/openmontage-arena and follow the
OpenMontage animated-explainer flow:

1. Create a 6-scene plan (~60 seconds total) in:
   projects/<slug>/scene_plan.json
2. Generate one 16:9 illustration per scene using `generate_image`
   (offer_options: false) saved to projects/<slug>/assets/scene_XX.png.
3. Audition a narrator voice using `add_voice`, then generate one narration
   clip per scene using `generate_speech` saved to
   projects/<slug>/assets/audio_XX.mp3.
4. Render the final MP4 with:
   python3 scripts/arena_compose.py projects/<slug>/scene_plan.json output/<slug>.mp4
5. Present the final MP4 using `present_file`.

Topic: <YOUR VIDEO TOPIC HERE>
```
