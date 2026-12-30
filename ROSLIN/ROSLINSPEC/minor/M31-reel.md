# M31 !Reel: films played

!Reel plays a film in a window of its own: a double-click on a film in the Filer, a film dropped on its icon, or one named on its command line. This chapter specifies the application and its engine. `docs/PLAYER.md` is the design and gives the reasons; !Movies, the editor, is specified in [ROSAPPS](../key/K14-rosapps.md).

## 1. Purpose

The sources are:

| Path | Content |
|---|---|
| `apps/reel/reel.cpp` | The application: its windows, the bar, the keys, the menu |
| `src/A7232ToolChain/rosgd/ports/rosapps/reel-engine` | The engine: one film, read, decoded, drawn and given its sound |
| `src/A7232ToolChain/rosgd/ports/rosapps/libs/movie` | The film library !Movies' engine and this one share: `source` (a film opened in place), `play` (the clock), `picture` (the thread that makes the pictures), `rgb`, `sound` |
| `apps/reel/!Boot,feb`, `!Run,feb`, `!Sprites,ff9` | Its run actions and its icons (`tools/mkreelsprites.py`; the vector icons are `res/AppIcons`') |
| `tools/rosapp-config.py` (`ROSLIN_EDIT_TYPES`) | !Movies' boot giving films to !Reel and keeping their edit action |

- The **engine** is a Linux program started for each film by `rosapps_open` ([libriscos's ROSAPPS link](../key/K14-rosapps.md)), with a socket and a page.
- A film's **facts** are its size upright, its frames a second, its length, its picture's codec, its sound and its container.

## 2. Context

```mermaid
flowchart LR
    F[the Filer] -->|"double-click: Message_DataOpen, or Alias$@RunType"| R["!Reel"]
    R -->|"lines: open, play, seek..."| E[its engine, one a film]
    E -->|"page: the picture"| R
    E -->|"a ring of sound"| S[soundd]
    F -->|"Shift-double-click: Alias$@EditType"| M["!Movies"]
    R -->|"Edit in !Movies"| M
```

## 3. Behaviour

1. A film of type &A64 (MP4), &A63 (MKV), &FB2 (AVI) or &BF8 (MPEG) double-clicked opens in a window of its own and plays at once. A second film opens a second window in the same task. libriscos types `.mp4`, `.m4v`, `.mov`, `.mkv`, `.webm`, `.avi`, `.mpg`, `.mpeg`, `.m2ts` and `.vob` so.
2. The window is the picture, at the film's shape and at most 1280 x 720 pixels, and under it the bar: the time, a slider over the film's length, its length, Back 10 s, Play/Pause, On 10 s, the level and Mute.
3. The keys: Space plays and pauses; Left and Right 5 s; Shift with them 60 s; Ctrl with them a frame when paused; Home and Copy (End) the start and the end; Up and Down the level by ten; M mutes; F or Return the whole screen, Escape back; Ctrl-W closes. A click on the picture plays or pauses; a double-click shows the whole screen.
4. The menu over a film: Info, Play/Pause, Whole screen, Films, Edit in !Movies (the type's edit action), Show in the Filer, Help, Close. The menu over the icon: Info, Open film, Edit in !Movies, Help, Quit.
5. The whole screen is a window of the Wimp's with no furniture over the screen, to which the engine's page is bound at the screen's size; the film's window is closed meanwhile. The bar is a window over the bottom of the screen while the pointer moves, and for three seconds after. Escape, a double-click or the bar's Window button brings the film's window back, its page bound to its surface again.
6. The engine opens the film as a project of one clip at its own size, at most 1920 x 1080, and its own rate, and plays it by `rosapps-movie`'s clock and picture thread, as !Movies does. The sound is the clock: the frame shown is the one the sound has reached, less the sound device's delay (word 9 of the ring). A frame made after its time is not shown; the sound never waits.
7. A film that cannot be played opens a window that says why, in words, and what Reel plays. If the engine ends while it plays, the window says so.
8. !Movies' boot sets the films' run actions only if none is set, and their edit actions always, so that Shift-double-click opens a film in !Movies.
9. The films of a film's directory are its list (Films, on the bar and the menu: their names and lengths, which the engine's `--facts` finds on a thread of its own). N and P play the next and the last in the same window; with "Play them in turn" the next plays when one ends, and one that cannot be played is passed over; with "Start again at the end" the first follows the last. A directory dropped on the icon plays its films in turn.
10. Subtitles in a SubRip (`.srt`) or WebVTT (`.vtt`) file of the film's name beside it, else the film's own first subtitle track of text (Matroska's SubRip, WebVTT, ASS and SSA, without their styles; MP4's 3GPP timed text, `tx3g`), are said by the engine at their times (`say`), and shown in two lines under the picture, or painted over the bottom of the whole screen in Homerton Bold, a line an eighteenth of the screen's height, white with a shadow, above the bar while it is shown.
11. A film closed more than a minute in and more than a minute from its end goes on from there when it is next opened, if it is the same file (its size and time), and the bar says "Going on from" the time for three seconds. Choices.ReelPlaces keeps the last 200.
12. !Reel started with a film while another !Reel runs gives the film to that one (Message_DataOpen) and ends.
13. Where there is a Mesa root with a render node and `Film-gl` beside `!RunImage` (the image puts `roslin-film-gl` there), a playing film's frames are given by the engine as planes and scaled and made R G B A by the GPU into a layer over the picture, by libriscos's `rosapps_film_*` as for !Movies (`docs/MOVIES-GPU.md`). Paused, the picture is the page's again. Over the whole screen, a film with subtitles is drawn by the processor, so that the subtitles painted over it are seen.

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M31-R01 | A film double-clicked shall play at once in a window of its own, with its sound. | `docs/PLAYER.md` 1 |
| M31-R02 | The sound shall not wait for the picture: a frame made after its time shall not be shown. | `docs/PLAYER.md` 6 |
| M31-R03 | A film that cannot be played shall say why in words, and shall stop no other task. | `docs/PLAYER.md` 1 |
| M31-R04 | Shift-double-click on a film shall open it in !Movies. | `docs/PLAYER.md` 8 |
| M31-R05 | The engine shall read the film and draw its page, and the application shall own its windows. | HLD-R17 |
| M31-R06 | Where a GPU is, a playing film's frames shall be shown by it, as !Movies' are, with the same code. | `docs/PLAYER.md` 11.4 |
| M31-R07 | Where the machine has a decoder that is fast enough for the film, !Reel shall use it, chosen by the code that chooses for !Movies. One that is missing, refuses the film or fails part way shall not stop the film: our own decoder shall go on from the same frame. | `docs/PLAYER.md` 11.4 |

## 5. Files

| File | Content |
|---|---|
| `Home.Choices.ReelPlaces` | A line a film: where it was left (ms), its size, its time and its path, separated by tabs |

## 6. Verification

`reeltest` makes a film with !Capture's encoders, plays it to its end and checks its facts, its window, its picture's colours, its time, the frames left out and the tone as soundd was given it; Space, Right and Home; F and Escape, the picture over the whole screen and back in the window; subtitles beside the film; N in a directory of films; a film of 130 s that goes on from where it was closed; and a file that is not a film. `filertest` has the films' types and the Shift-double-click by an edit action. `rosapps-reel-gl` has Film-gl on Mesa's software GL in a box draw a playing film's frame, which must be the engine's own byte for byte. The engine's own tests have the picture's fit and the reasons' words.

## 7. Known limitations

- 4K films leave frames out: each is made 1920 x 1080 and then the window's size on the processor (`docs/PLAYER.md` 9, stage 3).
- Of a film's subtitle tracks, the first of text is shown: there is no choice of track or language yet. Pictures as subtitles (DVD, Blu-ray) are not shown.
- The engine is not in a cell yet, as !Movies' is not.
- Interlaced films are refused (`docs/PLAYER.md` 4.1).

## 8. Related documents

- `docs/PLAYER.md`, the design
- [ROSAPPS](../key/K14-rosapps.md), [soundd](../key/K16-sound.md), [the Filer](../key/K18-filer.md)
