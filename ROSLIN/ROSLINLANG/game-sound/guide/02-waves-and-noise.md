# Waves and noise

A sound effect starts from something simple that repeats, or from something that never repeats. This chapter shows the five starting points in !Blightward, which has one line of code for each.

## Keeping the place in a wave

A wave needs to know how far through its cycle it is. This number is called the phase. It goes from 0 to 1, and then starts again. Each sample moves it on by the frequency divided by the rate:

From `apps/blightward/src/sfx.c`:

```c
v->phase += v->f / r;
double x;
if (v->phase >= 1) {
    v->phase -= floor(v->phase);
    if (v->wave == W_NOISE) v->held = rnd1(s);
}
```

At 400 Hz the phase moves by 400 / 48,000, so it takes 120 samples to go round. Because the phase is kept from one sample to the next, the frequency can change at any moment without a jump in the wave.

## Five shapes

The shape of the wave decides its tone. This is the code for all five:

From `apps/blightward/src/sfx.c`:

```c
case W_SINE: x = sin(tau * v->phase); break;
case W_SQUARE: x = v->phase < v->duty ? 0.8 : -0.8; break;
case W_TRI: x = 4 * fabs(v->phase - 0.5) - 1; break;
case W_SAW: x = (2 * v->phase - 1) * 0.8; break;
default: x = v->held; break;
```

![Each shape for 10 ms, and the frequencies in it](../pictures/shapes.png)

The left column shows the samples. The right column shows which frequencies are present, and how strong each is. All the frequencies in a repeating wave are multiples of its own frequency, and they are called harmonics.

| Shape | Harmonics | How it sounds | Used for |
|---|---|---|---|
| Sine | Only its own frequency | Pure and soft, like a whistle | Pick-ups, thumps, bells |
| Triangle | Odd ones, fading quickly | Soft and hollow, like a flute | Tunes, bumps |
| Square | Odd ones, fading slowly | Hollow and buzzy | Shots, alarms |
| Saw | All of them | Bright and rough | Engines, stings |
| Noise | Every frequency | A hiss or a rumble | Explosions, wind, water |

The square and the saw are multiplied by 0.8 because they sound louder than a sine with the same peak.

The sine in the picture has a weak second line at 1,200 Hz, 43 dB down. It is not in the sine itself. It comes from the soft limit that !Blightward applies to all its sound, which bends even a quiet wave a little. See [Mixing](../making/01-mixing.md).

## The square's duty

A square wave does not have to be up for half the time. The part of the cycle for which it is up is its duty. !Blightward's shot uses 0.25, which has a thinner, more nasal tone than 0.5. The game pane's chip calls the same setting the pulse width.

## Noise

Noise is a list of random numbers. !Blightward uses a small generator of its own, so that its sound never changes the random numbers that the game's rules depend on:

From `apps/blightward/src/sfx.c`:

```c
uint32_t x = s->noise;              /* xorshift32 */
x ^= x << 13, x ^= x >> 17, x ^= x << 5;
return s->noise = x;
```

If every sample is a new random number, the result is a bright hiss. !Blightward instead keeps each random number until the phase has gone round, so a noise voice has a frequency as well. At 4,000 Hz it takes 4,000 new values a second and holds each for 12 samples. This makes a coarser, darker noise. Lowering the frequency while the sound plays makes an explosion seem to sink.

The bottom row of the picture shows this. The noise is strongest at low frequencies, and has a gap at 4,000 Hz.

## See also

- [Envelopes](03-envelopes.md)
- [Sliding pitch and filters](04-pitch-and-filters.md)
