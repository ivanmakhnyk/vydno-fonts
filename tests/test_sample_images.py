"""Image generation works without installing the recognition packages."""
import csv
from hashlib import sha256
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench"))
from local_ocr import export, render
from sample_images import EFFECTS, Settings, transform, video_frames


class SampleChecks(unittest.TestCase):
    def test_manifest(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            effects = [effect for effect in EFFECTS if effect != "video"]
            cases = render(folder, [ROOT / "outputs/VydnoPilot-Regular.ttf"], effects,
                           sizes=[20], groups=["ukr"], quick=True)
            out = folder / "export"
            export(cases, folder, out, Settings())
            with (out / "manifest.csv").open(encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual([r["effect"] for r in rows], effects)
            self.assertEqual(len(set(r["sha256"] for r in rows)), len(effects))
            for row in rows:
                path = out / row["file"]
                self.assertEqual(sha256(path.read_bytes()).hexdigest(), row["sha256"])
                with Image.open(path) as image:
                    self.assertEqual(image.mode, "RGB")
                    if row["effect"] in ("low", "medium", "dark"):
                        self.assertEqual(image.getpixel((0, 0))[0], 0 if row["effect"] == "dark" else 255)

    def test_reproducibility(self):
        line = Image.new("RGB", (81, 31), "white")
        for effect in ["gaussian", "impulse", "scene"]:
            first = transform(line, effect, Settings(), "test")
            self.assertEqual(first, transform(line, effect, Settings(), "test"))
            self.assertNotEqual(first, transform(line, effect, Settings(seed=0), "test"))
        self.assertEqual(line.getextrema(), ((255, 255),) * 3)
        for kwargs in ({"qp": 52}, {"scale": 0}, {"impulse": -1}, {"sigma": -1}):
            with self.assertRaises(ValueError):
                Settings(**kwargs)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg missing")
    def test_h264_roundtrip(self):
        lines = [Image.new("RGB", size, "white") for size in [(57, 19), (83, 24)]]
        for i, line in enumerate(lines):
            line.paste("black", (6+i*30, 4, 17+i*30, 15))
        decoded = list(video_frames(lines, 36))
        self.assertEqual([im.size for im in decoded], [im.size for im in lines])
        for i, frame in enumerate(decoded):
            self.assertNotEqual(frame, lines[i])
            self.assertLess(frame.getpixel((10+i*30, 10))[0], 64)
            self.assertGreater(frame.getpixel((40-i*30, 10))[0], 192)
