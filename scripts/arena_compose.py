#!/usr/bin/env python3
"""Compose an OpenMontage-style animated explainer MP4 from a scene_plan.json.

Works out-of-the-box with zero external API keys using FFmpeg (system or
imageio-ffmpeg) + Pillow for crisp title/subtitle overlays.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError(
            "FFmpeg not found. Install system ffmpeg or run `pip install imageio-ffmpeg`."
        ) from exc


def get_audio_duration(ffmpeg: str, audio_path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg, "-i", str(audio_path)],
        capture_output=True,
        text=True,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not match:
        raise RuntimeError(f"Could not read duration for {audio_path}")
    h, m, s = int(match.group(1)), int(match.group(2)), float(match.group(3))
    return h * 3600 + m * 60 + s


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_overlay_png(out_path: Path, width: int, height: int, badge: str, title: str, subtitle: str) -> None:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Bottom gradient scrim for readable subtitles
    for y in range(height - 190, height):
        alpha = int(205 * ((y - (height - 190)) / 190.0))
        draw.line([(0, y), (width, y)], fill=(8, 12, 24, alpha))

    # Top-left pill badge
    if badge:
        font_badge = load_font(20, bold=True)
        bbox = draw.textbbox((0, 0), badge, font=font_badge)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad_x, pad_y = 16, 8
        draw.rounded_rectangle(
            [36, 28, 36 + tw + pad_x * 2, 28 + th + pad_y * 2],
            radius=18,
            fill=(15, 23, 42, 210),
            outline=(56, 189, 248, 220),
            width=2,
        )
        draw.text((36 + pad_x, 28 + pad_y - 2), badge, font=font_badge, fill=(125, 211, 252, 255))

    # Bottom title + subtitle
    font_title = load_font(28, bold=True)
    font_sub = load_font(22, bold=False)

    if title:
        draw.text((48, height - 138), title, font=font_title, fill=(248, 250, 252, 255))

    if subtitle:
        wrapped = textwrap.wrap(subtitle, width=78)[:2]
        y_pos = height - 92
        for line in wrapped:
            draw.text((48, y_pos), line, font=font_sub, fill=(203, 213, 225, 255))
            y_pos += 30

    img.save(out_path, "PNG")


def compose_scene_plan(plan_path: Path, out_mp4: Path, width: int = 1280, height: int = 720, fps: int = 30) -> None:
    ffmpeg = find_ffmpeg()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    base_dir = plan_path.parent
    scenes = plan["scenes"]

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    clips: list[Path] = []
    total_dur = 0.0

    with tempfile.TemporaryDirectory(prefix="openmontage_arena_") as tmp:
        tmp_dir = Path(tmp)
        for idx, sc in enumerate(scenes, start=1):
            img_path = (base_dir / sc["image"]).resolve()
            audio_path = (base_dir / sc["audio"]).resolve()
            dur = get_audio_duration(ffmpeg, audio_path) + 0.35
            total_dur += dur
            frames = max(1, int(round(dur * fps)))

            overlay_path = tmp_dir / f"overlay_{idx:02d}.png"
            make_overlay_png(
                overlay_path,
                width=width,
                height=height,
                badge=f"SCENE {idx:02d} / {len(scenes):02d}",
                title=sc.get("title", ""),
                subtitle=sc.get("subtitle", ""),
            )

            # Alternate gentle Ken Burns zoom-in / zoom-out
            if idx % 2 == 1:
                z_expr = f"1.0+0.08*(on/{frames})"
            else:
                z_expr = f"1.08-0.08*(on/{frames})"

            clip_path = tmp_dir / f"scene_{idx:02d}.mp4"
            filter_complex = (
                f"[0:v]scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,"
                f"crop={width * 2}:{height * 2},"
                f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"d={frames}:s={width}x{height}:fps={fps}[bg];"
                f"[bg][1:v]overlay=0:0:format=auto,"
                f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.0, dur - 0.35):.2f}:d=0.35,"
                f"format=yuv420p[v]"
            )
            cmd = [
                ffmpeg,
                "-y",
                "-loop",
                "1",
                "-i",
                str(img_path),
                "-loop",
                "1",
                "-i",
                str(overlay_path),
                "-i",
                str(audio_path),
                "-filter_complex",
                filter_complex,
                "-map",
                "[v]",
                "-map",
                "2:a",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "23",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-t",
                f"{dur:.2f}",
                "-shortest",
                str(clip_path),
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            clips.append(clip_path)
            print(f"[ok] Scene {idx:02d}: {dur:.2f}s -> {sc.get('title', '')}")

        concat_file = tmp_dir / "concat.txt"
        concat_file.write_text(
            "\n".join(f"file '{c.as_posix()}'" for c in clips) + "\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(out_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )

    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[done] {out_mp4} ({total_dur:.1f}s, {size_mb:.2f} MB)")


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: python3 scripts/arena_compose.py <scene_plan.json> <output.mp4>")
        return 1
    compose_scene_plan(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
