#!/usr/bin/env python3
"""Technical QC facts for one generated clip; never a quality or capability score.

Reports duration/size/fps against expectations, variable frame rate, scene cuts,
black and frozen spans, near-duplicate frame ratio, loudness and silence, and
optionally first-frame similarity to an I2V start image, first/last frame export,
a contact sheet with optional 9:16 safe-zone guides, and source-video
correspondence for V2V. Requires ffprobe and ffmpeg on PATH.
"""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

NOTE = ("Technical facts only. Cuts, freezes, duplicates and loudness do not establish "
        "motion quality, instruction following or a full-video review.")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def ffmpeg_log(source, filters, audio=False):
    """Run an analysis filter over one stream and return ffmpeg's log text."""
    stream = ["-vn", "-af", filters] if audio else ["-an", "-vf", filters]
    p = run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "info", "-i", str(source), *stream, "-f", "null", "-"])
    if p.returncode != 0:
        raise ValueError(f"ffmpeg analysis failed ({filters.split('=')[0]}): {p.stderr.strip()[-300:]}")
    return p.stderr


def fraction(text):
    if not text or text in ("0/0", "N/A"):
        return None
    if "/" in text:
        a, b = text.split("/", 1)
        return float(a) / float(b) if float(b) else None
    return float(text)


def probe(source):
    p = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(source)])
    if p.returncode != 0:
        raise ValueError(f"ffprobe failed: {p.stderr.strip()[-300:]}")
    data = json.loads(p.stdout)
    video = next((s for s in data["streams"] if s.get("codec_type") == "video"), None)
    if video is None:
        raise ValueError("no video stream")
    audio = next((s for s in data["streams"] if s.get("codec_type") == "audio"), None)
    duration = float(data["format"].get("duration") or video.get("duration") or 0)
    if duration <= 0:
        raise ValueError("duration is unavailable")
    c = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
             "-show_entries", "stream=nb_read_frames", "-of", "json", str(source)])
    frames = None
    if c.returncode == 0:
        value = json.loads(c.stdout)["streams"][0].get("nb_read_frames")
        frames = int(value) if value and value.isdigit() else None
    avg, real = fraction(video.get("avg_frame_rate")), fraction(video.get("r_frame_rate"))
    return {
        "duration_s": duration, "width": video["width"], "height": video["height"],
        "avg_fps": avg, "r_fps": real, "frame_count": frames,
        "variable_frame_rate_suspected": bool(avg and real and abs(avg - real) / real > 0.005),
        "codec": video.get("codec_name"), "pix_fmt": video.get("pix_fmt"),
        "color_space": video.get("color_space"), "color_primaries": video.get("color_primaries"),
        "color_transfer": video.get("color_transfer"),
        "bit_rate": int(data["format"]["bit_rate"]) if str(data["format"].get("bit_rate", "")).isdigit() else None,
        "has_audio": audio is not None,
        "audio": None if audio is None else {"codec": audio.get("codec_name"),
                                              "sample_rate": int(audio["sample_rate"]) if str(audio.get("sample_rate", "")).isdigit() else None,
                                              "channels": audio.get("channels")},
    }


def spans(log, start_key, end_key, duration):
    starts = [float(x) for x in re.findall(start_key + r"[:=]\s*(-?[0-9.]+)", log)]
    ends = [float(x) for x in re.findall(end_key + r"[:=]\s*(-?[0-9.]+)", log)]
    out = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else duration
        out.append([round(max(s, 0.0), 3), round(min(e, duration), 3)])
    return out


def scene_cuts(source, threshold):
    log = ffmpeg_log(source, f"select='gt(scene,{threshold})',showinfo")
    return [round(float(x), 3) for x in re.findall(r"Parsed_showinfo.*?pts_time:\s*([0-9.]+)", log)]


def duplicate_ratio(source, total):
    if not total:
        return None, None
    log = ffmpeg_log(source, "mpdecimate,showinfo")
    kept = len(re.findall(r"Parsed_showinfo[^\n]*\bn:\s*\d+", log))
    return kept, round(1 - kept / total, 4)


def loudness(source):
    log = ffmpeg_log(source, "ebur128=peak=true", audio=True)
    summary = log[log.rfind("Summary:"):] if "Summary:" in log else log
    def grab(pattern):
        m = re.search(pattern, summary)
        if not m:
            return None
        return None if m.group(1) in ("-inf", "inf", "nan") else float(m.group(1))
    return {"integrated_lufs": grab(r"I:\s*(-?inf|-?[0-9.]+)\s*LUFS"),
            "loudness_range_lu": grab(r"LRA:\s*(-?inf|-?[0-9.]+)\s*LU"),
            "true_peak_dbfs": grab(r"Peak:\s*(-?inf|-?[0-9.]+)\s*dBFS")}


def similarity(source, image, width, height):
    """SSIM/PSNR between frame 0 and a still, after scaling the still to the video size."""
    graph = (f"[0:v]trim=end_frame=1,setpts=PTS-STARTPTS,format=yuv420p[a];"
             f"[1:v]scale={width}:{height}:flags=bicubic,format=yuv420p[b];[a][b]{{}}")
    result = {}
    for name, pattern in (("ssim", r"All:\s*([0-9.]+)"), ("psnr", r"average:\s*([0-9.]+|inf)")):
        p = run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(source), "-i", str(image),
                 "-filter_complex", graph.format(name), "-f", "null", "-"])
        if p.returncode != 0:
            raise ValueError(f"first-frame {name} failed: {p.stderr.strip()[-300:]}")
        m = re.search(pattern, p.stderr)
        result[name] = None if not m or m.group(1) == "inf" else float(m.group(1))
    return result


def image_size(image):
    p = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", str(image)])
    if p.returncode != 0:
        raise ValueError(f"cannot read image: {p.stderr.strip()[-200:]}")
    s = json.loads(p.stdout)["streams"][0]
    return s["width"], s["height"]


def new_file(path):
    path = path.resolve()
    if path.exists():
        raise ValueError(f"refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def export_frame(source, target, last):
    target = new_file(target)
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-v", "error"]
    cmd += (["-sseof", "-1", "-i", str(source), "-update", "1"] if last else ["-i", str(source), "-frames:v", "1"])
    p = run(cmd + [str(target)])
    if p.returncode != 0 or not target.exists():
        raise ValueError(f"frame export failed: {p.stderr.strip()[-300:]}")
    return str(target)


FONT_CANDIDATES = ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf",
                   "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf")


def label_filters(font):
    style = "text='%{pts\\:hms}':x=8:y=8:fontsize=h/14:fontcolor=white:box=1:boxcolor=black@0.6"
    fonts = [font] if font else [f for f in FONT_CANDIDATES if Path(f).is_file()]
    out = [f"drawtext=fontfile='{str(Path(f).as_posix()).replace(':', chr(92) + ':')}':{style}" for f in fonts[:1]]
    return out + [f"drawtext={style}"]


def contact_sheet(source, target, duration, cols, rows, safe_zone, font=None):
    target = new_file(target)
    n = cols * rows
    base = [f"fps={n}/{duration:.6f}"]
    if safe_zone:
        top, bottom = safe_zone
        base += [f"drawbox=x=0:y=0:w=iw:h=ih*{top}:color=red@0.35:t=fill",
                 f"drawbox=x=0:y=ih*{1 - bottom}:w=iw:h=ih*{bottom}:color=red@0.35:t=fill"]
    tail = ["scale=360:-2", f"tile={cols}x{rows}:padding=4:margin=4"]
    notes = []
    attempts = [base + [label] + tail for label in label_filters(font)] + [base + tail]
    for i, chain in enumerate(attempts):
        if i == len(attempts) - 1:
            notes.append("timecode labels unavailable (no usable font for drawtext); sheet drawn without labels")
        p = run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-i", str(source),
                 "-vf", ",".join(chain), "-frames:v", "1", str(target)])
        if p.returncode == 0 and target.exists():
            break
        if target.exists():
            target.unlink()
    else:
        raise ValueError("contact sheet failed")
    times = [round(i * duration / n, 3) for i in range(n)]
    return {"file": str(target), "grid": f"{cols}x{rows}", "approx_times_s": times,
            "safe_zone_guides": None if not safe_zone else {"top_fraction": safe_zone[0], "bottom_fraction": safe_zone[1]},
            "notes": notes}


def parse_size(text):
    m = re.fullmatch(r"(\d+)[xX](\d+)", text or "")
    if not m:
        raise argparse.ArgumentTypeError("use WIDTHxHEIGHT, e.g. 1080x1920")
    return int(m.group(1)), int(m.group(2))


def parse_zone(text):
    try:
        top, bottom = (float(x) for x in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("use TOP,BOTTOM fractions, e.g. 0.15,0.25")
    if not (0 <= top < 0.5 and 0 <= bottom < 0.5):
        raise argparse.ArgumentTypeError("fractions must be in [0,0.5)")
    return top, bottom


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--output", type=Path, help="QC JSON; stdout when omitted")
    ap.add_argument("--expect-duration", type=float)
    ap.add_argument("--duration-tolerance", type=float, default=0.1)
    ap.add_argument("--expect-size", type=parse_size, help="WIDTHxHEIGHT")
    ap.add_argument("--expect-fps", type=float)
    ap.add_argument("--expect-audio", choices=("yes", "no"))
    ap.add_argument("--scene-threshold", type=float, default=0.3, help="ffmpeg scene score for cut candidates (0-1)")
    ap.add_argument("--freeze-min", type=float, default=0.5, help="minimum frozen span in seconds")
    ap.add_argument("--compare-first-frame", type=Path, help="I2V start image to compare with frame 0")
    ap.add_argument("--first-frame", type=Path, help="export frame 0 as a new PNG")
    ap.add_argument("--last-frame", type=Path, help="export the last frame as a new PNG (for chaining)")
    ap.add_argument("--contact-sheet", type=Path, help="new image file with a tiled overview")
    ap.add_argument("--sheet-grid", default="4x3", help="COLSxROWS for the contact sheet")
    ap.add_argument("--safe-zone", nargs="?", const="0.15,0.25", type=parse_zone,
                    help="draw top/bottom UI zones on the sheet (default 0.15,0.25)")
    ap.add_argument("--font", help="TTF/OTF file for contact-sheet timecodes (auto-detected when omitted)")
    ap.add_argument("--source-video", type=Path, help="V2V source clip for correspondence facts")
    a = ap.parse_args()
    try:
        for tool in ("ffprobe", "ffmpeg"):
            if not shutil.which(tool):
                raise ValueError(f"{tool} is required; QC not run")
        source = a.video.resolve(strict=True)
        if a.output and a.output.resolve() == source:
            raise ValueError("output must not overwrite the input video")
        meta = probe(source)
        d = meta["duration_s"]
        h = hashlib.sha256()
        with source.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        flags = []
        cuts = scene_cuts(source, a.scene_threshold)
        black = spans(ffmpeg_log(source, "blackdetect=d=0.1:pix_th=0.10"), "black_start", "black_end", d)
        freeze = spans(ffmpeg_log(source, f"freezedetect=n=-60dB:d={a.freeze_min}"),
                       r"lavfi\.freezedetect\.freeze_start", r"lavfi\.freezedetect\.freeze_end", d)
        kept, dup = duplicate_ratio(source, meta["frame_count"])
        result = {"video": str(source), "sha256": h.hexdigest(), "metadata": meta,
                  "scene_cut_candidates_s": cuts, "scene_threshold": a.scene_threshold,
                  "black_segments_s": black, "freeze_segments_s": freeze,
                  "unique_frames_after_mpdecimate": kept, "duplicate_frame_ratio": dup,
                  "audio_analysis": None, "first_frame_match": None, "exports": {},
                  "source_correspondence": None, "flags": [], "note": NOTE}
        if a.expect_duration is not None and abs(d - a.expect_duration) > a.duration_tolerance:
            flags.append(f"DURATION_MISMATCH: {d:.3f}s vs expected {a.expect_duration}s")
        if a.expect_size and (meta["width"], meta["height"]) != a.expect_size:
            flags.append(f"SIZE_MISMATCH: {meta['width']}x{meta['height']} vs expected {a.expect_size[0]}x{a.expect_size[1]}")
        if a.expect_fps and meta["avg_fps"] and abs(meta["avg_fps"] - a.expect_fps) / a.expect_fps > 0.01:
            flags.append(f"FPS_MISMATCH: {meta['avg_fps']:.3f} vs expected {a.expect_fps}")
        if meta["variable_frame_rate_suspected"]:
            flags.append("VFR_SUSPECTED: avg and real frame rates differ")
        if a.expect_audio == "yes" and not meta["has_audio"]:
            flags.append("AUDIO_MISSING")
        if a.expect_audio == "no" and meta["has_audio"]:
            flags.append("AUDIO_PRESENT_UNREQUESTED: listen for unrequested music or voice")
        if cuts:
            flags.append(f"SCENE_CUT_CANDIDATES: {len(cuts)} (verify by playback; fast motion or flashes can trigger)")
        if any(s <= 0.05 for s, _ in black):
            flags.append("BLACK_AT_START")
        if any(e >= d - 0.05 for _, e in black):
            flags.append("BLACK_AT_END")
        if any(e >= d - 0.05 for _, e in freeze):
            flags.append("FREEZE_AT_END: check whether pixels are stuck or the subject simply holds still")
        elif freeze:
            flags.append(f"FREEZE_SEGMENTS: {len(freeze)} (a held pose can also trigger)")
        if dup is not None and dup > 0.2:
            flags.append(f"HIGH_DUPLICATE_RATIO: {dup:.2f} (interpolated/held frames or very static content)")
        if meta["has_audio"]:
            audio = loudness(source)
            audio["silence_segments_s"] = spans(ffmpeg_log(source, "silencedetect=noise=-50dB:d=0.5", audio=True),
                                                "silence_start", "silence_end", d)
            result["audio_analysis"] = audio
            if audio["true_peak_dbfs"] is not None and audio["true_peak_dbfs"] > -1.0:
                flags.append(f"AUDIO_TRUE_PEAK_HIGH: {audio['true_peak_dbfs']} dBFS (> -1 dBFS)")
            if audio["integrated_lufs"] is None or any(e - s >= d - 0.1 for s, e in audio["silence_segments_s"]):
                flags.append("AUDIO_SILENT: track exists but is silent")
        if a.compare_first_frame:
            img = a.compare_first_frame.resolve(strict=True)
            iw, ih = image_size(img)
            match = {"image": str(img), "image_size": f"{iw}x{ih}", **similarity(source, img, meta["width"], meta["height"])}
            if abs(iw / ih - meta["width"] / meta["height"]) > 0.01:
                match["warning"] = "aspect ratios differ; the still was stretched for comparison, so values are not reliable"
            result["first_frame_match"] = match
        if a.first_frame:
            result["exports"]["first_frame"] = export_frame(source, a.first_frame, last=False)
        if a.last_frame:
            result["exports"]["last_frame"] = export_frame(source, a.last_frame, last=True)
        if a.contact_sheet:
            m = re.fullmatch(r"(\d+)x(\d+)", a.sheet_grid)
            if not m or not (1 <= int(m.group(1)) * int(m.group(2)) <= 64):
                raise ValueError("--sheet-grid must be COLSxROWS with at most 64 cells")
            result["exports"]["contact_sheet"] = contact_sheet(source, a.contact_sheet, d, int(m.group(1)), int(m.group(2)), a.safe_zone, a.font)
        if a.source_video:
            src = probe(a.source_video.resolve(strict=True))
            corr = {"source_duration_s": src["duration_s"], "source_size": f"{src['width']}x{src['height']}",
                    "source_avg_fps": src["avg_fps"], "source_frame_count": src["frame_count"],
                    "duration_delta_s": round(d - src["duration_s"], 3),
                    "same_size": (src["width"], src["height"]) == (meta["width"], meta["height"]),
                    "same_frame_count": src["frame_count"] == meta["frame_count"] if src["frame_count"] and meta["frame_count"] else None,
                    "note": "Differences are expected for retiming, extension or reframing tests; judge them against the test contract."}
            result["source_correspondence"] = corr
            if not corr["same_size"] or corr["same_frame_count"] is False or abs(corr["duration_delta_s"]) > 0.05:
                flags.append("SOURCE_CORRESPONDENCE_CHANGED: size, frame count or duration differs from source")
        result["flags"] = flags
        text = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if a.output:
            a.output.write_text(text, encoding="utf-8")
        else:
            print(text, end="")
    except (ValueError, OSError, KeyError, IndexError, json.JSONDecodeError) as e:
        ap.exit(2, f"QC failed: {e}\n")


if __name__ == "__main__":
    main()
