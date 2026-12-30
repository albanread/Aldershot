# M13 Desktop gadgets: Clock, Battery, CPU monitor and the bar kit

The desktop gadgets are four small programs whose main presence is an icon on the [icon bar](../glossary.md). !Clock shows the time, !CPUMon shows how busy the processors are, !Battery shows the battery's charge and controls the sound level, and !Lights sets the screen's and the keyboard's lights (section 3.16). !Clock and !CPUMon share the bar kit, a header-only C++ library in `apps/barkit/` that draws an icon at run time and gives it to the [Wimp](../glossary.md), the RISC OS window manager. !Battery is of the same kind but does not use the bar kit. It switches between pre-drawn sprites instead.

## 1. Purpose

This document specifies the four gadgets and the bar kit. It describes how each program draws its icon, when it wakes, what it reads from the machine, what it keeps in its Choices files and what it offers in its window and menu.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `apps/barkit/barkit.h` | 326 | The bar kit: Choices files, start-up flags, bar colours, pictures, sprites, live help |
| `apps/barkit/sysfigures.h` | 555 | Processor, memory, load, temperature, swap, pressure, disc, network and GPU figures, in namespace `sysfig` |
| `apps/barkit/procfigures.h` | 310 | The processes and services, shared with the Task Manager, in namespace `procfig` |
| `apps/clock/clock.cpp` | 972 | !Clock |
| `apps/cpumon/cpumon.cpp` | 468 | !CPUMon |
| `apps/cpumon/perfwin.h` | 903 | !CPUMon's Performance window ([section 3.15](#315-the-performance-window)) |
| `apps/cpumon/performance/!Run,feb` | | `Apps/!Performance`, which opens it |
| `apps/battery/battery.cpp` | 587 | !Battery |
| `apps/battery/!Sprites,ff9` | | !Battery's pre-drawn sprites, checked in |
| `tools/mkbatterysprites.py` | 107 | The generator of !Battery's sprites |
| `apps/lights/lights.cpp` | 326 | !Lights |
| `tools/mklightssprites.py` | 82 | The generator of !Lights' sprites |

The following terms are used throughout.

- A **task** is a program that has joined the desktop. See [the glossary](../glossary.md).
- A **sprite** is a RISC OS bitmap image with a name. The Wimp draws icons from sprites.
- The [pool](../glossary.md) is the Wimp's shared set of sprites that every task can name. Each task has 8 **pool slots**, numbered 0 to 7 (`WD_AREA_SLOTS` in `proto/wimpd_proto.h`). A task replaces a slot's sprite area whole with `wimp_pool_area()`. Both !Clock and !CPUMon use slot 0.
- A **Choices file** is a small text file of `key value` lines in the user's ROSLIN directory, in which a program keeps what the user chose. [Section 6](#6-configuration-and-files) gives the format.
- The [theme](../glossary.md) is the set of colours, fonts and shapes that the desktop is drawn in.
- An [OS unit](../glossary.md) is RISC OS's coordinate unit. Here there are two OS units to a pixel, and y increases upwards.
- `ICON_H` is 34 pixels, the height of an application's icon on the bar.
- A **Picture** is `barkit::Picture`: a Skia bitmap and canvas of w by h pixels, with y increasing downwards, that becomes the icon's sprite.
- A **tick** is a Declaritive timer event, asked for by setting the window property `tick` to a number of centiseconds.
- The [heat guard](../glossary.md) is a thread of the [BOX](../glossary.md) system that keeps the processor cool. roslin-init starts it on real machines. It writes a line `cpu DEGREES` to `/run/rosgd-heat`, and it appends a line to the battery record every 30 seconds. Its code is not in this repository.
- The **battery record** is the file `/run/rosgd-battery`, described in [section 6](#6-configuration-and-files).

## 2. Context

Each gadget is an ordinary Linux process and a single-threaded Wimp [task](../glossary.md). Each is a [Declaritive](../key/K13-declaritive.md) program: it describes its icon bar icon, its menu and its window in JSON, and Declaritive makes them. Declaritive talks to [wimpd](../key/K01-wimpd.md) through [libriscos](../key/K03-libriscos-wimp.md). [roslin-init](../key/K12-init.md) starts the gadgets in the default session.

```mermaid
flowchart LR
    init["roslin-init"] -->|starts| clock["!Clock"]
    init -->|starts| batt["!Battery"]
    init -->|starts| cpu["!CPUMon"]
    clock --> kit["barkit.h"]
    cpu --> kit
    cpu --> fig["sysfigures.h"]
    clock --> decl["Declaritive"]
    cpu --> decl
    batt --> decl
    decl --> lib["libriscos"]
    kit -->|"wimp_pool_area"| lib
    lib --> wimpd["wimpd"]
    fig --> proc["/proc and /run/rosgd-heat"]
    batt --> rec["battery record and power_supply"]
    batt -->|"Unix socket"| soundd["soundd"]
    cpu -->|"script message or spawn"| tm["Task Manager"]
```

!Clock and !CPUMon draw their icons on a Skia canvas and give them to the pool as 32-bit sprites with alpha. wimpd lays the icon bar out again from the pool's sprite sizes, so an icon that changes width moves its neighbours. !Battery loads a fixed set of sprites from its own `!Sprites` file and changes the icon's sprite with `wimp_iconbar_animate()`.

!Clock follows the machine's time zone, which [the Network settings](M03-network-keyring.md#313-setting-the-time) write to `Choices/Time`. !CPUMon opens the [Task Manager](M01-desktop-tasks.md#32-the-task-display). !Battery is a front end for [soundd's](../key/K16-sound.md#51-the-soundd-socket) level and mute.

The Wimp task names differ from the names of the applications and their Choices files:

| Application | Wimp task name | Choices name | Bar sprite |
|---|---|---|---|
| `!Clock` | `Clock` | `Clock` | `bar_clock`, made at run time |
| `!CPUMon` | `CPU Monitor` | `CPUMon` | `bar_cpumon`, made at run time |
| `!Battery` | `Battery` | none | one of `bat_0b` to `bat_10m`, pre-drawn |
| `!Lights` | `Lights` | `Lights` | `!lights`, pre-drawn |

## 3. Behaviour

### 3.1 A picture becomes a bar sprite

`barkit::show(slot, name, picture)` turns a Picture into a sprite in the task's pool slot.

1. The task draws into a `barkit::Picture(w, h)`. This is a Skia `SkBitmap` of premultiplied BGRA pixels, cleared to transparent. Its width and height are each at least 1.
2. Text goes through `Picture::text()`. It saves the look's canvas, screen height and origin, points the look at the picture's canvas, draws the text with `task_text()` in the desktop font, and restores the saved state. A task can therefore draw a picture during a window redraw.
3. `show()` builds a sprite area without its first word, as 32-bit words. Word 0 is 1 (one sprite), word 1 is 16 (the offset of the first sprite) and word 2 is 16 plus the sprite's size (the offset of the free space).
4. The sprite header of 44 bytes follows. It holds the size (44 + w × h × 4 bytes), a 12-byte name of at most 11 characters padded with NULs, the width in words minus 1, the height minus 1, first bit 0, last bit 31, image offset 44 and mask offset 44, which means that there is no separate mask.
5. The mode word is `0x78000001 | 6<<20 | 1<<4 | 1<<6 | 1<<15`, which is `0x78608051`. It is a RISC OS 5 mode word: sprite type 6 (32 bits a pixel), eigen factors 1, 90 dots an inch, with an alpha channel.
6. The pixels follow, top row first. Each word is `R | G<<8 | B<<16 | A<<24`, read with `SkBitmap::getColor()`, which is not premultiplied.
7. A static map keeps the last area sent for each slot. An area that is byte-identical to the last one is not sent. Otherwise `show()` calls `wimp_pool_area(slot, data, bytes)` and keeps the copy if the call succeeds.
8. `show()` returns 0 or the Wimp's error number.

libriscos keeps one copy of the area for each slot and loads it into the task's look when it differs from the copy. It then sends the area to wimpd in unnamed shared memory with the request `WD_AREA_SPRITES`. wimpd accepts only a slot from 0 to 7 and an area of 12 bytes to 16 MB. It decodes the area within the pool's pixel limit, keeps it for that task and slot, marks the screen for redraw and republishes the [mirror](../glossary.md), so the icon's box takes the new width. [Adding sprites to the pool](../key/K10-gfx-look.md#812-adding-sprites-to-the-pool) and [the icon bar](../key/K01-wimpd.md#815-the-icon-bar) describe the Wimp's side.

```mermaid
sequenceDiagram
    participant G as Gadget
    participant K as barkit::show
    participant L as libriscos
    participant W as wimpd
    G->>K: Picture, slot 0, name
    K->>K: build sprite area
    alt same as last area
        K-->>G: 0, nothing sent
    else changed
        K->>L: wimp_pool_area
        L->>W: area in shared memory
        W->>W: decode, keep, republish mirror
        K-->>G: 0 or error
    end
```

### 3.2 Bar colours and theme changes

`barkit::bar_colours()` works out the colours a picture is drawn in.

1. The bar colour is Wimp colour 1 (light grey) and the text colour is Wimp colour 7 (black) by default. When the look's state colours the icon bar (its `iconbar` flag is set), its `iconbar_bg` and `iconbar_text` are used, each only when it is not `NONE`. See [the Wimp palette](../key/K10-gfx-look.md#76-the-wimp-palette).
2. The accent is RGB `3D7BF5` by default, or the theme's control accent.
3. The bar is dark when its luma is less than the text's luma. Luma is (299 R + 587 G + 114 B) / 1000.
4. While the difference between the accent's luma and the bar's luma is less than 70, the accent is mixed 25% towards the text colour. This is repeated at most 8 times.
5. The faint colour is the bar colour mixed 45% towards the text colour.

`barkit::theme_changed(ev)` is true for a message or recorded message with action &53D00 from sender 0. wimpd broadcasts this message after the theme, the user's colours or the fonts change. libriscos loads the new look as it returns this event, so a task redraws its picture at this event and not earlier. On a theme change, !Clock measures its digit height and digit cell again and refreshes everything. !CPUMon measures its digit height again and redraws.

### 3.3 Figures in fixed columns

!Clock sets its digits in fixed-width columns so that the icon does not change width as the time changes.

- `digit_cell()` is the width, in OS units, of the widest of the digits 0 to 9 as `wimp_text_width()` measures them.
- `tab_text()` draws each digit centred in a column of that width. Other characters are drawn at their own width. Spaces are not drawn.
- `barkit::digit_height()` draws `0123456789` at baseline 60 in a picture 80 pixels high. It finds the first row with a pixel whose alpha exceeds 96. The height is 60 less that row, clamped to 6 to 40 pixels. The result is cached until a theme change asks for it again.

### 3.4 !Clock start-up

1. `decl_initialise()` joins the desktop as the task `Clock`. On an error the program prints `clock: ` and the error's text to standard error and exits with status 1.
2. It reads `Choices/Clock` (see [section 6](#6-configuration-and-files)).
3. If `ROSLIN_CLOCK_FAKE` is set, `fake_read()` reads that file as `SECONDS [ZONE]`. A further line `stopped` makes the time stand still. It records the seconds and the monotonic time now. If the zone is one of the known zones, it sets `TZ` to that zone's rule.
4. It draws the bar picture before the icon exists, so that the icon has its size from the start.
5. It registers the [picture painters](../key/K13-declaritive.md#55-picture-painters) `face` and `calendar`, then calls `decl_create()` with its window spec.
6. On Linux, when there is no fake time, it makes a timer with `timerfd_create(CLOCK_REALTIME, TFD_NONBLOCK | TFD_CLOEXEC)`. If that fails, the program goes on without clock-set detection. `arm_timer()` sets an absolute expiry 10 × 366 days ahead with `TFD_TIMER_ABSTIME | TFD_TIMER_CANCEL_ON_SET`. The program then calls `wimp_poll_word(&S.stepped, timer, clock_was_set, nullptr)`, so that libriscos watches the timer during the poll. A [poll word](../glossary.md) is a word that, when it is non-zero, makes `wimp_poll()` return.
7. With `--open` on the command line, it opens the window.
8. It refreshes everything and asks for its first tick.

### 3.5 !Clock's wake cycle

!Clock wakes only when its display must change, and at once when the system clock is set.

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> Handling : tick, event or clock step
    Handling --> Waiting : unrelated event, tick kept
    Handling --> Refreshing : tick, choice, click, step or theme
    Refreshing --> Waiting : next_wake sets tick
    Handling --> [*] : Quit
    Waiting --> [*] : more than 20 poll errors
```

`next_wake()` works out the next tick.

1. It reads the time now, t, in seconds.
2. The next boundary is the next whole second when seconds are shown or the window is open, and otherwise the next whole minute.
3. The wait is the time to that boundary, in centiseconds rounded up, plus 1. The extra centisecond makes the program wake just after the boundary and never just before it. The wait is clamped to 1 to 6100 centiseconds.
4. With a fake time, the wait is at most `ROSLIN_CLOCK_EVERY` centiseconds (20 by default, and at least 1), so that the program looks at the fake file often.
5. It sets the window property `tick` to the wait with `decl_set(win, "", "tick", cs)`.

While a second hand sweeps, the tick is instead 5 centiseconds for the window's hand, or 10 when only the bar's sweeps, and comes round by itself. A tick in the same second as the last refresh calls only `step()`. `step()` asks the Wimp to redraw the hand's old box and its new one in the window, and gives the bar's picture to the pool again at most every 10 centiseconds.

`look()` decides which hands sweep. `refresh()` calls it, so it runs once a second while a hand moves. A hand sweeps when the choice `sweep` is on, the machine is not on its battery, the screen is neither dark nor locked, and the face is not wholly covered. The window's face is covered by the outlines of the windows in front of it, and the bar's by those of all windows. The battery's record is read at most every 10 seconds. When no hand sweeps, the program wakes at the boundary above. While the window's face is wholly covered, or the screen is dark or locked, `refresh()` draws no face. While the screen is dark or locked it does not draw the icon's seconds either.

When the kernel steps the clock, it cancels the timer. libriscos then calls `clock_was_set()` inside `wimp_poll()`. A `read()` that fails with `ECANCELED` sets `S.stepped` to 1. The callback sets the timer again, and the poll word makes `wimp_poll()` return.

Each event from `decl_poll()` is handled as follows.

1. Quit (`DECL_EV_QUIT`) or the menu entry `quit` ends the loop.
2. The clock was set if `S.stepped` is non-zero, or if the fake file holds new text. `S.stepped` is cleared. When the clock was set, the program writes `clock: the time was set: it is now ` and the full date to standard error.
3. A theme change measures the digit height and the digit cell again and refreshes everything (see [section 3.2](#32-bar-colours-and-theme-changes)).
4. A click on the icon or the menu entry `open` opens the window, as [section 3.7](#37-the-clock-window-and-the-calendar) describes.
5. `DECL_EV_CLOSE` records that the window is closed.
6. The menu entries `h24`, `seconds`, `sweep`, `date`, `analogue` and `weeks` each flip one choice. The program then writes `Choices/Clock` and updates the menu's ticks. A change to the window's box `weekbox` (event `weeks`) sets the week-number choice from the box.
7. The menu entry `startup` flips the `Clock` line of `Choices/IconBar`.
8. The buttons `prev` and `next` move the calendar by one month. The button `today` returns it to the current month.
9. Any other event that is not a tick, when the clock was not set, the theme did not change and the face has not been painted in a new place, is ignored. The tick already asked for stays.
10. Otherwise the program refreshes the display and calls `next_wake()`.

`refresh()` compares the text it would show with what it last showed, for the bar, the calendar, the date heading and the face. It redraws only the parts that changed. The calendar and the date are kept up to date while the window is closed. The face is updated only while the window is open.

`local()` calls `rl_zone_follow()` before each conversion when there is no fake time, so the clock follows a change of time zone in `Choices/Time` at its next wake. `rl_zone_follow()` looks at the file's modification time at most once a second. When the time has changed, it sets `TZ` to the zone's rule and calls `tzset()`. It looks only in `$ROSLIN_HOME/Choices/Time`. When `ROSLIN_HOME` is not set, it does nothing and `TZ` stays as the program was given it.

### 3.6 !Clock's icon

`bar_text()` gives the text that the icon is drawn from.

| Choice | Example | Rule |
|---|---|---|
| 24-hour | `21:05` | `%02d:%02d` |
| 12-hour | `9:05 pm` | `%d:%02d`, then ` am` or ` pm`. Hours 0 and 12 show as 12 |
| Seconds | `21:05:42` | `:%02d` after the minutes, before `am` or `pm` |
| Date | `Sat 14 Nov\|21:05` | The date, a `\|`, then the time |
| Analogue | `face 21:05` | `face`, then `H:MM` or `H:MM:SS` |

`draw_bar()` draws the picture from that text.

- **Figures alone.** The picture is the tabbed width of the text plus 8 pixels (4 on each side), and 34 pixels high. The baseline is (height + digit height) / 2 pixels from the top.
- **Date above time.** The gap between the lines is the larger of 5 and half the digit height. The height is two digit heights plus the gap plus 6, clamped to 34 to 44 pixels. The width is the larger of the time's tabbed width and the date's width, plus 8. Both lines are centred. The date's figures are drawn at their own widths, and only the time is set in columns.
- **Analogue face.** The picture is a square of 34 pixels. With the date, it is wider by the date's width plus 10 pixels, and the date is drawn 6 pixels to the right of the square. The dial is the bar colour mixed 40% towards black on a dark bar, or 75% towards white on a light bar. The dial's centre is (17, 17) and its radius 17. The hands are in the text colour and the second hand in the accent.

`draw_face()` draws every clock face, on the bar and in the window. The rim is the larger of 1.2 pixels and a fourteenth of the radius. A face whose radius exceeds 30 pixels has twelve marks, and a smaller face has only the four quarter marks. The hour hand is half the radius long and the minute hand 0.76 of it. `draw_hand()` draws the second hand over it. The window's face always has one, and the bar's has one when seconds are shown. It runs from 0.15 of the radius behind the centre to 0.8 of it in front.

!Clock gives the picture to the pool as `bar_clock` in slot 0.

### 3.7 The clock window and the calendar

The window (id `clock`, title `Clock`) is closed at start. Its body holds:

- A picture `face` of 264 by 264 OS units is drawn by the painter `face`. The text `zone` lies below it.
- Beside these, the buttons `prev` (`<`) and `next` (`>`) stand on either side of the heading `month`, for example `November 2026`.
- A picture `cal` of 512 by 308 OS units is drawn by the painter `calendar`. It is 8 cells of 64 OS units across and 7 cells of 44 OS units down.
- A check box `weekbox` (`Week numbers`, event `weeks`) and a button `today` (`Today`) lie under the calendar.
- A divider is followed by the heading `fulldate`, for example `Saturday, 14 November 2026`.
- The hidden texts `bar` (the bar text) and `layout` (the month's layout) hold what the icon and the calendar are drawn from. Tests read them through [script messages](../key/K13-declaritive.md#56-script-messages).

Opening the window, by a click on the icon or the menu's `Calendar...`, sets the calendar to the current month and refreshes everything.

The calendar has two states. It follows today, so that it moves on with the date, or it shows a fixed month. `prev` and `next` move to a fixed month, wrapping across years. Moving back onto the current month returns the calendar to following today. The `today` button and opening the window also return it to following today.

`month_layout(y, m, today, weeks)` describes a month as text. It begins `Y M TODAY WEEKS`. Each week follows as `/WK d1 d2 d3 d4 d5 d6 d7`, Monday first, with 0 for a day outside the month. For example, December 2026 begins `2026 12 1 0/49 0 1 2 3 4 5 6/`.

- Dates are counted by `days_from_civil()`, in Gregorian 400-year eras from 1 January 1970. Weekday 0 is Monday.
- The week number is the ISO 8601 week of the first day of that row that lies in the month. `iso_week()` takes the year of the week's Thursday. The week is the days from 1 January of that year to the Thursday, divided by 7, plus 1.

`paint_calendar()` draws the day names `Mo` to `Su`, with `Sa` and `Su` in Wimp colour 4, and a rule 2 OS units thick under them. Day numbers are right-aligned 10 OS units inside their cells. Today has a block of the accent colour behind it, and its number is in the paper colour, or in the ink colour when the accent's luma exceeds 150. Week numbers are drawn in Wimp colour 4 in the left column when they are shown. Saturday and Sunday numbers, other than today, are also in Wimp colour 4. Without week numbers the grid is moved right by half a cell.

`paint_face()` draws a dial in Wimp colour 0 with hands in Wimp colour 7 and the second hand in the accent. It draws the face on a square Picture as wide, in pixels, as half the smaller of the picture's sides in OS units, so that the face fills that side. The radius is half the square less 1 pixel, and the face is centred.

`zone_text()` gives `Time zone: ` and the zone's name from `$ROSLIN_HOME/Choices/Time` (see [section 6](#6-configuration-and-files)) when there is no fake time and that file exists. A file with no known zone gives `UTC`. Otherwise, with a fake time or no such file, it names the known zone whose rule equals `TZ`. When none matches, it gives `Time zone: the system's.`

### 3.8 !CPUMon start-up and sampling

1. `main()` ignores `SIGCHLD`, so that a Task Manager it starts never becomes a zombie.
2. `decl_initialise()` joins the desktop as `CPU Monitor`. On an error the program prints `cpumon: ` and the text and exits with status 1.
3. It records the monotonic time and its own processor time, for its help.
4. Its application directory is the directory of `argv[0]`.
5. It reads `Choices/CPUMon` (see [section 6](#6-configuration-and-files)).
6. It takes one sample and draws the picture before `decl_create()`, so that the icon has its size from the start.
7. It sets the tick to `ROSLIN_CPUMON_EVERY` when that is greater than 0, and otherwise to the chosen rate.

`sample()` reads the processor times with `sysfig::cpu_times()`.

1. If the number of entries changed, or the total of entry 0 went backwards, the old reading is dropped.
2. The times have moved when the total of entry 0 increased.
3. When they moved, `cpu_use()` gives each entry's use, and entry 0's use is added to the history. The history keeps the last 25 readings.
4. The reading becomes the new baseline when the times moved or when there was no baseline.
5. `sample()` returns whether the times moved.

`cpu_use()` gives, for each entry, the busy time's change divided by the total time's change, clamped to 0 to 1. It gives 0 when the total did not grow or the busy time went backwards.

### 3.9 !CPUMon's pictures

!CPUMon has three styles. It gives its picture to the pool as `bar_cpumon` in slot 0.

| Style id | Menu name | Width | Picture |
|---|---|---|---|
| `history` | History | 52 pixels | The last 25 readings as columns 2 pixels wide, the newest at the right |
| `bars` | Processors | 34, 51 or 59 pixels for 4, 8 or 28 processors | One bar for each processor |
| `text` | Percentage | Width of `100%` plus 8 pixels | The use of all processors as a percentage, centred, in the bar's text colour |

All three are 34 pixels high.

- **The well.** The history and the bars stand in a well with a faint rim 1 pixel wide. The well's ground is the bar colour mixed 40% towards black on a dark bar, or 60% towards white on a light bar.
- **History.** Column i lies at x = w − 1 − (count − i) × 2. A reading u gives a column round(u × 30) pixels high, standing on the rim.
- **Bars.** With n processors, each bar is clamp(48 / n − 1, 1, 6) pixels wide, with 1 pixel between bars. The picture is the larger of 34 pixels and the bars' width plus 4. The bars are centred and stand on the rim, round(u × 30) pixels high.
- **Ink.** The history and the bars are drawn in the chosen colour: the theme's accent, green `4FB354`, amber `F18D27`, red `E2483B` or blue `3F8DE8`.

### 3.10 !CPUMon's event loop and live help

!CPUMon fetches its events itself rather than through `decl_poll()`, so that it can answer a help request with what the icon shows now.

1. The loop keeps a deadline, `wake`, which starts 0.1 seconds after start. The poll mask starts at 0 and the idle time at 100 ms.
2. If bit 0 of the mask is set, or the deadline has passed, it calls `wimp_poll()`. Otherwise it calls `wimp_poll_idle()` with the time to the deadline in milliseconds.
3. More than 20 poll errors in a row end the loop. !CPUMon does not print poll errors.
4. `barkit::answer_bar_help()` handles a help request for the icon. Such an event goes no further and does not change the deadline, so help requests never put the next sample off.
5. Every other event goes to `decl_dispatch()`. A dispatch error is printed and the event is skipped, and the deadline stays as it was. After a successful dispatch the deadline becomes the time now plus Declaritive's idle time, and the mask becomes the one Declaritive asks for.
6. Select on the icon, or the menu entry `perf`, opens the Performance window ([section 3.15](#315-the-performance-window)). Adjust on the icon, or the menu entry `tasks`, opens the Task Manager.
7. The `style-`, `colour-` and `rate-` menu entries set a choice, write `Choices/CPUMon` and update the menu's ticks. A style or colour change redraws the picture. A rate change sets the tick again.
8. A theme change measures the digit height again and redraws the picture.
9. The menu entry `startup` flips the `CPUMon` line of `Choices/IconBar`.
10. A tick takes a sample and redraws the picture if the times moved. While the Performance window is open, each tick also reads its figures and shows them.

`answer_bar_help()` acts on a message `Message_HelpRequest` (&502) whose window, at byte 12 of the data, is −2, which is the icon bar. It replies to the request's sender with `Message_HelpReply` (&503). The reply's `your_ref` is the request's `my_ref`. Its data is the text, cut to fit the message, and its size is 20 plus the text's length plus 1, rounded up to a multiple of 4. See [interactive help](../key/K13-declaritive.md#812-interactive-help).

`live_help()` builds the text from these parts, in this order. A part whose figure is not known is left out.

| Part | Example |
|---|---|
| Title and use | `The 4 processors are 37% busy.`, or `The processor is 37% busy.` when there is one. |
| Load average | `The load is 1.50.` |
| Temperature | `The processor is at 61 C.` |
| Memory | `Memory: 6.0 GB of 16 GB in use.` The amount in use is the total less the free memory. |
| Own cost | `The monitor has used 0.020% of a processor.` The figure is the program's user and system time from `getrusage()` divided by the time since it started. It is 0 during the first 0.5 seconds. |
| Action | Select opens the Performance window, and Adjust the Task Manager. |

The whole text must fit a help reply, 236 bytes (`barkit::answer_bar_help()`), so the parts are short.

`open_task_manager()` works as follows.

1. `task_named("Task Manager")` looks through the tasks with `taskmanager_enumerate_tasks()`, 32 at a time.
2. If the Task Manager is running, the program sends it `DECL_MSG_SCRIPT` (&53D10) with the NUL-separated fields `press`, `taskmanager`, `display` and an empty field. These are the request, the window, the node id and the value. This presses the Task Manager's menu entry `Task display`.
3. If it is not running, the program starts the first program that exists of `../!TaskManager/!RunImage` and `../../bin/!TaskManager/!RunImage`, relative to its own directory, with `--open`. It uses `posix_spawn()` and does not wait.
4. If neither exists, nothing happens.

```mermaid
sequenceDiagram
    participant U as User
    participant C as !CPUMon
    participant W as wimpd
    participant T as Task Manager
    U->>W: Adjust on the icon
    W->>C: click, as DECL_EV_ICONBAR
    C->>W: enumerate tasks
    alt Task Manager running
        C->>T: DECL_MSG_SCRIPT press display
        T->>W: open the task display
    else not running
        C->>T: posix_spawn with --open
    end
```

### 3.11 Machine figures

`apps/barkit/sysfigures.h` reads the machine's figures. Each source can be replaced by an environment variable for tests.

| Function | Linux source | Result |
|---|---|---|
| `cpu_times()` | `/proc/stat`, or `ROSLIN_PROC_STAT` | Busy and total time for all processors (entry 0) and each processor |
| `memory()` | `/proc/meminfo`, or `ROSLIN_PROC_MEMINFO` | Total (`MemTotal`), free (`MemAvailable`) and cached (`Buffers`, `Cached` and `SReclaimable` less `Shmem`, from 0 to the free figure), in KB |
| `load_average()` | `getloadavg()`, or the first number in `ROSLIN_PROC_LOADAVG` | The one-minute load, or −1 |
| `temperature()` | The first `cpu DEGREES` line of `/run/rosgd-heat`, or `ROSLIN_HEAT` | Degrees Celsius, or −1 |
| `kb()` | | A size as text, such as `6.0 GB` |

`parse_stat()` reads lines that start `cpu`. The line `cpu ` is entry 0, and `cpuN` is entry N + 1, with N at most 1023. It reads at least 4 and at most 8 numbers: user, nice, system, idle, iowait, irq, softirq and steal. Idle time is idle plus iowait. Busy time is the sum of all of them less the idle time.

`kb()` divides by 1024 while the value is 1000 or more, through the units KB, MB, GB and TB. It shows one decimal place when the value is below 10 and the unit is not KB, and no decimal places otherwise.

On the Mac host, used for tests, `host_processor_info()`, `host_statistics64()` and `sysctl hw.memsize` stand in for `/proc`. There, free memory is the free and inactive pages, and cached memory is the inactive pages.

### 3.12 !Battery's reading and display

1. `main()` ignores `SIGPIPE`, so that a write to a soundd that has gone does not end the program.
2. `decl_initialise()` joins the desktop as `Battery`.
3. `ro_icon_sprites()` loads `!Sprites` from the application directory, which is the directory of `argv[0]`, into the pool. It loads `!Sprites22` in its place when that exists, and it also loads the vector icons `!SpritesV`. See [the OS layer](../key/K04-libriscos-os.md).
4. The program reads the record, works out the time left and chooses a sprite.
5. It asks soundd for the level, registers the painter `battery` and makes its window.
6. It sets the tick to `ROSLIN_BATTERY_EVERY` centiseconds. The default is 500, and a value of 0 or less also gives 500.
7. With `--open` it opens the window.

`read_record()` reads only the last 4096 bytes of the record. It parses each line as `TIME PERCENT STATE MW MA MV DC` and keeps a line when all 7 fields parse and the percentage is 0 or more. The last such line is the reading now. The recent readings are those within 1800 seconds of it.

`time_left()` works out the time left only when the state is C (charging) or D (discharging).

1. It finds the first entry under `/sys/class/power_supply` (or `ROSLIN_POWER_SUPPLY`) whose `type` starts with `Battery`, and reads its `uevent` file. Entries whose names start with `.` are skipped. Unlike roslin-init, it does not look at the entry's `scope`.
2. It takes `POWER_SUPPLY_CHARGE_NOW`, `POWER_SUPPLY_CHARGE_FULL` and `POWER_SUPPLY_CURRENT_NOW`. A negative current is made positive.
3. If the current exceeds 10000 µA and both charges are known, the time is the charge to move times 3600 divided by the current, in seconds. The charge to move is the charge now when discharging, and the charge still to fill when charging.
4. Otherwise it uses the trend. It walks back from the reading now through the recent readings while their state matches the state now. The span must be at least 600 seconds, and the charge must have moved the right way. The rate is the percentage moved divided by the span. The time is the percentage still to move divided by the rate.
5. Otherwise the time is not known.

`sprite_for()` chooses the icon's sprite.

- With no reading, it is `bat_0b`.
- Otherwise the level is (percentage + 5) / 10, clamped to 0 to 10.
- The suffix is `m` on the mains (states C, F and M), `bl` when low, and `b` otherwise. Low means on the battery with a charge of 10% or less. Any state other than C, F and M counts as on the battery.

The sprite file holds `bat_0b` to `bat_10b`, `bat_0m` to `bat_10m`, and `bat_0bl` and `bat_1bl`, each 34 by 34 pixels with 32 bits a pixel and a 1-bit mask. It also holds the application's sprites `!battery` and `sm!battery`. A low charge of 10% or less always rounds to level 0 or 1, so only those two low sprites are needed.

When the chosen sprite differs from the one shown, `refresh()` calls `wimp_iconbar_animate(0, frames, 1, 1)` with the one name. Icon 0 means the task's first icon, and the last frame of an animation stays as the icon's sprite. See [the icon bar calls](../key/K03-libriscos-wimp.md#59-icon-bar-pointer-and-drags).

```mermaid
stateDiagram-v2
    [*] --> Unknown
    Unknown --> Discharging : reading D
    Unknown --> Charging : reading C
    Unknown --> Mains : reading F or M
    Discharging --> Low : 10% or less
    Low --> Discharging : above 10%
    Discharging --> Charging : C
    Low --> Charging : C
    Charging --> Mains : F or M
    Mains --> Discharging : D
    Charging --> Discharging : D
```

Each tick reads the record again, works out the time left and changes the icon's sprite if needed, whether the window is open or not. Select on the icon, or the menu entry `open`, reads the record, asks soundd for the level and opens the window.

The window (id `battery`, title `Battery`, 880 OS units wide) holds the picture `pic` (272 by 272 OS units), the heading `charge` (for example `85%`, or `-` with no reading), a lamp `lamp`, the text `state`, the text `left`, and a sound section. The sound section is the heading `Sound`, the slider `level` (0 to 100 in steps of 5), the check box `mutebox` and the text `soundout`. While the window is open, each tick updates the picture, the charge, the lamp and its help, the state and the time left.

| State | Lamp | State text |
|---|---|---|
| No battery: no reading, and no supply of type Battery in `/sys/class/power_supply` | `off` (grey ring) | `This machine has no battery.` |
| No reading | `off` | `There is no reading of the battery yet.` |
| D | `off` | `On the battery.` |
| Low | `fault` (red triangle) | `On the battery, and low: plug in the mains soon.` |
| C | `busy` (amber diamond) | `Charging, from the mains.` |
| F | `on` (green disc) | `Full, and on the mains.` |
| M | `on` | `On the mains, and not charging.` |

The text `left` reads `About 5 hours left.` or `Full in about 2 hours.`. The words ` (from how fast the charge has moved)` are added when the trend gave the time. When the time is not known, it says that the time left, or the time to full, is not known yet. Durations are rounded to the nearest minute, with at least 1 minute. With no reading, and in states F and M, the text is empty.

`paint_battery()` draws on a grid of 34 units scaled to the largest centred square. The fill's width is 24 units times the percentage divided by 100. The fill is green at 25% or more, amber at 15% or more, and red below that. On the mains a lightning bolt is drawn over the battery. When low, a red disc in a white ring is drawn at the upper right.

### 3.13 !Battery's sound control

`soundd(line, answer)` makes a new `AF_UNIX` stream connection to `ROSLIN_SOUNDD` (default `/tmp/roslin-soundd.sock`) for each command and writes the line and a newline. Only `get` asks for an answer. For it, the program waits up to 500 ms with `poll()`, makes one `read()` of up to 299 bytes and parses `level N mute M out WHAT`. The other commands do not wait for an answer.

| User action | Command sent |
|---|---|
| Adjust on the icon | `mute toggle` |
| Menu `Mute` | `mute toggle` |
| Menu `Louder` | `louder` |
| Menu `Quieter` | `quieter` |
| Slider `level` | `level N` |
| Box `mutebox` | `mute 1` or `mute 0` |

After each command, `sound_refresh()` sends `get` and sets the slider, the box, the menu's tick and the text `soundout` from the answer. The text says that the sound service is not running, that sound is off on this machine (output `none`), that sound goes to a file (output `file`), or which output it plays to, with `Muted.` in front when muted. While the window is open, each tick also calls `sound_refresh()`. soundd's protocol is in [the soundd socket](../key/K16-sound.md#51-the-soundd-socket).

### 3.14 Start with the desktop

roslin-init starts the gadgets in the default session, which is used when there is no `roslin.run` and no Session file. [One run of the desktop](../key/K12-init.md#85-one-run-of-the-desktop) describes the session.

1. The Pinboard, the filer, the Display Manager and the Task Manager start first.
2. The gadgets follow in the order Clock, Battery, CPUMon.
3. Clock is wanted unless `Choices/IconBar` has the exact line `Clock off`. CPUMon is wanted unless it has the exact line `CPUMon off`. roslin-init reads `Choices/IconBar` under its own `$ROSLIN_HOME`, or under ROSLIN's directory when that is not set, while the gadgets fall back to `$HOME/.roslin`.
4. Lights is wanted, after Battery, when `has_lights()` finds an entry of `/sys/class/backlight` not named `appletb*` or one of `/sys/class/leds` whose name holds `kbd_backlight`, unless `Choices/IconBar` has the exact line `Lights off`.
5. Battery is wanted when `has_battery()` finds an entry under `/sys/class/power_supply` whose `type` starts with `Battery` and whose `scope` does not start with `Device`. A `Device` scope belongs to a mouse or a keyboard.
6. For each wanted gadget whose `Apps/!<Name>/!RunImage` exists under ROSLIN's directory (the `roslin.home` kernel parameter, by default `/host/RL`, or `/roslin` on a disc boot), roslin-init starts it and then sleeps 200 ms.

The Wimp keeps the Display Manager's and Task Manager's icons at the right of the bar and places each new application's icon to the left of the earlier ones. The pauses therefore put the clock nearest those two icons, with !Battery and then !CPUMon to its left.

### 3.15 The Performance window

The window `performance` (docs/PERFMON.md) shows, in this order, the processors (all of them, then each, P and E apart where a machine has both), the heat, the memory, the discs, the network, the busiest processes, and the desktop as wimpd counts it. Each part can be hidden from the window's menu, which also chooses a minute or five of history, the busiest by processor or by memory, and opens the Task Manager. The choices are kept in `Choices/CPUMon` as `perf-hide`, `perf-span` and `perf-sort`.

The processors and memory are read at every sample, so the last minute is there when the window opens. Everything else is read only while it is open: the files of `/proc` and `/sys` that `sysfig` names, wimpd's figures with `taskmanager_read_stats()` (PRM 2, Desktop tasks), and every process once a reading. A figure the machine does not give leaves its part out. The pictures are drawn again at each reading, the texts and lists only when they change. The window is `plain` ([K13](../key/K13-declaritive.md)): the theme's tile under pictures drawn every second was most of what the window cost. With `ROSLIN_PERF_COST` set, the monitor writes the time each part took to its log every five readings, the redraws and its own reading among them.

`cpumon --open` opens the window. If a CPU monitor is already running, it presses that one's `perf` entry with `DECL_MSG_SCRIPT` and ends, so there is still one monitor. `Apps/!Performance` runs this.

### 3.16 !Lights

!Lights (`apps/lights/lights.cpp`, task name `Lights`, docs/LIGHTS.md) is a Declaritive front end for the lights that roslin-init owns: the panel's backlight and the keyboard's light. It writes no file of `/sys` itself. It asks roslin-init's socket, `ROSLIN_LIGHTS` (default `/run/roslin/lights.sock`; [the keys and the lid](../key/K12-init.md#813-the-keys-and-the-lid)), on a new connection for each request, waiting up to 1 s for the answer.

1. At the start it sends `get`, puts back the levels kept in `Choices/Lights` (`panel LEVEL MAX`, `keyboard LEVEL MAX`) for each light whose top is still MAX (`set panel N`, and `set keyboard N quiet`, so the keyboard is not lit), and sends `get` again.
2. Its window `lights` has a row for each light, `panelrow` and `keyboardrow`, hidden when the machine has not got that light: a label, a slider (`panel`, `keyboard`) and the level in per cent (`panelpct`, `keyboardpct`). The slider is in per cent, or in the device's own steps when its top is 100 or less. The panel's slider starts at one step, a sixteenth of the range, rounded up. Below the rows, `kbdstate` says whether the keyboard is lit now, out until the next key, or off (level 0), and `state` says when roslin-init does not answer or the machine has no light; it is hidden when it has nothing to say.
3. A slider moved sends `set ID N` and shows the level roslin-init answers. The slider itself is not moved by the answer.
4. Its tick is `ROSLIN_LIGHTS_EVERY` centiseconds (25) while the window is open and 500 while it is closed. At each it sends `get`. When the window is open it moves a slider whose light's level is not the one it shows: a brightness key's step shows within a tick.
5. After a slider is moved and at each tick, it writes `Choices/Lights` when a level differs from what it holds.
6. Select on the icon opens the window. The icon's menu has Info (the dialogue `info`) and Quit. The icon is the application's own, `!lights`.

## 4. Requirements

- **M13-R01** `barkit::show()` shall not call `wimp_pool_area()` when the sprite area it builds is byte-identical to the last area sent for that slot.
- **M13-R02** `barkit::show()` shall make a 32-bit sprite with an alpha channel and the mode word `0x78608051`, rows from the top, each pixel as `R | G<<8 | B<<16 | A<<24`.
- **M13-R03** !Clock and !CPUMon shall give their bar picture to the pool before they create the icon that names it.
- **M13-R04** !Clock and !CPUMon shall redraw their bar pictures in the new theme's colours when they receive message &53D00 from sender 0.
- **M13-R05** `bar_colours()` shall mix the accent towards the text colour until its luma differs from the bar's luma by at least 70, at most 8 times.
- **M13-R06** !Clock shall set each digit of its icon in a column as wide as the widest digit.
- **M13-R07** !Clock shall wake within 1 to 6100 centiseconds, at the first centisecond after the next second when seconds are shown or its window is open and after the next minute otherwise, except while a second hand sweeps (M13-R32).
- **M13-R32** While a second hand can be seen, `sweep` is on and the machine is not on its battery, !Clock shall draw it at the time with its fraction, every 5 centiseconds in the window and every 10 on the bar.
- **M13-R33** A step of the window's second hand shall ask for a redraw of the hand's old and new boxes only.
- **M13-R34** !Clock shall not draw the window's face while it is wholly covered, nor anything that shows seconds while the screen is dark or locked.
- **M13-R08** On Linux with the real clock, !Clock shall redraw at once when the system clock is set, through a timer made with `TFD_TIMER_CANCEL_ON_SET`.
- **M13-R09** !Clock shall ignore an event that changes nothing and keep the tick it already asked for.
- **M13-R10** !Clock shall show the time in 24-hour form as `HH:MM` and in 12-hour form as `H:MM am` or `H:MM pm`, with hours 0 and 12 shown as 12.
- **M13-R11** !Clock's calendar shall put Monday first and number weeks by ISO 8601.
- **M13-R12** !Clock's calendar shall follow today again when the user moves back onto the current month.
- **M13-R13** !Clock shall follow the time zone named in `Choices/Time` when there is no fake time.
- **M13-R14** !CPUMon shall keep the last 25 readings of the use of all processors.
- **M13-R15** !CPUMon shall drop its baseline when the number of processors changes or the total time goes backwards.
- **M13-R16** !CPUMon shall answer a help request for its icon bar icon with text built from the figures at that moment.
- **M13-R17** A help request shall not delay !CPUMon's next sample.
- **M13-R18** Adjust on !CPUMon's icon shall open the Task Manager's task display, and shall start the Task Manager with `--open` when it is not running. Select shall open the Performance window (PERFMON.md, PM-R1).
- **M13-R19** !CPUMon shall accept only the rates 50, 100, 200 and 500 centiseconds from its Choices file, and shall use 100 for any other value.
- **M13-R20** !Battery shall read no more than the last 4096 bytes of the battery record.
- **M13-R21** !Battery shall work out the time left from the current only when the current exceeds 10000 µA.
- **M13-R22** !Battery shall use the charge's trend only when the readings in the same state span at least 600 seconds and the charge moved the right way.
- **M13-R23** !Battery shall show `bat_0b` when it has no reading.
- **M13-R24** !Battery shall change its icon's sprite only when the chosen sprite's name changes.
- **M13-R25** Adjust on !Battery's icon shall send `mute toggle` to soundd.
- **M13-R26** !Battery shall wait no longer than 500 ms for an answer from soundd.
- **M13-R27** Each gadget shall end with exit status 0 after more than 20 consecutive poll errors.
- **M13-R28** Each gadget shall exit with status 1 when it cannot join the desktop or make its window.
- **M13-R29** A Choices file shall be written to a `.new` file and renamed over the old one, keeping the lines whose keys the program does not know.
- **M13-R30** roslin-init shall leave a gadget out of the default session only for an exact line `<Name> off` in `Choices/IconBar`, or, for !Battery, when the machine has no battery of its own.
- **M13-R31** roslin-init shall wait 200 ms after starting each gadget.
- **M13-R35** !Lights shall change a light only through roslin-init's socket, and shall open no file of `/sys`.
- **M13-R36** !Lights shall show a slider only for a light that roslin-init's `get` lists.
- **M13-R37** When a slider of !Lights is moved, !Lights shall send `set ID N` with N the slider's value in the device's units, and show the level roslin-init answers in per cent.
- **M13-R38** While the window of !Lights is open, !Lights shall move a slider to its light's level within one tick of the level changing (a brightness key, the other light's program), and shall not move a slider whose light is at the level it shows.
- **M13-R39** When !Lights starts, it shall put back each level kept in `Choices/Lights` whose MAX is the light's top, the keyboard's with `quiet`.
- **M13-R40** When a light's level differs from the one in `Choices/Lights`, !Lights shall write the file, at the latest at its next tick.
- **M13-R41** If roslin-init does not answer, or lists no light, then !Lights shall hide the sliders and say so in its window.

## 5. Interfaces

### 5.1 Provided: programs

| Program | Command | Installed as | Window id | Menu entry ids |
|---|---|---|---|---|
| !Clock | `clock [--open]` | `Apps/!Clock/!RunImage` | `clock` | `open`, `h24`, `seconds`, `sweep`, `date`, `analogue`, `weeks`, `startup`, `quit` |
| !CPUMon | `cpumon [--open]` | `Apps/!CPUMon/!RunImage` | `cpumon` (never opened), `performance` | `perf`, `tasks`, `style-history`, `style-bars`, `style-text`, `colour-accent`, `colour-green`, `colour-amber`, `colour-red`, `colour-blue`, `rate-50`, `rate-100`, `rate-200`, `rate-500`, `startup`, `quit` |
| !Battery | `battery [--open]` | `Apps/!Battery/!RunImage` | `battery` | `open`, `louder`, `quieter`, `mute`, `quit` |
| !Lights | `lights [--open]` | `Apps/!Lights/!RunImage` | `lights`, `info` | `info`, `quit` |

The icon menus read as follows.

- **!Clock:** Calendar..., 24 hour, Seconds, Sweep, Date, Analogue, Week numbers, Start with desktop, Quit.
- **!CPUMon:** Performance..., Task display, History, Processors, Percentage, Colour (Theme's, Green, Amber, Red, Blue), Update (Half a second, A second, 2 seconds, 5 seconds), Start with desktop, Quit.
- **!Battery:** Battery..., Louder, Quieter, Mute, Quit. It has no Start with desktop entry.
- **!Lights:** Info, Quit.

!Clock's icon help is fixed text in its spec, which Declaritive answers. !Battery's icon help is also fixed. Only !CPUMon answers help live.

### 5.2 Provided: the bar kit

`apps/barkit/barkit.h`, namespace `barkit`:

| Name | What it does |
|---|---|
| `json(s)`, `help(h)` | `json()` builds a JSON string. It escapes quotes and backslashes and replaces control characters with spaces. `help()` builds a `help` member with the comma before it |
| `env_or(name, def)` | An environment variable, or a default |
| `home_dir()` | `$ROSLIN_HOME`, or `$HOME/.roslin` |
| `Choices` | A Choices file, with `get()`, `on()`, `set()` and `save()` |
| `starts(name)`, `set_starts(name, on)` | Read and write the task's line in `Choices/IconBar` |
| `Colours`, `bar_colours()` | The bar, text, accent and faint colours, and whether the bar is dark |
| `wimp_colour()`, `luma()`, `mix()`, `sk()` | Colour helpers |
| `theme_changed(ev)` | Whether the event is message &53D00 from sender 0 |
| `ICON_H` | 34 pixels |
| `Picture` | A Skia bitmap and canvas, with `text()`, `paint()` and `at()` |
| `text_width()`, `digit_height(again)` | Text measurements |
| `show(slot, name, picture)` | Give a picture to the pool as a sprite |
| `answer_bar_help(ev, text)` | Answer a help request for the icon bar icon |

`apps/barkit/sysfigures.h`, namespace `sysfig`, provides `CpuTimes`, `slurp()`, `parse_stat()`, `cpu_times()`, `cpu_use()`, `memory()`, `load_average()`, `temperature()` and `kb()`, as [section 3.11](#311-machine-figures) describes.

### 5.3 Used

| From | What |
|---|---|
| [Declaritive](../key/K13-declaritive.md) | `decl_initialise()`, `decl_create()`, `decl_poll()`, `decl_dispatch()`, `decl_set()`, `decl_open()`, `decl_register_painter()` and `decl_closedown()`. The events `DECL_EV_QUIT`, `MENU`, `ICONBAR`, `CLICK`, `CHANGE`, `CLOSE` and `TICK`. The message `DECL_MSG_SCRIPT` |
| [libriscos, the Wimp](../key/K03-libriscos-wimp.md) | `wimp_pool_area()`, `wimp_iconbar_animate()`, `wimp_poll_word()`, `wimp_poll()`, `wimp_poll_idle()`, `wimp_send_message()`, `wimp_text_width()`, the `wimp_paint_*()` calls, `riscos::paint_look()`, `taskmanager_enumerate_tasks()` |
| [libriscos, the OS layer](../key/K04-libriscos-os.md) | `ro_icon_sprites()` |
| [The look](../key/K10-gfx-look.md) | `rolook::Look` and its state, `Look::begin()`, `task_text()`, the Wimp palette, Skia |
| [wimpd](../key/K01-wimpd.md) | Icon bar layout from pool sprite sizes, and the theme-changed message |
| [The Wimp protocol](../key/K02-wimp-protocol.md) | The event and message layouts, `Message_HelpRequest` and `Message_HelpReply` |
| [roslin-init](../key/K12-init.md) | Start in the default session, and the heat guard's files |
| [Sound](../key/K16-sound.md) | soundd's line protocol |
| [The Task Manager](M01-desktop-tasks.md) | The task named `Task Manager`, its menu entry `display` in window `taskmanager`, and its program |
| [Network settings](M03-network-keyring.md) | `Choices/Time` and `proto/time_choices.h` (`RL_ZONES`, `rl_zone_tz()`, `rl_time_read()`, `rl_zone_follow()`) |
| Linux | `/proc/stat`, `/proc/meminfo`, `getloadavg()`, `/sys/class/power_supply`, `timerfd_create()`, `posix_spawn()`, `getrusage()` |

## 6. Configuration and files

Every Choices file that the bar kit reads or writes lies in `$ROSLIN_HOME/Choices/`, or in `$HOME/.roslin/Choices/` when `ROSLIN_HOME` is not set. Each line is a key and a value, split at the first space. Lines without a space, and lines that start with `#`, are dropped. Lines are read up to 300 bytes. `save()` makes the directories with mode 0755 if they are missing.

| File | Lines | Defaults |
|---|---|---|
| `Choices/Clock` | `hours 24\|12`, `seconds on\|off`, `sweep on\|off`, `date on\|off`, `face digital\|analogue`, `weeks on\|off` | 24, off, on, off, digital, off |
| `Choices/CPUMon` | `style history\|bars\|text`, `colour accent\|green\|amber\|red\|blue`, `rate 50\|100\|200\|500` (centiseconds) | history, accent, 100 |
| `Choices/IconBar` | `Clock on\|off`, `CPUMon on\|off`, `Lights on\|off` | on |
| `Choices/Lights` | `panel LEVEL MAX`, `keyboard LEVEL MAX`, in the device's units | none: the levels are left as they are |
| `Choices/Time` | `zone NAME`, read by !Clock and written by !Network | `UTC` when the file exists without a known zone. `TZ` as given when the file is missing |

The bar kit's `starts()` counts any value other than `off` in `Choices/IconBar` as on, and roslin-init likewise leaves a gadget out only for the exact line `<Name> off`. An unknown CPUMon style becomes `history`. An unknown colour is kept in the file but drawn in the theme's accent. Any value of `hours` other than `12` gives the 24-hour form. Any value of an on/off line other than `on` means off.

The battery record has one line for each reading:

| Field | Meaning |
|---|---|
| TIME | The time of the reading, in seconds |
| PERCENT | The charge, as a percentage |
| STATE | C charging, D discharging, F full, M on the mains and not charging |
| MW | Power, in milliwatts, which !Battery reads but does not use |
| MA | Current, in milliamps, which !Battery reads but does not use |
| MV | A further figure, which !Battery reads but does not use |
| DC | A further figure, which !Battery reads but does not use |

The environment variables are:

| Variable | Program | Default | Meaning |
|---|---|---|---|
| `ROSLIN_HOME` | !Clock, !CPUMon | `$HOME/.roslin` | The user's ROSLIN directory. `rl_zone_follow()` follows `Choices/Time` only when it is set |
| `ROSLIN_CLOCK_FAKE` | !Clock | not set | A file `SECONDS [ZONE]` that gives a made-up time, which stands still if the file has a line `stopped`. New text in it counts as the clock being set |
| `ROSLIN_CLOCK_EVERY` | !Clock | 20 | How often, in centiseconds, the fake file is read |
| `ROSLIN_CPUMON_EVERY` | !CPUMon | not set | A sampling interval, in centiseconds, that overrides the choice |
| `ROSLIN_PROC_STAT`, `ROSLIN_PROC_MEMINFO`, `ROSLIN_PROC_LOADAVG`, `ROSLIN_HEAT` | !CPUMon | the real sources | Replacement figure files, read on any system |
| `ROSLIN_BATTERY` | !Battery | `/run/rosgd-battery` | The battery record |
| `ROSLIN_POWER_SUPPLY` | !Battery | `/sys/class/power_supply` | The power supply directory |
| `ROSLIN_BATTERY_EVERY` | !Battery | 500 | The tick, in centiseconds |
| `ROSLIN_SOUNDD` | !Battery | `/tmp/roslin-soundd.sock` | soundd's socket |
| `ROSLIN_LIGHTS` | !Lights | `/run/roslin/lights.sock` | roslin-init's lights socket |
| `ROSLIN_LIGHTS_EVERY` | !Lights | 25 | The tick while the window is open, in centiseconds |
| `TZ` | !Clock | | The zone when there is no `Choices/Time` |

The build lists `apps/clock/clock`, `apps/cpumon/cpumon`, `apps/battery/battery` and `apps/lights/lights` in the `Makefile`'s `PROGS`, and Battery, Clock, CPUMon and Lights in `APPDIRS`. The application directory rule copies each program to `!<Name>/!RunImage` through a `.new` file and a rename, copies the application's `!Sprites,ff9`, and runs `tools/appicons.py`. !Clock, !CPUMon and their tests depend on `barkit.h`, `sysfigures.h` and `tests/bar/bartest.h`. !Battery does not. `tools/mkbatterysprites.py` makes !Battery's sprites, but the `Makefile` does not run it. See [the build](../key/K20-build-test.md).

## 7. Errors and limits

### 7.1 Errors

| Condition | Result |
|---|---|
| `decl_initialise()` or `decl_create()` fails | The program prints its name and the error to standard error and exits with status 1 |
| A poll fails | !Clock and !Battery print the error. !CPUMon does not. More than 20 failures in a row end the program with status 0 |
| `decl_dispatch()` fails in !CPUMon | The error is printed and the event is skipped |
| A `/proc` file is missing | `cpu_times()` fails and `sample()` gives nothing new |
| Memory, load or temperature is not known | The help leaves that sentence out |
| The battery record is missing or has no good line | The icon is `bat_0b`. The window says that the machine has no battery when `/sys/class/power_supply` has none, and otherwise that there is no reading yet |
| No `uevent`, or a current of 10 mA or less | The trend is used. Failing that, the time is not known |
| soundd cannot be reached | The window says that the sound service is not running |
| The fake time file is unreadable or does not start with a number | It is ignored |
| No Task Manager program is found | Nothing happens |

`barkit::show()` returns the Wimp's error, and `Choices::save()` returns false on a failed write. The gadgets do not act on either result.

### 7.2 Limits

| Item | Limit |
|---|---|
| Pool slots per task | 8 |
| Pool area | 16 MB at most |
| Pool pixels, all tasks together | 32 × 2^20 |
| Sprite name | 11 characters |
| Icon height | 34 pixels. !Clock's two-line picture is 34 to 44 pixels |
| !Clock tick | 1 to 6100 centiseconds |
| !CPUMon history | 25 readings, 2 pixels each |
| !CPUMon rates | 50, 100, 200 or 500 centiseconds |
| !Battery tick | 500 centiseconds by default |
| Trend window | 1800 seconds, with at least 600 seconds needed |
| soundd answer | 500 ms, at most 299 bytes |
| `/proc/stat` read | a buffer of 16384 bytes, processor indices up to 1023 |
| `/proc/meminfo` read | a buffer of 4096 bytes |
| `/run/rosgd-heat` read | a buffer of 1024 bytes |
| Battery record | last 4096 bytes, lines read into a buffer of 160 bytes |
| `uevent` read | a buffer of 2048 bytes. `type` is read into a buffer of 32 bytes |
| Choices line | a buffer of 300 bytes |
| Fake time file | 127 bytes. Zone name 39 characters |
| Pause between gadget starts | 200 ms |
| Consecutive poll errors | 20 |

### 7.3 Concurrency

Each gadget runs on one thread. !Clock's clock-step callback runs inside `wimp_poll()` and only sets the poll word. !CPUMon keeps its own deadline so that help requests do not delay sampling. !Battery's soundd calls block the program: each connection and write is blocking, and each `get` that follows a change waits up to 500 ms for its answer. Each request of !Lights to roslin-init waits up to 1 s for its answer. !Clock and !CPUMon both read and rewrite `Choices/IconBar` without a lock. Each write is a rename, so the file is never half-written, but one program's change can be lost if both write at once.

### 7.4 Security

The gadgets run as the desktop user with no special privileges. They read world-readable kernel files and the heat guard's files in `/run`, with the bounded buffers listed above. Commands to soundd are fixed strings, except `level` followed by the slider's value. !CPUMon starts only the two fixed paths relative to its own directory. Sprites reach wimpd in unnamed shared memory, never through a file.

## 8. Verification

The suites are rows of `tests/suites.tab`. See [a row of the suites table](../key/K20-build-test.md#71-a-row-of-testssuitestab).

| Suite | Host limit | Box limit | Tags | What it checks |
|---|---|---|---|---|
| `clocktest` | 240 s | 400 s | quick | Formats, the minute's roll-over, month and year ends, ISO weeks, zones and summer time, the clock set forwards and back, the icon's pixels in three themes, the bar laid out again, Choices files, the second hand's angle, its rate and when it must not sweep, wake counts on the real clock, a Linux clock set |
| `cpumontest` | 120 s | 300 s | quick | History column heights against readings, bars for 4, 8 and 28 processors, the percentage, the live help sentences, Select opening and starting the Task Manager, Choices, themes, its own processor time below 0.2% of one processor |
| `perfmontest` | 120 s | 300 s | quick | The Performance window: each reader against its made-up file, the texts, wimpd's figures for each task with a slow one among them, the menu's choices kept, `--open`, its own cost, and the figures refused while the screen is locked |
| `lightstest` | 120 s | 240 s | | !Lights and roslin-init's lights over a made-up `/sys`: `get` and `set`, the panel held to one step, another user turned away, the sliders, the brightness keys, the keyboard lit and out after its delay, the levels kept in Choices, and a machine with no light |
| `batterytest` | 120 s | not run | | Icon colours by pixel counts, window texts, lamp states, the trend estimate, and the slider, Mute and Louder against soundd's `get` |

`tests/clocktest.cpp` drives !Clock with `ROSLIN_CLOCK_FAKE` for most of its cases, and requires that a clock set shows within 1000 ms. On Linux it also runs !Clock on the real clock. There it requires that !Clock wakes at most twice in 4 seconds of an unchanged minute, counted from the process's voluntary context switches, and that setting the system clock makes !Clock report the change. `tests/cpumontest.cpp` gives made-up `/proc` files. `tests/batterytest.cpp` writes a made-up record and `uevent` and starts its own wimpd and a soundd that plays into a file. Both !Clock's and !CPUMon's suites use the shared harness `tests/bar/bartest.h`, which reads Declaritive nodes through script messages, asks for help with &502, clicks icons and reads back wimpd's screen.

## 9. Known limitations

- !Clock has no alarms.
- A change of time zone in `Choices/Time` shows at !Clock's next wake, not at once.
- Clock-set detection works only on Linux. On the Mac a step shows at the next scheduled wake.
- The order of the icons on the bar depends on roslin-init's pauses between starts. The Wimp has no order of priority for icons.
- !Battery does not use the bar kit. It carries its own `json()`, `help()` and `env_or()`, uses fixed sprites, does not redraw on a theme change and has no Start with desktop entry.
- !Battery's sprite file is checked in. Its generator, `tools/mkbatterysprites.py`, is not run by the build and depends on a tool in BOX.
- !Battery's suite does not run in a box, and `tests/run-box.sh` does not stage !Battery.
- !Battery talks to soundd on its only thread, and each `get` can hold it for up to 500 ms.
- The icon's colour bands are by tenths (red at levels 0 and 1, amber at 2), while the window's painter uses percentages (red below 15%, amber below 25%).
- `sysfig::memory()` reads the same figures as the Task Manager's memory reading, in separate code.
- !Clock's face and calendar use Wimp colours 0, 4 and 7 and the accent, not the bar's theme colours.
- Bar pictures are sent as whole sprites each time they change.
- `Choices/IconBar` is rewritten by two programs without a lock.

## 10. Related documents

- [The high-level design](../01-high-level-design.md) and [its programs](../01-high-level-design.md#33-programs)
- [The glossary](../glossary.md)
- [wimpd](../key/K01-wimpd.md), in particular [the icon bar](../key/K01-wimpd.md#815-the-icon-bar)
- [The Wimp protocol](../key/K02-wimp-protocol.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [libriscos: the OS layer](../key/K04-libriscos-os.md)
- [The look](../key/K10-gfx-look.md), in particular [laying out the icon bar](../key/K10-gfx-look.md#810-laying-out-the-icon-bar)
- [roslin-init and the machine](../key/K12-init.md)
- [Declaritive](../key/K13-declaritive.md), in particular [theme changes](../key/K13-declaritive.md#814-theme-changes)
- [Sound](../key/K16-sound.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](M01-desktop-tasks.md)
- [Appearance and Display](M02-appearance-display.md)
- [Network settings and the Keyring](M03-network-keyring.md)
- [Music](M12-music.md)
