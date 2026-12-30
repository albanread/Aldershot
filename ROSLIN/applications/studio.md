# !Studio

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Studio**

A place to put sounds together. Recordings and tunes lie side by side on tracks, where you cut them, move them and set how loud each is. The result is one WAV, AIFF or FLAC file.

![!Studio: a tune in four tracks: fiddle, concertina, double bass and drums](pictures/studio.jpg)

## How to start

1. Write a tune in [!Edit](edit.md), and save it as `Tune`:

```
X:1
T:First tune
L:1/4
K:C
CDEF|GABc|cBAG|FEDC|
```

2. Open !Studio from the Media tab of !Launch. A session opens with four empty tracks.
3. Drag `Tune` to Track 1. It is played on instruments and becomes a clip.
4. Drag a recording, or the same tune, to Track 2.
5. Press Space to hear both together. Press it again to stop.
6. Choose `File > Export mix as WAV...` and drag the icon to a Filer window.

## Common tasks

| To do this | Do this |
| --- | --- |
| Move a clip in time, or to another track | drag it |
| Start it at an exact time | type the time in Starts at, such as `1:07.50` |
| Cut it in two | click the ruler at the place, click the clip, then `Clip > Split at playhead` |
| Make a clip louder or quieter | drag Gain, in the pane at the right |
| Do the same for a whole track | click its name and drag Volume |
| Silence something without losing it | tick Muted |
| Choose the sound of tunes | the `Tunes` menu: `General MIDI instruments` or `Chip sound` |

## Keys

| Key | What it does |
| --- | --- |
| Space | play from the playhead, or stop |
| Delete | remove the chosen clip |
| +, - | show the time line nearer or further |
| Ctrl-Z, Ctrl-Y | undo, redo. It goes back 200 steps |

## Files

It saves sessions of its own type. WAV, AIFF and FLAC sounds, MIDI files and ABC tunes go in when you drop them on a track. It exports the mix as WAV, AIFF or FLAC, and the arrangement as a sprite.

## Advice

- **Turn things down rather than up.** If a voice is lost under the music, lower the music. Six decibels less is half the level.
- **Choose the instruments before you drop a tune.** It is turned into sound as it arrives.
- **Listen to each track alone.** Mute the others for a moment. A fault is much easier to hear by itself.
- **Give every track a colour.** `Style > All tracks` does it at once, and you find your place faster in a long session.
- **Save the session before you export.** The session keeps the clips apart, so you can change them later.
- **Leave the sound files where they are.** A session says where its sounds are and does not hold copies. Keep your tunes too, because the sound made from one is a temporary file.
- **Export FLAC to keep and WAV to pass on.** FLAC is smaller and loses nothing. Nearly every program reads WAV.

## More

- [The guide to !Studio](../ROSLINLANG/rosapps/apps/studio.md) has the styles, the menus and the window.
- [!Music](music.md) plays the result, and [!Movies](movies.md) puts it under a film.
