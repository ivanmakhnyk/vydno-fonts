"""Fetch only the published OCR weights used by the local recognition benchmark."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

MODELS = Path(__file__).resolve().parents[1] / "work/models"
DIGESTS = {
    "easy/cyrillic_g2.pth": "48d0f3b58f28aa64651ab1032cc2d498c4de25135829668e87c14e7a07529f29",
    "easy/english_g2.pth": "e2272681d9d67a04e2dff396b6e95077bc19001f8f6d3593c307b9852e1c29e8",
    "en_PP-OCRv5_mobile_rec/inference.json": "fd1b6ec722ea841a72d3ba43e527df1d1066d5d7808e0503ee3eec7265188753",
    "en_PP-OCRv5_mobile_rec/inference.pdiparams": "3ec8a97ed6cefe8568d3e2ee90bb193299b566a7661aa4fd52d224b96b59f66b",
    "en_PP-OCRv5_mobile_rec/inference.yml": "27e91d0582f40168aa218303c76e184bc78fa7a5d105aad0cfbad8458b441067",
    "eslav_PP-OCRv5_mobile_rec/inference.json": "3fb6e2e658f5139ff16e35260de8f0577f106a9505c902e1dfc1f4f1d03cc9cb",
    "eslav_PP-OCRv5_mobile_rec/inference.pdiparams": "f11057b05d8517868bca505271278973d706600d9dcc184cbcf5c4512091c32b",
    "eslav_PP-OCRv5_mobile_rec/inference.yml": "025039bac23eb4a308efcefa4d58eab3af440767815c6ba6938468bf6353ee5a",
    "tessdata/eng.traineddata": "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
    "tessdata/ukr.traineddata": "d59e53e2bded32f4445f124b4b00240fcac7e8044c003ab822ccb94f0b3db59b",
}


def download(name):
    folder, file = name.split("/")
    if folder == "easy":
        version = "v1.3" if file == "english_g2.pth" else "v1.6.1"
        url = f"https://github.com/JaidedAI/EasyOCR/releases/download/{version}/{file[:-4]}.zip"
    elif folder == "tessdata":
        url = f"https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/{file}"
    else:
        url = f"https://huggingface.co/PaddlePaddle/{folder}/resolve/main/{file}"
    with urlopen(url, timeout=120) as response:
        data = response.read()
    if folder == "easy":
        with ZipFile(BytesIO(data)) as archive:
            data = archive.read(file)
    return data


def verify(fetch=False, engines=None):
    for name, digest in DIGESTS.items():
        folder = name.split("/")[0]
        engine = {"easy": "easy", "tessdata": "tesseract"}.get(folder, "paddle")
        if engines is not None and engine not in engines:
            continue
        path = MODELS / name
        if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest:
            continue
        if not fetch:
            raise RuntimeError(f"Missing or modified {name}. Run python bench/ocr_models.py")
        print("Downloading", name, flush=True)
        data = download(name)
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


if __name__ == "__main__":
    verify(fetch=True)
    print("All local OCR weights verified.")
