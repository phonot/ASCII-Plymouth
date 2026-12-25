#!/usr/bin/env python3
"""Change the settings below, then run: python3 make_images.py"""
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SIZE = 60          # ring size, % of screen height (45 to 80)
THICKNESS = 90     # ring thickness, % (70 to 130)
COLOURS = "white"  # "brown" or "white"

NAMES = {
    "arch": ("PSA", "photon system arch"),
    "kali": ("PSK", "photon system kali"),
    "ubuntu": ("PSU", "photon system ubuntu"),
    "mint": ("PSM", "photon system mint"),
    "fedora": ("PSF", "photon system fedora"),
    "debian": ("PSD", "photon system debian"),
    "raspberry": ("PSR", "photon system raspberry"),
}

BG, FG = {
    "brown": ((83, 64, 64), (233, 218, 196)),
    "white": ((0, 0, 0), (255, 255, 255)),
}[COLOURS]

# the big letters, 10 rows each
LETTERS = {
    "P": "@@@@@@@ |@@@@@@@@|@@!  @@@|!@!  @!@|@!@@!@! |!!@!!!  |!!:     |:!:     | ::     | :      ",
    "S": " @@@@@@ |@@@@@@@ |!@@     |!@!     |!!@@!!  | !!@!!! |     !:!|    !:! |:::: :: |:: : :  ",
    "A": " @@@@@@ |@@@@@@@@|@@!  @@@|!@!  @!@|@!@!@!@!|!!!@!!!!|!!:  !!!|:!:  !:!|::   :::| :   : :",
    "K": "@@@  @@@|@@@  @@@|@@!  !@@|!@!  @!!|@!@@!@! |!!@!!!  |!!: :!! |:!:  !:!| ::  :::| :   :::",
    "U": "@@@  @@@|@@@  @@@|@@!  @@@|!@!  @!@|@!@  !@!|!@!  !!!|!!:  !!!|:!:  !:!|::::: ::| : :  : ",
    "M": "@@@@@@@@@@ |@@@@@@@@@@@|@@! @@! @@!|!@! !@! !@!|@!! !!@ @!@|!@!   ! !@!|!!:     !!:|:!:     :!:|:::     :: | :      :  ",
    "F": "@@@@@@@@|@@@@@@@@|@@!     |!@!     |@!!!:!  |!!!!!:  |!!:     |:!:     | ::     | :      ",
    "D": "@@@@@@@ |@@@@@@@@|@@!  @@@|!@!  @!@|@!@  !@!|!@!  !!!|!!:  !!!|:!:  !:!| :::: ::|:: :  : ",
    "R": "@@@@@@@ |@@@@@@@@|@@!  @@@|!@!  @!@|@!@!!@! |!!@!@!  |!!: :!! |:!:  !:!|::   :::| :   : :",
}

# rn it is drawn for a 1920x1080 screen, but the script should rescale for others
U = 3
CW, CH = 4.6 * U, 7.6 * U
R = SIZE / 100 * 180 * U
K = THICKNESS / 100
OUTER_IN = R - R * 0.24 * K
INNER_OUT = OUTER_IN - R * 0.07
INNER_IN = INNER_OUT - R * 0.14 * K

def find_font():
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono-Bold.ttf",
    ):
        if Path(path).exists():
            return path
    return subprocess.check_output(["fc-match", "-f", "%{file}", "monospace:bold"], text=True)

FONT_FILE = find_font()

def font(size):
    return ImageFont.truetype(FONT_FILE, round(size))

def blank(w, h):
    return Image.new("RGBA", (w, h), FG + (0,))

def ring(half, pick):
    """A square picture made of upright characters. pick() chooses each one."""
    img = blank(2 * half, 2 * half)
    pen, f = ImageDraw.Draw(img), font(8 * U)
    nx, ny = int(half / CW), int(half / CH)
    for row in range(-ny, ny + 1):
        for col in range(-nx, nx + 1):
            dx, dy = col * CW, row * CH
            char, alpha = pick(math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 360)
            if char:
                pen.text((half + dx, half + dy), char, font=f, fill=FG + (alpha,), anchor="mm")
    return img

def inner(n):
    head = -10 * n                       # fast & anticlockwise
    def pick(r, a):
        d = (a - head) % 360             # how far behind the head
        if INNER_IN <= r <= INNER_OUT and d < 290 and d % 20 > 3:
            return ("@" if d < 65 else "!" if d < 140 else ":" if d < 215 else "."), 255
        return None, 0
    return ring(math.ceil(INNER_OUT + CH), pick)

def outer(n):
    turn = 2.5 * n                       # slow & clockwise; 30 degrees
    def pick(r, a):
        if not OUTER_IN <= r <= R:
            return None, 0
        if (a - turn) % 30 < 6:
            return "@", 255
        if r < OUTER_IN + CH * 0.7 or r > R - CH * 0.7:
            return "!", 255
        return ":", 128
    return ring(math.ceil(R + CH), pick)

def centre(short, long_name):
    rows = ["  ".join(parts) for parts in zip(*(LETTERS[c].split("|") for c in short))]
    cw = INNER_IN * 0.97 / math.hypot(31 / 2, 10.2)   # 31 = widest name, PSM
    ch = cw * 1.7
    half = math.ceil(INNER_IN)
    img = blank(2 * half, 2 * half)
    pen, f = ImageDraw.Draw(img), font(cw * 1.66)
    for i, line in enumerate(rows + ["", long_name]):
        for j, char in enumerate(line):
            x = half + (j - (len(line) - 1) / 2) * cw
            pen.text((x, half + (i - 5.5) * ch), char, font=f, fill=FG + (255,), anchor="mm")
    return img

def words(text, size, width=None):
    f = font(size)
    img = blank(width or math.ceil(f.getlength(text)) + 4, round(size * 1.4))
    ImageDraw.Draw(img).text((img.width / 2, img.height / 2), text, font=f, fill=FG + (255,), anchor="mm")
    return img

here = Path(__file__).resolve().parent
out = here / "theme"
out.mkdir(exist_ok=True)

for n in range(36):
    inner(n).save(out / f"inner-{n}.png")
for n in range(12):
    outer(n).save(out / f"outer-{n}.png")
for os_name, (short, long_name) in NAMES.items():
    centre(short, long_name).save(out / f"os-{os_name}.png")
words("ENTER PASSWORD", 30).save(out / "password.png")
words("*", 36, width=24).save(out / "star.png")
words("INSTALLING UPDATES - DO NOT POWER OFF", 28).save(out / "updates.png")

colours = "".join(f"bg_{c} = {v / 255:.3f}; " for c, v in zip("rgb", BG))
colours += "".join(f"fg_{c} = {v / 255:.3f}; " for c, v in zip("rgb", FG))
body = (here / "script.in").read_text()
(out / "photon.script").write_text(f"{colours}\nradius = {round(R)};\n\n{body}")
print("theme written to", out)
