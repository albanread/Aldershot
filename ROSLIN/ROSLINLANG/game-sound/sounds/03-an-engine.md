# An engine

A shot is started and forgotten. An engine plays all the time, and has to follow the car. !Daredown's engine shows how to do this.

## What an engine sounds like

A petrol engine makes a small explosion each time a cylinder fires. In a four-cylinder engine this happens twice for each turn, so at 3,000 turns a minute, which is 50 turns a second, it fires 100 times a second. That is the pitch you hear.

The cylinders are never quite equal, and each one fires once in two turns. The sound therefore repeats exactly only once in two turns, 25 times a second. An engine has frequencies at every multiple of 25 Hz here, with the multiples of 100 Hz strongest. The weaker ones between them are the roughness.

## Following the speed

The game gives the engine's speed as a number that is 0 when idling and about 1 at full speed. The sound turns it into turns a minute:

From `apps/daredown/src/sfx.cpp`:

```cpp
tone_f.want = 850 + 6300 * (float)clampd(c.rpm, 0, 1.15);
```

The engine idles at 850 turns a minute. This is what the game wants, but the sound does not jump there. For each sample it goes a small part of the way:

From `apps/daredown/src/sfx.cpp`:

```cpp
rpm += (tone_f.want - rpm) * 0.0006f;
/* once round for two turns of the engine */
phase += rpm / 60 / 2 / RATE;
if (phase >= 1) phase -= 1;
```

The game runs 60 times a second and the sound has 48,000 samples a second, so each step of the game covers 800 samples. If the pitch changed only at the start of each step, you would hear a staircase. The number 0.0006 makes the pitch cover most of any change in about 35 ms.

## Ten harmonics

The engine's sound is ten sine waves, at 1 to 10 times the slow repeat:

From `apps/daredown/src/sfx.cpp`:

```cpp
static const float EASY[10] = {0.10f, 0.22f, 0.08f, 1.0f, 0.07f, 0.30f,
    0.05f, 0.42f, 0.03f, 0.16f}, HARD[10] = {0.24f, 0.36f, 0.22f, 1.0f,
    0.24f, 0.62f, 0.20f, 0.78f, 0.16f, 0.52f};
```

From `apps/daredown/src/sfx.cpp`:

```cpp
s += (EASY[k] + (HARD[k] - EASY[k]) * a) * std::sin(TURN * phase * n
    + 0.7f * n * n) / (1 + f / 1500);
```

The fourth number in each list is 1.0. It is the firing, and the eighth is its octave. `EASY` is for a car that is rolling, and `HARD` for one that is pulling. `a` is how hard the gas is pressed, from 0 to 1, so the sound moves smoothly from one list to the other. On full gas the other numbers are between one and a half and five times larger, and the engine growls.

![The engine at 3,000 turns a minute, off the gas and on it](../pictures/harmonics.png)

## The exhaust

The total then goes through `tanh`, which rounds its peaks and adds more harmonics when the engine works hard. After that come three band filters:

From `apps/daredown/src/sfx.cpp`:

```cpp
s = std::tanh(s * (0.8f + 0.9f * a));
s = 0.55f * s + 0.9f * band(pipe[0], s, 165, 0.7f) + 0.7f * band(pipe[1],
    s, 520, 0.6f) + 0.5f * band(pipe[2], s, 1400, 0.7f);
```

These stand for the exhaust pipe. They stay at 165, 520 and 1,400 Hz whatever the engine does. A real pipe has a fixed length, so it strengthens the same frequencies at every speed. As the engine speeds up, its harmonics pass through these bands one after another, and the tone changes in the way that you expect from a car.

![The engine idling, pulling for four seconds, and let go](../pictures/engine.png)

For this picture the engine's speed was raised evenly for four seconds. In the game it follows the wheels.

## The Skiff's engine

!Blightward's Skiff is a hovering craft, and its engine is simpler. It is filtered noise with a low saw wave under it. Two lines connect it to the game:

From `apps/blightward/src/sfx.c`:

```c
s->bed_target = play_on && g->alive && g->thrusting ? 0.24 : 0;
double speed = sqrt(g->v.x * g->v.x + g->v.y * g->v.y + g->v.z * g->v.z);
s->bed_tone = 44 + clampd(speed, 0, 0.35) * 110;
```

The first sets the level that the engine should reach. It is 0 as soon as the thrust stops, and the sound follows in about 40 ms, so it neither clicks nor lingers. The last sets the pitch of the saw wave, from 44 Hz when still to 82.5 Hz at full speed. The pitch follows more slowly, in about 150 ms, so that the engine seems to have some weight.

## The rule for any continuous sound

1. The game sets a target, once in each step.
2. The sound moves towards the target a little with every sample.
3. When the sound is not wanted, its target level is 0. It is never simply switched off.
