#!/usr/bin/env python3
"""Inspect video metadata and optionally extract timestamped frames; no scoring."""
import argparse
from bisect import bisect_left
from fractions import Fraction
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_SAMPLES = 120
MAX_FRAMES = 500_000


def probe(source, *args):
    cmd = ["ffprobe", "-v", "error", *args, "-of", "json", str(source)]
    return json.loads(subprocess.run(cmd, capture_output=True, check=True).stdout)


def timeline(source):
    """Decode in display order. Keep the exact timestamp ticks, never infer from FPS."""
    command = ["ffprobe", "-v", "error", "-select_streams", "V:0", "-show_frames",
               "-show_entries", "frame=best_effort_timestamp,duration,pkt_duration:frame_side_data=",
               "-of", "compact=p=1:nk=0", str(source)]
    ticks = []
    with tempfile.TemporaryFile() as log, subprocess.Popen(command, stdout=subprocess.PIPE, stderr=log) as proc:
        try:
            for line in proc.stdout:
                if not line.startswith(b"frame|"):
                    continue
                if len(ticks) >= MAX_FRAMES:
                    raise ValueError(f"more than {MAX_FRAMES} decoded frames; inspect a shorter clip")
                fields = dict(x.split(b"=", 1) for x in line.strip().split(b"|") if b"=" in x)
                raw = fields.get(b"best_effort_timestamp")
                if raw in (None, b"N/A") or (ticks and int(raw) < ticks[-1]):
                    raise ValueError("missing or decreasing frame timestamps; cannot establish timing")
                ticks.append(int(raw))
            log.seek(0)
            errors = log.read(500)
            if proc.wait() or errors or not ticks:
                raise ValueError(f"could not establish frame timeline: {errors.decode('utf-8', 'replace')}")
        finally:
            if proc.poll() is None:
                proc.kill()
    last_duration = fields.get(b"duration") or fields.get(b"pkt_duration")
    return ticks, int(last_duration) if last_duration not in (None, b"N/A") else 0


def sample_windows(source, video, result, args):
    ticks, last_duration = timeline(source)
    scale = Fraction(video["time_base"])
    if scale <= 0:
        raise ValueError("invalid video time base")
    # Some containers include the initial PTS offset or a longer audio tail in their duration.
    if last_duration > 0:
        result["duration_s"] = float((ticks[-1] - ticks[0] + last_duration) * scale)
        result["duration_source"] = "decoded_video"
    result.update(first_timestamp=ticks[0], decoded_frames=len(ticks), time_base=video["time_base"])
    rows = result["frames"]
    directory = args.frames_dir.resolve()
    for requested in args.times:
        if requested >= result["duration_s"]:
            raise ValueError("requested timestamp outside the video duration")
        anchor = min(bisect_left(ticks, ticks[0] + Fraction(str(requested)) / scale), len(ticks) - 1)
        for i in range(max(0, anchor - args.neighbors), min(len(ticks), anchor + args.neighbors + 1)):
            rows.append({"requested_time_s": requested, "frame_index": i, "offset_frames": i - anchor,
                         "timestamp": ticks[i], "time_base": video["time_base"],
                         "relative_time_s": float((ticks[i] - ticks[0]) * scale),
                         "file": str(directory / f"frame-{i:06d}.png")})
    indices = sorted({row["frame_index"] for row in rows})
    if len(indices) > MAX_SAMPLES:
        raise ValueError(f"at most {MAX_SAMPLES} distinct PNGs per invocation")
    if args.output:
        report = args.output.resolve()
        if report == directory or report in directory.parents or any(
                report == Path(r["file"]) or Path(r["file"]) in report.parents for r in rows):
            raise ValueError("JSON output path collides with frame export")
    expression = "+".join(f"eq(n,{i})" for i in indices)
    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory.parent) as stage:
        # A single select pass preserves decoded order even when adjacent frame intervals differ.
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-n", "-i", str(source),
                        "-map", "0:V:0", "-vf", f"select='{expression}'", "-fps_mode", "passthrough",
                        "-frames:v", str(len(indices)), "-start_number", "0", "sample-%03d.png"],
                       cwd=stage, check=True, capture_output=True)
        files = sorted(Path(stage).glob("sample-*.png"))
        if len(files) != len(indices) or any(not p.stat().st_size for p in files):
            raise ValueError("decoded image count differs from the requested frame count")
        directory.mkdir(exist_ok=False)
        for i, sample in zip(indices, files):
            sample.rename(directory / f"frame-{i:06d}.png")
    result["sampling_note"] = (
        "Offset 0 is the first frame at or after the request, clamped to the last displayed frame. "
        "timestamp is ffprobe best_effort_timestamp in time_base ticks. relative_time_s starts at the "
        "first video frame. Frame indices and offsets follow display order. Overlapping windows share files.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--output", type=Path, help="Metadata JSON; stdout when omitted")
    ap.add_argument("--frames-dir", type=Path, help="Optional new directory for PNG frames")
    ap.add_argument("--times", nargs="+", type=float, default=[], help="Seconds from the first displayed video frame")
    ap.add_argument("--neighbors", type=int, default=0, help="Adjacent frames on each side, clipped at video boundaries")
    a = ap.parse_args()
    try:
        if not shutil.which("ffprobe"):
            raise ValueError("ffprobe is required; metadata inspection not run")
        source = a.video.resolve(strict=True)
        if a.output and (a.output.exists() or a.output.is_symlink()):
            raise ValueError("JSON output path already exists")
        if a.frames_dir and (a.frames_dir.exists() or a.frames_dir.is_symlink()):
            raise ValueError("choose a new frames directory")
        if bool(a.frames_dir) != bool(a.times) or (a.neighbors and not a.times):
            raise ValueError("sampling requires --frames-dir and --times together")
        if not 0 <= a.neighbors < MAX_SAMPLES or len(a.times) > MAX_SAMPLES or any(
                not math.isfinite(t) or t < 0 for t in a.times):
            raise ValueError("provide at most 120 finite, nonnegative timestamps and 0–119 neighbors")
        info = probe(source, "-select_streams", "V:0", "-show_format", "-show_streams")
        if not info.get("streams"):
            raise ValueError("no video stream")
        video = info["streams"][0]
        duration = float(video.get("duration") or info["format"].get("duration") or 0)
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError("duration is unavailable")
        audio = probe(source, "-select_streams", "a", "-show_entries", "stream=index")
        h = hashlib.sha256()
        with source.open("rb") as f:
            for chunk in iter(lambda: f.read(1024*1024), b""):
                h.update(chunk)
        result = {"video": str(source), "sha256": h.hexdigest(), "duration_s": duration,
                  "duration_source": "video_stream" if video.get("duration") else "container",
                  "width": video["width"], "height": video["height"],
                  "avg_frame_rate": video.get("avg_frame_rate"), "r_frame_rate": video.get("r_frame_rate"),
                  "codec": video.get("codec_name"), "has_audio": bool(audio.get("streams")),
                  "frames": [], "note": "Metadata and sampled frames do not establish motion quality or a full-video review."}
        if a.frames_dir:
            if not shutil.which("ffmpeg"):
                raise ValueError("ffmpeg is required for frame extraction")
            sample_windows(source, video, result, a)
        text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if a.output:
            a.output.parent.mkdir(parents=True, exist_ok=True)
            with a.output.open("x", encoding="utf-8") as output:
                output.write(text)
        else:
            sys.stdout.buffer.write(text.encode("utf-8"))
    except subprocess.CalledProcessError as e:
        ap.exit(2, f"Inspection failed: {e.stderr.decode('utf-8', 'replace')[-500:]}\n")
    except (ValueError, OSError, ZeroDivisionError, KeyError) as e:
        ap.exit(2, f"Inspection failed: {e}\n")


if __name__ == "__main__":
    main()
