# FM and ring modulation

The methods so far shape one wave with something slow, such as an envelope or a falling pitch. If one wave is changed by another that is fast, new frequencies appear that were in neither.

## Frequency and phase modulation

In frequency modulation (FM), one wave pushes the pitch of another up and down, hundreds of times a second. Phase modulation pushes the wave's place in its cycle instead, and sounds much the same. Many digital synthesisers of the 1980s worked this way, and used one sine wave to change another. That part is general knowledge, because none of ROSLIN's games makes a note like that. The built-in synth [PHASE](../synths/03-wheel-noise-phase.md) is a close relative, and bends one wave instead of shaking it.

!Daredown does use phase modulation, but with noise in place of the second wave. Its tyres squeal like this:

From `apps/daredown/src/sfx.cpp`:

```cpp
const float w = band(skid_p, white(), skid_f * 1.6f, 0.35f);
const float s = skid.now * (0.35f * std::sin(TURN * skid_phase + 2.2f * w)
    + 0.2f * std::sin(2 * TURN * skid_phase + 3 * w) + 0.9f * w);
```

`w` is noise that has passed through a band filter. The first sine is the squeal, and the second is an octave higher. Adding `2.2f * w` inside the brackets of the sine shakes its place in the cycle at random. If the 2.2 were 0, the squeal would be a clean whistle. As it grows, the tone is torn and becomes rubber. The last term adds some of the noise itself.

![A hard slide: two torn tones with noise around them](../pictures/skid.png)

The squeal's pitch rises with the speed of the car, in metres a second:

From `apps/daredown/src/sfx.cpp`:

```cpp
skid_f = 760 + 14 * s;
```

At 20 m/s this is 1,040 Hz. The lines in the picture also waver, because another part of the code moves the pitch up and down by 3%.

## Ring modulation

Ring modulation multiplies two waves. The result contains the sum and the difference of their frequencies, and usually neither original, so it often sounds like a bell or a gong.

The game pane's chip has it, in the form that the sound chips of the 1980s had. A triangle wave is made by folding a rising count at its middle. With ring modulation on, the place of another voice in its cycle also decides when to fold:

From `rosgd/ports/gamepane/chip.c`:

```c
uint32_t folded = acc24;
if ((acc24 ^ ring_source_msb) & 0x800000u)
    folded = (~acc24) & 0xFFFFFFu;
```

A tune can turn it on for a voice with `ring=1` in a `[I:chip ...]` instruction. The chip also has hard sync, with `sync=1`, where one voice restarts another's cycle. The games' tunes on the chip use neither, so they are free for you to try. The built-in synth [TRIO](../synths/02-analog-lofi-trio.md) has both, and its bells and leads are in the music of !Galaxigans3D.

## See also

- [Wind and bells](../synths/04-wind-and-bells.md), for a ring-modulated bell in and out of tune
- [Pick-ups and tunes](../sounds/07-pickups-and-tunes.md), for the `[I:chip ...]` instruction
