"""Verify timestamp, picture and export behavior using locally generated clips."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("inspect_video.py")


def inspect(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-n", *args], check=True,
                          capture_output=True).stdout


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg and ffprobe")
class InspectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name) / "프레임 증거 100%"
        cls.root.mkdir()
        cls.clip = cls.root / "테스트 클립.mkv"
        # Six distinct gray levels. The first PTS is 2s; the third frame jumps from 2.1 to 2.4.
        ffmpeg("-f", "lavfi", "-i", "nullsrc=s=16x16:r=10:d=0.6,geq=lum='20+N*25':cb=128:cr=128",
               "-vf", "setpts='PTS+20+2*gte(N,2)'", "-fps_mode", "passthrough", "-c:v", "ffv1", str(cls.clip))

    def test_vfr_timestamps_and_decoded_picture_correspondence(self):
        out = self.root / "주변 프레임"
        result = inspect(self.clip, "--frames-dir", out, "--times", ".15", ".4", "--neighbors", 1)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        rows = data["frames"]
        self.assertEqual(data["decoded_frames"], 6)
        self.assertEqual(data["first_timestamp"], 2000)
        self.assertEqual(data["time_base"], "1/1000")
        self.assertEqual(data["duration_s"], .8)
        self.assertEqual([row["timestamp"] for row in rows], [2100,2400,2500]*2)
        self.assertEqual([row["relative_time_s"] for row in rows], [.1,.4,.5]*2)
        self.assertEqual([row["offset_frames"] for row in rows], [-1,0,1]*2)
        self.assertEqual([row["frame_index"] for row in rows], [1,2,3]*2)
        self.assertEqual([row["requested_time_s"] for row in rows], [.15]*3+[.4]*3)
        self.assertEqual(len(list(out.glob("*.png"))), 3)
        self.assertEqual(rows[1]["file"], rows[4]["file"])
        # Compare pixels with a full sequential decode, independent of the sampler's frame selection.
        source = ffmpeg("-i", str(self.clip), "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
        stride = 16 * 16 * 3
        for i,row in enumerate(rows[:3],1):
            pixels = ffmpeg("-i", row["file"], "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
            self.assertEqual(pixels, source[i*stride:(i+1)*stride])

    def test_edges_and_no_overwrite(self):
        out = self.root / "양 끝"
        record = out / "증거.json"
        args = (self.clip, "--frames-dir", out, "--times", "0", ".79", "--neighbors", 1, "--output", record)
        result = inspect(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        original = record.read_bytes()
        rows = json.loads(original)["frames"]
        self.assertEqual([r["frame_index"] for r in rows], [0,1,4,5])
        self.assertEqual([r["offset_frames"] for r in rows], [0,1,-1,0])
        self.assertEqual(inspect(self.clip, "--output", record).returncode, 2)
        self.assertEqual(inspect(self.clip, "--frames-dir", out, "--times", 0).returncode, 2)
        self.assertEqual(record.read_bytes(), original)

    def test_legacy_times_and_metadata(self):
        clip = self.root / "오디오.mp4"
        ffmpeg("-f", "lavfi", "-i", "testsrc2=s=64x64:r=24:d=1", "-f", "lavfi", "-i", "sine=d=1",
               "-c:v", "libx264", "-c:a", "aac", str(clip))
        metadata = json.loads(inspect(clip).stdout)
        self.assertTrue(metadata["has_audio"])
        self.assertEqual(metadata["frames"], [])
        result = inspect(clip, "--times", ".5", "--frames-dir", self.root / "기본")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads(result.stdout)["frames"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["frame_index"], 12)
        self.assertEqual(rows[0]["relative_time_s"], .5)

    def test_bad_requests_leave_no_evidence(self):
        out = self.root / "잘못된 요청"
        for args in (("--times", "nan"), ("--times", ".8"), ("--times", "0", "--neighbors", "-1"),
                     ("--times", "0", "--neighbors", "120"), ("--times", "0", "--output", out / "frame-000000.png")):
            self.assertEqual(inspect(self.clip, "--frames-dir", out, *args).returncode, 2)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
