# SPDX-License-Identifier: MIT OR Apache-2.0
"""plot.py: reads WAV files, measures them, and draws them as SVG. Standard
library only, so that the pictures can be made again on any machine."""
import array, base64, cmath, math, struct, sys, wave, zlib

RATE = 48000
INK, GREY, RULE, PAPER = "#191919", "#666666", "#dcdcdc", "#ffffff"
SERIES = ["#257de0", "#f47230", "#00b894"]


def read(path):
    """The file's left and right samples, from -1 to 1."""
    with wave.open(path) as w:
        assert w.getframerate() == RATE and w.getsampwidth() == 2
        a = array.array("h", w.readframes(w.getnframes()))
        if sys.byteorder == "big":
            a.byteswap()
        n = w.getnchannels()
    return [x / 32768 for x in a[0::n]], [x / 32768 for x in a[n - 1::n]]


def fft(x):
    """The discrete Fourier transform; the length is a power of two."""
    n = len(x)
    a = [complex(v) for v in x]
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    size = 2
    while size <= n:
        half = size // 2
        tw = [cmath.exp(-2j * math.pi * k / size) for k in range(half)]
        for s in range(0, n, size):
            for k in range(half):
                u, v = a[s + k], a[s + k + half] * tw[k]
                a[s + k], a[s + k + half] = u + v, u - v
        size *= 2
    return a


def spectrum(x, n=4096, at=0):
    """Magnitude of each frequency from 0 to half the rate, in n / 2 steps, of n samples from `at`; a sine of level 1 gives 1."""
    w = [0.5 - 0.5 * math.cos(2 * math.pi * i / n) for i in range(n)]
    part = x[at:at + n] + [0.0] * max(0, at + n - len(x))
    return [abs(v) * 4 / n for v in fft([a * b for a, b in zip(part, w)])[:n // 2]]


def average_spectrum(x, n=4096):
    """The power of each frequency over the whole of x, as a magnitude."""
    sums, count = [0.0] * (n // 2), 0
    for at in range(0, len(x) - n + 1, n // 2):
        for i, v in enumerate(spectrum(x, n, at)):
            sums[i] += v * v
        count += 1
    return [math.sqrt(s / count) for s in sums]


def db(v, floor=-120.0):
    return max(floor, 20 * math.log10(v)) if v > 0 else floor


def peak(x):
    return max(abs(v) for v in x)


def rms(x):
    return math.sqrt(sum(v * v for v in x) / len(x)) if x else 0.0


def loudness(x, ms=5):
    """The RMS of each piece of `ms` milliseconds."""
    n = RATE * ms // 1000
    return [rms(x[i:i + n]) for i in range(0, len(x), n) if x[i:i + n]]


def length_ms(x, below=0.001):
    """Milliseconds until the sound has gone below a thousandth (60 dB) of its loudest sample for good."""
    top = peak(x) * below
    for i in range(len(x) - 1, -1, -1):
        if abs(x[i]) > top:
            return (i + 1) * 1000 / RATE
    return 0.0


def strongest(x, at_ms, n=2048):
    """The strongest frequency, in Hz, of n samples from at_ms."""
    m = spectrum(x, n, int(at_ms * RATE / 1000))
    k = max(range(2, len(m) - 1), key=lambda i: m[i])
    a, b, c = (math.log(max(m[i], 1e-12)) for i in (k - 1, k, k + 1))
    return (k + (0.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c else 0)) * RATE / n


def shade(u):
    """One hue, white at 0 and dark blue at 1."""
    stops = [(255, 255, 255), (196, 220, 247), (108, 168, 236), (37, 125, 224), (15, 72, 145), (8, 32, 72)]
    u = min(max(u, 0.0), 1.0) * (len(stops) - 1)
    i = min(int(u), len(stops) - 2)
    return tuple(round(a + (b - a) * (u - i)) for a, b in zip(stops[i], stops[i + 1]))


def png(rows):
    """A PNG of rows of (r, g, b)."""
    raw = b"".join(b"\0" + bytes(c for px in r for c in px) for r in rows)
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def neat(v):
    return ("%g" % round(v, 4)).replace("-", "\u2212")


class Figure:
    """A picture of one or more panels, 700 units wide."""

    def __init__(self, height, width=700):
        self.w, self.h, self.body = width, height, []

    def add(self, s):
        self.body.append(s)

    def text(self, x, y, s, anchor="start", size=12, colour=INK, bold=False, turn=0):
        s = str(s).replace("&", "&amp;").replace("<", "&lt;")
        t = f' transform="rotate({turn} {x:.1f} {y:.1f})"' if turn else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{colour}"{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""}{t}>{s}</text>')

    def panel(self, x, y, w, h, xs, ys, xlabel="", ylabel="", xticks=(), yticks=(), title="", logx=False):
        return Panel(self, x, y, w, h, xs, ys, xlabel, ylabel, xticks, yticks, title, logx)

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" font-family="Homerton, Liberation Sans, Helvetica, Arial, sans-serif">'
                f'<rect width="{self.w}" height="{self.h}" fill="{PAPER}"/>' + "\n".join(self.body) + "</svg>\n")


class Panel:
    def __init__(self, fig, x, y, w, h, xs, ys, xlabel, ylabel, xticks, yticks, title, logx):
        self.f, self.x, self.y, self.w, self.h, self.xs, self.ys, self.logx = fig, x, y, w, h, xs, ys, logx
        self.over = []
        for t in yticks:
            v, name = t if isinstance(t, tuple) else (t, neat(t))
            fig.add(f'<line x1="{x}" x2="{x + w}" y1="{self.py(v):.1f}" y2="{self.py(v):.1f}" stroke="{RULE}"/>')
            fig.text(x - 6, self.py(v) + 4, name, "end", 11, GREY)
        for t in xticks:
            v, name = t if isinstance(t, tuple) else (t, neat(t))
            fig.add(f'<line x1="{self.px(v):.1f}" x2="{self.px(v):.1f}" y1="{y + h}" y2="{y + h + 4}" stroke="{GREY}"/>')
            fig.text(self.px(v), y + h + 16, name, "middle", 11, GREY)
        fig.add(f'<line x1="{x}" x2="{x + w}" y1="{y + h}" y2="{y + h}" stroke="{GREY}"/>')
        if title:
            fig.text(x, y - 8, title, bold=True)
        if xlabel:
            fig.text(x + w / 2, y + h + 32, xlabel, "middle", 12, GREY)
        if ylabel:
            fig.text(x - 42, y + h / 2, ylabel, "middle", 12, GREY, turn=-90)

    def px(self, v):
        a, b = self.xs
        u = math.log(v / a) / math.log(b / a) if self.logx else (v - a) / (b - a)
        return self.x + u * self.w

    def py(self, v):
        a, b = self.ys
        return self.y + self.h - (min(max(v, min(a, b)), max(a, b)) - a) / (b - a) * self.h

    def line(self, points, colour=SERIES[0], width=2, dash=""):
        d = " ".join(f"{self.px(a):.1f},{self.py(b):.1f}" for a, b in points)
        self.f.add(f'<polyline points="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linejoin="round"{" stroke-dasharray=" + chr(34) + dash + chr(34) if dash else ""}/>')

    def dots(self, points, colour=SERIES[0], r=3):
        for a, b in points:
            self.f.add(f'<circle cx="{self.px(a):.1f}" cy="{self.py(b):.1f}" r="{r}" fill="{colour}" stroke="{PAPER}" stroke-width="1"/>')

    def wave(self, x, per_x=1000 / RATE, start=0, colour=SERIES[0]):
        """Samples as a line, or as the band between the least and the greatest where many share a place."""
        a, b = self.xs
        lo, hi = max(0, int((a - start) / per_x)), min(len(x), int((b - start) / per_x) + 1)
        cols = int(self.w * 2)
        if hi - lo <= cols * 2:
            self.line([(start + i * per_x, x[i]) for i in range(lo, hi)], colour, 1.5)
            return
        top, bottom = [], []
        for c in range(cols):
            part = x[lo + (hi - lo) * c // cols:lo + (hi - lo) * (c + 1) // cols]
            at = self.x + c / 2
            top.append(f"{at:.1f},{self.py(max(part)) - 0.4:.1f}"), bottom.append(f"{at:.1f},{self.py(min(part)) + 0.4:.1f}")
        self.f.add(f'<polygon points="{" ".join(top + bottom[::-1])}" fill="{colour}"/>')

    def note(self, v, u, s, anchor="start", dx=0, dy=0, size=12, colour=INK):
        self.f.text(self.px(v) + dx, self.py(u) + dy, s, anchor, size, colour)

    def spectrogram(self, x, top_db=None, span=60, n=1024, x_per_s=1000):
        """How strong each frequency is at each moment: columns of FFTs, dark where strong."""
        cols, rows = int(self.w * 1.4), int(self.h * 1.6)
        a, b = self.xs
        cache = []
        pad = [0.0] * (n // 2) + x + [0.0] * n
        for c in range(cols):
            t = (a + (b - a) * (c + 0.5) / cols) / x_per_s
            cache.append(spectrum(pad, n, max(0, int(t * RATE))))
        loud = db(max(max(m) for m in cache)) if top_db is None else top_db
        img = []
        for r in range(rows):
            f0, f1 = (self.ys[1] - (self.ys[1] - self.ys[0]) * (r + k) / rows for k in (1, 0))
            k0, k1 = f0 * n / RATE, f1 * n / RATE
            line = []
            for m in cache:
                if k1 - k0 < 1:                 # between two steps of the FFT: the level between theirs
                    k = min((k0 + k1) / 2, len(m) - 1.001)
                    i = int(k)
                    v = m[i] + (m[i + 1] - m[i]) * (k - i)
                else:
                    v = max(m[int(k0):max(int(k1), int(k0) + 1)])
                line.append(shade(1 + (db(v) - loud) / span))
            img.append(line)
        data = base64.b64encode(png(img)).decode()
        self.f.add(f'<image x="{self.x}" y="{self.y}" width="{self.w}" height="{self.h}" preserveAspectRatio="none" href="data:image/png;base64,{data}"/>')
        self.f.add(f'<rect x="{self.x}" y="{self.y}" width="{self.w}" height="{self.h}" fill="none" stroke="{RULE}"/>')

    def key(self, span=60):
        """What the spectrogram's shades mean, above the panel's right-hand end."""
        w, x, y = 90, self.x + self.w - 90 - 46, self.y - 17
        for i in range(30):
            self.f.add(f'<rect x="{x + i * w / 30:.1f}" y="{y}" width="{w / 30 + 0.3:.1f}" height="9" fill="rgb{shade((i + 0.5) / 30)}"/>')
        self.f.add(f'<rect x="{x}" y="{y}" width="{w}" height="9" fill="none" stroke="{RULE}"/>')
        self.f.text(x - 5, y + 9, neat(-span) + " dB", "end", 10, GREY)
        self.f.text(x + w + 5, y + 9, "loudest", "start", 10, GREY)
