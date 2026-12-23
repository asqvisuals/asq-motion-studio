"""Automated technical QA inspector & visual contact sheet generator for ASQ Studio."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps


def inspect_mp4(mp4_path: Path, sample_count: int = 6) -> Dict[str, Any]:
    """Run automated ffprobe, ebur128 loudness, blank/frozen frame, and AV-sync checks."""
    report: Dict[str, Any] = {
        "file": str(mp4_path),
        "exists": mp4_path.exists(),
        "issues": [],
        "checks": {},
        "note": "Automated technical checks only; human artistic inspection is still required.",
    }
    if not mp4_path.exists():
        report["issues"].append("Output MP4 does not exist.")
        return report

    report["file_mb"] = round(mp4_path.stat().st_size / (1024 * 1024), 2)

    # Video & audio streams
    vp = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels", "-of", "json", str(mp4_path)],
        capture_output=True, text=True, shell=False,
    )
    streams = json.loads(vp.stdout or "{}").get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    report["video"] = v_stream
    report["audio"] = a_stream

    if not v_stream:
        report["issues"].append("Missing video stream.")
        return report

    if a_stream and v_stream.get("duration") and a_stream.get("duration"):
        diff = abs(float(v_stream["duration"]) - float(a_stream["duration"]))
        report["checks"]["av_duration_diff_s"] = round(diff, 3)
        if diff > 0.25:
            report["issues"].append(f"Audio/video duration mismatch: {diff:.2f}s")

    # Loudness & true peak via ebur128
    if a_stream:
        eb = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
            capture_output=True, text=True, shell=False,
        )
        m_lufs = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", eb.stderr or "")
        m_peak = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", eb.stderr or "")
        if m_lufs:
            report["checks"]["lufs"] = float(m_lufs[-1])
        if m_peak:
            tp = float(m_peak[-1])
            report["checks"]["true_peak_dbfs"] = tp
            if tp > -0.2:
                report["issues"].append(f"Possible audio clipping (true peak {tp} dBFS).")

    # Blank / frozen frame inspection with OpenCV
    cap = cv2.VideoCapture(str(mp4_path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    blank_frames = 0
    frozen_pairs = 0
    prev = None
    step = max(1, total // max(2, sample_count))
    for idx in range(0, total, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if float(gray.mean()) < 2.0 and float(gray.std()) < 1.5:
            blank_frames += 1
        if prev is not None and float(np.mean(np.abs(gray.astype(np.float32) - prev.astype(np.float32)))) < 0.25:
            frozen_pairs += 1
        prev = gray
    cap.release()
    report["checks"]["blank_sampled"] = blank_frames
    report["checks"]["frozen_pairs_sampled"] = frozen_pairs
    if blank_frames > 0:
        report["issues"].append(f"Detected {blank_frames} nearly blank frame(s) in sample.")
    report["ok"] = len(report["issues"]) == 0
    return report


def generate_contact_sheet(images: List[Path], out_png: Path, title: str = "ASQ Visual Contact Sheet", cols: int = 3) -> Path:
    """Create a labeled grid contact sheet PNG from representative rendered frames."""
    imgs = [p for p in images if p.exists()]
    if not imgs:
        raise ValueError("No existing image paths provided for contact sheet.")
    rows = (len(imgs) + cols - 1) // cols
    tw, th, pad, top = 420, 420, 24, 72
    W = pad + cols * (tw + pad)
    H = top + pad + rows * (th + 36 + pad)
    sheet = Image.new("RGB", (W, H), (11, 14, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 24), title, fill=(255, 255, 255))

    for i, p in enumerate(imgs):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = top + pad + r * (th + 36 + pad)
        pic = ImageOps.contain(Image.open(p).convert("RGB"), (tw, th))
        draw.rectangle([x - 2, y - 2, x + tw + 2, y + th + 2], fill=(22, 28, 44))
        sheet.paste(pic, (x + (tw - pic.width) // 2, y + (th - pic.height) // 2))
        draw.text((x, y + th + 8), p.name, fill=(180, 210, 240))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png, "PNG")
    return out_png
