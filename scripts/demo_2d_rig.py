#!/usr/bin/env python3
"""True 2D articulated/rigged character animation demo (zero external APIs).

Renders Ramesh (the honest shopkeeper) walking across a sunny rural Bengal
village lane, blinking, smiling, and waving his hand with articulated arm,
forearm, leg, and head joints.
"""

from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def load_font(size: int, bold: bool = False):
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def draw_capsule(draw: ImageDraw.ImageDraw, x1: float, y1: float, x2: float, y2: float, width: float, color, outline=None):
    r = width / 2.0
    draw.line([(x1, y1), (x2, y2)], fill=outline or color, width=int(width + (4 if outline else 0)))
    if outline:
        draw.ellipse([x1 - r - 2, y1 - r - 2, x1 + r + 2, y1 + r + 2], fill=outline)
        draw.ellipse([x2 - r - 2, y2 - r - 2, x2 + r + 2, y2 + r + 2], fill=outline)
        draw.line([(x1, y1), (x2, y2)], fill=color, width=int(width))
    draw.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=color)
    draw.ellipse([x2 - r, y2 - r, x2 + r, y2 + r], fill=color)


def joint_end(x: float, y: float, length: float, angle_deg: float) -> tuple[float, float]:
    # 0 deg = straight down, positive = swing forward (right)
    rad = math.radians(angle_deg)
    return x + math.sin(rad) * length, y + math.cos(rad) * length


def draw_background(draw: ImageDraw.ImageDraw, w: int, h: int, t: float) -> None:
    # Sky gradient
    for y in range(0, int(h * 0.72), 4):
        frac = y / (h * 0.72)
        r = int(125 + (254 - 125) * frac)
        g = int(205 + (232 - 205) * frac)
        b = int(248 + (185 - 248) * frac)
        draw.rectangle([0, y, w, y + 4], fill=(r, g, b))

    # Warm sun
    sx, sy = 1040, 125
    draw.ellipse([sx - 72, sy - 72, sx + 72, sy + 72], fill=(255, 240, 165))
    draw.ellipse([sx - 50, sy - 50, sx + 50, sy + 50], fill=(255, 224, 102))

    # Drifting clouds
    for cx_base, cy, scale in [(180, 110, 1.0), (580, 85, 0.85), (900, 165, 0.7)]:
        cx = (cx_base + t * 14 * scale) % (w + 220) - 110
        draw.ellipse([cx - 55 * scale, cy - 22 * scale, cx + 55 * scale, cy + 22 * scale], fill=(255, 255, 255))
        draw.ellipse([cx - 30 * scale, cy - 38 * scale, cx + 25 * scale, cy + 16 * scale], fill=(255, 255, 255))
        draw.ellipse([cx + 5 * scale, cy - 30 * scale, cx + 45 * scale, cy + 18 * scale], fill=(255, 255, 255))

    # Distant rolling green hills
    draw.ellipse([-180, 360, 720, 620], fill=(102, 168, 92))
    draw.ellipse([480, 350, 1480, 630], fill=(86, 152, 78))

    # Small village shop in the background (left side)
    draw.rectangle([90, 320, 360, 495], fill=(242, 219, 179), outline=(120, 84, 52), width=3)
    draw.polygon([(60, 325), (225, 235), (390, 325)], fill=(184, 88, 56), outline=(112, 48, 28))
    draw.rectangle([140, 385, 310, 495], fill=(138, 92, 54))
    draw.rectangle([152, 397, 298, 445], fill=(84, 54, 30))
    # Rice sack inside shop
    draw.ellipse([168, 448, 222, 498], fill=(214, 184, 134), outline=(138, 108, 66), width=2)
    draw.ellipse([226, 452, 280, 498], fill=(204, 172, 122), outline=(138, 108, 66), width=2)

    # Swaying palm/village tree on right
    sway = math.sin(t * 1.8) * 10
    draw.line([(1060, 500), (1075 + sway * 0.4, 370), (1090 + sway, 260)], fill=(116, 78, 46), width=22)
    for ang_deg in (-130, -85, -40, 15, 65, 115):
        ang = math.radians(ang_deg + sway * 0.7)
        tx, ty = 1090 + sway + math.cos(ang) * 95, 260 + math.sin(ang) * 58
        draw.line([(1090 + sway, 260), (tx, ty)], fill=(54, 128, 58), width=16)

    # Ground grass & warm dirt road
    draw.rectangle([0, 490, w, h], fill=(118, 178, 86))
    draw.polygon([(0, 525), (w, 525), (w, 650), (0, 650)], fill=(214, 178, 126))
    draw.line([(0, 525), (w, 525)], fill=(168, 132, 86), width=4)
    draw.line([(0, 650), (w, 650)], fill=(168, 132, 86), width=4)


def draw_ramesh(draw: ImageDraw.ImageDraw, cx: float, ground_y: float, t: float, walk_phase: float, is_waving: bool) -> None:
    outline = (48, 34, 24)
    skin = (212, 152, 108)
    skin_dark = (186, 128, 88)
    kurta = (250, 247, 238)
    dhoti = (240, 232, 212)
    hair = (36, 30, 28)
    red_pouch = (204, 52, 48)

    # Walk bounce
    bob = abs(math.sin(walk_phase)) * (-10 if not is_waving else 0)
    hip_x, hip_y = cx, ground_y - 108 + bob
    shoulder_x, shoulder_y = cx, hip_y - 86

    # Shadow on ground
    shadow_w = 56 - abs(bob) * 1.2
    draw.ellipse([cx - shadow_w, ground_y - 10, cx + shadow_w, ground_y + 10], fill=(156, 126, 86))

    # Swing angles
    if is_waving:
        l_thigh, l_shin = -8, -4
        r_thigh, r_shin = 8, 4
        l_arm, l_fore = -18, 22
        r_arm = -142 + math.sin(t * 9.0) * 18
        r_fore = -28 + math.sin(t * 9.0 - 0.5) * 26
    else:
        l_thigh = math.sin(walk_phase) * 32
        l_shin = max(-38, -math.cos(walk_phase) * 30 - 6)
        r_thigh = math.sin(walk_phase + math.pi) * 32
        r_shin = max(-38, -math.cos(walk_phase + math.pi) * 30 - 6)
        l_arm = math.sin(walk_phase + math.pi) * 28
        l_fore = 18 + max(0, math.sin(walk_phase + math.pi) * 18)
        r_arm = math.sin(walk_phase) * 28
        r_fore = 18 + max(0, math.sin(walk_phase) * 18)

    # --- BACK LEG (Left) ---
    lk_x, lk_y = joint_end(hip_x - 8, hip_y, 52, l_thigh)
    lf_x, lf_y = joint_end(lk_x, lk_y, 52, l_thigh + l_shin)
    draw_capsule(draw, hip_x - 8, hip_y, lk_x, lk_y, 26, dhoti, outline)
    draw_capsule(draw, lk_x, lk_y, lf_x, lf_y, 20, skin_dark, outline)
    draw.ellipse([lf_x - 10, lf_y - 6, lf_x + 26, lf_y + 10], fill=(92, 62, 42), outline=outline, width=2)

    # --- BACK ARM (Left) carrying red pouch ---
    le_x, le_y = joint_end(shoulder_x - 12, shoulder_y + 6, 44, l_arm)
    lh_x, lh_y = joint_end(le_x, le_y, 40, l_arm + l_fore)
    draw_capsule(draw, shoulder_x - 12, shoulder_y + 6, le_x, le_y, 20, kurta, outline)
    draw_capsule(draw, le_x, le_y, lh_x, lh_y, 16, skin_dark, outline)
    # Red cloth pouch swinging in left hand
    draw.ellipse([lh_x - 14, lh_y + 2, lh_x + 14, lh_y + 30], fill=red_pouch, outline=outline, width=2)
    draw.polygon([(lh_x - 6, lh_y + 4), (lh_x + 6, lh_y + 4), (lh_x, lh_y - 8)], fill=(232, 184, 62), outline=outline)

    # --- FRONT LEG (Right) ---
    rk_x, rk_y = joint_end(hip_x + 8, hip_y, 52, r_thigh)
    rf_x, rf_y = joint_end(rk_x, rk_y, 52, r_thigh + r_shin)
    draw_capsule(draw, hip_x + 8, hip_y, rk_x, rk_y, 26, dhoti, outline)
    draw_capsule(draw, rk_x, rk_y, rf_x, rf_y, 20, skin, outline)
    draw.ellipse([rf_x - 10, rf_y - 6, rf_x + 26, rf_y + 10], fill=(104, 70, 48), outline=outline, width=2)

    # --- TORSO (White Kurta) ---
    draw.rounded_rectangle(
        [cx - 32, shoulder_y - 4, cx + 32, hip_y + 16],
        radius=20,
        fill=kurta,
        outline=outline,
        width=3,
    )
    # Kurta collar & buttons
    draw.line([(cx + 4, shoulder_y - 2), (cx + 4, shoulder_y + 36)], fill=(195, 188, 172), width=3)
    # Warm shoulder gamchha/scarf stripe
    draw.line([(cx - 26, shoulder_y + 4), (cx - 4, shoulder_y + 52)], fill=(204, 62, 54), width=10)

    # --- HEAD (nodding + blinking + smiling) ---
    nod = math.sin(t * 3.5) * 3
    head_cx, head_cy = cx + 2, shoulder_y - 38 + nod
    # Neck
    draw.rectangle([head_cx - 10, head_cy + 14, head_cx + 10, shoulder_y + 4], fill=skin, outline=outline, width=2)
    # Head oval
    draw.ellipse([head_cx - 30, head_cy - 32, head_cx + 30, head_cy + 30], fill=skin, outline=outline, width=3)
    # Hair cap
    draw.pieslice([head_cx - 32, head_cy - 35, head_cx + 32, head_cy + 14], start=180, end=360, fill=hair, outline=outline, width=2)
    # Eye (blink every ~2.6s)
    blinking = (t % 2.6) > 2.45
    ex, ey = head_cx + 13, head_cy - 4
    if blinking:
        draw.line([(ex - 5, ey), (ex + 5, ey)], fill=outline, width=3)
    else:
        draw.ellipse([ex - 5, ey - 6, ex + 5, ey + 6], fill=(30, 24, 22))
        draw.ellipse([ex - 1, ey - 4, ex + 2, ey - 1], fill=(255, 255, 255))
    # Mustache
    draw.arc([head_cx + 4, head_cy + 5, head_cx + 24, head_cy + 15], start=190, end=350, fill=hair, width=4)
    # Warm smile
    mouth_open = 6 if is_waving and math.sin(t * 8) > 0 else 2
    draw.arc([head_cx + 5, head_cy + 8, head_cx + 22, head_cy + 18 + mouth_open], start=10, end=170, fill=(138, 46, 42), width=3)

    # --- FRONT ARM (Right) — swings while walking, waves at end ---
    re_x, re_y = joint_end(shoulder_x + 14, shoulder_y + 6, 44, r_arm)
    rh_x, rh_y = joint_end(re_x, re_y, 40, r_arm + r_fore)
    draw_capsule(draw, shoulder_x + 14, shoulder_y + 6, re_x, re_y, 20, kurta, outline)
    draw_capsule(draw, re_x, re_y, rh_x, rh_y, 16, skin, outline)
    draw.ellipse([rh_x - 10, rh_y - 10, rh_x + 10, rh_y + 10], fill=skin, outline=outline, width=2)


def render_demo(out_mp4: Path, width: int = 1280, height: int = 720, fps: int = 30, duration: float = 10.0) -> None:
    ffmpeg = find_ffmpeg()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    total_frames = int(fps * duration)
    font_title = load_font(28, bold=True)
    font_sub = load_font(20, bold=False)

    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-s",
        f"{width}x{height}",
        "-pix_fmt",
        "rgb24",
        "-r",
        str(fps),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "22",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    for f in range(total_frames):
        t = f / fps
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)
        draw_background(draw, width, height, t)

        # 0–6s: walk from x=260 to x=680; 6–10s: stop & wave!
        if t < 6.0:
            prog = t / 6.0
            cx = 260 + prog * 420
            walk_phase = t * 6.5
            is_waving = False
            caption = "Walk Cycle: articulated legs, arms & swinging red pouch"
        else:
            cx = 680
            walk_phase = 0.0
            is_waving = True
            caption = "Wave & Blink: joint-based arm wave, nodding head & eye blink"

        draw_ramesh(draw, cx=cx, ground_y=595, t=t, walk_phase=walk_phase, is_waving=is_waving)

        # Top-left HUD badge
        draw.rounded_rectangle([32, 24, 520, 96], radius=16, fill=(15, 23, 42))
        draw.text((52, 34), "2D Rigged Character Demo - Ramesh", font=font_title, fill=(248, 250, 252))
        draw.text((52, 68), caption, font=font_sub, fill=(125, 211, 252))

        proc.stdin.write(img.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.read().decode("utf-8", errors="ignore"))

    size_kb = out_mp4.stat().st_size / 1024
    print(f"[done] {out_mp4} ({duration:.1f}s, {total_frames} frames, {size_kb:.1f} KB)")


if __name__ == "__main__":
    render_demo(Path("/home/user/openmontage-arena/output/ramesh_2d_rig_demo.mp4"))
