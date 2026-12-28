# Code-to-Video 3D (C++) with `petergpt/cpp-3d-styles`

This guide lets any Arena.ai Agent render **deterministic, editable 3D short films in C++** with zero paid video API keys or GPUs.

## Source Library
- Repository: `https://github.com/petergpt/cpp-3d-styles` (MIT License)
- 630 ready 3D styles + 16 longer films (`sora-in-cpp`, `night-shift`, `twelve-steps-from-the-sea`, `parkour`)
- Agent skill: `skills/code-to-video-cpp/SKILL.md`
- Instructions: `AGENTS.md`

## Workflow for a New Agent

1. **Shallow clone the library:**
   ```bash
   git clone --depth 1 https://github.com/petergpt/cpp-3d-styles.git /home/user/cpp-3d-styles
   ```
2. **Read the agent contract:**
   - `/home/user/cpp-3d-styles/AGENTS.md`
   - `/home/user/cpp-3d-styles/skills/code-to-video-cpp/SKILL.md`
3. **Suggest up to 3 styles** to the user and recommend one based on the story mood.
4. **Adapt the chosen style's C++ source** to the user's story (timing, camera, lighting, objects).
5. **Compile & render frames** using `g++` and assemble into an MP4 using FFmpeg (or `imageio-ffmpeg`).
6. **Preview & deliver** the MP4 via `present_file` along with the editable `.cpp` source.

## Copy-Paste Prompt

```text
Open https://github.com/petergpt/cpp-3d-styles
Read AGENTS.md and follow skills/code-to-video-cpp/SKILL.md.

Make a 12-second 3D film about: <YOUR STORY HERE>

Suggest up to 3 styles and recommend one. After I choose, adapt the C++
source, render the frames to MP4, and present the video with present_file.
```
