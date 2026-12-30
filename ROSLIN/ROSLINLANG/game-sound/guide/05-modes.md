# Things that are struck

When you hit a bell, a plank or a golf ball, it shakes in several ways at the same time. Each way has its own pitch and dies away in its own time. These are called its modes. If you know the modes of a thing, you can make its sound by adding a few fading sine waves.

Most of ROSLIN's games that calculate their own sound are built on this idea. The three in this book, !Puttlewick, !Lamplighter and !Daredown, make almost every knock, bell and note from up to six modes and one puff of noise.

## A cheap fading sine

A game may have 40 voices with six modes each, which is 240 sine waves. Calling `sin` for every one of them, 48,000 times a second, would be wasteful. The games use a point that goes round a circle instead. The height of the point is a sine wave.

From `apps/puttlewick/src/sfx.cpp`:

```cpp
void Sound::mode(Voice *q, float f, float level_, float seconds)
{
    if (q->modes >= 6 || f > 19000) return;
    const float k = std::exp(-6.9f / (seconds * RATE));
    q->m[q->modes++] = {level_, 0, k * std::cos(TURN * f / RATE),
        k * std::sin(TURN * f / RATE)};
}
```

The last two numbers describe a small turn. Because they are multiplied by `k`, which is slightly less than 1, the point also moves a little towards the centre each time. The wave therefore dies away without any other envelope. This is the work for each sample:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
Mode &m = q.m[k];
const float re = m.re * m.c - m.im * m.s;
m.im = m.re * m.s + m.im * m.c, m.re = re, s += m.im;
```

That is four multiplications, an addition and a subtraction, and one more addition to the total.

The three numbers that a mode needs are its frequency, its level and the time until it is gone. The point starts at height 0, so a mode starts without a click.

## A bar and a bell

The modes decide what a thing seems to be made of. This is a steel chime bar in !Lamplighter:

From `apps/lamplighter/src/sfx.cpp`:

```cpp
mode(q, f, 0.50f, seconds), mode(q, f * 1.003f, 0.22f, seconds * 0.9f);
mode(q, f * 2.756f, 0.26f, seconds * 0.42f),
    mode(q, f * 5.404f, 0.13f, seconds * 0.18f),
    mode(q, f * 8.933f, 0.06f, seconds * 0.08f);
puff(q, 0.14f, 0.012f, 5200, 1);
```

![The frequencies of the chime bar 5 ms after it is struck](../pictures/bar.png)

- `f` is the note that you hear, and it lasts longest.
- The second mode is only 0.3% higher. The two drift in and out of step, and the note seems to shimmer. At 587 Hz they do this 1.8 times a second.
- The modes at 2.756, 5.404 and 8.933 times the note are not whole multiples. That is what makes the sound metal and not a flute or a string. They are also the first to fade, so the sound is bright when it is struck and soft afterwards.
- `puff` adds 12 ms of noise for the hammer itself.

!Lamplighter's `bell()` uses other ratios, 2.41, 3.02 and 4.63, and adds a mode an octave below the note.

## Choosing modes

These patterns hold in all three games:

| To suggest | Use |
|---|---|
| Wood | A few modes below about 1,600 Hz, gone in 0.1 s or less |
| Metal | Modes that are not multiples of each other, lasting longer, some above 2,000 Hz |
| Stone or steel balls | High modes only, gone in 0.03 to 0.09 s |
| Something big | A strong mode below 150 Hz |
| Something hollow | A low mode with multiples of it: 148, 297 and 446 Hz for !Puttlewick's pipe |

In nearly all of them, higher modes fade sooner than lower ones, as they do in real things.

## The puff

Hitting something also makes a short burst of noise. `puff` gives a voice one, with its level, the time until it is gone, a cutoff and a choice of low, band or high. For !Puttlewick's putter it lasts 6 ms. Without it the putt would sound like a small bell. With it, two things have met.
