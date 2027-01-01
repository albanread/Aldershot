# Wind and water

Wind, surf and splashing water are all noise. What makes them different is which frequencies are let through, and how that changes.

## Wind that rises and falls

Lightkeeper is the lighthouse table in !Lamplighter. It has a quiet surf by day and a storm at night. Both come from the same few lines:

From `apps/lamplighter/src/sfx.cpp`:

```cpp
const float swell = 0.62f + 0.30f * std::sin(wind_t * 0.83f) + 0.16f
    * std::sin(wind_t * 2.1f + 1),
    f = TURN * (wind_low * (0.75f + 0.75f * swell)) / RATE;
for (int i = 0; i < n; i++) {
    wind += (wind_want - wind) * 0.0004f;
    const float w = white();
    s1 += f * s2, s2 += f * (w - s1 - 0.45f * s2);
    const float s = s1 * wind * swell;
```

`swell` is the gust. It is the sum of two slow sine waves, one that repeats every 7.6 seconds and one that repeats every 3 seconds. They do not fit into each other, so the pattern takes a long time to repeat.

The gust does two things. It multiplies the level, and it raises the cutoff of the low-pass filter. The second is the important one. Real wind gets brighter as it gets stronger, and noise that only becomes louder sounds like a radio being turned up.

![The surf and the wind for twelve seconds](../pictures/wind.png)

The day and the night differ in two numbers:

From `apps/lamplighter/src/sfx.cpp`:

```cpp
wind_want = !sea || still ? 0 : g.night ? 0.20f : 0.050f,
    wind_low = g.night ? 420.f : 240.f;
```

At night the level is four times higher, and the filter's cutoff moves around 420 Hz where it moved around 240 Hz.

The number 0.45 in the filter is its damping. It is low enough for the filter to favour the frequencies near its cutoff, and this gives the wind a faint howl.

!Daredown's wind is simpler. The level grows with the square of the car's speed up to 45 m/s, and the middle of its band moves from 260 to 1,160 Hz.

## A splash

When the ball falls into the water in !Puttlewick, three things happen one after the other:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
/* the plop, and then the drops that fall back */
case E_SPLASH:
    q = fresh(e.x, 0.75f);
    mode(q, 165, 0.7f, 0.12f), mode(q, 330, 0.3f, 0.09f),
        puff(q, 0.7f, 0.35f, 900, 1, 1.00006f);
    q = fresh(e.x, 0.32f, 0.13f);
    puff(q, 0.7f, 0.65f, 3600, 2, 0.99997f), q->attack = 0.05f * RATE;
    for (int j = 0; j < 4; j++) q = fresh(e.x, 0.14f, 0.20f + 0.09f * j),
        mode(q, 620.f + 210 * j, 0.6f, 0.06f);
    break;
```

![The plop, the spray and four drops](../pictures/splash.png)

1. **The plop** is a low note at 165 Hz with its octave, and noise around 900 Hz whose band slowly rises.
2. **The spray** starts 0.13 seconds later. It is high noise, above about 3,600 Hz, with a soft attack of 50 ms. This is the water that was thrown up coming down again.
3. **Four drops** start from 0.20 seconds on, 0.09 seconds apart. Each is a single short sine, and each is 210 Hz higher than the last. In the picture they are the four steps at the bottom.

The delays do much of the work. If everything started together, it would be one dull noise.

## A brook

Crossing shallow water uses the same parts with other numbers. There is one puff of noise and only three drops, quieter and closer together:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
q = fresh(e.x, 0.20f + 0.2f * k), puff(q, 0.7f, 0.22f, 1500, 1, 1.00003f);
for (int j = 0; j < 3; j++) q = fresh(e.x, 0.12f, 0.05f + 0.06f * j),
    mode(q, 780.f + 170 * j, 0.6f, 0.05f);
```
