from pathlib import Path
import json
import unittest
from zipfile import ZipFile

OUT = Path(__file__).resolve().parents[1] / "outputs"
DOWNLOADS = OUT / "downloads"


class DownloadChecks(unittest.TestCase):
    def test_archives(self):
        manifest = (DOWNLOADS / "catalog.js").read_text().strip()
        data = json.loads(manifest.removeprefix("const downloads = ").removesuffix(";"))
        self.assertEqual(set(data["families"]), {"Sans", "HUD", "UI", "Mono", "Pilot"})
        expected = {}
        for kind, item in data["families"].items():
            folder = OUT if kind == "Pilot" else OUT / "family" / kind
            files = {f.name: f.read_bytes() for f in folder.glob("Vydno*")
                     if f.suffix in (".ttf", ".woff2")}
            self.assertEqual(set(files), {f"Vydno{kind}-{style}.{ext}"
                                         for style in item["styles"] for ext in ("ttf", "woff2")})
            files["OFL.txt"] = (OUT / "OFL.txt").read_bytes()
            self.check_archive(item["zip"], files)
            expected.update({kind + "/" + key: value for key, value in files.items()})
        self.check_archive(data["all"], expected)

    def check_archive(self, name, files):
        with ZipFile(DOWNLOADS / name) as archive:
            self.assertCountEqual(archive.namelist(), files.keys())
            for key, value in files.items():
                self.assertEqual(archive.read(key), value, key)
