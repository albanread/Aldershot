# M02 Appearance and Display

This document specifies two small desktop programs that set how the desktop looks and how large it is. `!Appearance` chooses the theme, the controls, the wallpaper, the colours, the icons, the fonts, the sound and the screen blanker. `!Display`, whose task name is "Display Manager", chooses the screen mode, the colour depth and the night light. Both are [Declaritive](../key/K13-declaritive.md) programs: each describes its windows as JSON and runs over [libriscos](../key/K03-libriscos-wimp.md). Terms are defined in the [glossary](../glossary.md).

## 1. Purpose

The desktop's look and size belong to [wimpd](../key/K01-wimpd.md), the window server. wimpd loads the theme, lays the backdrop, runs the screen blanker and owns the screen mode. These two programs give the user a window in which to change those settings, and they keep the user's choices in files that wimpd reads when it next starts.

`!Appearance` has one window with ten sections: Themes, Controls, Wallpaper, Scenes, Embossed, Colours, Icons, Fonts, Sound and Screen. Every choice takes effect at once. There is no Apply or OK button.

`!Display` lists the screen's modes as picture cards. When the user picks one, it sets the mode, then asks for 10 seconds whether to keep it. If the user does not answer, it goes back to the mode in use before. Only a kept mode is saved.

The source is:

| File | Content |
|---|---|
| `apps/appearance/appearance.cpp` | `!Appearance`: its state, the choices file, the tint, twelve painters, the window's JSON and the event loop |
| `apps/appearance/walltint.h` | A header-only wallpaper tinter in the namespace `walltint` |
| `apps/display/display.cpp` | `!Display`: the modes, the colour depth, the night light, three painters, the window and the keep box, and the event loop |
| `apps/appearance/!Sprites,ff9`, `apps/display/!Sprites,ff9` | The two applications' icon sprites |

The high-level design places this component under requirement HLD-R13 in [the component table](../01-high-level-design.md#16-the-components).

## 2. Context

Both programs are ordinary [Wimp](../glossary.md#w) [tasks](../glossary.md#t). They change the desktop only through requests to wimpd, and the sound only through requests to soundd, the sound service described in [sound](../key/K16-sound.md). They read wimpd's mirror to learn the desktop's state. The mirror is the shared memory that wimpd writes and every task maps read-only, described in [the Wimp protocol](../key/K02-wimp-protocol.md#7-data-structures).

```mermaid
flowchart LR
    user["User"] --> app["!Appearance"]
    user --> disp["!Display (Display Manager)"]
    app -- "WD_SET_THEME, WD_SET_LOOK, WD_SET_BACKDROP, WD_SET_MOVING, WD_SET_BLANK" --> wimpd["wimpd"]
    disp -- "WD_MODE" --> wimpd
    wimpd -- "mirror, messages" --> app
    wimpd -- "mirror, Message_ModeChange" --> disp
    app -- "sound_ask, sound_beep" --> soundd["soundd"]
    app --> cha["Choices/Appearance"]
    app --> wall["Choices/Wallpaper"]
    disp --> chd["Choices/Display"]
    cha --> wimpd
    chd --> wimpd
    res["res/Themes, res/Wallpapers, res/Fonts"] --> app
```

[roslin-init](../key/K12-init.md) starts wimpd with `--choices $ROSLIN_HOME/Choices/Appearance`. When there is no `Session` file, roslin-init starts `!Display` among the default desktop tasks. It does not start `!Appearance` by default.

The pictures on `!Appearance`'s cards are drawn by the look library `rolook`, described in [the look](../key/K10-gfx-look.md). The mode change itself, with its new buffers and display mode, is the work of wimpd and the display back ends, described in [the presenter and the displays](../key/K11-presenter-display.md).

## 3. Behaviour

### 3.1 Terms used in this document

| Term | Meaning |
|---|---|
| Theme | A directory under `res/Themes` that sets the whole desktop's look. `Classic` is the look that RISC OS's ROM gives. |
| Controls | The window [furniture](../glossary.md#f), buttons, writable fields and option, radio, adjuster and pop-up icons. They may come from a second theme. The name is then written `THEME+CONTROLS`. The menus, the icon bar, the backgrounds and the icons stay the first theme's. |
| Look lines | Text lines that override a theme's settings: `wimpcolour`, `accent`, `highlight`, `icons`, `font`, `menufont` and `shade on`. They are also called override lines. |
| Accent | A theme's seven-step [accent ramp](../glossary.md#a), light to dark, with indices 0 to 6. The highlight is an eighth colour. |
| Tile, paper, wallpaper | A sprite file laid over the backdrop colour. In the choices file, `paper` names the original tile from which a tinted copy was made. |
| Tinted copy | A tile recoloured by `walltint`, kept in `Choices/Wallpaper`. The desktop lays it in place of the tile. |
| Layout | How the tile is laid: tiled from the top left (`WB_TILE`, 0), centred (`WB_CENTRE`, 1) or scaled (`WB_SCALE`, 2). |
| [Mode](../glossary.md#m) | A display resolution W x H at a whole-number scale. The desktop is W/scale x H/scale pixels, and each desktop pixel is 2 [OS units](../glossary.md#o). |
| Native mode | The mode flagged `WMF_NATIVE`: the display's preferred mode at the scale it starts at. |
| SIZE16 | A font size in sixteenths of a point. 192 is 12 pt, the default. |
| `&BBGGRR00` | RISC OS's palette-word colour format: blue in bits 24 to 31, green in bits 16 to 23 and red in bits 8 to 15. Both programs use it throughout. |

### 3.2 Appearance start-up

1. `decl_initialise()` registers the task as "Appearance". If it fails, the program prints `appearance: ` and the error message to standard error and exits with status 1.
2. The application directory is `$APPEARANCE_DIR` if that is set, otherwise the directory of `argv[0]`, otherwise `.`. `ro_icon_sprites()` loads its `!Sprites`.
3. The previews' [icon bar](../glossary.md#i) shows the [sprite](../glossary.md#s) `!appearance`, and also `!taskmanager` if `../!TaskManager/!Sprites,ff9` exists beside the application directory.
4. The program reads wimpd's mirror. `rolook::theme_split()` divides the mirror's theme name, or `Classic` if it is empty, into the theme and the controls. The backdrop colour and the tile come from the mirror's backdrop.
5. The list of themes is the set of subdirectories of `$ROSLIN_RES/Themes`, less `Icons`, in name order with `Classic` put first. The list of tiles is the set of files in `$ROSLIN_RES/Wallpapers` whose names end in `,ff9`. Both listings skip names that start with `.`.
6. If the mirror names no controls, the program takes `controls NAME` from `Choices/Appearance`, but only if NAME is a known theme.
7. The look lines come from the mirror's `look` field if it is not empty, otherwise from the whole of `Choices/Appearance`. `read_look()` parses them with `rolook::look_over_parse()`.
8. The icon sets are the directories under `$ROSLIN_RES/Themes` that hold a `SpritesV` file, as `rolook::riscos_file()` finds it. The directory `Icons` is included in this list. The fonts are those that `rofont::list_fonts()` finds in `$ROSLIN_RES/Fonts`.
9. The program reads soundd's state, the layout from the `wallpaper` line, the blanker's delay and the tint (section 3.5). When the desktop lays a file inside `Choices/Wallpaper`, the program takes that file as the tinted copy and takes the `paper` line as the tile.
10. It calls `make_tinted()` and records the accent as seen. The theme's accent may differ from the one the copy was made with. If the copy that results differs from the one in use, it lays the new copy with `wimp_set_backdrop_laid()` and saves the choices.
11. It registers its twelve painters, creates the window closed with `decl_create()`, and opens it if `--open` was given.

### 3.3 The Appearance window

The window has no padding and fits its content. Its body is a row: a list of the ten sections on the left, and a stack on the right that holds one page for each section. Closing the window leaves the icon bar icon in place.

| Section | What it sets | Request to wimpd or soundd |
|---|---|---|
| Themes | The theme, from cards that each preview the whole desktop in that theme | `wimp_set_theme()` with `THEME` or `THEME+CONTROLS` |
| Controls | The theme whose controls are used, or the theme's own ("controls-as"); and whether a double click on a title bar rolls the window up | `wimp_set_theme()`, and `wimp_set_look()` for `shade on` |
| Wallpaper | The backdrop colour, the tile, the layout, and the tint with its colour and strength | `wimp_set_backdrop_laid()` |
| Scenes | A picture laid over the whole desktop, and what moves over the backdrop: snow, leaves, petals, seeds, fireflies or nothing | `wimp_set_backdrop_laid()`, `wimp_set_moving()` |
| Embossed | A tile with a motif raised in relief, with the tint of the Wallpaper page | `wimp_set_backdrop_laid()` |
| Colours | Any of the Wimp's 16 colours, the theme's 7 accents and its highlight, from ten ready-made accent ramps, or "As the theme" to reset them | `wimp_set_look()` |
| Icons | The vector icon set | `wimp_set_look()` |
| Fonts | The desktop font and the menu and title font, each with a size | `wimp_set_look()` |
| Sound | Sound on or off, its level, and a test of the bell | `sound_ask()`, `sound_beep()` |
| Screen | The blanker's delay, 0 to 600 minutes, 0 meaning never | `wimp_set_blank()` |

The window is `min(1560, screen width - 96)` OS units wide. The theme and controls grids use cards 380 units wide with gaps of 28 units. `spec()` estimates the size of a theme card so that it can choose how many rows to show.

1. The inner width is the window's width less 292 units.
2. The number of columns is `max(1, (inner + 28) / 408)`.
3. A card's width is the inner width less the gaps, divided by the columns, rounded down to an even number. Its height is five eighths of its width, rounded down to an even number, plus 56 units.
4. `rows_for()` takes the room as the screen's height less 228 units and less the height of anything above the grid. The number of visible rows is that room divided by the card's height plus 28, clamped to 1 to 3.

The controls grid uses the same rule with a card height of 368 units and 200 units above it.

The ten ready-made ramps are named Lavender, Azure, Lagoon, Copper, Crimson, Emerald, Gold, Plum, Teal and Silver. Each sets all seven accent steps. A ramp is shown as chosen only when all seven accents match it.

### 3.4 Appearance event handling

The event loop calls `decl_poll()`. On every event it first compares the accent at step 3 with the accent that the tint's pictures were last drawn for. The accent at step 3 is the user's accent 3 if one is set, otherwise the theme's. If the two differ and the tint follows the accent, the program calls `backdrop_changed()`. If they differ and the tint does not follow the accent, it records the new accent and redraws the tint cards. It then handles the event.

```mermaid
flowchart TD
    poll["decl_poll()"] --> acc{"Accent changed?"}
    acc -- "yes, tint follows it" --> bd["backdrop_changed()"]
    acc -- "yes, tint does not follow it" --> rd["Record accent, redraw tint cards"]
    acc -- "no" --> ev{"Which node?"}
    bd --> ev
    rd --> ev
    ev -- "theme or controls" --> th["wimp_set_theme()"]
    ev -- "tile, layout, colour, tint" --> bd2["backdrop_changed()"]
    ev -- "colours, ramp, icons, fonts, shade" --> lk["look_changed()"]
    ev -- "sound" --> snd["sound_ask(), then read the state"]
    ev -- "blank delay" --> bl["wimp_set_blank()"]
    th --> save["save()"]
    bd2 --> save
    lk --> save
    bl --> save
```

The handling of each kind of choice is as follows.

- **Theme.** The program calls `wimp_set_theme()` with the joined name. If wimpd accepts it, the program records the theme and saves. If wimpd refuses it, the old card is marked again.
- **Controls.** The two grids `controls-as` and `controls` send the same event, `controls`. A choice from `controls-as`, whose one card has the value `as`, means the theme's own controls and is taken as the empty string. A card in `controls` has a theme name as its value. The program calls `wimp_set_theme()` with the theme and the controls joined, and records the controls only if wimpd accepts them. Whether or not wimpd accepts them, the program then re-marks both controls grids and the themes, redraws the wallpaper preview, and saves.
- **Wallpaper.** A change of tile, layout, colour, tint, tint colour or tint strength updates the state and calls `backdrop_changed()` (section 3.5). Choosing a tint colour also sets the tint to follow that colour. The strength is clamped to 10 to 100.
- **Scenes and Embossed.** Their cards send the same event as the tiles, so there is one choice of tile. A scene is laid scaled, and a tile chosen after a scene is tiled again. A choice under Moving calls `wimp_set_moving()` and saves. A scene has a moving thing of its own, or none. While something moves, a scene that has its own changes it to that; while nothing moves, a scene starts nothing.
- **Colours.** A click on one of the Wimp's colours or one of the accents makes it the colour being changed, clears the mark in the other grid, and shows the colour in the colour strip `newcolour`. This click sends nothing to wimpd. A new colour from the strip for Wimp colour N is marked as set only if it differs from the Wimp's default colour N. A new colour for an accent or the highlight is always marked as set. A ramp sets all seven accents. "As the theme" clears every colour that is set. A new colour, a ramp and "As the theme" each call `look_changed()`.
- **Icons.** The chosen set is recorded and `look_changed()` is called. The set held in the directory `Icons` is shown under the name `BOX`. The strip of the icons in use is for show only, so a click on it is undone.
- **Fonts.** A desktop font of `Homerton.Medium` at 192 is recorded as the empty string, which means the theme's font. A new desktop size with no desktop font chosen records `Homerton.Medium` as the font, unless the size is 192. A size is accepted from 4 to 40 pt and is otherwise taken as 192. The menu font "As the theme" is recorded as the empty string. The menu font's size is sent only with a menu font, so it has no effect while the menu font is "As the theme". Each change calls `look_changed()`.
- **Sound.** Opening the Sound page reads soundd's state again. The switch sends `sound on` or `sound off` unless the sound is fixed. The program then waits 50 ms and asks soundd for its state, up to 20 times. It stops early when the sound is fixed, when soundd does not answer, or when the state matches the switch. The level slider sends `level N`, with N clamped to 0 to 100, and reads the state again. The test button calls `sound_beep()`.
- **Screen.** The slider's value is clamped to 0 to 600, recorded as chosen, and sent with `wimp_set_blank()`. The program then saves and refreshes the line of text under the slider, which gives the delay in hours and minutes, for example "The screen goes dark after 10 hours".

A QUIT event, or the menu entry Quit, leaves the loop and calls `decl_closedown()`. A click on the icon bar icon, or the menu entry Open, opens the window.

### 3.5 The backdrop and the tint

`backdrop_changed()` makes the tinted copy if one is wanted, lays the backdrop and saves.

1. `make_tinted()` decides which copy is wanted. If the tint is not off and a tile is set, the wanted file is named from the tile, the tint colour and the strength (section 6.3). Otherwise no copy is wanted.
2. If the wanted file is missing or smaller than 60 bytes, the program makes `$ROSLIN_HOME`, `Choices` and `Choices/Wallpaper`, reads the tile with `walltint::read_paper()`, tints it and writes it with `walltint::write_sprite()`. A tile that cannot be read, or that has any pixel that is not fully opaque, is not tinted. The same holds when the copy cannot be written. In each of these cases the program records the failure and wants no copy.
3. Every other file in `Choices/Wallpaper` is deleted, so that only the copy in use is kept. When no copy is wanted, every file there is deleted.
4. The program records the accent as seen.
5. It calls `wimp_set_backdrop_laid()` with the colour, the tinted copy or else the tile, and the layout.
6. It calls `save()`.
7. It updates the Wallpaper page's nodes and redraws the theme cards.

The tint has three settings. Off lays the tile as it is. Accent follows step 3 of the theme's accent ramp, so the copy is made again whenever the theme or the accents change. Colour uses a colour of the user's.

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Accent : user picks Accent
    Off --> Colour : user picks Colour or a tint colour
    Accent --> Colour : user picks a tint colour
    Colour --> Accent : user picks Accent
    Accent --> Off : user picks Off
    Colour --> Off : user picks Off
    Accent --> Accent : accent changes, copy made again
```

`walltint::tint()` keeps the paper's texture and moves its colour to the tint.

1. The tint colour is split into R, G and B from the `&BBGGRR00` word. The strength s is clamped to 0 to 100.
2. M is the mean, over all pixels, of the luma 299R + 587G + 114B, which is the luminance times 1000. The mean is an integer, rounded down. A paper with no pixels is left as it is.
3. For a pixel of luma L, each component's target is the tint's component plus (L - M) / 1000 in integer arithmetic, clamped to 0 to 255.
4. Each component becomes (original x (100 - s) + target x s + 50) / 100. Alpha is not changed.

### 3.6 Look changes

`look_changed()` sends the look lines to wimpd and saves.

1. The program calls `wimp_set_look()` with the lines made by `look_lines()`. If wimpd refuses them, it prints `appearance: wimpd refused the look's lines` to standard error.
2. wimpd keeps only lines that start with `wimpcolour`, `accent`, `highlight`, `icons`, `font`, `menufont` or `shade`, up to 480 bytes in all. It drops an `icons` line whose name holds `/` or `..`. It sets its title-bar shade option and reloads the theme. The reload publishes the mirror and broadcasts Message_WimpThemeChanged (&53D00), so that every task loads its look again. If the reload fails, wimpd restores the old lines and replies with `WE_BAD_PATH`. These steps are specified in [wimpd](../key/K01-wimpd.md#8-behaviour).
3. The program calls `save()`.
4. It refreshes the colour strip, the font preview, the icon sets and the ramps.

### 3.7 Display start-up

1. `decl_initialise()` registers the task as "[Display Manager](../glossary.md#d)". wimpd recognises this exact name: it lets this task set the mode, and keeps its icon just left of the Task Manager's.
2. `ro_icon_sprites()` loads the application's `!Sprites`. The application directory is the directory of `argv[0]`, or `.` when `argv[0]` holds no `/`.
3. `read_modes()` asks wimpd for the modes with `wimp_screen_modes(WM_READ)`. If that fails, the program prints `display: wimpd gives no modes`. The scale shown is that of the mode in use, or 1.
4. The backdrop colour for the pictures comes from the mirror.
5. The program registers the painters `mode`, `scale` and `colours`, creates the window, and creates the keep box closed. It opens the window if `--open` was given.

### 3.8 The Display window

The window is `min(1240, screen width - 96)` OS units wide. A line of text at the top describes the mode in use. It starts "This screen is W × H", where W × H is the desktop's size in its own pixels. For a scale S above 1 it adds ", each of its pixels S × S of the display's". When the mode's resolution differs from the display's own size PW × PH, it adds " (the display PW × PH)". The line ends with a full stop. If the mode cannot be read, the line says "The screen's mode cannot be read."

Below it, the modes of one scale are shown as cards 240 units wide, with gaps of 24 units. The cards have the shape of the display, or 16 by 10 when the display's size is not known. Each card's picture is the desktop at that resolution drawn to scale: the backdrop colour, an icon bar 68 desktop pixels high with three icons, and a window 800 x 500 desktop pixels. Three rows are visible if the screen is at least 1400 units high, and two otherwise.

Below the modes is a row of two scale cards, "1x: actual pixels" and "2x: pixels doubled", each showing a letter A at that scale. When the screen has no mode at scale 2, this row is replaced by an empty spacer.

The icon bar menu holds Open, Scale 1x, Scale 2x, Night light, a separator and Quit. The entry for the scale in use is ticked, and Night light is ticked while it is on. The colour depth and the night light are below the scales (sections 3.12a and 3.12b). A click on the icon bar icon with any button but Adjust, or the menu entry Open, reads the modes again, updates the window and opens it.

### 3.9 Choosing and keeping a mode

```mermaid
sequenceDiagram
    participant U as User
    participant D as !Display
    participant W as wimpd
    U->>D: Select a mode card
    D->>W: WD_MODE WM_SET
    W-->>D: the new mode list
    W-->>D: Message_ModeChange
    D->>D: open the keep box, tick every 100 centiseconds
    alt Keep or Return
        U->>D: Keep
        D->>D: write Choices/Display
    else Go back, Escape, close, Quit or 10 s pass
        D->>W: WD_MODE WM_SET with the old mode
        W-->>D: the old mode list
    end
```

1. A change of the `modes` node sends the event `mode` with a value of the form `WxH@S`. `parse()` also accepts `W H S`. The scale must be above 0, and a value that does not parse is ignored.
2. A click with Adjust, the right mouse button, on a card (a mouse click whose raw buttons have a bit of `0x101` set) changes to the other scale, at the mode there whose pixel count is nearest to the card's (section 3.10). Any other click calls `use()` with the card's mode and asks to keep it.
3. `use()` does nothing if the mode is already in use. Otherwise it calls `wimp_screen_modes(WM_SET)`. If wimpd refuses, the program shows the error box "The screen cannot have that mode." with the title "Display", reads the modes again and returns.
4. On success it records the new mode list and scale, and updates the window. Steps 5 to 7 follow only when `use()` is asked to keep the mode. Going back calls `use()` without asking.
5. If no question is open, it records the mode in use before as the one to go back to. A second choice made while the question is open keeps the first mode recorded, so that going back returns to the mode from before the first choice.
6. It sets the box's question, "Keep this mode, W × H?" with " at Sx" added for a scale above 1, and a count of 10 seconds. W × H is the desktop's size in its own pixels. It opens the box centred on the new screen and asks for a tick every 100 centiseconds (cs).
7. It gives the box the [caret](../glossary.md#c), made invisible by bit 25 of the caret's height, so that Return and Escape reach the box.
8. On each tick the count goes down by one, and the box's line says "It goes back to W × H in N seconds." It adds " at Sx" after W × H when the mode to go back to has a scale above 1, and says "second" when N is 1. At 0 the program goes back.
9. Keep, or Return, stops the ticks, closes the box and writes the mode to `Choices/Display`.
10. Go back, Escape, or closing the box stops the ticks, closes the box and sets the mode recorded in step 5, without asking again.

While the question is open, Return (13) and Escape (27) are taken from the box's own key events and also from key events that Declaritive does not know to be for the program. Other keys that are not for the program's windows are passed on with `wimp_process_key()`.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Asking : use(m, ask) succeeds
    Asking --> Asking : another mode chosen, or a tick
    Asking --> Idle : Keep or Return, mode saved
    Asking --> Idle : Go back, Escape, close, Quit or count at 0
```

### 3.10 Changing the scale

The menu entries Scale 1x and Scale 2x, the scale cards, and a click with Adjust on the icon bar icon each change the scale. Adjust on the icon toggles between 1 and 2. `mode_at()` picks the mode at the new scale whose pixel count W x H is nearest to that of the mode in use. That is the same resolution when the screen has it at the new scale. If there is no mode at the new scale, the window shows the present scale again. If the mode found is the mode in use, nothing changes and no question is asked. Otherwise the mode is used and the keep box asks as in section 3.9.

### 3.11 Following mode changes

On Message_ModeChange (&400C1), a Wimp [message](../glossary.md#m) sent normally or as a [recorded message](../glossary.md#r), `!Display` reads the modes and the backdrop colour again. Unless a question is open, it sets the scale shown to the scale in use. It then updates the window. A change made by any other source is shown in the same way.

### 3.12 Quitting Display

On QUIT, or the menu entry Quit, the program goes back first, so that a mode that has not been kept does not outlive the program. It then calls `decl_closedown()`. When the program stops after more than 20 `decl_poll()` errors in a row, it does not go back.

### 3.12a The colour depth

Under the modes (and the scales) is a row of six colour depths: 16 million colours, 64K colours, 256 colours, 16 colours, 256 shades of grey and 16 shades of grey (`docs/DEPTH.md` in ROSLIN's source). Each card's picture, drawn by the painter `colours`, is a band of hues and a grey ramp as that depth shows them (`wd_depth_pixel`, `proto/wimpd_depth.h`). The card of the depth in use is marked. A click sends `wimp_screen_depth()` (WD_MODE's `WM_DEPTH`) and the desktop is shown in that depth from the next frame. No box asks whether to keep it, for the screen stays visible. The display's mode, the screen's size and every program's pixels stay as they are, and no Message_ModeChange is sent. The depth is written to `Choices/Display` at once (section 6.4). If wimpd refuses it, an error box says so and the marked card is put back.

### 3.12b The night light

At the foot of the window are a switch, Night light, and a slider, 10 to 100, for its strength (`docs/NIGHT.md` in ROSLIN's source). The icon's menu has the entry Night light, ticked while it is on. A change sends `wimp_night_light()` (WD_MODE's `WM_NIGHT`), and the whole screen is shaded from the next frame. It is a filter on the way to the panel, after the colour depth. Moving the slider turns the light on. Another program asks for it with `MSG_NIGHT_WANTED` (&53D47), one word, the strength or 0; `!Display` does as it is asked, keeping the strength within 1 to 100. wimpd broadcasts `MSG_NIGHT_LIGHT` (&53D46) at each change, and `!Display` shows it.

### 3.13 The server side of a mode change

wimpd's `set_mode()` is specified in [wimpd](../key/K01-wimpd.md#8-behaviour). In outline:

1. The mode must be in the list of the screen's modes, or wimpd replies `WE_BAD_REQUEST`. The new desktop must fit the window surfaces made at start-up, which are made once for the largest mode. A mode that does not fit is also refused with `WE_BAD_REQUEST`.
2. If the mode is already in use, wimpd changes nothing and replies with the mode list.
3. Otherwise wimpd closes the menus, cancels any drag, sets the screen size to the desktop's pixels times 2 OS units, and gives the display its new mode. It keeps the pointer on the new screen.
4. It broadcasts Message_ModeChange with the new width and height in OS units, as two words of data.
5. It re-opens each open top-level window onto the screen, unless the window's flag bit 6 is set. It posts Open_Window_Request to the task of every open top-level window, whether or not it moved the window.
6. It replies with the mode list as it is afterwards.

## 4. Requirements

### 4.1 Appearance

- M02-R01: `!Appearance` shall register as a Wimp task named "Appearance" with an icon bar icon whose menu holds Open and Quit.
- M02-R02: `!Appearance` shall show its choices in one window with ten sections: Themes, Controls, Wallpaper, Scenes, Embossed, Colours, Icons, Fonts, Sound and Screen.
- M02-R03: `!Appearance` shall send each choice to wimpd or soundd as soon as the user makes it.
- M02-R04: `!Appearance` shall set the theme with `wimp_set_theme()`, naming the controls' theme after a `+` when the controls come from another theme.
- M02-R05: When wimpd refuses a theme, `!Appearance` shall mark the card of the theme still in use.
- M02-R06: `!Appearance` shall set the backdrop colour, the tile and the layout with one `wimp_set_backdrop_laid()` request.
- M02-R07: When the tint is on and a tile is set, `!Appearance` shall lay a tinted copy of the tile in place of the tile.
- M02-R08: `!Appearance` shall keep at most one tinted copy in `$ROSLIN_HOME/Choices/Wallpaper` and delete every other file there.
- M02-R09: When the tint follows the accent and the theme's accent at step 3 changes, `!Appearance` shall make and lay a new tinted copy at its next event.
- M02-R10: `!Appearance` shall lay the plain tile, and show that the paper cannot be tinted, when the tile cannot be read or has any pixel that is not fully opaque.
- M02-R11: `walltint::tint()` shall leave each pixel's alpha unchanged.
- M02-R12: `walltint::write_sprite()` shall write a one-sprite file of 32 bits a pixel under the name `path.new` and then rename it to `path`.
- M02-R13: `!Appearance` shall send the colours, accents, highlight, icon set, fonts and title-bar shade option as look lines with `wimp_set_look()`.
- M02-R14: `!Appearance` shall send a Wimp colour as set only when it differs from the Wimp's default colour of that number.
- M02-R15: Choosing a ready-made ramp shall set all seven accents to the ramp's colours.
- M02-R16: "As the theme" shall clear every Wimp colour, accent and highlight that the user has set.
- M02-R17: `!Appearance` shall accept font sizes from 4 to 40 pt and take any other size as 12 pt.
- M02-R18: `!Appearance` shall turn the sound on or off only when soundd reports that the sound is not fixed.
- M02-R19: After a change of the sound switch, `!Appearance` shall ask soundd for its state at most 20 times, 50 ms apart, and stop as soon as the state matches the switch.
- M02-R20: `!Appearance` shall send the blanker's delay, clamped to 0 to 600 minutes, with `wimp_set_blank()`.
- M02-R21: After every theme that wimpd accepts, and after every controls, wallpaper, colour, icon, font, shade or blanker choice, `!Appearance` shall write all its choices to `$ROSLIN_HOME/Choices/Appearance`.
- M02-R22: `!Appearance` shall write a `blank` line only once the user has chosen a delay.
- M02-R23: At start, `!Appearance` shall take the theme and the backdrop from wimpd's mirror, and shall take the controls and the look lines from the mirror when it holds them and from `Choices/Appearance` otherwise.

### 4.2 Display

- M02-R24: `!Display` shall register as a Wimp task named "Display Manager".
- M02-R25: `!Display` shall show the screen's modes of one scale as cards, each picturing the desktop at that resolution.
- M02-R26: `!Display` shall set a mode with `wimp_screen_modes(WM_SET)` and show the error "The screen cannot have that mode." when wimpd refuses it.
- M02-R27: After setting a mode chosen by the user, `!Display` shall ask whether to keep it and count 10 seconds down, one second for each tick of 100 centiseconds.
- M02-R28: When the count reaches 0, or the user chooses Go back, presses Escape or closes the box, `!Display` shall set the mode that was in use before the first unkept choice.
- M02-R29: When the user chooses Keep or presses Return, `!Display` shall write the mode to `$ROSLIN_HOME/Choices/Display` as the line `mode W H SCALE`.
- M02-R30: `!Display` shall write `Choices/Display` under the name `Display.new` and then rename it, so that no reader sees half a file.
- M02-R31: On quitting, `!Display` shall set the mode from before any choice that has not been kept.
- M02-R32: A change of scale shall choose the mode at the new scale whose pixel count is nearest to that of the mode in use.
- M02-R33: `!Display` shall offer only scales 1 and 2, and shall leave out the scale cards when the screen has no mode at scale 2.
- M02-R34: `!Display` shall read the modes again and update its window on every Message_ModeChange.

### 4.3 Both programs

- M02-R35: Each program shall open its window at once when started with `--open`.
- M02-R36: Each program shall exit with status 1, after printing its name and the error, when `decl_initialise()` or `decl_create()` fails.
- M02-R37: Each program shall stop after more than 20 errors in a row from `decl_poll()`.
- M02-R38: Each window, icon bar icon, menu entry and control that the user can click or drag, or each of its cards, shall carry help text for [!Help](M04-help.md).
- M02-R39: `!Display` shall offer the six colour depths of `docs/DEPTH.md` in ROSLIN's source under the modes, mark the one in use, and set the one the user chooses at once, with no question.
- M02-R40: When the user chooses a colour depth, `!Display` shall write it to `Choices/Display` as the line `colours WORD`, keeping the file's other lines.
- M02-R41: wimpd shall read the first `colours WORD` line of `Choices/Display` at start and show the desktop in that depth from its first frame.
- M02-R42: `!Display` shall set the night light at once when the user, or another program by `MSG_NIGHT_WANTED`, asks for it, and shall write it to `Choices/Display` as the line `night on N` or `night off N`, keeping the file's other lines.
- M02-R43: wimpd shall read the first `night` line of `Choices/Display` at start, and shall shade its first frame if the line says `on`.
- M02-R44: wimpd shall set the night light only for the Display Manager, or for any task when it has `--control`; shall refuse a strength over 100 with `WE_BAD_REQUEST`; and shall broadcast `MSG_NIGHT_LIGHT` when the strength changes.
- M02-R45: No picture or recording of the screen shall have the whole screen's night light.

## 5. Interfaces

### 5.1 Provided

| Interface | Kind | Description |
|---|---|---|
| `appearance [--open]` | Command | Starts `!Appearance` with the icon `!appearance` on the icon bar. |
| `display [--open]` | Command | Starts `!Display` as "Display Manager" with the icon `!display` on the icon bar. |
| `$ROSLIN_HOME/Choices/Appearance` | File | The appearance choices (section 6.2). wimpd reads it at start. |
| `$ROSLIN_HOME/Choices/Wallpaper/` | Directory | The one tinted copy in use (section 6.3). |
| `$ROSLIN_HOME/Choices/Display` | File | The kept mode, the colour depth and the night light (section 6.4). wimpd reads it at start. |
| `walltint::read_paper()`, `walltint::tint()`, `walltint::write_sprite()` | C++ functions | The header-only wallpaper tinter in `apps/appearance/walltint.h`. |
| Declaritive node ids | Script interface | The named nodes that tests press through Declaritive's script messages (below). |

`walltint` holds these functions.

| Function | Description |
|---|---|
| `read_paper(path, p)` | Reads the first sprite of a sprite file with `rosprite::read_file()` into `p` as RGBA, top row first, with its pixel shape (`xeig`, `yeig`). It records whether every pixel is opaque. Returns false if the file holds no sprite with an image, if the sprite is less than 1 pixel or more than 4096 pixels on a side, or if its pixels cannot be read. |
| `luma(r, g, b)` | Returns 299r + 587g + 114b. |
| `tint(p, colour, strength)` | Tints `p` in place with a `&BBGGRR00` colour at a strength of 0 to 100. |
| `write_sprite(p, path, name)` | Writes `p` as a one-sprite file of 32 bits a pixel, under the name `path.new`, then renames it to `path`. Returns false, and removes `path.new`, if the file cannot be written or renamed. |

`Paper` holds `w` and `h` in pixels, `xeig` and `yeig` (each 1 by default), `rgba` with four bytes a pixel, and `opaque`.

`!Appearance` registers twelve painters with `decl_register_painter()`: `desk`, `controls`, `wall`, `none`, `laid`, `tint`, `section`, `moving`, `swatch`, `ramp`, `icons` and `fontprev`. `!Display` registers three: `mode`, whose argument is `W H SCALE`; `scale`, whose argument is `1` or `2`; and `colours`, whose argument is a colour depth's word (section 6.4).

The scriptable nodes are these.

| Window | Node ids |
|---|---|
| `appearance` | `pages`, `themes`, `controls-as`, `controls`, `shade`, `wallprev`, `layout`, `colour`, `tint`, `tintcolour`, `tintstrength`, `tintnote`, `tiles`, `scenes`, `moving`, `movingnote`, `embossprev`, `etint`, `etintcolour`, `etintstrength`, `etintnote`, `embossed`, `wcolours`, `acolours`, `ramps`, `newcolour`, `creset`, `iconsets`, `iconsnow`, `fontprev`, `dfont`, `dsize`, `mfont`, `msize`, `soundon`, `soundlevel`, `soundtest`, `soundwhat`, `blankdelay`, `blankwhat` |
| `display` | `now`, `modes` (card values `WxH@S`), `scales`, `colours` (card values as the words of section 6.4), `night`, `warmth` |
| `keep` (the box) | `q`, `count`, `back`, `keepit` |

A grid, switch, slider or select sends an event whose name differs from its node id. The program matches on the event name.

| Node id | Event name |
|---|---|
| `pages` | `page` |
| `themes` | `theme` |
| `controls-as`, `controls` | `controls` |
| `tiles`, `layout`, `colour`, `tint`, `tintcolour`, `tintstrength` | `tile`, `layout`, `colour`, `tint`, `tintcolour`, `tintstrength` |
| `scenes`, `embossed`, `moving` | `tile`, `tile`, `moving` |
| `etint`, `etintcolour`, `etintstrength` | `tint`, `tintcolour`, `tintstrength` |
| `wcolours`, `acolours`, `ramps`, `newcolour` | `wcol`, `acol`, `ramp`, `newcolour` |
| `iconsets`, `iconsnow` | `iconset`, `iconnow` |
| `dfont`, `dsize`, `mfont`, `msize` | the same names |
| `shade`, `soundon`, `soundlevel`, `blankdelay` | the same names |
| `modes`, `scales` | `mode`, `scale` |
| `colours`, `night`, `warmth` | the same names |

The buttons `creset`, `soundtest`, `back` and `keepit` send click events with their node ids.

### 5.2 Used

| From | What is used |
|---|---|
| [Declaritive](../key/K13-declaritive.md) | `decl_initialise()`, `decl_create()`, `decl_open()`, `decl_close()`, `decl_poll()`, `decl_set()` (including the window's `tick` property), `decl_get()`, `decl_handles()`, `decl_register_painter()` and `decl_closedown()`. The widgets sections, picture-grid, swatches, slider, select, switch, checkbox, button, text, heading, picture, row, stack and spacer. The colour picker that opens from a swatch strip's last swatch |
| [The Wimp client](../key/K03-libriscos-wimp.md) | `wimp_set_theme()`, `wimp_set_look()`, `wimp_set_backdrop_laid()`, `wimp_set_moving()`, `wimp_set_blank()`, `wimp_screen_modes()`, `wimp_screen_depth()`, `wimp_night_light()`, `wimp_screen_size()`, `wimp_mirror()`, `wimp_paint_rect()`, `wimp_paint_line()`, `wimp_paint_pixels()`, `wimp_report_error()`, `wimp_process_key()`, `wimp_set_caret_position_at()`, `riscos::paint_look()` |
| [The Wimp protocol](../key/K02-wimp-protocol.md) | The requests `WD_SET_THEME`, `WD_SET_BACKDROP`, `WD_MODE` (57), `WD_SET_LOOK` (61), `WD_SET_BLANK` (65) and `WD_SET_MOVING` (66); the mirror's `theme[64]`, `backdrop` and `look[480]`; Message_ModeChange (&400C1), Message_WimpThemeChanged (&53D00), `MSG_NIGHT_LIGHT` (&53D46) and `MSG_NIGHT_WANTED` (&53D47) |
| [wimpd](../key/K01-wimpd.md) | Reading the choices files at start, the Display Manager rule, the placing of its icon, the mode change and the screen blanker |
| [The OS layer](../key/K04-libriscos-os.md) | `ro_icon_sprites()` |
| [The look](../key/K10-gfx-look.md) | `rolook::theme_join()`, `theme_split()`, `look_over_lines()`, `look_over_parse()`, `preview_desktop()`, `preview_controls()`, `preview_icons()`, `riscos_file()`, `PreviewScene`; `rosprite::read_file()` and `wimp_palette_default`; `rofont::list_fonts()` |
| [Sound](../key/K16-sound.md) | `sound_ask()` with the requests `get`, `sound`, `sound on`, `sound off` and `level N`; `sound_beep()`, which plays `$ROSLIN_RES/Sounds/Beep.wav` |
| Linux | `opendir()`, `readdir()`, `stat()`, `mkdir()`, `rename()`, `remove()`, `getenv()`, `usleep()` |

soundd's replies that `!Appearance` reads are these.

| Request | Reply |
|---|---|
| `get` | `level N mute M out WHAT` |
| `sound` | `sound on`, `sound off` or `sound fixed`, followed by `out WHAT` |

A soundd that does not answer the `sound` request is treated as fixed, and the sound is then taken as on when WHAT is not `none`. soundd obeys `sound on` and `sound off` only when its output is the user's choice.

## 6. Configuration and files

### 6.1 Environment

| Variable | Default | Use |
|---|---|---|
| `ROSLIN_HOME` | `$HOME/.roslin`, or `./.roslin` if `HOME` is not set | Where `Choices/Appearance`, `Choices/Wallpaper` and `Choices/Display` live |
| `ROSLIN_RES` | `res` | The resources: `Themes/`, `Wallpapers/`, `Fonts/` and `Sounds/Beep.wav` |
| `APPEARANCE_DIR` | The directory of `argv[0]` | `!Appearance`'s application directory, whose `!Sprites` gives the previews' icon bar |
| `ROSLIN_BLANK_STATE` | `/run/roslin/blank` | wimpd's blanker state file, which holds the line `delay N` |

Other settings that affect these programs belong to other components.

- wimpd's options `--choices FILE`, `--blank MINUTES`, `--control` and `--panel WxH` are specified in [wimpd](../key/K01-wimpd.md#11-configuration).
- The boot option `roslin.sound` sets soundd's output. Its default, `choice`, leaves the sound to the user. Any other value, such as `device`, `none` or `file:PATH`, fixes the sound, so `!Appearance` shades its switch.
- The boot option `roslin.theme=NAME` is used only until `Choices/Appearance` names a theme.

### 6.2 Choices/Appearance

`save()` writes these lines, in this order.

| Line | Present | Meaning |
|---|---|---|
| `theme NAME` | Always | The theme |
| `controls NAME` | When set | The theme whose controls are used |
| `backdrop &BBGGRR00[ TILE]` | Always | The colour, and the tinted copy if there is one, else the tile |
| `paper TILE` | When a tile is set | The original tile |
| `papertint off\|accent\|colour` | Always | The tint setting |
| `papertintcolour &BBGGRR00` | Always | The user's tint colour |
| `papertintstrength N` | Always | The tint strength, 10 to 100 |
| `wallpaper tiled\|centred\|scaled` | Always | The layout |
| `moving NAME` | While something moves | What moves over the backdrop: `snow`, `leaves`, `petals`, `seeds` or `fireflies` |
| `blank N` | Once the user has chosen it | The blanker's delay in minutes |
| `wimpcolour N &BBGGRR00` | For each Wimp colour set | Wimp colour N, 0 to 15 |
| `accent N &BBGGRR00` | For each accent set | Accent step N, 0 to 6 |
| `highlight &BBGGRR00` | When set | The highlight |
| `icons SET` | When set | The vector icon set |
| `font NAME SIZE16` | When set | The desktop font |
| `menufont NAME SIZE16` | When set | The menu and title font |
| `shade on` | When set | A double click on a title bar rolls the window up |

wimpd reads this file at start with `read_choices()`. It takes the `theme`, `controls`, `backdrop`, `wallpaper`, `moving` and `blank` lines and the look lines, and ignores the `paper`, `papertint`, `papertintcolour` and `papertintstrength` lines. It reads lines of up to 512 bytes. The `controls` line is also read by `*WimpTheme`, specified in [the OS layer](../key/K04-libriscos-os.md), when it is given a theme name without a `+`.

### 6.3 Choices/Wallpaper

The tinted copy is named `LEAF-RRGGBB-STRENGTH,ff9`. LEAF is the tile's leaf name cut at its first comma, RRGGBB is the tint colour in hexadecimal, and STRENGTH is the strength in decimal. For example, the tile `Linen` tinted with `&3B3B7A00` at 100 gives `Linen-7A3B3B-100,ff9`.

The file holds one sprite named `wallpaper`, in this layout.

| Part | Content |
|---|---|
| File header | Three words: 1 (the number of sprites), 16 (the offset of the first sprite), 16 + the sprite's size (the offset of the first free byte) |
| Sprite size | 44 + W x H x 4 bytes |
| Name | `wallpaper`, in 12 bytes |
| Width, height | Width in words less 1, height less 1 |
| First and last bit | 0 and 31 |
| Image and mask offsets | Both 44, which means there is no mask |
| Mode word | 6 << 27, with the vertical dots per inch at bit 14, the horizontal at bit 1, and bit 0 set. Each is 180 >> eig, from the paper's pixel shape. |
| Pixels | One word each: R, G << 8, B << 16 |

### 6.4 Choices/Display

The file holds up to three lines, each ended by a newline: `mode W H SCALE`, `colours WORD` and `night on N` or `night off N`. W and H are the display's resolution in pixels, not the desktop's size. WORD is `16M`, `64K`, `256`, `16`, `grey256` or `grey16`. N is the night light's strength, 1 to 100. `!Display` writes one line and keeps the others as they were. wimpd reads the file at start, and only when `ROSLIN_HOME` is set. If `ROSLIN_HOME` is not set or the file is missing, wimpd looks for the lines in the file given with `--choices`. It takes the first `mode` line and uses the mode only if it is one of the screen's modes, and the first `colours` line whose word it knows. It takes the night light from the first `night` line.

### 6.5 Build

`apps/appearance/appearance` and `apps/display/display` are in the Makefile's `PROGS`, and `Appearance` and `Display` are in its `APPDIRS`. The application-directory rule makes `out/<target>/!Name/!RunImage` and copies `!Sprites,ff9`, and `tools/appicons.py` adds the vector icons. The build is specified in [build and test](../key/K20-build-test.md).

## 7. Errors and limits

### 7.1 Errors

| Condition | Response |
|---|---|
| `decl_initialise()` or `decl_create()` fails | The program prints its name and the error message to standard error and exits with status 1. |
| More than 20 `decl_poll()` errors in a row | The program stops, taking it that wimpd has gone. |
| wimpd refuses a theme | `!Appearance` marks the old theme's card again. |
| wimpd refuses the look lines | `!Appearance` prints `appearance: wimpd refused the look's lines` to standard error. |
| wimpd refuses the blanker's delay | `!Appearance` prints `appearance: wimpd refused the blanker's delay` to standard error. |
| A tile cannot be tinted, or its tinted copy cannot be written | `!Appearance` lays the plain tile and shows "This paper is of a kind that cannot be tinted." |
| A choices file cannot be opened for writing | Nothing is written and no error is shown. |
| wimpd refuses a mode | `!Display` shows the error box "The screen cannot have that mode." with the title "Display", and reads the modes again. |
| wimpd gives no modes | `!Display` prints `display: wimpd gives no modes`, and its window says the mode cannot be read. |
| Closing `Display.new` fails | `!Display` removes the temporary file and leaves `Choices/Display` unchanged. |

wimpd's own checks decide what is refused.

| Request | wimpd refuses it when | Error |
|---|---|---|
| `WD_SET_THEME` | The name is empty, longer than 63 characters, holds `/` or starts with `.`, or the theme does not load into a probe look | `WE_BAD_PATH` |
| `WD_SET_LOOK` | The theme does not reload with the new lines | `WE_BAD_PATH` |
| `WD_SET_BACKDROP` | A tile is named and it is not a plain file | `WE_BAD_PATH` |
| `WD_MODE` | The operation is not `WM_READ` (0), `WM_SET` (1), `WM_DEPTH` (2) or `WM_NIGHT` (3) | `WE_BAD_REQUEST` |
| `WD_MODE` `WM_SET`, `WM_DEPTH`, and `WM_NIGHT` with a strength | The task is not named "Display Manager" and wimpd was not started with `--control` | `WE_NOT_OWNER` |
| `WD_MODE` `WM_DEPTH`, `WM_NIGHT` | The depth is not one of the six, or the strength is over 100 | `WE_BAD_REQUEST` |
| `WD_MODE` `WM_SET` | The mode is not one of the screen's modes, or its desktop is larger than the window surfaces | `WE_BAD_REQUEST` |

### 7.2 Limits

| Limit | Value |
|---|---|
| Modes in a list (`WD_MAX_MODES`) | 48 |
| Look lines kept by wimpd and the mirror | 480 bytes |
| Theme name in the mirror | 64 bytes, of which 63 are characters |
| Tile path in the mirror's backdrop | 256 bytes |
| Paper size that can be tinted | 4096 x 4096 pixels |
| Tint strength | 10 to 100 in the window, 0 to 100 in `walltint::tint()` |
| A tinted copy smaller than this is made again | 60 bytes |
| Blanker's delay | 0 to 600 minutes, in steps of 5 in the window |
| Sound level | 0 to 100, in steps of 5 |
| Wait for soundd after on or off | 20 polls, 50 ms apart |
| Font sizes offered | 8, 9, 10, 11, 12, 14, 16, 18, 20 and 24 pt are offered. 4 to 40 pt are accepted. |
| Lines read from a choices file | 512 bytes in `!Appearance` and in wimpd for `Choices/Appearance`. 256 bytes in wimpd for `Choices/Display`. |
| Keep box count | 10 seconds, at one tick each 100 cs |
| Visible rows of theme and controls cards | 1 to 3 |
| Visible rows of mode cards | 3 on a screen at least 1400 OS units high, otherwise 2 |
| Scales offered by `!Display` | 1 and 2 |

### 7.3 Concurrency

Each program is a single-threaded Wimp task with one `decl_poll()` loop. `!Appearance` blocks for up to 1 s after a sound switch while it waits for soundd. Tinting a paper and drawing the previews run on the main thread and block it while they work. The previews are cached by `rolook`'s preview code, which is not thread-safe, and the tint painter keeps the tile it read in a static variable.

`Choices/Display` and the tinted copies are written under a temporary name and renamed, so wimpd never reads half a file. wimpd's mode change waits for no task: it posts Open_Window_Request and broadcasts Message_ModeChange, and each task follows in its own time.

### 7.4 Security

wimpd lets only the task named "Display Manager" set the mode, the colour depth and the night light, unless it was started with `--control`. The check is by name only, so any task that registers under that name may set the mode. Theme names are checked as leaf names, and tiles must be plain files. The choices live in the user's own `$ROSLIN_HOME`, not in a system directory. Wider rules are given in [the high-level design](../01-high-level-design.md#10-security-and-privilege).

## 8. Verification

The suites are listed in `tests/suites.tab` and run as described in [build and test](../key/K20-build-test.md).

| Suite | Time limit | What it checks |
|---|---|---|
| `apptest` (`tests/apptest.cpp`) | 300 s on the host, 300 s in a box | `!Appearance`, with `!Network`, `!Free` and `!Pinboard`, driven by the pointer and by Declaritive's scripting messages |
| `displaytest` (`tests/displaytest.cpp`) | 120 s on the host, 300 s in a box | `WD_MODE` and `!Display` end to end |
| `disptest` (`tests/disptest.cpp`, through `tests/run-vm.sh`) | Not listed | `WD_MODE` on a real DRM display in a virtual machine |

`apptest` checks these properties of `!Appearance`.

- The icon opens the window, and the window has ten sections.
- A theme card sets the mirror's theme.
- A controls card gives `Pinstripe+AcornFlat`, is saved as `controls AcornFlat`, and survives a restart of wimpd.
- A tile, a backdrop colour and each of the three layouts are kept and laid.
- A tint makes `Linen-7A3B3B-100,ff9`, whose mean colour is within 3 of the tint and whose texture spread is more than 0.9 of the original's.
- Only one tinted copy is kept. The accent tint follows the Colours page and the theme. Turning the tint off restores the exact pixels and leaves no copy.
- Wimp colours, accents, the Crimson ramp, "As the theme" and `shade on` reach the look lines.
- An icon set, a desktop font and a menu font reach the look lines.
- The Sound page is shaded when the sound is fixed, and the Screen slider has a maximum of 600 and shows a delay of 30 read from the choices file.

`displaytest` checks these properties of `!Display` and wimpd.

- `!Display`'s icon is just left of the Task Manager's.
- Choosing 1920 x 1200 brings Message_ModeChange with 3840 x 2400 OS units, and Keep writes `mode 1920 1200 1`.
- Choosing 1024 x 640 moves the test's window onto the smaller screen with Open_Window_Request, and the mode goes back by itself after the count.
- Scale 2x from the menu, then Escape, goes back. A new mode, then Quit, goes back.
- A wimpd started without `--control` starts in the kept mode, refuses a task named "Intruder" with `WE_NOT_OWNER`, allows "Display Manager", and refuses a mode not in the list with `WE_BAD_REQUEST`.
- 16 colours chosen on the window writes `colours 16` beside the mode kept.
- The night light turned on from the icon's menu shades the screen and writes its line.

The suites `themetest` and `platinumtest` check the look that the themes give, but not these programs.

## 9. Known limitations

- `Choices/Appearance` is rewritten in place, not under a temporary name, unlike `Choices/Display`.
- wimpd reads `Choices/Display` only when `ROSLIN_HOME` is set, although `!Display` writes it under `$HOME/.roslin` when `ROSLIN_HOME` is not set.
- The tile's layout is not in wimpd's mirror. `!Appearance` reads it only from `Choices/Appearance`.
- A paper with any transparent pixel, or larger than 4096 pixels on a side, cannot be tinted. A coloured paper loses its own colours when it is tinted.
- The Display Manager's authority rests on its task name only.
- `!Display` offers only scales 1 and 2, and Adjust and the menu toggle only between them.
- `!Appearance` checks the accent only when an event arrives, so the accent tint is redrawn and remade at the next event after the accent changes.
- roslin-init does not start `!Appearance` by default.

## 10. Related documents

- [The high-level design](../01-high-level-design.md) and the [glossary](../glossary.md)
- [wimpd, the window server](../key/K01-wimpd.md): the theme, the backdrop, the blanker and the mode change
- [The Wimp protocol](../key/K02-wimp-protocol.md): the requests and [the mirror](../key/K02-wimp-protocol.md#7-data-structures)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [libriscos: the OS layer](../key/K04-libriscos-os.md): `ro_icon_sprites()` and `*WimpTheme`
- [Graphics: the look](../key/K10-gfx-look.md): themes, look lines and previews
- [The presenter and the displays](../key/K11-presenter-display.md): how a mode reaches the panel
- [roslin-init and the machine](../key/K12-init.md): how wimpd and `!Display` are started
- [Declaritive: declared windows](../key/K13-declaritive.md)
- [Sound](../key/K16-sound.md): soundd's requests
- [Build, packaging and test system](../key/K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](M01-desktop-tasks.md): the Task Manager's icon, beside which `!Display`'s sits
- [Help, StrongHelp and the manuals](M04-help.md): the help text of each node
