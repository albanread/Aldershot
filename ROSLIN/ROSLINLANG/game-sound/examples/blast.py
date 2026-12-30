# SPDX-License-Identifier: MIT OR Apache-2.0
# blast.py: an explosion, built up in six steps.
# Each step writes a WAV file into the directory Blast, in Home.
import array
import math
import os
import random
import sys
import wave

RATE = 48000                            # samples a second
LENGTH = int(1.2 * RATE)                # the file: 1.2 seconds
FOLDER = os.path.expanduser("~/Blast")  # where the files go
os.makedirs(FOLDER, exist_ok=True)
random.seed(1)                          # the same noise each time


def save(name, sound):
    """Write the samples, from -1 to 1, as a 16-bit mono WAV file."""
    held = [max(-1.0, min(1.0, s)) for s in sound]
    words = array.array("h", [int(32767 * s) for s in held])
    if sys.byteorder == "big":
        words.byteswap()        # a WAV file has the low byte first
    with wave.open(os.path.join(FOLDER, name), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(words.tobytes())
    peak = max(abs(s) for s in sound)
    clipped = sum(abs(s) > 1 for s in sound)
    loud = [s for s in range(LENGTH) if abs(sound[s]) > peak / 1000]
    print("%s  peak %.2f, %d samples clipped, %4d ms long"
          % (name, peak, clipped, 1000 * (loud[-1] + 1) // RATE))


def fall(i, seconds, curve):
    """The level of sample i: 1 at the start, 0 after `seconds`."""
    u = i / (seconds * RATE)
    return (1 - u) ** curve if u < 1 else 0.0


# Step 1: noise. Every sample is a new random number.
noise = [random.uniform(-1, 1) for i in range(LENGTH)]
save("blast1.wav", [0.8 * s for s in noise])

# Step 2: an envelope. It dies away in 0.9 seconds.
dying = [0.8 * noise[i] * fall(i, 0.9, 2) for i in range(LENGTH)]
save("blast2.wav", dying)

# Step 3: a low-pass filter that closes, from 4,200 Hz down to 300 Hz.
low = 0.0
cut = 4200.0
closing = (300 / 4200) ** (1 / (0.9 * RATE))
rumble = []
for i in range(LENGTH):
    low += (1 - math.exp(-2 * math.pi * cut / RATE)) * (noise[i] - low)
    rumble.append(2.5 * low * fall(i, 0.9, 2))
    cut = max(300.0, cut * closing)
save("blast3.wav", rumble)

# Step 4: a second layer, a sine wave that falls from 150 Hz to 40 Hz.
turn = 0.0
pitch = 150.0
sinking = (40 / 150) ** (1 / (0.5 * RATE))
both = []
for i in range(LENGTH):
    turn += pitch / RATE
    pitch = max(40.0, pitch * sinking)
    thump = 0.7 * math.sin(2 * math.pi * turn) * fall(i, 0.5, 1.5)
    both.append(rumble[i] + thump)
save("blast4.wav", both)

# Step 5: an echo, 90 milliseconds behind, at 0.35 of the level.
late = int(0.090 * RATE)
echo = list(both)
for i in range(late, LENGTH):
    echo[i] += 0.35 * echo[i - late]
save("blast5.wav", echo)

# Step 6: a soft limit. The loudest part is rounded and not cut off.
save("blast6.wav", [0.9 * math.tanh(s) for s in echo])
print("The files are in", FOLDER)
