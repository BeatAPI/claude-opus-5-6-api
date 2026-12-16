#!/usr/bin/env python3
"""Deterministic HTML -> 60fps MP4 renderer using window.seek(t) + Playwright + FFmpeg."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path


def render_html_to_mp4(html_path: Path, out_mp4: Path, duration: float, fps: int, width: int, height: int):
    from playwright.sync_api import sync_playwright

    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found on PATH.")
    total_frames = max(1, int(round(duration * fps)))
    with tempfile.TemporaryDirectory(prefix="opus-seek-frames-") as tmp:
        tmp_dir = Path(tmp)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(html_path.resolve().as_uri(), wait_until="load")
            has_seek = page.evaluate("typeof window.seek === 'function'")
            if not has_seek:
                raise RuntimeError("Input HTML must expose window.seek(t) for deterministic frame capture.")
            for i in range(total_frames):
                t = i / fps
                page.evaluate("(sec) => window.seek(sec)", t)
                page.screenshot(path=str(tmp_dir / f"frame_{i:06d}.png"))
            browser.close()
        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(fps),
            "-i", str(tmp_dir / "frame_%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
            str(out_mp4),
        ], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Render deterministic window.seek(t) HTML animation to MP4.")
    ap.add_argument("html", type=Path, help="Path to single-file HTML exposing window.seek(t)")
    ap.add_argument("output", type=Path, help="Output MP4 file path")
    ap.add_argument("--duration", type=float, default=4.0)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    args = ap.parse_args()
    render_html_to_mp4(args.html, args.output, args.duration, args.fps, args.width, args.height)
