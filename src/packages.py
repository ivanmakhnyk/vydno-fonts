"""Package only Vydno faces. Keep archives byte-reproducible across builds."""
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from family import DESIGNS, VERSION, WEIGHTS


def package(out, pilot_version):
    folder = out / "downloads"
    folder.mkdir(exist_ok=True)
    data = {}
    all_files = {}
    for kind in [*DESIGNS, "Pilot"]:
        pilot = kind == "Pilot"
        version = pilot_version if pilot else VERSION
        base = out if pilot else out / "family" / kind
        styles = ["Regular"]
        if not pilot:
            styles = [*WEIGHTS.values(), "Variable"]
            if DESIGNS[kind].italic:
                styles.extend(["Italic", "MediumItalic", "SemiBoldItalic", "BoldItalic", "ItalicVariable"])
        files = {"OFL.txt": out / "OFL.txt"}
        for style in styles:
            for ext in ("ttf", "woff2"):
                filename = f"Vydno{kind}-{style}.{ext}"
                files[filename] = base / filename
        path = folder / f"Vydno{kind}-{version}.zip"
        archive(path, files)
        data[kind] = dict(styles=styles, zip=path.name, version=version)
        all_files.update({kind + "/" + name: file for name, file in files.items()})
    bundle = folder / f"Vydno-All-{VERSION}.zip"
    archive(bundle, all_files)
    manifest = json.dumps(dict(all=bundle.name, families=data), indent=2)
    (folder / "catalog.js").write_text(f"const downloads = {manifest};\n", encoding="utf-8", newline="\n")


def archive(path, files):
    with ZipFile(path, "w") as z:
        for name, source in sorted(files.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, source.read_bytes(), compress_type=ZIP_DEFLATED)
