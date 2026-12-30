# M43 !FlickBook, a pad of pages that move

With !FlickBook a user draws a page, turns it, draws the next, and plays them. This chapter specifies stage 1 of the program: drawing, the pages, playing, and the book's file. The design, with the reasons for it and the stages to come, is `docs/FLICKBOOK.md`.

## 1. Purpose

Somebody who has read nothing makes a drawing that moves, within five minutes.

| Path | Content |
|---|---|
| `apps/flickbook/draw.hpp` | The pen, the rubber and the paint pot |
| `apps/flickbook/pen.hpp` | Every place that the pointer has been, from wimpd's trail |
| `apps/flickbook/pack.hpp` | A page packed and unpacked, and its small picture |
| `apps/flickbook/book.hpp` | The book, Undo and the file |
| `apps/flickbook/flickbook.cpp` | The window |

- A **page** is a drawing of 1280 by 720 pixels, its background, and how many turns it is held for.
- A **background** is a colour, with or without a drawing on it.
- A **turn** is the time that a page is shown for: a fifth, a tenth or a twentieth of a second.

## 2. Context

```mermaid
flowchart LR
    U["the pointer's trail"] --> D["the open page, not packed"]
    D -->|"the pen comes up"| P["the book: packed pages"]
    P <--> H["Undo: lists of pages"]
    P <--> F["a file, type &A95"]
    P --> W["the page, the strip and playing"]
```

The window is made with [Declaritive](../key/K13-declaritive.md).

## 3. Behaviour

1. While the pen is down, each move draws the line up to the pen, and only the part of the page that changed is drawn again. No other change is made until the pen is up.
2. When the pen comes up, the drawing is packed, and is not changed after that. Every change makes a new list of pages, which share the drawings they have in common. A step of Undo is one such list.
3. The page shown while playing is worked out from a clock.
4. A file is read a part at a time, and each part has a check sum. A page whose part is spoiled is left out, and the user is told its number. What was read of a damaged file is never saved over it.
5. A file is written beside the old one, and then takes its place.
6. While a book has changes that are not saved, a copy of it is written to `Choices/FlickBook.Recovery` once nothing has changed for five seconds, and at least each minute. If the application is stopped by a fault, its next start offers the copy, to open, to leave for later or to delete. A save, Discard and a quit that has asked remove it. The user's own file is written only by a save (`docs/UNSAVED.md`).

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M43-R01 | The line shall be drawn up to the pen within 10 ms of its move, as the middle of the times of a quick stroke. | |
| M43-R02 | A quick stroke shall be the same line as a slow one along the same path. | |
| M43-R03 | Paint shall leave no pale rim inside a line, and shall not go past it. | |
| M43-R04 | The last change shall always be one that can be undone. | |
| M43-R05 | Work that has not been saved shall not be lost without a question. | |
| M43-R06 | No file, however damaged, shall end the application or make it use memory beyond the limits. | HLD-R23 |
| M43-R07 | A book cut short shall open with the pages before the cut. | |
| M43-R08 | Each page shall be shown for its turns, at the speed chosen, in the book's order. | |
| M43-R09 | While !FlickBook has a book that is not saved, it shall keep a copy of it in Choices, and shall offer the copy after it has stopped without a proper end. | |

## 5. Tests

| Suite | What |
|---|---|
| `flickbook` | R03, R04, R06 and R07, with no window |
| `flickbook-window` | R01, R02, R05, R07 and R08, and each task of a user, by mouse and keyboard |
| `recover-flickbook` | R09: killed with unsaved work, and started again |

## 6. Limits

- 2,000 pages, and 256 MB of packed drawings. A change that would go past either is refused, with a message.
- A page is held for at most 99 turns.
- Undo has 200 steps and 64 MB. The oldest go first.
- A tablet's pen is treated as a mouse: how hard it is pressed is not known.
