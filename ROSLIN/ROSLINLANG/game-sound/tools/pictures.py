#!/usr/bin/env python3
# SPDX-License-Identifier: MIT OR Apache-2.0
"""pictures.py: makes this book's pictures from the games' real sounds.

    python3 -I ROSLINLANG/game-sound/tools/pictures.py            all of it
    python3 -I ROSLINLANG/game-sound/tools/pictures.py shot putt  those pictures
    python3 -I ROSLINLANG/game-sound/tools/pictures.py --keep DIR keep the WAV files in DIR

It compiles each game's own sound code with a small program beside this file
(blightward.c, daredown.cpp, puttlewick.cpp, lamplighter.cpp, chips.c), which
writes WAV files and plays nothing. It draws ../pictures/NAME.png from them and
writes what it measured to measured.txt. It needs a C and a C++ compiler and
resvg, and takes about half a minute.
"""
import math, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from plot import *  # noqa: E402,F403

BOOK = os.path.dirname(HERE)
ROOT = os.path.normpath(os.path.join(BOOK, "..", ".."))
BOX = os.path.normpath(os.path.join(ROOT, "..", "A7232ToolChain", "rosgd"))
WAVS = ""
PICTURES = {}


def build(into):
    pane = os.path.join(BOX, "ports", "gamepane")
    c = ["cc", "-std=gnu11", "-O2", "-ffp-contract=off"]
    jobs = [(c + ["-Iapps/gamekit", "-Iapps/blightward/src", f"{HERE}/blightward.c", "-lm"], "blightward")]
    for g in ("daredown", "puttlewick", "lamplighter"):
        jobs.append((["c++", "-std=c++20", "-O2", "-ffp-contract=off", "-Iapps/gamekit", f"-Iapps/{g}/src", f"{HERE}/{g}.cpp"], g))
    jobs.append((c + ["-DSOUND_ON_PUMP", "-Iapps/gamepane", f"-I{pane}", f"-I{BOX}/platform", f"{HERE}/chips.c"]
                 + [f"{pane}/{f}.c" for f in ("sound", "chip", "abc")] + [f"{BOX}/platform/audio_mix.c", "-lm"], "chips"))
    synth = os.path.join(BOX, "modules", "synth")
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, "-I", "synth/vendor/felucca/gen_engine_tables.py", "--fs", "48000", os.path.join(t, "fe_tables.h")], cwd=ROOT, check=True)
        jobs.append((c + ["-w", "-Isynth", f"-I{t}", f"-I{synth}", f"-I{HERE}", f"{HERE}/synths.c", "synth/felucca.c", "-lm"], "synths"))
        for args, name in jobs:
            exe = os.path.join(t, name)
            subprocess.run(args + ["-o", exe], cwd=ROOT, check=True)
            subprocess.run([exe, into], check=True)
        subprocess.run([sys.executable, "-I", os.path.join(BOOK, "examples", "blast.py")], env={**os.environ, "HOME": into}, check=True, stdout=subprocess.DEVNULL)
        for n in range(1, 7):
            os.replace(os.path.join(into, "Blast", "blast%d.wav" % n), os.path.join(into, "blast%d.wav" % n))
        os.rmdir(os.path.join(into, "Blast"))


def left(name):
    return read(os.path.join(WAVS, name + ".wav"))[0]


def picture(f):
    PICTURES[f.__name__] = f
    return f


@picture
def samples():
    """Two and a half milliseconds of Blightward's sine voice."""
    f = Figure(250)
    x = left("bw-wave-sine")[4800:]
    p = f.panel(70, 34, 600, 160, (0, 2.5), (-0.4, 0.4), "time, milliseconds", "sample value", (0, 0.5, 1, 1.5, 2, 2.5), (-0.4, -0.2, 0, 0.2, 0.4),
                "One cycle of a 400 Hz sine wave: 120 samples, each a number")
    p.wave(x)
    p.dots([(i / 48, x[i]) for i in range(121)], r=2.6)
    return f


@picture
def shapes():
    """The five waves of Blightward's voices, and the frequencies in each."""
    f = Figure(660)
    for i, name in enumerate(("sine", "triangle", "square", "saw", "noise")):
        x, y = left("bw-wave-" + name)[9600:], 30 + i * 122
        last = i == 4
        p = f.panel(70, y, 260, 78, (0, 10), (-0.35, 0.35), "time, milliseconds" if last else "", "", (0, 2.5, 5, 7.5, 10), (-0.3, 0, 0.3), name.capitalize() + (", 400 Hz" if not last else ", 4,000 new values a second"))
        p.wave(x)
        m = average_spectrum(x, 4096) if name == "noise" else spectrum(x, 4096)
        top = max(m)
        q = f.panel(410, y, 260, 78, (0, 8), (-60, 0), "frequency, kHz" if last else "", "dB", (0, 2, 4, 6, 8), (-60, -40, -20, 0), "Its frequencies")
        q.line([(k * RATE / 4096 / 1000, db(m[k] / top, -60)) for k in range(int(8000 * 4096 / RATE) + 1)], width=1.3)
    return f


@picture
def envelopes():
    """Blightward's fall, pow(1 - u, curve), as the level of three rendered voices."""
    f = Figure(270)
    p = f.panel(70, 34, 600, 170, (0, 500), (0, 1), "time, milliseconds", "level", (0, 100, 200, 300, 400, 500), (0, 0.25, 0.5, 0.75, 1),
                "One voice of half a second with a 20 ms attack, and three curves for its fall")
    for i, (c, label, at) in enumerate(((10, "1: a straight fall", 330), (16, "1.6: the shot's", 265), (20, "2: the explosion's", 120))):
        lev = [v / 0.24 for v in loudness(left("bw-curve-%d" % c), 2)]
        p.line([(2 * k + 1, v) for k, v in enumerate(lev)], SERIES[i])
        x = 70 + 600 * 0.62
        f.add(f'<rect x="{x}" y="{44 + i * 18}" width="12" height="12" rx="2" fill="{SERIES[i]}"/>')
        f.text(x + 18, 54 + i * 18, "curve " + label)
    return f


@picture
def adsr():
    """The game pane chip's envelope: attack, decay, sustain, release."""
    f = Figure(270)
    x = left("gp-adsr")
    lev = loudness(x, 4)
    top = max(lev)
    p = f.panel(70, 34, 600, 170, (0, 1100), (0, 1), "time, milliseconds", "level", (0, 200, 400, 600, 800, 1000), (0, 0.25, 0.5, 0.75, 1),
                "One note of the game pane's chip: attack 6, decay 8, sustain 8, release 8")
    p.line([(4 * k + 2, v / top) for k, v in enumerate(lev) if 4 * k < 1100])
    for t, u, s in ((125, 0.87, "attack for 68 ms, then decay"), (290, 0.60, "sustain, while the note is held"), (590, 0.45, "release, from 500 ms")):
        p.note(t, u, s)
    return f


@picture
def filters():
    """One noise with no filter, and through Blightward's low pass at 2,000 and 500 Hz."""
    f = Figure(290)
    p = f.panel(70, 34, 600, 190, (50, 20000), (-50, 5), "frequency, Hz", "dB", ((50, "50"), (100, "100"), (200, "200"), (500, "500"), (1000, "1,000"), (2000, "2,000"), (5000, "5,000"), (20000, "20,000")),
                (-50, -40, -30, -20, -10, 0), "The same noise through one low-pass filter at three settings", logx=True)
    base = None
    for i, (cut, name, at, up) in enumerate(((0, "no filter", 6000, 3), (2000, "2,000 Hz", 5600, 0), (500, "500 Hz", 1650, 0))):
        m = average_spectrum(left("bw-filter-%d" % cut), 2048)
        pts = []
        lo = 50.0
        while lo < 20000:
            hi = lo * 2 ** (1 / 3)
            part = [v * v for k, v in enumerate(m) if lo <= k * RATE / 2048 < hi] or [m[round(lo * 2048 / RATE)] ** 2]
            pts.append((min(math.sqrt(lo * hi), 20000), 10 * math.log10(sum(part) / len(part))))
            lo = hi
        base = base if base is not None else sum(b for _, b in pts) / len(pts)
        pts = [(a, b - base) for a, b in pts]
        p.line(pts, SERIES[i])
        v = min(pts, key=lambda q: abs(q[0] - at))
        p.note(v[0], v[1], name, dx=8, dy=-6 if i else -8)
    return f


def wave_and_picture(name, ms, khz, title, wide=1.0, n=1024, ticks=None, amp=None):
    x = left(name)
    f = Figure(400)
    amp = amp or math.ceil(peak(x) * 10.5) / 10
    ticks = ticks or [ms * k / 5 for k in range(6)]
    p = f.panel(70, 34, 600, 110, (0, ms), (-amp, amp), "", "sample value", ticks, (-amp, 0, amp), title)
    p.wave(x)
    q = f.panel(70, 190, 600, 160, (0, ms), (0, khz * 1000), "time, milliseconds", "frequency, kHz", ticks, [(khz * 1000 * k / 4, neat(khz * k / 4)) for k in range(5)], "Its frequencies")
    q.spectrogram(x, n=n)
    q.key()
    return f, p, q


@picture
def shot():
    f, p, q = wave_and_picture("bw-shot", 75, 12, "Blightward's shot", n=512, ticks=(0, 15, 30, 45, 60, 75))
    return f


@picture
def explosion():
    """An explosion of two layers."""
    f = Figure(560)
    ticks = (0, 100, 200, 300, 400, 500, 600)
    for i, (name, title) in enumerate((("bw-kill-noise", "Layer 1: noise"), ("bw-kill-square", "Layer 2: a falling square wave"), ("bw-kill", "Both: the explosion the player hears"))):
        p = f.panel(70, 30 + i * 112, 600, 66, (0, 600), (-0.4, 0.4), "", "", ticks, (-0.4, 0, 0.4), title)
        p.wave(left(name))
    q = f.panel(70, 370, 600, 140, (0, 600), (0, 6000), "time, milliseconds", "frequency, kHz", ticks, [(k * 1500, neat(k * 1.5)) for k in range(5)], "The frequencies of both")
    q.spectrogram(left("bw-kill"))
    q.key()
    return f


@picture
def engine():
    """Daredown's engine, idling, pulling and let go."""
    f = Figure(430)
    x = left("dd-engine")
    ticks = [(k * 1000, k) for k in range(9)]
    p = f.panel(70, 34, 600, 80, (0, 8000), (-0.3, 0.3), "", "sample value", ticks, (-0.3, 0, 0.3), "Daredown's engine: idling for 2 s, full gas for 4 s, then the gas released")
    p.wave(x)
    q = f.panel(70, 165, 600, 210, (0, 8000), (0, 800), "time, seconds", "frequency, Hz", ticks, (0, 200, 400, 600, 800), "Its frequencies: each line is one harmonic, and all rise together")
    q.spectrogram(x, n=4096, span=50)
    q.key(50)
    return f


@picture
def harmonics():
    """The engine's harmonics at 3,000 turns a minute, off the gas and on it."""
    f = Figure(350)
    for i, (name, title) in enumerate((("dd-engine-ease", "Off the gas"), ("dd-engine-pull", "On full gas"))):
        m = average_spectrum(left(name)[RATE:], 8192)
        p = f.panel(70, 34 + i * 150, 600, 100, (0, 600), (-60, 0), "frequency, Hz" if i else "", "dB", (0, 100, 200, 300, 400, 500, 600), (-60, -40, -20, 0), title + ", 3,000 turns a minute")
        p.line([(k * RATE / 8192, db(m[k], -60)) for k in range(int(600 * 8192 / RATE) + 1)], SERIES[i], 1.6)
        p.note(100, db(max(m[15:20])), "the firing strokes, 100 Hz", dx=-4, dy=-7)
    return f


@picture
def putt():
    """A putt: its four modes, one at a time, and all together with the puff and the echo."""
    f = Figure(560)
    ticks = (0, 5, 10, 15, 20, 25, 30)
    for i, (hz, ms) in enumerate(((310, 50), (940, 45), (2310, 28), (4150, 16))):
        p = f.panel(70, 30 + i * 84, 600, 46, (0, 30), (-0.3, 0.3), "", "", (), (-0.3, 0, 0.3), f"{hz:,} Hz, gone in {ms} ms")
        p.wave(left("pw-mode-%d" % hz))
    p = f.panel(70, 380, 600, 130, (0, 30), (-0.6, 0.6), "time, milliseconds", "sample value", ticks, (-0.6, -0.3, 0, 0.3, 0.6), "All four, and a puff of noise: the putt")
    p.wave(left("pw-putt"))
    return f


@picture
def flipper():
    f, p, q = wave_and_picture("ll-flipper", 120, 4, "Lamplighter's flipper", n=1024, ticks=(0, 20, 40, 60, 80, 100, 120))
    return f


@picture
def echo():
    """The end of a putt, and the echo after it."""
    f = Figure(290)
    x = left("pw-putt")
    lev = loudness(x, 2)
    top = max(lev)
    p = f.panel(70, 34, 600, 190, (0, 240), (-80, 0), "time, milliseconds", "level, dB", (0, 40, 80, 120, 160, 200, 240), (-80, -60, -40, -20, 0), "A putt, and the wall behind that answers it")
    p.line([(2 * k + 1, db(v / top, -80)) for k, v in enumerate(lev) if 2 * k < 240])
    p.note(12, -8, "the putt itself")
    p.note(45, -13, "40 ms")
    p.note(101, -21, "96 ms")
    p.note(141, -30, "136 ms")
    p.note(197, -38, "191 ms")
    return f


@picture
def bar():
    """A chime bar's five partials."""
    f = Figure(270)
    x = left("ll-bar")
    m = spectrum(x, 8192, 240)
    top = max(m)
    p = f.panel(70, 34, 600, 170, (0, 6000), (-60, 5), "frequency, Hz", "dB", (0, 1000, 2000, 3000, 4000, 5000, 6000), (-60, -40, -20, 0), "Lamplighter's chime bar, playing D5")
    p.line([(k * RATE / 8192, db(m[k] / top, -60)) for k in range(int(6000 * 8192 / RATE) + 1)], width=1.6)
    base = 440 * 2 ** ((74 - 69) / 12)
    for r in (1, 2.756, 5.404, 8.933):
        k = round(base * r * 8192 / RATE)
        p.note(base * r, db(max(m[k - 3:k + 4]) / top), f"{base * r:,.0f} Hz" + ("" if r == 1 else ", \u00d7 " + str(r)), *(("end", -8, 4) if r > 8 else ("start", 8, 4)))
    return f


@picture
def splash():
    f, p, q = wave_and_picture("pw-splash", 900, 8, "Puttlewick's ball falling in the water", ticks=(0, 150, 300, 450, 600, 750, 900))
    return f


@picture
def crowd():
    """Daredown's crowd when a stunt fails, and when it is done."""
    f = Figure(390)
    for i, (name, title) in enumerate((("dd-fail", "The stunt has failed: \u201cOooh\u201d"), ("dd-win", "The stunt is done: a cheer, with the horns' tune"))):
        q = f.panel(70, 34 + i * 178, 600, 118, (0, 2000), (0, 3000), "time, seconds" if i else "", "frequency, kHz", [(k * 500, k / 2) for k in range(5)], [(k * 1000, k) for k in range(4)], title)
        q.spectrogram(left(name), n=2048, span=45)
        q.key(45)
    return f


@picture
def skid():
    f, p, q = wave_and_picture("dd-skid", 1000, 6, "Daredown's tyres in a hard slide at 20 metres a second", ticks=(0, 200, 400, 600, 800, 1000))
    return f


@picture
def wind():
    """Lightkeeper's surf by day and its storm at night."""
    f = Figure(430)
    ticks = [(k * 2000, k * 2) for k in range(7)]
    p = f.panel(70, 34, 600, 100, (0, 12000), (0, 0.03), "", "loudness, RMS", ticks, (0, 0.01, 0.02, 0.03), "Lightkeeper's surf by day, and the storm's wind at night")
    for i, (name, label) in enumerate((("ll-surf", "the surf"), ("ll-wind", "the wind"))):
        lev = loudness(left(name), 200)
        p.line([(200 * k + 100, v) for k, v in enumerate(lev)], SERIES[i])
        p.note(2900 if i else 9500, lev[(2900 if i else 9500) // 200], label, "middle", dy=-9)
    q = f.panel(70, 190, 600, 180, (0, 12000), (0, 2000), "time, seconds", "frequency, kHz", ticks, [(k * 500, neat(k * 0.5)) for k in range(5)], "The wind's frequencies: it is brighter when it is louder")
    q.spectrogram(left("ll-wind"), n=2048, span=50)
    q.key(50)
    return f


@picture
def pickup():
    """Two ways to say "well done": the chip's pick-up, and Gemsmith's run of notes."""
    f = Figure(400)
    for i, (name, ms, title) in enumerate((("gp-pickup", 500, "The game pane's pick-up: one triangle wave that falls"), ("gs-run1", 500, "Gemsmith's run of three: a tune of three notes, G4, B4 and D5"))):
        q = f.panel(70, 34 + i * 182, 600, 122, (0, ms), (0, 3000), "time, milliseconds" if i else "", "frequency, kHz", (0, 100, 200, 300, 400, 500), [(k * 1000, k) for k in range(4)], title)
        q.spectrogram(left(name), n=2048, span=50)
        q.key(50)
    return f


@picture
def chips():
    """The pane's shot and explosion, and Tidewind's jump."""
    f = Figure(560)
    for i, (name, ms, khz, title, n) in enumerate((("gp-shot", 250, 8, "Effect 0, the shot", 1024), ("tw-jump", 250, 8, "Effect 0 with \u22121200: Tidewind's jump", 1024), ("gp-boom", 1500, 8, "Effect 1, the explosion", 1024))):
        q = f.panel(70, 34 + i * 178, 600, 118, (0, ms), (0, khz * 1000), "time, milliseconds" if i == 2 else "", "frequency, kHz", [ms * k / 5 for k in range(6)], [(k * 2000, k * 2) for k in range(5)], title)
        q.spectrogram(left(name), n=n)
        q.key()
    return f


@picture
def waltz():
    """The first four bars of Lamplighter's waltz."""
    f = Figure(300)
    q = f.panel(70, 34, 600, 210, (0, 3600), (0, 2000), "time, seconds", "frequency, Hz", [(k * 600, neat(k * 0.6)) for k in range(7)], (0, 500, 1000, 1500, 2000), "Lamplighter's street organ: the first four bars of its waltz")
    q.spectrogram(left("ll-waltz")[:int(3.7 * RATE)], n=4096, span=45)
    q.key(45)
    return f


@picture
def limits():
    """What each soft limit does to a level that is too high."""
    f = Figure(330)
    p = f.panel(70, 34, 600, 230, (0, 3), (0, 1.2), "level in", "level out", (0, 0.5, 1, 1.5, 2, 2.5, 3), (0, 0.2, 0.4, 0.6, 0.8, 1, 1.2), "Four ways to keep a level within bounds")
    def soundd(v):
        c, k = 0.8913, 0.8913 * 0.75
        return k + (c - k) * math.tanh((v - k) / (c - k)) if v > k else v
    curves = ((lambda v: min(v, 1.0), GREY, "clipped at 1", "5 4", 1.02), (math.tanh, SERIES[0], "Blightward, tanh(x)", "", 0), (lambda v: 0.96 * v * (27 + v * v) / (27 + 9 * v * v), SERIES[1], "Puttlewick and Daredown", "", 0), (soundd, SERIES[2], "soundd's knee", "", 0))
    for i, (fn, col, name, dash, _) in enumerate(curves):
        p.line([(k / 100, fn(k / 100)) for k in range(301)], col, 2, dash)
        x, y = 70 + 600 * 0.62, 34 + 230 * 0.58 + i * 18
        f.add(f'<line x1="{x}" x2="{x + 18}" y1="{y - 4}" y2="{y - 4}" stroke="{col}" stroke-width="3"{" stroke-dasharray=" + chr(34) + dash + chr(34) if dash else ""}/>')
        f.text(x + 25, y, name)
    return f


@picture
def steps():
    """The six steps of examples/blast.py."""
    f = Figure(640)
    names = ("Step 1: noise", "Step 2: it dies away", "Step 3: its filter closes", "Step 4: a falling thump under it", "Step 5: an echo", "Step 6: a soft limit")
    for i, title in enumerate(names):
        last = i == 5
        p = f.panel(70, 30 + i * 98, 600, 56, (0, 1200), (-1, 1), "time, milliseconds" if last else "", "", (0, 200, 400, 600, 800, 1000, 1200), (-1, 0, 1), title)
        p.wave(left("blast%d" % (i + 1)))
    return f


def waves(rows, title_of, ms=20, khz=5, at=9600, n=8192):
    """Rows of a wave at the left and its frequencies at the right."""
    f = Figure(40 + len(rows) * 122 + 20)
    for i, name in enumerate(rows):
        x, y, last = left(name)[at:], 30 + i * 122, i == len(rows) - 1
        amp = 1.1 * peak(x[:ms * 48])
        p = f.panel(70, y, 260, 78, (0, ms), (-amp, amp), "time, milliseconds" if last else "", "", [ms * k / 4 for k in range(5)], (0,), title_of[i])
        p.wave(x)
        m = average_spectrum(x, n) if n < 4096 else spectrum(x, n)      # (noise needs the average of many)
        top = max(m[3:])
        q = f.panel(410, y, 260, 78, (0, khz), (-50, 0), "frequency, kHz" if last else "", "dB", range(khz + 1), (-50, -25, 0), "Its frequencies")
        q.line([(k * RATE / n / 1000, db(m[k] / top, -50)) for k in range(int(khz * 1000 * n / RATE) + 1)], width=1.3)
    return f


@picture
def synths_six():
    """One note, A of 220 Hz, on a preset of each of the six built-in synths."""
    return waves(["fe-six-%d" % i for i in range(6)], ("ANALOG, SAW LEAD", "LOFI, STEP LEAD", "TRIO, SYNC LEAD", "WHEEL, FULL ORGAN", "NOISE, METAL", "PHASE, BELL"))


@picture
def synths_decay():
    """DEC at five values: the level of ANALOG's sine."""
    f = Figure(270)
    p = f.panel(70, 34, 600, 170, (0, 1600), (0, 1), "time, milliseconds", "level", range(0, 1601, 200), (0, 0.25, 0.5, 0.75, 1), "One note with SUS at 0, and DEC at five values")
    for i, v in enumerate((20, 40, 60, 80, 110)):
        lev = loudness(left("fe-dec-%d" % v), 10)
        # (a sine's level swings a little over 10 ms, so each point is the mean of three)
        pts = [(10 * k + 5, sum(lev[max(0, k - 1):k + 2]) / len(lev[max(0, k - 1):k + 2])) for k in range(160)]
        top = max(u for _, u in pts)
        p.line([(a, u / top) for a, u in pts], SERIES[i % 3])
        ms = 1 + v * v * 2000 / 127 ** 2
        p.note(ms * 0.62, 0.40, v, dx=4, colour=SERIES[i % 3])
    return f


@picture
def synths_cut():
    """ANALOG's filter: one saw with CUT at four places."""
    f = Figure(290)
    p = f.panel(70, 34, 600, 190, (50, 20000), (-70, 5), "frequency, Hz", "dB", ((50, "50"), (100, "100"), (200, "200"), (500, "500"), (1000, "1,000"), (2000, "2,000"), (5000, "5,000"), (20000, "20,000")),
                (-60, -40, -20, 0), "The harmonics of one saw of 110 Hz, with CUT at four places", logx=True)
    for i, cut in enumerate((127, 90, 60, 30)):
        m = spectrum(left("fe-cut-%d" % cut), 16384, 9600)
        whole = whole if i else max(m)
        pts = []
        for h in range(1, 170):
            k = round(h * 110 * 16384 / RATE)
            pts.append((h * 110, db(max(m[k - 3:k + 4]) / whole, -70)))
        pts = pts[:next((j + 1 for j, u in enumerate(pts) if u[1] <= -70), len(pts))]
        p.line(pts, (SERIES + [INK])[i], 1.8)
        p.note(52, -18 - 11 * i, "CUT %d" % cut, colour=(SERIES + [INK])[i])
    return f


@picture
def synths_sync():
    """TRIO's hard sync with the second oscillator at three intervals."""
    return waves(["fe-sync-%d" % i for i in (0, 7, 19)], ("INT2 at 0", "INT2 at 7", "INT2 at 19"), ms=30, khz=4, at=4800)


@picture
def synths_ring():
    """RING BELL's frequencies with INT3 at 18 and at 12."""
    f = Figure(330)
    for i, (n, title) in enumerate(((18, "INT3 at 18, as in the preset: hardly a line falls on a harmonic"), (12, "INT3 at 12: every line is a harmonic of 440 Hz"))):
        p = f.panel(70, 30 + i * 145, 600, 95, (0, 5280), (-40, 3), "frequency, Hz; the grey lines are the harmonics of 440 Hz" if i else "", "dB", range(0, 5281, 440), (-40, -20, 0), title)
        for h in range(1, 13):
            x = p.px(h * 440)
            f.add(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{p.y}" y2="{p.y + p.h}" stroke="{RULE}" stroke-width="3"/>')
        m = spectrum(left("fe-ring-%d" % n), 16384, 2400)
        top = max(m)
        p.line([(k * RATE / 16384, db(m[k] / top, -40)) for k in range(int(5280 * 16384 / RATE))], width=1.3)
    return f


@picture
def synths_bars():
    """WHEEL's nine partials in three registrations."""
    f = Figure(300)
    names = ("FLUTE, 008000000", "REED, 008765432", "FULL, 888888888")
    feet = (0.5, 1.5, 1, 2, 3, 4, 5, 6, 8)
    for i, reg in enumerate((0, 10, 15)):
        m = spectrum(left("fe-reg-%d" % reg), 16384, 9600)
        lev = [max(m[round(k * 220 * 16384 / RATE) - 3:round(k * 220 * 16384 / RATE) + 4]) for k in feet]
        p = f.panel(70 + i * 215, 40, 170, 190, (0, 9), (0, 1.05), "partial, times the note", "level" if not i else "", [(k + 0.5, str(v)) for k, v in enumerate(feet)], (0, 0.5, 1), names[i])
        for k, v in enumerate(lev):
            y = p.py(v / max(lev))
            f.add(f'<rect x="{p.px(k + 0.18):.1f}" y="{y:.1f}" width="{170 * 0.64 / 9:.1f}" height="{p.y + p.h - y:.1f}" rx="2" fill="{SERIES[0]}"/>')
    return f


@picture
def synths_noise():
    """NOISE's four sources, with its filter open."""
    return waves(["fe-noise-%d" % i for i in range(4)], ("ANLG", "DUST", "LFSR", "META"), ms=40, khz=8, at=4800, n=1024)


@picture
def synths_dcw():
    """PHASE's saw at four amounts of DCW."""
    f = Figure(250)
    for i, v in enumerate((0, 40, 80, 127)):
        x = left("fe-dcw-%d" % v)[9600:]
        start = min(range(437), key=lambda k: x[k])
        x = x[start:start + 880]
        amp = 1.1 * peak(x)
        f.panel(70 + i * 157, 40, 130, 140, (0, 18), (-amp, amp), "milliseconds", "", (0, 9, 18), (0,), "DCW at %d" % v).wave(x)
    return f


@picture
def synths_drums():
    """The kick, snare and hat of examples/band.bas."""
    f = Figure(270)
    for i, (name, title, khz, n) in enumerate((("fe-kick", "The kick", 0.6, 4096), ("fe-snare", "The snare", 16, 512), ("fe-hat", "The hat", 16, 512))):
        p = f.panel(70 + i * 215, 40, 170, 165, (0, 250), (0, khz * 1000), "milliseconds", "kHz" if not i else "", (0, 100, 200), [(khz * 1000 * k / 4, neat(khz * k / 4)) for k in range(5)], title)
        p.spectrogram(left(name), n=n, span=50)
    return f


def measure():
    """What the book's figures come from: each sound's length, loudest sample and loudness."""
    lines = ["# Made by pictures.py. length: until the sound stays 60 dB below its loudest sample; peak: the loudest", "# sample, where 1 is full scale; rms: the loudest 5 ms; strongest: the strongest frequency at 10 ms.", f"# {'sound':<18}{'length ms':>10}{'peak':>8}{'rms':>8}{'strongest Hz':>14}"]
    for name in sorted(n[:-4] for n in os.listdir(WAVS) if n.endswith(".wav")):
        l, r = read(os.path.join(WAVS, name + ".wav"))
        x = l if peak(l) >= peak(r) else r
        if peak(x) == 0:
            lines.append(f"{name:<20}silent"); continue
        lines.append(f"{name:<20}{length_ms(x):>10.0f}{peak(x):>8.3f}{max(loudness(x)):>8.3f}{strongest(x + [0.0] * 4096, 10):>14.0f}")
    l, r = (rms(c) for c in read(os.path.join(WAVS, "bw-kill-left.wav")))
    lines.append(f"# bw-kill-left: left {l:.4f}, right {r:.4f}")
    with open(os.path.join(HERE, "measured.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


def main():
    global WAVS
    args = sys.argv[1:]
    keep = None
    if "--keep" in args:
        i = args.index("--keep")
        keep = args[i + 1]
        del args[i:i + 2]
    with tempfile.TemporaryDirectory() as t:
        WAVS = os.path.abspath(keep) if keep else t
        os.makedirs(WAVS, exist_ok=True)
        build(WAVS)
        out = os.path.join(BOOK, "pictures")
        os.makedirs(out, exist_ok=True)
        for name in args or PICTURES:
            svg = os.path.join(t, name + ".svg")
            with open(svg, "w", encoding="utf-8") as f:
                f.write(PICTURES[name]().svg())
            subprocess.run(["resvg", "--zoom", "2", svg, os.path.join(out, name + ".png")], check=True)
            print("made", name)
        if not args:
            measure()
    return 0


if __name__ == "__main__":
    sys.exit(main())
