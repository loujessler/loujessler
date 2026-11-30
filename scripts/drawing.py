from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONTS = Path(__file__).with_name("fonts")
SCALE = 2


@dataclass(frozen=True)
class Palette:
    paper: str
    ink: str
    secondary: str
    rule: str
    faint: str
    accent: str
    heat: tuple


LIGHT = Palette("#f4f2eb", "#1e2221", "#4b514e", "#a6aaa2", "#d4d6cc", "#a73929", (
    ("#e8e8e1", "#555b54"), ("#d2d4cb", "#242825"), ("#afb4a9", "#232723"),
    ("#62685f", "#ffffff"), ("#843e32", "#ffffff"),
))
DARK = Palette("#1b1e1d", "#f1f0e9", "#c1c4bc", "#767c74", "#42483f", "#f69477", (
    ("#282c2a", "#b9bdb6"), ("#3d443f", "#ecf0e8"), ("#59625b", "#ffffff"),
    ("#a5aba1", "#141916"), ("#e7977e", "#191d1a"),
))


@lru_cache(maxsize=64)
def font(size, face):
    filename = "InstrumentSerif-Regular.ttf" if face == "serif" else "IBMPlexMono-Medium.ttf"
    return ImageFont.truetype(FONTS / filename, round(size * SCALE))


class Canvas:
    def __init__(self, w, h, background):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w * SCALE, h * SCALE), background)
        self.draw = ImageDraw.Draw(self.image)

    def rect(self, box, color):
        self.draw.rectangle(tuple(round(v * SCALE) for v in box), fill=color)

    def dot(self, x, y, radius, color):
        self.draw.ellipse(tuple(round(v * SCALE) for v in (x-radius, y-radius, x+radius, y+radius)), fill=color)

    def line(self, points, color, weight=1):
        self.draw.line([(round(x * SCALE), round(y * SCALE)) for x, y in points],
                       fill=color, width=max(1, round(weight * SCALE)), joint="curve")

    def polygon(self, points, color):
        self.draw.polygon([(round(x * SCALE), round(y * SCALE)) for x, y in points], fill=color)

    def text(self, x, y, value, size, color, *, face="mono", anchor="lt"):
        self.draw.text((round(x * SCALE), round(y * SCALE)), value,
                       font=font(size, face), fill=color, anchor=anchor)

    def save(self, name):
        indexed = self.image.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        indexed.save(ASSETS / name, optimize=True)
