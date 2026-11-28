"""Tests for qc_video.py and blind_pack.py on synthetic ffmpeg clips (not model output)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HAVE_FF = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", *args], check=True)


def tool(name, *args):
    return subprocess.run([sys.executable, "-I", str(HERE / name), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


@unittest.skipUnless(HAVE_FF, "ffmpeg/ffprobe not installed")
class MediaToolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="vme-test-"))
        cls.clip = cls.tmp / "synthetic.mp4"
        # 0-1s black, 1-3s moving pattern, 3-4.5s frozen color, 4.5-6s static bars; 440 Hz tone; revealing title tag
        ff("-f", "lavfi", "-i", "color=black:s=320x568:r=24:d=1", "-f", "lavfi", "-i", "testsrc2=s=320x568:r=24:d=2",
           "-f", "lavfi", "-i", "color=0x3366aa:s=320x568:r=24:d=1.5", "-f", "lavfi", "-i", "smptebars=s=320x568:r=24:d=1.5",
           "-f", "lavfi", "-i", "sine=f=440:d=6:sample_rate=48000",
           "-filter_complex", "[0:v][1:v][2:v][3:v]concat=n=4:v=1:a=0,format=yuv420p[v]",
           "-map", "[v]", "-map", "4:a", "-c:v", "libx264", "-c:a", "aac", "-shortest",
           "-metadata", "title=SECRET-MODEL-NAME", str(cls.clip))
        cls.silent = cls.tmp / "silent.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=s=320x568:r=24:d=2", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
           "-t", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(cls.silent))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def qc(self, *args):
        p = tool("qc_video.py", *args)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_technical_facts_and_flags(self):
        d = self.qc(self.clip, "--expect-duration", 10, "--expect-size", "320x568", "--expect-audio", "no")
        self.assertAlmostEqual(d["metadata"]["duration_s"], 6.0, delta=0.1)
        self.assertEqual(d["metadata"]["frame_count"], 144)
        flags = " ".join(d["flags"])
        for expected in ("DURATION_MISMATCH", "BLACK_AT_START", "FREEZE_AT_END", "HIGH_DUPLICATE_RATIO", "AUDIO_PRESENT_UNREQUESTED"):
            self.assertIn(expected, flags)
        self.assertNotIn("SIZE_MISMATCH", flags)
        self.assertTrue(any(abs(t - 4.5) < 0.1 for t in d["scene_cut_candidates_s"]))
        self.assertTrue(any(abs(s - 3.0) < 0.2 for s, _ in d["freeze_segments_s"]))
        self.assertIsNotNone(d["audio_analysis"]["integrated_lufs"])
        self.assertIn("quality", d["note"].lower())

    def test_matching_expectations_raise_no_mismatch(self):
        d = self.qc(self.clip, "--expect-duration", 6, "--expect-fps", 24)
        self.assertFalse(any("MISMATCH" in f for f in d["flags"]))

    def test_silent_audio_flagged(self):
        self.assertTrue(any(f.startswith("AUDIO_SILENT") for f in self.qc(self.silent)["flags"]))

    def test_frames_sheet_first_frame_match_and_no_overwrite(self):
        work = self.tmp / "exports"
        first, last, sheet = work / "first.png", work / "last.png", work / "sheet.jpg"
        d = self.qc(self.clip, "--first-frame", first, "--last-frame", last, "--contact-sheet", sheet, "--safe-zone")
        for f in (first, last, sheet):
            self.assertTrue(f.exists())
        self.assertEqual(len(d["exports"]["contact_sheet"]["approx_times_s"]), 12)
        match = self.qc(self.clip, "--compare-first-frame", first)["first_frame_match"]
        self.assertGreater(match["ssim"], 0.95)
        far = self.qc(self.clip, "--compare-first-frame", last)["first_frame_match"]
        self.assertLess(far["ssim"], match["ssim"])
        again = tool("qc_video.py", self.clip, "--last-frame", last)
        self.assertEqual(again.returncode, 2)

    def test_source_correspondence(self):
        d = self.qc(self.silent, "--source-video", self.clip)
        self.assertFalse(d["source_correspondence"]["same_frame_count"])
        self.assertTrue(any(f.startswith("SOURCE_CORRESPONDENCE_CHANGED") for f in d["flags"]))

    def test_blind_pack(self):
        out, key = self.tmp / "review", self.tmp / "keys" / "key.json"
        bad = tool("blind_pack.py", self.clip, self.silent, "--out", out, "--key", out / "key.json")
        self.assertEqual(bad.returncode, 2)
        p = tool("blind_pack.py", self.clip, self.silent, "--out", out, "--key", key, "--strip-metadata")
        self.assertEqual(p.returncode, 0, p.stderr)
        k = json.loads(key.read_text(encoding="utf-8"))
        names = sorted(x.name for x in out.iterdir())
        self.assertIn("review-sheet.csv", names)
        self.assertEqual(len(names), 3)
        self.assertFalse(any("synthetic" in n or "silent" in n for n in names))
        originals = {Path(e["original"]).name for e in k["entries"]}
        self.assertEqual(originals, {"synthetic.mp4", "silent.mp4"})
        blinded = next(out / e["blinded_file"] for e in k["entries"] if e["original"].endswith("synthetic.mp4"))
        tags = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-of", "json", str(blinded)],
                                         capture_output=True, text=True, check=True).stdout)["format"].get("tags", {})
        self.assertNotIn("SECRET-MODEL-NAME", json.dumps(tags))
        self.assertEqual(tool("blind_pack.py", self.clip, "--out", out, "--key", self.tmp / "k2.json").returncode, 2)


if __name__ == "__main__":
    unittest.main()
