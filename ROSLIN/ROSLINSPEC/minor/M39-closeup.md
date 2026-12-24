# M39 !CloseUp, the magnifier

!CloseUp enlarges a part of the screen, in its window or in a glass at the pointer. This chapter specifies the application. [wimpd](../key/K01-wimpd.md#8194-the-enlarged-part-of-the-screen) and [the presenter](../key/K11-presenter-display.md#51-the-layer-list) draw the enlarged picture. The design, with the reasons for it, is `docs/CLOSEUP.md`.

## 1. Purpose

A reader has a page with small text and wants to read a part of it. An artist wants to see single pixels.

| Path | Content |
|---|---|
| `apps/closeup/closeup.cpp` | The application: its two windows, its keys and its choices |
| `proto/wimpd_lens.h` | The sums: which part of the desktop is shown, and where |
| `wimpd/wimpd.cpp`, `wimpd/compose.cpp` | The lens, and its drawing on a screen with no GPU |
| `presenter/roslin-present.c` | Its drawing on a GPU |
| `apps/filer/filer.cpp` | Starts the application for the key |

- The **lens** is the part of the screen that is enlarged, and how.
- The **place** is the pixel of the desktop at its middle.

## 2. Context

```mermaid
flowchart LR
    U[the user] -->|"Ctrl-Alt-Z"| W[wimpd]
    W -->|"MSG_CLOSEUP, not running"| F[the Filer]
    F -->|starts| C["!CloseUp"]
    W -->|MSG_CLOSEUP| C
    C -->|"WD_LENS, WD_LENS_PICK"| W
    W -->|"a WL_LENS layer, and the place"| P[the presenter]
```

## 3. Behaviour

1. There are three ways. **Follow** shows what is round the pointer, or the caret when that moved last. **Hold** shows one place. **Glass** enlarges the page under the pointer, and the pixel under the pointer keeps its place.
2. The place does not move while the pointer is over the application's own window, and the glass is not shown there.
3. Follow and Hold use the window `main`, which has the picture and the controls. Glass uses `glass`, which has the controls alone. One is open at a time.
4. Area asks wimpd for a part that the user drags out. The enlargement is then the largest at which it fits in the window, and the way is Hold.
5. Dragging the picture, or a cursor key, moves the place and holds it.
6. SELECT on the picture shows the pixel's place and colour, when wimpd gives it.
7. Closing the window ends the program. A second copy asks the first to show its window, and ends.

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M39-R01 | With square pixels, every pixel of the enlarged picture shall be the screen's own at that place. | |
| M39-R02 | !CloseUp shall be given no pixels of the screen but the colour of one that the user pressed. | HLD-R33 |
| M39-R03 | Nothing shall be enlarged while the screen is locked. | HLD-R33 |
| M39-R04 | While no lens is open, there shall be no layer, no copy and no drawing for it. | |
| M39-R05 | The enlarged picture shall be drawn at most once a frame, and not at all while neither the place nor the part shown changes. | |

## 5. Files

`Home.Choices.CloseUp` has lines of "name value": `how`, `zoom`, `smooth`, `marker`, `window`, `glasswin`.

## 6. Verification

`closeuptest` compares the picture with the screen's own pixels, for wimpd's drawing, for the layer list and for `roslin-present` on software GL. It tests the ways, the keys, the wheel, the area, the lock screen, a private window, a second task and the frames drawn, and it drives the application by clicks and keys. `wirefuzz` sends the two requests with every kind of content.

## 7. Known limitations

- Text is enlarged from its pixels, and is not drawn again at the larger size (`docs/CLOSEUP.md` 4).
- The pointer is not enlarged.
- The caret is followed in a window's work area. It is not followed in a writable icon.
- !CloseUp's own window is blank where it is itself enlarged.
- In QEMU on a Mac, a page that the Mac draws is blank.
- No suite has a GPU layer, such as a film, under the lens.

## 8. Related documents

- `docs/CLOSEUP.md`, the design
- [wimpd](../key/K01-wimpd.md), [the Wimp protocol](../key/K02-wimp-protocol.md), [the presenter](../key/K11-presenter-display.md)
- [Security](../02-security.md)
