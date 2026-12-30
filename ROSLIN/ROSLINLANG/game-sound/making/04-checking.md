# Checking a sound without hearing it

Whether a sound is good can only be judged by listening. Many faults can be found by measuring, though, and a program can measure every sound in a game each time the game is built. None of ROSLIN's own tests makes a sound on a machine. They calculate the samples and look at the numbers.

This is possible because the games keep the code that makes the samples apart from the code that plays them. In !Blightward, `sfx.c` makes them and `sfxout.c` plays them. A test uses the first without the second.

## What can be measured

| Question | Measure |
|---|---|
| Can it be heard? | The RMS over the first part of the sound |
| Is it too loud? | The peak |
| Does it end? | The RMS after it should have ended |
| Does it click? | The largest difference between one sample and the next |
| Is it always the same? | A checksum of all the samples, from two runs |
| Is the pitch right? | The strongest frequency, from a spectrum |
| Does it thump? | The average of all the samples, which should be 0 |

## A function that measures

From `apps/blightward/tests/bwtest.c`:

```c
double sum = 0, pk = 0;
for (int i = 0; i < 2 * n; i++) {
    double v = buf[i];
    if (v != v) v = 9;              /* a NaN counts as a clip */
    sum += v * v;
    if (fabs(v) > pk) pk = fabs(v);
}
if (peak) *peak = pk;
return sqrt(sum / (2 * n));
```

It finds the peak and the RMS together. The line about NaN deserves its place. A filter that goes wrong produces "not a number", which is neither larger nor smaller than anything, so a simple test for the peak would miss it.

## Checks from the games

Every event must be heard. !Blightward's test goes through the list of events, plays each, and complains if the RMS is below 0.004:

From `apps/blightward/tests/bwtest.c`:

```c
if (l < 0.004) all = 0, printf("     %s is not heard (%.5f)\n",
    evs[i].name, l);
```

This finds the event that somebody added to the rules and forgot in the sound code.

A pause must be silent soon, and a silenced game must be free of voices:

From `apps/blightward/tests/bwtest.c`:

```c
check(loudness(&s, 0.2, NULL) == 0 && !bw_sfx_busy(&s),
    "a hush is silent within 12 ms");
```

A whole game must not clip or click. !Puttlewick's test plays rounds on both courses with a player made of code, and looks at every sample:

From `apps/puttlewick/tests/pwtest.cpp`:

```cpp
check(jump < 0.6f,
    "nor a click in it (the greatest step between samples %.2f)", jump);
```

The same game must sound the same twice. This finds memory that was never set, and sounds that depend on the clock.

## Writing a game's sound to a file

!Blightward, !Daredown and !Lamplighter can play without a window and write their sound to a WAV file, with the options `-headless` and `-wav`. The file can then be measured, or listened to later.

## Looking at a sound

The pictures in this book are the other way to check a sound. Two kinds are useful.

A **waveform** shows the samples against time. It shows whether the sound starts sharply or softly, how long it lasts, and whether its top is flat, which means clipping.

A **spectrogram** shows time from left to right and frequency from bottom to top, with darker colours for louder parts. With a little practice you can read it:

| In the picture | In the sound |
|---|---|
| A level line | A steady note |
| Several level lines, evenly spaced | One note with harmonics |
| Lines that slope down together | A falling pitch |
| A cloud | Noise |
| A cloud whose top comes down | A low-pass filter that closes |
| A thin upright stripe | A click |

`tools/plot.py`, beside this book in ROSLIN's source, draws both kinds with nothing but Python's own modules. `tools/pictures.py` shows how to compile a game's sound code without the game.

## What measuring cannot tell you

A sound can pass every check and still be dull, annoying, or wrong for what it stands for. Play it in the game, many times, among the other sounds. A sound that is pleasant once may be tiresome after the hundredth shot, and this is why the most common sounds in these games are also the quietest and the shortest.
