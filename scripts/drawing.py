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
    secondary: str
    heat: tuple


LIGHT = Palette("#f5f7fc", "#4b5870", (
    ("#e9edf5", "#535e72"), ("#d6e2ff", "#293c6c"), ("#9ab7ff", "#152f66"),
    ("#4568c3", "#ffffff"), ("#1f3d96", "#ffffff"),
))
DARK = Palette("#101827", "#b3c2dd", (
    ("#1a2538", "#a3b2cb"), ("#283c65", "#dce7ff"), ("#3a5794", "#ffffff"),
    ("#819fea", "#121c32"), ("#bdcfff", "#11213c"),
))


@lru_cache(maxsize=64)
def font(size, face):
    pixels = round(size * SCALE)
    if face == "mono":
        return ImageFont.truetype(FONTS / "IBMPlexMono-Medium.ttf", pixels)
    result = ImageFont.truetype(FONTS / "Inter.ttf", pixels)
    result.set_variation_by_axes([32, 660] if face == "display" else [20, 520])
    return result


class Canvas:
    def __init__(self, w, h, background):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w * SCALE, h * SCALE), background)
        self.draw = ImageDraw.Draw(self.image)

    def rect(self, box, color):
        self.draw.rectangle(tuple(round(v * SCALE) for v in box), fill=color)

    def line(self, points, color, weight=1):
        self.draw.line([(round(x * SCALE), round(y * SCALE)) for x, y in points],
                       fill=color, width=max(1, round(weight * SCALE)), joint="curve")

    def text(self, x, y, value, size, color, *, face="mono", anchor="lt"):
        self.draw.text((round(x * SCALE), round(y * SCALE)), value,
                       font=font(size, face), fill=color, anchor=anchor)

    def save(self, name):
        indexed = self.image.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        indexed.save(ASSETS / name, optimize=True)
