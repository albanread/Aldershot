#!/usr/bin/env python3
# SPDX-License-Identifier: MIT OR Apache-2.0
"""pictures.py: the drawn figures of this book, made from frames.

  pictures.py steps FRAMES OUT     the detail steps of one frame, side by side
  pictures.py faces OUT            the chart of what is drawn at each step

FRAMES has a directory for each step (a to e), with one PPM in it, as
apps/daredown/tests/framelook.cpp draws them. The settings of each step are
in STEPS. The screen pictures of the book are photographs of a running
machine, cut to the game's window, and are not made here."""
import glob
import sys
from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/Helvetica.ttc"
# directory, name, what is set
STEPS = [("a", "Full, with rr35's details", "density 2"),
         ("b", "Full picture (rr34)", "density 2"),
         ("c", "Less in the distance", "density 1.5"),
         ("d", "Light picture", "density 1"),
         ("e", "Raspberry Pi 4", "the scene at density 0.5")]
# thousands of triangles in one frame, as framelook counted them
FACES = [("Kerbtide, the park by day", [677, 131, 99, 97, 95]),
         ("Winter Games, Home by the Church", [600, 261, 195, 137, 113]),
         ("Surftide, a wave", [76, 36, 36, 27, None])]


def font(n):
    return ImageFont.truetype(FONT, n)


def steps(frames, out, box):
    """box: the part to enlarge, in parts of the frame's width and height"""
    w, h, gap, head = 460, 345, 12, 58
    im = Image.new("RGB", (3 * w + 4 * gap, 2 * (h + head) + 3 * gap), "white")
    d = ImageDraw.Draw(im)
    cells = [(None, "The whole frame", "the square is enlarged in the others")] + STEPS
    for i, (name, title, note) in enumerate(cells):
        src = Image.open(glob.glob("%s/%s/*.ppm" % (frames, name or "b"))[0])
        W, H = src.size
        x, y = gap + i % 3 * (w + gap), gap + i // 3 * (h + head + gap)
        if name:
            part = src.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
            im.paste(part.resize((w, h), Image.BILINEAR), (x, y + head))
        else:
            k = max(w / W, h / H)
            full = src.resize((round(W * k), round(H * k)), Image.LANCZOS)
            ox = (full.width - w) // 2
            im.paste(full.crop((ox, 0, ox + w, h)), (x, y + head))
            X = [x + round(b * full.width) - ox for b in (box[0], box[2])]
            Y = [y + head + round(b * full.height) for b in (box[1], box[3])]
            d.rectangle((X[0], Y[0], X[1], Y[1]), outline="white", width=4)
            d.rectangle((X[0] - 2, Y[0] - 2, X[1] + 2, Y[1] + 2), outline="black", width=2)
        d.text((x, y + 2), title, font=font(25), fill="black")
        d.text((x, y + 32), note, font=font(19), fill="#444444")
    im.save(out, quality=88)


def faces(out):
    W, H, left, right, row = 1100, 0, 300, 90, 30
    shade = ["#1f5f8b", "#3b8ec2", "#7fb8dc", "#c98a2b", "#8a5a14"]
    H = 20 + sum(44 + row * sum(v is not None for v in f[1]) + 18 for f in FACES)
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    y = 14
    for name, vals in FACES:
        d.text((16, y), name, font=font(24), fill="black")
        y += 40
        for (_, step, _), v, c in zip(STEPS, vals, shade):
            if v is None:
                continue
            d.text((left - 12, y + row / 2 - 2), step, font=font(19), fill="black", anchor="rm")
            x = left + v / 700 * (W - left - right)
            d.rectangle((left, y, x, y + row - 7), fill=c)
            d.text((x + 8, y + row / 2 - 2), "%d,000" % v, font=font(19), fill="black", anchor="lm")
            y += row
        y += 22
    im.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "steps":
        steps(sys.argv[2], sys.argv[3], [float(v) for v in sys.argv[4:8]])
    else:
        faces(sys.argv[2])
