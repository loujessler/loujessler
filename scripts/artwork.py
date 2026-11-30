from math import atan2, cos, pi, radians, sin

from drawing import Canvas, DARK, LIGHT


# Measured QuadCast 2 S lamp centers in mm, relative to the cylinder axis.
# Source: MacGenuity/Domain/QuadCast2SLighting.swift, QuadCast2SLampLayout.
COLUMNS = (
    (-9.5, -16.4), (-16.5, -9.5), (-19, 0), (-16.5, 9.5), (-9.5, 16.5), (0, 19),
    (9.5, 16.5), (16.5, 9.5), (19, 0), (16.5, -9.5), (9.5, -16.4), (0, -19),
)
ROWS = (17.4, 27.8, 38.2, 48.6, 59.1, 69.5, 79.9, 90.3, 100.7)
LETTER = (".....", ".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", ".....")


def lit(column, row):
    return 3 <= column <= 7 and LETTER[row][column-3] == "#"


def lamp_array(canvas, palette, cx, cy, scale):
    yaw, elevation, tilt = map(radians, (-12, 22, 51))

    def depth(x, y):
        return -x*sin(yaw) + y*cos(yaw)

    def project(x, y, z):
        u = x*cos(yaw) + y*sin(yaw)
        v = (z-59.05)*cos(elevation) + depth(x, y)*sin(elevation)
        return cx + scale*(u*cos(tilt)-v*sin(tilt)), cy + scale*(u*sin(tilt)+v*cos(tilt))

    def rim(z, front, color, weight):
        start = yaw if front else yaw+pi
        angles = [start + pi*i/64 for i in range(65)]
        canvas.line([project(19*cos(a), 19*sin(a), z) for a in angles], color, weight)

    ends = (ROWS[0]-4, ROWS[-1]+4)
    for z in ends:
        rim(z, False, palette.rule, 0.8)
    for angle in (yaw, yaw+pi):
        x, y = 19*cos(angle), 19*sin(angle)
        canvas.line([project(x, y, z) for z in ends], palette.rule, 1)

    # Draw rear columns first. Every pad is tangent to the cylindrical surface.
    for col, (x, y) in sorted(enumerate(COLUMNS), key=lambda c: depth(*c[1])):
        front = depth(x, y) > 0
        canvas.line([project(x, y, z) for z in ends], palette.rule if front else palette.faint, 0.8)
        angle = atan2(y, x)
        tx, ty = -sin(angle), cos(angle)
        for row, z in enumerate(ROWS):
            active = lit(col, row)
            r = 2.5 if active else 1.5
            corners = ((-r, -r), (r, -r), (r, r), (-r, r))
            pad = [project(x+u*tx, y+u*ty, z+v) for u, v in corners]
            color = palette.accent if active else palette.secondary if front else palette.rule
            canvas.polygon(pad, color)
    for z in ends:
        rim(z, True, palette.ink, 1.2)


def flat_layout(canvas, palette, x, y):
    for col in range(len(COLUMNS)):
        for row in range(len(ROWS)):
            xx, yy = x+12*col, y+12*row
            if lit(col, row):
                canvas.rect((xx-3, yy-3, xx+3, yy+3), palette.accent)
            else:
                canvas.dot(xx, yy, 1.8, palette.secondary)


def cover(mobile, theme, palette):
    w, h = (400, 228) if mobile else (1120, 310)
    page = Canvas(w, h, palette.paper)
    left, rule_y = (19, 162) if mobile else (42, 249)
    page.text(left, 21 if mobile else 30, "@loujessler", 18 if mobile else 19, palette.secondary)
    page.text(left-2, 140 if mobile else 212, "Alex", 106 if mobile else 184,
              palette.ink, face="serif", anchor="ls")

    if mobile:
        lamp_array(page, palette, 299, 80, 1.52)
    else:
        lamp_array(page, palette, 724, 126, 2.58)
        page.line([(849, 126), (887, 126), (880, 122)], palette.rule, 1.2)
        page.line([(887, 126), (880, 130)], palette.rule, 1.2)
        flat_layout(page, palette, 920, 78)

    page.line([(left, rule_y), (w-left, rule_y)], palette.rule)
    if mobile:
        page.text(left, 174, "Утилиты для macOS", 17.5, palette.ink)
        page.text(left, 198, "и Telegram-боты", 17.5, palette.ink)
        page.text(w-left, 174, "QuadCast 2 S", 16, palette.secondary, anchor="rt")
        page.text(w-left, 198, "12 × 9 LED", 16, palette.secondary, anchor="rt")
    else:
        page.text(left, 273, "Утилиты для macOS и Telegram-боты", 20, palette.ink)
        page.text(w-left, 274, "QuadCast 2 S  /  12 × 9 LED", 18, palette.secondary, anchor="rt")
    page.save(f"header-{'mobile-' if mobile else ''}{theme}.png")


if __name__ == "__main__":
    for name, colors in (("light", LIGHT), ("dark", DARK)):
        cover(False, name, colors)
        cover(True, name, colors)
