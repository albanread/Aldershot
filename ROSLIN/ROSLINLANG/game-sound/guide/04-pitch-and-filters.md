# Sliding pitch and filters

Two changes turn a plain wave into most of the effects in an arcade game. The first is to slide its pitch while it plays. The second is to take away its high frequencies, a little or a lot.

## Sliding the pitch

A falling pitch suggests something moving away, shrinking or being hit. A rising pitch suggests something good, or a warning.

!Blightward gives each voice a starting and an ending frequency, and works out one number from them:

From `apps/blightward/src/sfx.c`:

```c
v->f = n.f0;
v->fmul = n.f1 > 0 ? pow(n.f1 / n.f0, 1.0 / len) : 1;
```

Each sample multiplies the frequency by `fmul`. For a slide from 1,500 Hz to 420 Hz in 3,360 samples, `fmul` is 0.99962. After the last sample the frequency is 420 Hz.

Multiplying is better than subtracting. The ear hears pitch by ratios, so a pitch that is multiplied by the same number each time seems to fall evenly. One that falls by the same number of hertz each time seems to fall slowly at first and then to plunge.

The game pane's chip slides its effects in steps instead. Fifty times a second it takes away a twelfth:

From `rosgd/ports/gamepane/sound.c`:

```c
/* a falling sweep is the difference between a shot and a beep */
unsigned step = c->v[v].step;
c->v[v].step = step - step / 12;
```

You can see the steps in the picture in [A shot](../sounds/01-a-shot.md).

## Low-pass filters

A low-pass filter lets low frequencies through and weakens high ones. Its cutoff is the frequency where the weakening begins. The simplest one keeps a single number and moves it part of the way towards each new sample:

From `apps/blightward/src/sfx.c`:

```c
if (v->cut > 0) {
    v->lp += (1 - exp(-tau * v->cut / r)) * (x - v->lp);
    x = v->lp;
    v->cut *= v->cutmul;
}
```

The filter's output `lp` cannot follow a fast change, because it only moves part of the way each time. It can follow a slow one. The expression with `exp` turns the cutoff in hertz into the size of the part. At 500 Hz it is 0.063, and at 2,000 Hz it is 0.23.

![The same noise with no filter, and with the cutoff at 2,000 Hz and at 500 Hz](../pictures/filters.png)

This filter is gentle. Above its cutoff, each doubling of the frequency is about 6 dB weaker.

The last line in the code slides the cutoff, as the pitch was slid. A sound whose cutoff falls seems to go dull or to move away. This is the main ingredient of [an explosion](../sounds/02-an-explosion.md).

## Filters that pick out a band

!Daredown, !Lamplighter, !Puttlewick and the game pane's chip use a filter with two numbers of memory. It can deliver three results at once: the low frequencies, the high ones, or the band around the cutoff.

From `apps/daredown/src/sfx.cpp`:

```cpp
float Sound::band(Pole &p, float in, float f, float q)
{
    const float g = std::min(1.0f, TURN * f / RATE);
    p.lo += g * p.band;
    p.band += g * (in - p.lo - q * p.band);
    return p.band * q;
}
```

`f` is the frequency in the middle of the band. `q` is the damping. A large `q` gives a wide, vague band. A small `q` gives a narrow one that almost rings at its own note. !Daredown uses 0.7 for the pipes of the car's exhaust and about 0.2 for the vowels of its crowd.

This kind of filter has one danger. If the cutoff is too high for the damping, its numbers grow without limit. The limit of 1 on `g` in the code above is there for that reason. The game pane's chip has a similar limit, and a comment that describes how the fault was found.
