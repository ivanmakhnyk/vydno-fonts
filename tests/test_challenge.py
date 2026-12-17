import csv
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bench"))
from challenge import corpus
from scorecard import alignment, compare


class ChallengeTests(unittest.TestCase):
    def test_coverage(self):
        items = corpus(16039)
        self.assertEqual(items, corpus(16039))
        self.assertEqual(len(set(items["codes"])),10000)
        self.assertEqual(set(items["timer"]),{f"{m:02}:{s:02}" for m in range(60) for s in range(60)})
        for lang in ("ukr","eng"):
            self.assertEqual(len(set(items[lang])),1000)

    def test_edits(self):
        self.assertEqual(list(alignment("B8","88")),[("B","8")])
        self.assertEqual(list(alignment("a b","ab")),[(" ","")])
        self.assertEqual(list(alignment("ab","a b")),[(""," ")])

    def test_paired_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name,reading in [("Previous","ґанок"),("Pilot","танок"),("Roboto","ганок")]:
                (root/(name+".csv")).write_text(
                    "engine,group,px,effect,expected,read\ntesseract,ukr,16,clean,ґанок,"+reading+"\n",
                    encoding="utf-8")
            self.assertEqual(compare(root),1)
            with (root/"scorecard.csv").open(encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(rows[1]["delta_roboto"],"-1")
            self.assertEqual(rows[2]["exact"],"0")
            self.assertEqual(rows[2]["accepted"],"1")
            with (root/"Pilot.csv").open("a",encoding="utf-8") as file:
                file.write("easy,eng,12,clean,A,B\n")
            with self.assertRaises(ValueError):
                compare(root)
