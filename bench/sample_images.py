"""Deterministic single-line OCR samples. Each condition starts from a clean render."""
from dataclasses import dataclass
from io import BytesIO
from math import sin
from random import Random
import shutil
import subprocess

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

EFFECTS = ("clean", "dark", "color", "scene", "medium", "low", "offset", "blur",
           "motion", "gaussian", "impulse", "jpeg", "small", "video")


@dataclass(frozen=True)
class Settings:
    seed: int = 42
    sigma: float = 24
    impulse: float = 0.035
    blur: float = 0.9
    quality: int = 30
    scale: float = 2/3
    qp: int = 36

    def __post_init__(self):
        if not (0 <= self.sigma <= 255 and 0 <= self.impulse <= 1 and
                0 <= self.blur <= 20 and 1 <= self.quality <= 100 and
                0 < self.scale <= 4 and 0 <= self.qp <= 51):
            raise ValueError("Invalid sample settings. See docs/sample-images.md for ranges.")


def scene(size, rng):
    """Layer a sky gradient, distant ridges and a tiled city behind the line."""
    w, h = size
    canvas = Image.new("RGB", size)
    draw = ImageDraw.Draw(canvas)
    phase = rng.random() * 6
    for y in range(h):
        t = y / h
        draw.line((0, y, w, y), fill=(int(42+160*t), int(60+67*t), int(110-40*t)))
    for x in range(w):
        y = int(h * (.48 + .16*sin(x/15+phase) + .05*sin(x/4)))
        draw.line((x, y, x, h), fill=(38, 67, 94))
    for x in range(0, w, 10):
        top = rng.randint(h//3, 4*h//5)
        draw.rectangle((x, top, x+8, h), fill=(19, 34, 59))
        for y in range(top+2, h, 5):
            if rng.random() < .6:
                draw.rectangle((x+2, y, x+5, y+1), fill=(255, 190, 81))
    return canvas


def transform(line, effect, settings, sample):
    rng = Random(f"{settings.seed}:{sample}:{effect}")
    if effect == "clean":
        return line
    if effect == "offset":
        return ImageChops.offset(line, 1, 0)  # rightmost column is white padding
    if effect in ("dark", "color", "medium", "low"):
        ink, paper = {"dark": ("white", "black"), "color": ("#ffe584", "#244291"),
                      "medium": ("#777777", "#ffffff"), "low": ("#bfbfbf", "#ffffff")}[effect]
        return ImageOps.colorize(line.convert("L"), ink, paper)
    if effect == "scene":
        background = scene(line.size, rng)
        background.paste("white", (0, 0, *line.size), ImageOps.invert(line.convert("L")))
        return background
    if effect == "blur":
        return line.filter(ImageFilter.GaussianBlur(settings.blur))
    if effect == "motion":
        return line.filter(ImageFilter.Kernel((5, 5), [0]*10 + [1]*5 + [0]*10, scale=5))
    if effect in ("gaussian", "impulse"):
        pixels = bytearray(line.convert("L").tobytes())
        for i, value in enumerate(pixels):
            if effect == "gaussian":
                pixels[i] = max(0, min(255, round(value + rng.gauss(0, settings.sigma))))
            elif rng.random() < settings.impulse:
                pixels[i] = rng.choice((0, 255))
        return Image.frombytes("L", line.size, bytes(pixels)).convert("RGB")
    if effect == "small":
        return line.resize(tuple(max(1, round(d*settings.scale)) for d in line.size),
                           Image.Resampling.BILINEAR)
    if effect == "jpeg":
        buf = BytesIO()
        line.save(buf, "JPEG", quality=settings.quality)
        with Image.open(buf) as decoded:
            return decoded.convert("RGB")
    raise ValueError(effect)


def video_frames(batch, qp):
    """Encode independent three-frame groups and return the final decoded P-frames."""
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("The video condition requires FFmpeg with libx264 on PATH.")
    w = (max(im.width for im in batch) + 17) // 16 * 16
    h = (max(im.height for im in batch) + 15) // 16 * 16
    raw = bytearray()
    for line in batch:
        for x in (2, 1, 0):
            frame = Image.new("RGB", (w, h), "white")
            frame.paste(line, (x, 0))
            raw.extend(frame.tobytes())

    def ffmpeg(args, data):
        proc = subprocess.run([exe, "-v", "error", *args, "pipe:1"], input=data,
                              capture_output=True, timeout=120)
        if proc.returncode:
            raise RuntimeError(proc.stderr.decode(errors="replace"))
        return proc.stdout

    encoded = ffmpeg(["-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{w}x{h}",
                      "-i", "pipe:0", "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p",
                      "-g", "3", "-bf", "0", "-sc_threshold", "0", "-qp", str(qp), "-f", "h264"], raw)
    decoded = ffmpeg(["-f", "h264", "-i", "pipe:0", "-pix_fmt", "rgb24", "-f", "rawvideo"], encoded)
    stride = 3*w*h
    if len(decoded) != len(raw):
        raise RuntimeError("Incomplete FFmpeg output")
    for i, line in enumerate(batch):
        end = (i+1)*3*stride
        frame = Image.frombytes("RGB", (w, h), decoded[end-stride:end])
        yield frame.crop((0, 0, *line.size))
