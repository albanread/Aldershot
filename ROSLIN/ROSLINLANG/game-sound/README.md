# Game sound synthesis

This book explains how ROSLIN's games make their sounds, with the games' own code. Most of them contain no recordings. When a flipper snaps up in !Lamplighter, or a car lands on its wheels in !Daredown, the game calculates the sound at that moment, as a list of numbers.

It is written for a reader who can program a little and knows nothing about sound. The code is in C and C++, with some BASIC, Lua and Python, and each piece is short. You do not need to know those languages well, because the text says what each number does.

![An explosion in !Blightward: two layers, and the two together](pictures/explosion.png)

## What is in the book

| Chapter | What it covers |
|---|---|
| **How sound is made** | |
| [Sound as numbers](guide/01-sound-as-numbers.md) | Samples, rate, loudness, clipping |
| [Waves and noise](guide/02-waves-and-noise.md) | Sine, triangle, square, saw and noise |
| [Envelopes](guide/03-envelopes.md) | How a sound starts and dies away |
| [Sliding pitch and filters](guide/04-pitch-and-filters.md) | The two sweeps behind most effects |
| [Things that are struck](guide/05-modes.md) | Bells, wood and steel, built from a few fading sine waves |
| [FM and ring modulation](guide/06-fm-and-ring.md) | One wave that changes another |
| **Sounds from the games** | |
| [A shot](sounds/01-a-shot.md) | !Blightward, and the game pane's sound chip |
| [An explosion](sounds/02-an-explosion.md) | Layers of noise and tone |
| [An engine](sounds/03-an-engine.md) | A pitch that follows the engine's speed |
| [A ball, a putter and a flipper](sounds/04-ball-and-flipper.md) | !Puttlewick and !Lamplighter |
| [Wind and water](sounds/05-wind-and-water.md) | Filtered noise that rises and falls |
| [A crowd](sounds/06-a-crowd.md) | Eighteen voices and a mouth |
| [Pick-ups and tunes](sounds/07-pickups-and-tunes.md) | Notes, ABC, an organ and BASIC's `SOUND` |
| **Making your own** | |
| [Mixing](making/01-mixing.md) | Many voices, soft limits, clicks, stereo and echo |
| [From the game to the speakers](making/02-to-the-speakers.md) | Timing, delay and `soundd` |
| [An explosion in six steps](making/03-six-steps.md) | A complete Python program to run and change |
| [Checking a sound without hearing it](making/04-checking.md) | What the games' tests measure |
| **The built-in synths** | |
| [Meeting the six synths](synths/01-meeting-them.md) | A note in one line, presets, settings and envelopes |
| [ANALOG, LOFI and TRIO](synths/02-analog-lofi-trio.md) | Filters, chip sounds, hard sync |
| [WHEEL, NOISE and PHASE](synths/03-wheel-noise-phase.md) | An organ, four noises, and a bent cosine |
| [Wind and bells](synths/04-wind-and-bells.md) | Two BASIC programs: a wind that rises and falls, and a bell in and out of tune |
| [A band of six](synths/05-a-band.md) | Drums, bass, chords and a melody, and the music of our games |

[Every game and how it makes its sound](games.md) lists the games in ROSLIN, with the method and the voices of each.

## About the code and the pictures

Every piece of code marked "From" and a file name is copied from that file in ROSLIN's source. The code is moved to the left, long lines are divided and a comment at the end of a long line is put before it, so that it fits the page. Nothing else is changed. A line with only `...` shows where something was omitted. File names start from `src/ROSLIN`, except that those starting with `rosgd` start from `src/A7232ToolChain`.

The pictures are drawn from the games' real output. The script `tools/pictures.py`, beside this book in the source, compiles each game's sound code without the game round it, writes the samples to files and draws them. The measurements quoted in the text come from the same files, and `tools/measured.txt` lists them. Where a chapter relies on general knowledge about sound that no game here demonstrates, it says so.

!Books cannot play a sound, so the book shows sounds as pictures. The program in [An explosion in six steps](making/03-six-steps.md) makes sound files that you can play. The four BASIC programs in [The built-in synths](synths/01-meeting-them.md) play the synths, and a click on a program's link runs it.

## Whose code it is

The code quoted in this book belongs to ROSLIN. !Blightward, !Reefhawk and !Hivebane are under the Apache License 2.0. The other games quoted, the game pane and `soundd` are under the MIT licence or the Apache License 2.0, at your choice, or under the MIT licence alone. The licence is named at the top of each source file. The six synths are Felucca-Engines, copyright (c) 2026 Leo Kuroshita (@kurogedelic), Hügelton Instruments, under the MIT licence. Nothing is quoted from !Antiquity or !Metropole, whose recorded sounds are other people's work.

## See also

- [The game pane: input and sound](../programming/gamepane/04-input-and-sound.md)
- [BBC BASIC: sound](../bbcbasic/library/11-sound.md)
