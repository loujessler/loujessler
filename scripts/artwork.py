from math import exp
from pathlib import Path

from PIL import Image, ImageFilter

from drawing import ASSETS, SCALE, Canvas


def backdrop(size):
    field = Image.new("RGB", (308, 112))
    pixels = []
    for row in range(field.height):
        y = row / (field.height - 1)
        for col in range(field.width):
            x = col / (field.width - 1)
            glow = exp(-(((x - 0.73) / 0.39) ** 2 + ((y - 0.26) / 0.8) ** 2))
            shade = exp(-(((x - 1.1) / 0.52) ** 2 + ((y - 1.25) / 0.52) ** 2))
            pixels.append((round(23 + 26 * glow - 10 * shade),
                           round(44 + 39 * glow - 9 * shade),
                           round(122 + 90 * glow - 30 * shade + 10 * x)))
    field.putdata(pixels)
    return field.resize(size, Image.Resampling.BICUBIC)


def place_art(page, source, x, y, width, blur, shadow_color):
    size = (width * SCALE, round(width * SCALE * source.height / source.width))
    art = source.resize(size, Image.Resampling.LANCZOS)
    alpha = art.getchannel("A")
    shadow = Image.new("L", page.image.size)
    shadow.paste(alpha, ((x + 5) * SCALE, (y + 9) * SCALE))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur * SCALE))
    page.image.paste(shadow_color, (0, 0, *page.image.size), shadow.point(lambda p: round(0.35 * p)))
    page.image.paste(art, (x * SCALE, y * SCALE), alpha)


def cover(mobile, links):
    if mobile:
        width, height, margin = 464, 236, 22
        title_size, baselines = 54, (67, 124)
        art_x, art_y, art_width = 301, 30, 144
        rule, footer, role_size, location_size = 169, 209, 23, 21
    else:
        width, height, margin = 1120, 368, 48
        title_size, baselines = 104, (116, 226)
        art_x, art_y, art_width = 695, 19, 320
        rule, footer, role_size, location_size = 295, 341, 28, 23

    page = Canvas(width, height, "#172c7a")
    page.image.paste(backdrop(page.image.size))
    place_art(page, links, art_x, art_y, art_width, 16 if mobile else 21, "#0b1548")

    for name, baseline in zip(("Александр", "Данилин"), baselines):
        page.text(margin, baseline, name, title_size, "#fcfcfa", face="display", anchor="ls")
    page.line([(margin, rule), (width - margin, rule)], "#7187c6")
    page.text(margin, footer, "Бэкенд-разработчик", role_size, "#f4f6fd", face="caption", anchor="ls")
    page.text(width - margin, footer, "Сербия", location_size, "#dfe9ff", face="caption", anchor="rs")
    filename = "cover-mobile.webp" if mobile else "cover.webp"
    page.image.save(ASSETS / filename, quality=95, method=6)


def project_card(mobile, device):
    if mobile:
        width, height, margin = 464, 298, 22
        title_size, title_y, subtitle_size, subtitle_y = 45, 61, 22, 98
        art_x, art_y, art_width = 34, 119, 396
    else:
        width, height, margin = 1120, 204, 44
        title_size, title_y, subtitle_size, subtitle_y = 61, 108, 26, 151
        art_x, art_y, art_width = 673, 31, 340

    page = Canvas(width, height, "#263143")
    place_art(page, device, art_x, art_y, art_width, 12, "#070e1c")
    page.text(margin, title_y, "MacGenuity", title_size, "#f6f8fc", face="display", anchor="ls")
    page.text(margin, subtitle_y, "Устройства HyperX в macOS", subtitle_size,
              "#d1dbeb", face="caption", anchor="ls")
    page.text(width - margin, 20, "↗", 28, "#c6d7f6", face="caption", anchor="rt")
    filename = "macgenuity-mobile.webp" if mobile else "macgenuity.webp"
    page.image.save(ASSETS / filename, quality=95, method=6)


if __name__ == "__main__":
    with Image.open(Path(__file__).with_name("integrations.webp")) as links:
        cover(False, links)
        cover(True, links)
    # Cropped from the public MacGenuity/docs/menu-preview.png screenshot.
    with Image.open(Path(__file__).with_name("macgenuity-device.webp")) as device:
        project_card(False, device)
        project_card(True, device)
