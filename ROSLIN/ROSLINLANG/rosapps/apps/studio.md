# !Studio

!Studio arranges sound in tracks. Recordings, MIDI files and tunes written in ABC are laid side by side and one after another, then cut, moved and played together. The whole arrangement is mixed and exported as a WAV, AIFF or FLAC file. A session is saved with its tracks and clips.

## The first five minutes

1. Double-click `Apps.Media.!Studio`. A new session opens with four empty tracks and the playhead at the start.
2. Drag a sound (a WAV, AIFF or FLAC file) from a Filer window onto Track 1. It becomes a clip on the track.
3. Drag another onto Track 2. The two play together.
4. Press Space, or click the palette's play button, to play from the playhead. Space again, or the stop button, stops it.
5. Choose File > Export mix as WAV... and drag the Save as box's icon to a Filer window. The mix of every track is saved as one sound file.

![!Studio with a session of four tracks, a clip chosen](../pictures/studio-01.jpg)

## Common tasks

### Clips

- Drag sound files, MIDI files and ABC tunes onto a track. Each becomes a clip.
- With the selection tool, click a clip to choose it and drag it along the track to move it, or to another track.
- Clip > Split at playhead cuts the chosen clip in two at the playhead, Clip > Delete removes it, and Clip > Move to playhead moves it so that it starts at the playhead.

### Tracks

- Track > New track adds a track under the others, and Track > Delete track removes the chosen one.
- Click a track's name to choose the track by itself. A click on a clip chooses the clip and its track.

### How loud it is

The properties pane at the right of the window shows what is chosen.

1. Click a clip. The pane shows the clip, with its track below.
2. Drag Gain to make the clip louder or quieter, or Volume for everything on the track. Both are in decibels, where 0 is the level as recorded and 6 less is half.
3. Click Muted to leave out the clip, or the whole track. It stays in place, in duller colours.

You hear the change immediately if the session is playing, and the exported mix includes it too. Under a track's name is its volume, if that is not 0, or a note that it is muted.

Type a time in Starts at, such as `1:07.50`, to put a clip at an exact position.

### Colours and styles

- Style > All tracks gives every track a colour from a set: Bright, Harbour, Heather, Autumn, Evening or Slate.
- Style > Track colour and Style > Clip colour give a colour to what is chosen. A clip has its track's colour until you give it its own, and As its track restores the track's colour. Any other colour can be picked or typed in the pane.
- Style > Apply style gives the chosen track the colour of one of the styles listed, such as Voice, Bass or Drums.
- Style > New style... saves the colour and the volume of the chosen track under a name. The style then appears in Apply style, in every session.
- Style > Change style updates one of your styles to match the chosen track. Other tracks in the session that matched the style exactly change with it.
- Style > Copy style and Paste style copy one track's colour and volume to another. Clear style restores a track's first colour and a volume of 0.

### Undoing

Edit > Undo (Ctrl-Z) undoes the last change to the session, and Edit > Redo (Ctrl-Y) repeats it. Undo goes back 200 steps. The whole drag of a clip, or of a slider, is one step. Moving the playhead is not a step.

### Tunes

A MIDI file or an ABC tune is played on instruments, and is converted into sound when it is dropped. The Tunes menu chooses the instruments: General MIDI instruments (the SoundFont's) or Chip sound (an old computer's sound chip).

### Moving about

- The palette's to-the-start button returns to the start, play plays from the playhead, and stop stops, leaving the playhead where it has reached.
- Click the ruler above the tracks to move the playhead.
- The palette's zoom buttons show more or less of the arrangement across the window.

### Exporting

File > Export mix as WAV..., AIFF... or FLAC... writes the whole mix as one sound file. Export arrangement as sprite... writes a picture of the tracks.

## The window

- **The palette**: the selection tool, Zoom in and Zoom out; then To the start, Play and Stop.
- **The tracks**: one under another, each with its name and how many clips it has at the left, and the time along the ruler at the top.
- **The properties pane**: for the chosen clip and track, their names, colours, how loud they are, whether they are muted, and when the clip starts. With nothing chosen, it shows the session's name, its tracks and its length. The toolbar's last button hides it.
- **The inspector**: the playhead's time, how many tracks there are and how long the arrangement is.

## The menus

| Menu | Items |
| --- | --- |
| Track | New track, Delete track |
| Clip | Split at playhead, Delete; Move to playhead |
| Tunes | General MIDI instruments, Chip sound |
| Style | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style; All tracks, Track colour, Clip colour |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| a !Studio session (&A7D) | yes | saved: !Studio's own type |
| WAVE (&FB1) | dropped on a track | File > Export mix as WAV... |
| AIFF (&FC2) | dropped on a track | File > Export mix as AIFF... |
| FLAC (&1CF) | dropped on a track | File > Export mix as FLAC... |
| MIDI (&FD4) | dropped on a track: a tune | |
| Text (&FFF): an ABC tune | dropped on a track: a tune | |
| Sprite (&FF9) | | File > Export arrangement as sprite... |

## Tips

- An ABC tune is a few lines of text: `X:1`, `T:` its title, `K:` its key, then the notes, such as `CDEF GABc`. It can be written in !Edit or !Code.
- Save the session before exporting, because the session keeps the clips as they are, and the export contains only their sound.
