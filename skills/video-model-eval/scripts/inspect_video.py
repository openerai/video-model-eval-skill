#!/usr/bin/env python3
"""Inspect video metadata and optionally extract timestamped frames; no scoring."""
import argparse
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--output", type=Path, help="Metadata JSON; stdout when omitted")
    ap.add_argument("--frames-dir", type=Path, help="Optional new directory for PNG frames")
    ap.add_argument("--times", nargs="*", type=float, default=[], help="Exact requested sample times in seconds")
    a = ap.parse_args()
    try:
        if not shutil.which("ffprobe"):
            raise ValueError("ffprobe is required; metadata inspection not run")
        source = a.video.resolve(strict=True)
        if a.output and a.output.resolve() == source:
            raise ValueError("output must not overwrite the input video")
        p = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(source)], capture_output=True, text=True, check=True)
        probe = json.loads(p.stdout)
        video = next((s for s in probe["streams"] if s["codec_type"] == "video"), None)
        if video is None:
            raise ValueError("no video stream")
        duration = float(probe["format"].get("duration", video.get("duration", 0)))
        if duration <= 0:
            raise ValueError("duration is unavailable")
        h = hashlib.sha256()
        with source.open("rb") as f:
            for chunk in iter(lambda: f.read(1024*1024), b""):
                h.update(chunk)
        result = {"video": str(source), "sha256": h.hexdigest(), "duration_s": duration,
                  "width": video["width"], "height": video["height"],
                  "avg_frame_rate": video.get("avg_frame_rate"), "r_frame_rate": video.get("r_frame_rate"),
                  "codec": video.get("codec_name"), "has_audio": any(s["codec_type"] == "audio" for s in probe["streams"]),
                  "frames": [], "note": "Metadata and sampled frames do not establish motion quality or a full-video review."}
        if a.times and not a.frames_dir:
            raise ValueError("--times requires --frames-dir")
        if a.frames_dir:
            if not a.times:
                raise ValueError("--frames-dir requires explicit --times")
            if not shutil.which("ffmpeg"):
                raise ValueError("ffmpeg is required for frame extraction")
            if len(a.times) > 120 or any(not math.isfinite(t) or not 0 <= t < duration for t in a.times):
                raise ValueError("provide at most 120 finite timestamps in [0,duration)")
            a.frames_dir.mkdir(parents=True, exist_ok=False)
            for i,t in enumerate(a.times):
                target = a.frames_dir.resolve() / f"frame-{i:03d}-requested-{t:.3f}s.png"
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-i", str(source), "-ss", str(t), "-frames:v", "1", str(target)], check=True, capture_output=True)
                if not target.exists():
                    raise ValueError(f"no frame extracted at {t}s")
                result["frames"].append({"requested_time_s": t, "file": str(target)})
            result["sampling_note"] = "Requested timestamps; decoded frames may be quantized to source frame timestamps. Inspect the original clip for exact event timing."
        text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if a.output:
            a.output.write_text(text, encoding="utf-8")
        else:
            print(text, end="")
    except (ValueError, OSError, subprocess.CalledProcessError, StopIteration, KeyError) as e:
        ap.exit(2, f"Inspection failed: {e}\n")


if __name__ == "__main__":
    main()
