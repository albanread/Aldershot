# A ball, a putter and a flipper

These are the sounds of things that hit each other. They are made of [modes](../guide/05-modes.md), which are sine waves that fade, with a puff of noise.

## A putt

This is !Puttlewick's putter striking the ball:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
case E_PUTT:                    /* a putter's flat face on a hard ball */
    q = fresh(e.x, 0.30f + 0.55f * k);
    mode(q, 940, 0.55f, 0.045f), mode(q, 2310, 0.35f, 0.028f),
        mode(q, 4150, 0.16f, 0.016f), mode(q, 310, 0.35f, 0.05f),
        puff(q, 0.3f, 0.006f, 4200, 1);
    break;
```

![Four modes, and the putt that they make](../pictures/putt.png)

| Part | What it does to the sound |
|---|---|
| `mode(q, 940, 0.55f, 0.045f)` | The main note of the click, gone in 45 ms |
| `mode(q, 2310, 0.35f, 0.028f)` | The hardness of the ball |
| `mode(q, 4150, 0.16f, 0.016f)` | The edge. It lasts only 16 ms, but without it the ball sounds soft |
| `mode(q, 310, 0.35f, 0.05f)` | The weight of the putter |
| `puff(q, 0.3f, 0.006f, 4200, 1)` | 6 ms of noise around 4,200 Hz, where the two surfaces meet |

`k` is how hard the ball was struck, from 0 to 1. It changes only the level here. The gentlest putt has a level of 0.30 and the hardest one of 0.85, so even a tap can be heard.

`e.x` is where it happened. A putt at the left of the picture comes more from the left speaker.

## What the ball hits

The same few calls with other numbers make other materials:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
mode(q, 236, 0.6f, 0.10f), mode(q, 590, 0.35f, 0.06f),
    mode(q, 1290, 0.18f, 0.03f), puff(q, 0.25f, 0.010f, 2100, 1);
...
mode(q, 1720, 0.45f, 0.09f), mode(q, 2890, 0.3f, 0.06f),
    mode(q, 4700, 0.2f, 0.03f), puff(q, 0.3f, 0.005f, 5200, 1);
...
mode(q, 412, 0.5f, 0.22f), mode(q, 1080, 0.3f, 0.14f),
    mode(q, 2030, 0.18f, 0.07f), puff(q, 0.25f, 0.008f, 3000, 1);
```

The first is a wooden cushion, the second a stone, and the third a hollow bar. The wood is low and short. The stone is high. The bar is in between and rings for 220 ms, more than twice as long as the others.

## Too many knocks

A ball that settles against a cushion can touch it in every step of the game. Sixty knocks a second would be a buzz. The code allows one in three steps:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
if (g.step - last < 3) break;
last = g.step;
```

!Lamplighter does the same for wood, rubber and metal.

## A flipper

A pinball flipper is moved by a solenoid, which is a coil of wire that pulls an iron rod against a stop. !Lamplighter's sound for it has a strong, falling thump and very little ring:

From `apps/lamplighter/src/sfx.cpp`:

```cpp
void Sound::solenoid(float x, float gain, float f)
{
    Voice *q = fresh(x, gain, 0);
    mode(q, f, 0.85f, 0.13f, 0.988f),
        mode(q, f * 2.3f, 0.34f, 0.07f, 0.994f),
        mode(q, 1180, 0.10f, 0.035f), mode(q, 2650, 0.07f, 0.022f);
    puff(q, 0.42f, 0.022f, 2600, 1, 0.8f);
}
```

![The left flipper](../pictures/flipper.png)

- The first mode is the thump. `f` is 118 Hz for the left flipper and 126 Hz for the right, so that the two sound like two different parts of one machine.
- The fifth number, 0.988, makes the pitch fall. !Lamplighter works in blocks of 32 samples, and multiplies the pitch by this number for each block. After 20 ms the thump is about 30% lower. A falling thump sounds like something heavy that stops.
- The modes at 1,180 and 2,650 Hz are the iron. They are quiet and short.
- The puff is the loudest part at the very start, and it is gone in 22 ms.

The fainter patches after 30 ms in the lower picture are the echo of the room.

The same function makes the bumpers, slings and other coils of the table, with `f` from 118 to 185 Hz.

## A ball that rolls

Rolling is a continuous sound. !Puttlewick makes it from noise through a filter whose cutoff rises with the ball's speed:

From `apps/puttlewick/src/sfx.cpp`:

```cpp
roll_want = moves ? 0.20f * std::min(1.f, s / 600) * (b.sand ? 1.8f : 1.f)
    : 0;
roll_cut = b.track < 0 ? 260 + 0.9f * s
    : (*g.course)[(size_t)g.hole].track[(size_t)b.track].loop ? 2400
    : 210;
```

A fast ball is louder and brighter, and one on sand is louder still. Inside a pipe the cutoff stays at 210 Hz, so the ball sounds far away. On the metal rails of a loop it is 2,400 Hz, which is thin and hard.
