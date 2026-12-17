"""Build the offline, participant-facing reading study with both font licenses."""
from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def build():
    html = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    notices = []
    for key, path in [("A", OUT / "VydnoPilot-Regular.woff2"),
                      ("B", OUT / "reference/roboto/regular.ttf")]:
        html = html.replace(f"@{key}@", b64encode(path.read_bytes()).decode())
        notices.append((path.parent / "OFL.txt").read_text(encoding="utf-8"))
    html = html.replace("</html>", "<!--\n" + "\n".join(notices)
                        + "\n-->\n</html>")
    target = ROOT / "work/reading-study.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print(target)


if __name__ == "__main__":
    build()
