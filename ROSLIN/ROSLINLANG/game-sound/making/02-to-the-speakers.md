# From the game to the speakers

This chapter follows a sound from the moment in the game when something happens to the moment when it is heard.

```mermaid
flowchart LR
  rules["The game's rules"] -- "what happened" --> listen["The sound code"]
  listen --> thread["A thread: 480 frames at a time"]
  thread --> ring["A ring of 16,384 frames"]
  ring --> soundd["soundd"]
  others["Other programs"] --> soundd
  soundd --> speakers["The speakers"]
```

## The rules do not know about sound

A game in this collection runs its rules 60 times a second. The rules only note what happened, for example that a shot was fired. After each step, the sound code reads the notes and starts voices:

From `apps/blightward/src/engine.c`:

```c
bw_step(&game, &in);
if (flew && !game.alive && game.respawn > 0
    && !demo) gamepad_rumble(GAMEPAD_ANY, 90, 60, 400);
bw_sound_listen(&game);
```

The rules never wait for the sound and never ask it anything. A game that is replayed from a recording of its keys therefore goes the same way with the sound on or off. The sound can also be tested without a window.

## A thread that stays a little ahead

The speakers need 48 samples in every millisecond, without a gap. The game's own loop cannot promise that, because drawing a picture may take longer than usual. A separate thread therefore makes the sound. It works in chunks of 480 frames, which is 10 ms, and puts them in a ring:

From `apps/blightward/src/sfxout.c`:

```c
#define CHUNK 480                       /* 10 ms, in frames */
/* how far ahead of soundd the ring is filled */
#define LEAD (3 * CHUNK)
#define RING_FRAMES 16384u
```

A ring is a block of memory that is used again from its beginning when its end is reached. The game writes at one place, and the sound server reads at another behind it. The memory is shared between the two programs, so nothing is copied from one to the other.

The thread fills the ring until it is 30 ms ahead, and then sleeps for 4 ms at a time:

From `apps/blightward/src/sfxout.c`:

```c
if (hdr[4] - hdr[5] >= LEAD) {
    struct timespec ts = {0, 4000000};
    nanosleep(&ts, NULL);
    continue;
}
```

`hdr[4]` counts the frames written and `hdr[5]` the frames read.

## Choosing the lead

The lead is a compromise. With a small lead, a sound follows its cause closely, but any delay to the thread leaves the ring empty, and the gap is heard as a crackle. With a large one there are no gaps, but the shot is heard after the flash.

| Part | Lead |
|---|---|
| The games that calculate their own sound | 30 ms |
| The game pane's chips, in a program that opens a pane | 30 ms |
| The chips of the games that !GamePane itself runs | 100 ms |

The sound device adds its own delay after this. `soundd` asks the device for about 40 ms on most machines.

## When there is nothing to play

A game is often silent, for example at its title. After one second of silence, the thread tells the sound server to forget the ring, and sleeps until the next sound. A quiet game then costs nothing. When a sound is wanted, the thread puts 30 ms of silence in the ring and joins again.

## The sound server

`soundd` is the only program that uses the sound device. Every 10 ms it takes 480 frames from the ring of each program, adds them up, and applies the level that the user has set:

From `soundd/soundd.cpp`:

```cpp
const float gain = muted ? 0.0f : (float)pct * pct * pct / 1000000.0f;
for (int i = 0; i < CHUNK * 2; i++) bus[i] = bend(bus[i] * gain);
```

`pct` is the level from 0 to 100. It is multiplied by itself twice, because the ear hears ratios. At 50 the samples are an eighth of their full size, which sounds like roughly half as loud.

`bend` is one more soft limit, in case several programs are loud together:

From `soundd/soundd.cpp`:

```cpp
const float ceiling = 0.8913f, knee = ceiling * 0.75f,
    room = ceiling - knee, a = fabsf(v);
return a > knee ? copysignf(knee + room * tanhf((a - knee) / room), v)
    : v;
```

Below 0.67 it changes nothing at all. Above that it bends, and it never passes 0.89. You can see it with the games' limits in the picture in [Mixing](01-mixing.md).

## Turning a game's sound off

The games that calculate their own sound look at the system variable `Games$Sound` when they start. If it is `off`, they make no sound. !Gemsmith and !Spindrift do the same. The tests of the games set it:

From `apps/gamekit/gamekit.h`:

```c
/* ---- sound: off if Games$Sound is "off", which the suites set ---- */
```

The music has a switch of its own. In most games that have music, M turns it off and on, and the effects stay. !Gemsmith and !Spindrift read the key only at the title. !Tidewind and !Galaxigans do not have it. The choice is kept in `Choices:Games.Music`, and the games that have the key share it.

## Using this from your own program

If your program uses the game pane, call `gamepane_effect` and `gamepane_music`, and the chips, the thread and the ring are made for you. See [the game pane's sound](../../programming/gamepane/04-input-and-sound.md#sound).

If you want to calculate every sample yourself in C or C++, `apps/blightward/src/sfxout.c` is less than 200 lines, and little of it is about that game.
