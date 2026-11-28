#!/usr/bin/env python3
"""Copy clips under random codes for blind review and write the unblinding key separately.

The review folder gets shuffled files named by code plus an empty review sheet (CSV,
UTF-8 with BOM for spreadsheet apps). The key (code -> original path, SHA-256) is
written outside that folder so reviewers do not see it. Optional --strip-metadata
remuxes with ffmpeg to drop container tags that can reveal the generator. Visible
watermarks or burned-in logos are not touched; note them as a blinding limitation.
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import random
import secrets
import shutil
import subprocess
from pathlib import Path

SHEET_COLUMNS = ["code", "file", "evaluator", "playback", "objects", "event", "gate_notes",
                 "errors_timecodes", "decision", "usable_ranges_s", "notes"]


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True, help="new or empty review folder")
    ap.add_argument("--key", type=Path, required=True, help="unblinding key JSON, outside --out")
    ap.add_argument("--link", action="store_true", help="hard-link instead of copying (same volume only)")
    ap.add_argument("--strip-metadata", action="store_true", help="remux with ffmpeg -map_metadata -1 (no re-encode)")
    a = ap.parse_args()
    try:
        out, key = a.out.resolve(), a.key.resolve()
        if out in key.parents:
            raise ValueError("the key must be stored outside the review folder")
        if key.exists():
            raise ValueError(f"refusing to overwrite existing key: {key}")
        if out.exists() and any(out.iterdir()):
            raise ValueError("review folder must be new or empty")
        if a.link and a.strip_metadata:
            raise ValueError("--link and --strip-metadata cannot be combined")
        if a.strip_metadata and not shutil.which("ffmpeg"):
            raise ValueError("ffmpeg is required for --strip-metadata")
        sources = [v.resolve(strict=True) for v in a.videos]
        if len(set(sources)) != len(sources):
            raise ValueError("duplicate input files")
        codes = set()
        while len(codes) < len(sources):
            codes.add(secrets.token_hex(3).upper())
        codes = list(codes)
        order = list(range(len(sources)))
        random.SystemRandom().shuffle(order)
        out.mkdir(parents=True, exist_ok=True)
        entries = []
        for code, idx in zip(codes, order):
            src = sources[idx]
            target = out / f"{code}{src.suffix.lower()}"
            if a.strip_metadata:
                p = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-n", "-i", str(src),
                                    "-map", "0", "-map_metadata", "-1", "-map_chapters", "-1", "-c", "copy", str(target)],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace")
                if p.returncode != 0:
                    raise ValueError(f"metadata strip failed for {src.name}: {p.stderr.strip()[-200:]}")
            elif a.link:
                os.link(src, target)
            else:
                shutil.copy2(src, target)
            entries.append({"code": code, "blinded_file": target.name, "original": str(src),
                            "original_sha256": sha256(src), "blinded_sha256": sha256(target)})
        entries.sort(key=lambda e: e["code"])
        with (out / "review-sheet.csv").open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(SHEET_COLUMNS)
            for e in entries:
                w.writerow([e["code"], e["blinded_file"]] + [""] * (len(SHEET_COLUMNS) - 2))
        key.parent.mkdir(parents=True, exist_ok=True)
        key.write_text(json.dumps({"created": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                                   "review_folder": str(out), "metadata_stripped": a.strip_metadata,
                                   "limitations": "Visible watermarks, logos or a model's recognizable look can still reveal the source.",
                                   "entries": entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"review_folder": str(out), "clips": len(entries), "key": str(key)}, ensure_ascii=False))
    except (ValueError, OSError) as e:
        ap.exit(2, f"Blind pack failed: {e}\n")


if __name__ == "__main__":
    main()
