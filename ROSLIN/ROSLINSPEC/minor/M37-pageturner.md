# M37 !PageTurner, a reader of electronic books

!PageTurner opens books in the EPUB form, versions 2 and 3, and shows them a page at a time. This chapter specifies its two programs and what passes between them. The design, with the reasons for it, is `docs/PAGETURNER.md`.

## 1. Purpose

A reader double-clicks a book and reads it: pages that fit the window, in a font and at a size of the reader's choosing, from the place where it was left. Books are kept on a shelf, by their covers.

A book is made by a stranger. The program that has the windows never reads any of it.

| Path | Content |
|---|---|
| `apps/pageturner/pageturner.cpp`, `apps/pageturner/Layout,a8b` | The application: its windows, and what is asked of the engine |
| `apps/pageturner/shelf.hpp` | What is kept in `Choices.PageTurner`, and a book's checksum |
| `apps/pageturner/pageturner-engine.cpp`, `apps/pageturner/canvas.hpp` | The engine's `main`, and its drawing with Skia |
| `../pageturner/src/zip.rs`, `book.rs`, `clean.rs` | The zip, the package and its contents, and a chapter made into plain HTML |
| `../pageturner/src/pages.rs`, `engine.rs`, `find.rs`, `wire.rs` | Pages, places, notes, links and selection; finding; the lines |
| `../roslin-html/src/strip.rs` | Where the lines of a laid-out page are, and its letters |

- The **engine** is one process for each open book.
- A **place** is a chapter's number and a count of the letters before it, spaces left out.
- A **key** is the checksum by which a book is known.

## 2. Context

```mermaid
flowchart LR
    R[the reader] --> A["!PageTurner, the desktop's user"]
    A -->|"the book's descriptor, and lines"| E["the engine, in a cell"]
    E -->|"a picture of the page, and lines"| A
    F["the font set, read-only"] --> E
    A --> C["Choices.PageTurner"]
    A -->|"an address, once the reader says yes"| B["the browser"]
```

The engine draws with [the renderer's](../key/K13-declaritive.md) Skia and lays out with `roslin-html`. The link is [ROSAPPS'](../key/K14-rosapps.md), and the cell is [the library's](M16-shared-libraries.md#31-cells).

## 3. Behaviour

### 3.1 Opening

1. The application opens the file, and takes its key: 64-bit FNV-1a of its length and of its first and last 64 KB.
2. If that book is open already, its window comes to the front. Seven books may be open at once.
3. It starts an engine, tells it the look and the place kept for that key, and sends it the descriptor.
4. The window opens when the engine says `open`. If it says `refused`, or ends, or ten seconds pass, there is no window, and a message says why.

### 3.2 The engine's cell

An empty root, with the font set at `/res/Fonts`, read-only, and nothing else of the system's; no network; 2 GB of memory and 64 descriptors at most; 1 MB for scraps. The descriptors it is given are the link's, the picture's and the book's.

### 3.3 Reading a book

The limits, and what is done with each part of a book, are in `docs/PAGETURNER.md` 5. In short: no length in a file is believed; no name in a file is used as the name of a file; a file that a page asks for is looked for in the zip and nowhere else; scripts, frames, forms' actions, sound, films and the book's own fonts are left out.

A book is refused as protected if its `META-INF` has `rights.xml`, `license.lcpl` or `sinf.xml`, if `encryption.xml` covers anything but fonts, or if the zip asks for a password.

### 3.4 Pages

A chapter is laid out as one strip, and cut between lines, never through one. A heading stays with what follows it, and one line of a paragraph is not left alone at the head or foot of a page. A picture is made to fit a page.

### 3.5 What is kept

| File in `Choices.PageTurner` | Content |
|---|---|
| `Shelf` | A line for each book, its fields between tabs: key, chapter, letter, thousandths read, when, path, title, author |
| `Marks.KEY` | A line for each bookmark: chapter, letter, the words there |
| `Covers.KEY` | Width and height, then red, green and blue. It is made from the engine's pixels, at most 240 by 360 |
| `Look` | The look of the page, and the night light: `night` 0 or 1, `warmth` 10 to 100, `whole` 0 or 1 |

Each is written beside its place and renamed over it.

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M37-R01 | No byte of a book shall be read, but for its checksum, by a process that is not in a cell without the network and without Home. | HLD-R23 |
| M37-R02 | No script in a book shall run. | |
| M37-R03 | A copy-protected book shall not be opened, and the reader shall be told that that is why. Nothing shall be tried on the protection. | |
| M37-R04 | No line of text shall be cut at the foot of a page. | |
| M37-R05 | The place, the bookmarks and what is found shall be the same place in the text at any size of window and of letters. | |
| M37-R06 | A book whose file is moved or renamed shall keep its place and its bookmarks. | |
| M37-R07 | A link out of a book shall be followed only when the reader has seen its address and agreed, and only if it is `http:`, `https:` or `mailto:`. | HLD-R23 |
| M37-R08 | An engine that fails shall close its own book, with a message, and nothing else. | |
| M37-R09 | The application shall take from the engine text to show, numbers in bounds, and pixels, and nothing that is run or used as a file's name. | HLD-R23 |
| M37-R10 | The clipboard shall have a book's text only when the reader has asked for a copy. | |
| M37-R11 | The night light shall shade the page's pixels by the arithmetic of `proto/wimpd_night.h`, and shall not move the reader's place. | |
| M37-R12 | A page shall have no night light of its own while the whole screen has one. | |
| M37-R13 | When the reader asks for the whole screen, the application shall ask the task "Display Manager" by `MSG_NIGHT_WANTED`, and shall say so if there is none. | [M02](M02-appearance-display.md) |

## 5. Tests

| Suite | What |
|---|---|
| `epub-engine` | The engine without a window (R02 to R05, R11): books of our own in both versions, zips that lie, protected books, 600 books with bytes changed at random |
| `pageturner` | The application, by its keys, clicks and wheel (R03, R05 to R08, R10 to R13) |
| `pageturner-cell` | The engine's cell looked at from outside, in a box (R01) |

`epubenginetest COUNT SEED` runs as many changed books as are wanted.

## 6. Limits

- Books of fixed pages are shown as running text, with a message that says so.
- Mathematics is shown as its letters in a row. Text is set from left to right, in lines across.
- There is no printing, and no notes of the reader's own.
- A Mac has no cells. The engine runs there for the tests, without one.

## 7. Related documents

- [ROSAPPS](../key/K14-rosapps.md), [Declaritive](../key/K13-declaritive.md), [shared libraries](M16-shared-libraries.md), [security](../02-security.md#61-what-reads-untrusted-files)
