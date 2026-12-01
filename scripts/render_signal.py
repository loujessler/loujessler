"""Render the profile's Morse signature and its waveform. Requires Pillow."""

from array import array
from math import cos, exp, pi, sin, tau
import wave

from PIL import Image, ImageDraw

from drawing import ASSETS, SCALE


HANDLE = "loujessler"
MORSE = {"l": ".-..", "o": "---", "u": "..-", "j": ".---", "e": ".", "s": "...", "r": ".-."}
RATE = 24000
UNIT = round(0.08 * RATE)
DURATION = 8


def synthesize():
    samples = [0.0] * (RATE * DURATION)
    cursor = round(0.12 * RATE)
    for index, letter in enumerate(HANDLE):
        semitone = (0, 3, 5, 7, 10)[(ord(letter) - ord("a")) % 5]
        frequency = 220 * 2 ** (semitone / 12)
        accent = 0.32 + 0.68 * sin(pi * (index + 0.55) / 6) ** 2
        for mark in MORSE[letter]:
            length = UNIT * (3 if mark == "-" else 1)
            for i in range(length):
                t = i / RATE
                phase = tau * frequency * t
                # A short fade at each edge keeps the Morse gaps distinct and click-free.
                edge = min(1.0, i / (0.007 * RATE), (length - 1 - i) / (0.014 * RATE))
                envelope = (0.5 - 0.5 * cos(pi * edge)) * (0.45 + 0.55 * exp(-t / 0.052))
                bright = exp(-t / 0.085)
                tone = (0.63 * sin(phase) + 0.28 * sin(2 * phase + bright * 0.34 * sin(3 * phase))
                        + 0.14 * bright * sin(4.01 * phase))
                samples[cursor + i] = accent * envelope * tone
            cursor += length + UNIT
        cursor += 2 * UNIT  # The last one-unit gap becomes a three-unit letter break.

    dry = samples.copy()
    for delay, gain in ((0.021, 0.055), (0.043, 0.025), (0.068, 0.012)):
        offset = round(delay * RATE)
        for i in range(offset, len(samples)):
            samples[i] += gain * dry[i - offset]
    gain = 19500 / max(map(abs, samples))
    return array("h", (round(sample * gain) for sample in samples))


def peaks(samples, width):
    result = []
    peak = max(map(abs, samples))
    for x in range(width):
        window = samples[x * len(samples) // width:(x + 1) * len(samples) // width]
        result.append((max(0, max(window)) / peak, max(0, -min(window)) / peak))
    return result


def render_header(samples, theme, compact):
    if compact:
        width, height, signature_width, signature_y = 430, 147, 282, 0
        left, right, middle, amplitude = 3, 416, 103, 35
    else:
        width, height, signature_width, signature_y = 1000, 144, 286, 27
        left, right, middle, amplitude = 375, 994, 74, 55
    image = Image.new("RGBA", (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(image)
    red, ink = ("#e44053", "#27212a") if theme == "light" else ("#fa5968", "#e6e2e8")

    def line(points, color, weight=0.5):
        draw.line([(round(x * SCALE), round(y * SCALE)) for x, y in points],
                  fill=color, width=max(1, round(weight * SCALE)), joint="curve")

    with Image.open(ASSETS / f"signature-{theme}.webp") as signature:
        height_px = round(signature.height * signature_width * SCALE / signature.width)
        logo = signature.resize((signature_width * SCALE, height_px), Image.Resampling.LANCZOS)
    image.alpha_composite(logo, (0, signature_y * SCALE))
    # Continue the wordmark's existing red terminal stroke into the recording.
    start_x = signature_width * 211 / 214
    start_y = signature_y + signature_width * 26 / 214
    if compact:
        control1, control2, end_x = (368, 6), (455, middle), right
    else:
        gap = left - start_x
        control1 = (start_x + gap / 3, start_y - 8)
        control2, end_x = (left - gap / 3, middle), left
    bridge = []
    for i in range(81):
        t = i / 80
        s = 1 - t
        a, b, c, d = s**3, 3 * s**2 * t, 3 * s * t**2, t**3
        x = a * start_x + b * control1[0] + c * control2[0] + d * end_x
        y = a * start_y + b * control1[1] + c * control2[1] + d * middle
        bridge.append((x, y))
    line(bridge, red, 0.78)

    envelope = peaks(samples, (right - left) * SCALE)
    # Offset contours leave open space between the two sides of the waveform.
    layers = (6, 3, -2, -6) if compact else (6, 5, 4, 3, 2, 1, -1, -2, -3, -4, -5, -6)
    line([(left, middle), (right, middle)], red, 0.7)
    for layer in layers:
        depth = layer / 6
        points = []
        for j, (high, low) in enumerate(envelope):
            level = high if depth < 0 else low
            x = left + j / SCALE + depth * level * (5 if compact else 11)
            y = middle + depth * level * amplitude
            points.append((x, y))
        color = red if layer in (-6, -2, 1) else ink
        line(points, color, 1.0 if abs(layer) == 6 else 0.5)
    suffix = "-mobile" if compact else ""
    image.save(ASSETS / f"signal{suffix}-{theme}.webp", lossless=True, method=6)


if __name__ == "__main__":
    recording = synthesize()
    with wave.open(str(ASSETS / "loujessler-signal.wav"), "wb") as audio:
        audio.setparams((1, 2, RATE, len(recording), "NONE", "not compressed"))
        audio.writeframes(recording.tobytes())
    for variant in ("light", "dark"):
        for mobile in (False, True):
            render_header(recording, variant, mobile)
