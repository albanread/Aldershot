# Sound as numbers

A sound is a quick change in air pressure. A loudspeaker makes one by moving a cone forwards and backwards, and a computer drives the loudspeaker with a list of numbers. Each number says where the cone should be at one moment. The numbers are called samples.

![One cycle of a sine wave as 120 separate samples](../pictures/samples.png)

Everything in this book is a way of deciding what the next number is.

## Rate

ROSLIN's sound server works at 48,000 samples a second, and so do the games that calculate their own sound. One sample therefore lasts about 0.02 ms. This constant is at the head of the code:

From `apps/blightward/src/sfx.h`:

```c
#define BW_SFX_RATE 48000
```

The rate limits which pitches are possible. It is a general rule that a sound must have at least two samples in each cycle, so 48,000 samples a second can hold frequencies up to 24,000 Hz. People hear from about 20 Hz to 20,000 Hz at best, so this is enough.

Code uses the rate to convert between seconds and samples. A sound of 0.07 seconds is 0.07 × 48,000 = 3,360 samples.

## Pitch

A sound that repeats has a pitch. The number of repeats in a second is its frequency, in hertz (Hz). The wave in the picture repeats every 2.5 ms, so its frequency is 400 Hz. Doubling the frequency raises the pitch by an octave.

The games write notes as numbers, one for each semitone, with 69 for the A at 440 Hz. This function converts a note to a frequency:

From `apps/lamplighter/src/sfx.cpp`:

```cpp
static float note(float n) { return 440.f * std::exp2((n - 69) / 12); }
```

There are 12 semitones in an octave, so adding 12 to `n` doubles the result. Note 60 is middle C, at 261.6 Hz.

## Loudness

The further the samples are from zero, the louder the sound. The games calculate with fractions, where 1 and -1 are the furthest that the loudspeaker can be asked to go. This limit is called full scale.

There are two useful ways to measure a sound:

- its **peak**, the sample furthest from zero, which tells you whether it fits;
- its **RMS** (root mean square), the square root of the average of the squared samples, which is closer to how loud it seems.

!Blightward's shot has a peak of 0.12, and its explosion one of 0.41.

People judge loudness by ratios, so it is often given in decibels (dB). Halving the samples is a fall of 6 dB, and dividing them by 1,000 is a fall of 60 dB. In this book, 0 dB is the loudest part of the sound that is shown, unless the text says otherwise. "Gone" means that a sound has fallen by 60 dB.

## Sixteen bits

The sound server takes each sample as a 16-bit whole number, from -32,768 to 32,767. The game converts its fractions as the last step:

From `apps/blightward/src/sfxout.c`:

```c
float v = out ? out[i] * 32767.0f : 0.0f;
ring[((w + (uint32_t)(i >> 1)) & (RING_FRAMES - 1)) * 2 + (i & 1)] =
    (int16_t)(v > 32767.0f ? 32767 : v < -32768.0f ? -32768 : v);
```

## Clipping

The last line above also deals with a sample that is too large. A 16-bit number cannot hold 40,000, so the code replaces it with 32,767. This is called clipping. It cuts the top off the wave, and the flat top is heard as a harsh buzz.

Clipping is easy to cause. Two sounds with peaks of 0.7 can add up to 1.4. The line above prevents the worst result, where the number wraps round from positive to negative, but a game should keep its samples within bounds before this point. [Mixing](../making/01-mixing.md) shows how.

## Stereo

A stereo sound has two samples for each moment, one for the left speaker and one for the right. The pair is called a frame. The samples are stored in turn, left and then right, so frame `i` is at `out[2 * i]` and `out[2 * i + 1]`.
