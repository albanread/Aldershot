# An explosion in six steps

This is a complete program in Python. It builds an explosion in six steps, and writes a sound file after each one, so that you can hear what each step adds. It uses only modules that come with Python.

The program is [blast.py](../examples/blast.py). In !Books, a click on that link runs it. You can also type it in. The pieces below, in order, are the whole program.

## Running it

The program runs in a task window and takes a few seconds. It makes a directory called `Blast` in Home, writes its files there, and prints one line for each:

```
blast1.wav  peak 0.80, 0 samples clipped, 1200 ms long
blast2.wav  peak 0.80, 0 samples clipped,  871 ms long
blast3.wav  peak 1.90, 660 samples clipped,  848 ms long
blast4.wav  peak 2.44, 1221 samples clipped,  838 ms long
blast5.wav  peak 2.44, 1425 samples clipped,  986 ms long
blast6.wav  peak 0.89, 0 samples clipped, 1076 ms long
The files are in /home/Blast
```

Open `Blast` in Home, and double-click a file to play it in !Music. **The first files are harsh, so turn the sound down before you play them.**

![The six files](../pictures/steps.png)

## The start

From `ROSLINLANG/game-sound/examples/blast.py`:

```python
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
```

`save` turns the samples into 16-bit numbers and writes them. It also measures them. It counts the samples that had to be clipped, and finds the last one that is above a thousandth of the peak, which is where the sound is gone.

`fall` is the envelope from [Envelopes](../guide/03-envelopes.md).

## Step 1: noise

```python
# Step 1: noise. Every sample is a new random number.
noise = [random.uniform(-1, 1) for i in range(LENGTH)]
save("blast1.wav", [0.8 * s for s in noise])
```

This is a steady, harsh hiss, 1.2 seconds long. It starts and stops suddenly.

## Step 2: an envelope

```python
# Step 2: an envelope. It dies away in 0.9 seconds.
dying = [0.8 * noise[i] * fall(i, 0.9, 2) for i in range(LENGTH)]
save("blast2.wav", dying)
```

Now it is an event and not a state. It could be a wave on a beach, or steam. It is still too bright for an explosion.

## Step 3: a filter that closes

```python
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
```

This is the step that makes it an explosion. It starts with a crack and becomes a rumble. The filter takes away much of the sound, so the result is multiplied by 2.5 to make up for it.

The program now reports 660 clipped samples. The peak is 1.90, and only 1 fits. The next steps make it worse, and the last one puts it right.

## Step 4: a second layer

```python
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
```

A sine wave falls from 150 to 40 Hz in half a second. It adds weight. Small loudspeakers cannot play the lowest part of it, so listen with headphones if you can.

## Step 5: an echo

```python
# Step 5: an echo, 90 milliseconds behind, at 0.35 of the level.
late = int(0.090 * RATE)
echo = list(both)
for i in range(late, LENGTH):
    echo[i] += 0.35 * echo[i - late]
save("blast5.wav", echo)
```

Each sample has 0.35 of the one from 90 ms earlier added to it. Because the loop reads samples that already have an echo, the echo has echoes of its own. The explosion now happens somewhere and not nowhere.

## Step 6: a soft limit

```python
# Step 6: a soft limit. The loudest part is rounded and not cut off.
save("blast6.wav", [0.9 * math.tanh(s) for s in echo])
print("The files are in", FOLDER)
```

The peak was 2.44. Now it is 0.89, nothing is clipped, and the quiet parts have hardly changed.

## Things to change

| Change | Result |
|---|---|
| In step 3, start the filter at 1,200 Hz | An explosion far away, or under water |
| In step 3, close it from 300 up to 4,200 Hz. Swap the numbers, and use `min` with 4200.0 in place of `max` | A rush of air |
| In steps 2 and 3, change 0.9 seconds to 0.15 | A gunshot |
| In step 4, start the sine at 600 Hz | A cartoon |
| In step 5, use 0.25 seconds | A canyon |

To change the program, type it in or copy it from the page, and save it as a Python file in Home. Double-click your file to run it. Change one number at a time, and run the program again after each change. It is the quickest way to learn what each one does.

## From a file to a game

This program calculates the whole sound before it plays any of it. A game cannot do that, because it does not know what will happen next. The sums are the same, but a game keeps `low`, `cut`, `turn` and `pitch` in a voice, and does 480 samples at a time. That is all that [!Blightward's code](../sounds/02-an-explosion.md) adds to it.
