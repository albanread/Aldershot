# K13 Declaritive: declared windows

Declaritive is ROSLIN's widget library. A program describes a window in JSON, as a tree of containers and controls, and Declaritive lays the window out to the RISC OS Style Guide, makes ordinary Wimp icons for it, draws what icons cannot show, and turns each Wimp_Poll event into a named, high-level event such as a click on `ok` or a change of `volume` to 40. Declaritive is linked into every ROSLIN program, and it is reached both through a C API and through RISC OS's Declaritive SWIs. See also [the glossary entry](../glossary.md#d).

## 1. Purpose

Declaritive exists so that a desktop program can have a correct RISC OS window without placing icons by hand. It serves:

- ROSLIN's own desktop programs, such as `!Appearance`, `!Network`, `!Display`, `!Free`, `!Help`, `!Keyring`, `!Printers`, the Task Manager and the desktop gadgets;
- the ROSAPPS shell, whose document windows are Declaritive windows with an engine's page shown in a surface (see [ROSAPPS](K14-rosapps.md));
- language runtimes that build windows from scripts: Tcl, Lua, Lisp, Scheme, Smalltalk, BCPL and Mojo (see [the language runtimes](../minor/M08-languages.md));
- BBC BASIC programs and RISC OS C programs, which call the Declaritive SWIs (see [BBC BASIC](K15-bbc-basic.md) and [the SWI layer](K05-swi-layer.md)).

The same JSON gives the same window on BOX, where Declaritive is a RISC OS module, and on ROSLIN, where it is part of each program.

## 2. Scope and context

### 2.1 What the component covers

| File | Contents |
|---|---|
| `declaritive/declaritive.h` | The public C API: the `decl_*` calls, `decl_result`, the event kinds, the painter type and the script message numbers |
| `declaritive/decl_app.hpp` | A header-only C++ layer over the C API: `riscos::decl::app` (handlers by event name, the poll loop), `riscos::decl::window` (properties, models, links) and `riscos::decl::error` |
| `declaritive/decl_api.c` | The C API over `decl_wimp.c`, the poll mask and idle time, `decl_poll()`, and the script message handler |
| `declaritive/decl_wimp.c` | The Wimp half: tasks, windows, icons, layout passes, panes, surfaces, redraw, menus, events, save boxes, the clipboard, memory transfers, help, wheel scrolling and `ds_dispatch()` |
| `declaritive/decl_pic.cpp`, `declaritive/decl_pic.h` | Picture widgets: their translation into canvases, the painter registry, their drawing, clicks, properties and help |
| `declaritive/decl_tree.cpp`, `declaritive/decl_tree.h` | The tree widget, and the drag of its rows |
| `declaritive/decl_widget.cpp`, `decl_widget.h`, `decl_widget_impl.hpp` | The drawn controls' interface to `decl_wimp.c`: kept by node, translated from the spec, and what they share (docs/DECL-CONTROLS.md) |
| `declaritive/decl_tiles.cpp` | Tiles (`tiles`): buttons with a picture and a name, in rows |
| `declaritive/decl_richtext.cpp` | Rich text (`rich-text`): styles, marks, paragraphs, the caret and selection, undo, the clipboard |
| `declaritive/decl_code.cpp`, `declaritive/rope.h` | Source code (`code`): monospaced, on a rope, nothing laid out but what is shown |
| `declaritive/decl_document.cpp` | Documents (`document`): a page of Markdown to read, with its tables, pictures, links and places found |
| `declaritive/markdown.*`, `declaritive/mermaid.*` | Markdown read into blocks, and mermaid diagrams laid out, with nothing of the Wimp |
| `declaritive/decl_drawing.cpp` | Drawings (`drawing`): items with ids and tags, hit-testing, drags, damaged-area redraws |
| `declaritive/decl_gradient.cpp` | The strip of a gradient's stops (`gradient`) |
| `declaritive/decl_html.cpp`, `declaritive/html_skia.cpp` | The `html` control, linked only by the programs that use it |
| `declaritive/decl_3d.h`, `declaritive/decl_3d*` | The 3D view ([M36](../minor/M36-3d-view.md)) |
| `declaritive/decl_recover.hpp`, `declaritive/decl_keep.*`, `declaritive/decl_keeplist.*` | A copy of work that is not saved, offered back after a fault: for C++, for C, and for other languages (`docs/UNSAVED.md`) |
| `declaritive/decl_picker.c` | The ColourPicker dialogue, built as a Declaritive window |
| `declaritive/kernel.h` | The error block type `_kernel_oserror` for BOX's headers |
| `declaritive/examples/Tree,fd1` | A BBC BASIC example of the tree widget |

Declaritive's portable half is BOX's own code, compiled unchanged from BOX's Declaritive checkout: the JSON reader `json.c`, the spec reader `spec.c`, the layout `layout.c` and the links and models `links.c` in `module/c`, with the headers `decl.h`, `json.h`, `events.h` and `wimpside.h` in `module/h`. The build variable `DECL` names the checkout. These files define the node and window structures, the Style Guide sizes and the spec format. This document describes how ROSLIN uses them, and does not repeat their internals.

The Declaritive SWIs are answered in `libriscos/swix.c`, which belongs to [the SWI layer](K05-swi-layer.md). The ColourPicker's interface is declared in `libriscos/riscos_colourpicker.h`.

### 2.2 Context

```mermaid
flowchart TD
    Prog["ROSLIN program (C, C++)"]
    Lang["Tcl, Lua, Lisp, Mojo, BCPL"]
    Basic["BBC BASIC and RISC OS C programs"]
    Swix["libriscos/swix.c: Declaritive SWIs"]
    Api["decl_api.c: declaritive.h"]
    Wimp["decl_wimp.c: windows, icons, events"]
    Portable["BOX json.c, spec.c, layout.c"]
    Pic["decl_pic.cpp and decl_tree.cpp"]
    Picker["decl_picker.c: ColourPicker"]
    Lib["libriscos Wimp client"]
    Look["gfx look and Skia"]
    Rosapps["ROSAPPS engine link"]
    Wimpd["wimpd"]
    Prog --> Api
    Lang --> Api
    Basic --> Swix --> Api
    Api --> Wimp
    Picker --> Wimp
    Wimp --> Portable
    Wimp --> Pic
    Pic --> Look
    Wimp --> Lib
    Wimp --> Rosapps
    Lib --> Wimpd
```

Declaritive runs entirely inside the calling program's process. It has no server of its own. It talks to [wimpd](K01-wimpd.md) only through [the Wimp client](K03-libriscos-wimp.md), and it reads [the mirror](../glossary.md#m) for window outlines, modifier keys and the icon bar.

### 2.3 Terms

These terms appear throughout this document.

| Term | Meaning |
|---|---|
| [Wimp](../glossary.md#w) | The RISC OS window manager. On ROSLIN, wimpd plays its part. |
| [Task](../glossary.md#t) | A program that has registered with the Wimp. On ROSLIN, one process is one task. |
| Wimp_Poll | The call with which a task waits for its next event. The poll mask is a bit set of event reasons that the task does not want. Wimp_PollIdle is the same call with a time before which no [null event](../glossary.md#n) is delivered. |
| [Icon](../glossary.md#i) | A rectangle in a window that the Wimp draws and reports clicks in, such as a button or a writable field. |
| [Furniture](../glossary.md#f) | A window's title bar, scroll bars, close icon and size icon. |
| [Work area](../glossary.md#w) | The scrollable content of a window, whose size is its extent. |
| [OS unit](../glossary.md#o) | RISC OS's unit of screen distance, normally half a pixel. |
| cs | A centisecond, one hundredth of a second, RISC OS's unit of time. |
| SELECT, MENU, ADJUST | The left, middle and right mouse buttons. MENU always opens a menu. ADJUST usually does the reverse of SELECT or leaves a menu open. |
| Style Guide | The RISC OS Style Guide, Acorn's rules for the sizes and spacing of window parts. |
| Pane | A window that is kept attached to another window, its owner, such as a toolbar. |
| Surface | In Declaritive, a node shown as a child window that the program draws in or an engine fills. It differs from the shared-memory [surface](../glossary.md#s) of a Wimp window. |
| [Engine](../glossary.md#e) | A separate process that owns a document and draws its page into shared memory. |
| [Message](../glossary.md#m), [recorded message](../glossary.md#r) | Data sent between tasks through the Wimp. A recorded message comes back to its sender if no task acknowledges it. |
| [RAMFetch](../glossary.md#r) | The message pair Message_RAMFetch and Message_RAMTransmit, by which one task copies data straight into another's buffer. |
| [SWI](../glossary.md#s) | A RISC OS system call, made with registers R0 to R9. |
| [Sprite](../glossary.md#s) | A RISC OS bitmap image with a name. |
| [Poll word](../glossary.md#p) | A word in a task's memory whose becoming non-zero wakes the task from Wimp_Poll. |
| [BOX](../glossary.md#b) | The sister project from which Declaritive's portable code and its spec format come. |

## 3. Responsibilities

Declaritive:

1. reads a window spec (the JSON description of a window) into a tree of nodes, after it has translated ROSLIN's own node types into nodes that BOX's reader knows;
2. lays the window out with BOX's layout, measuring text with libriscos;
3. makes one Wimp window for each Declaritive window, and one icon for each visible part of each node, with fixed flags and validation strings;
4. moves the icons when a new layout wants the same set, and remakes them when it does not;
5. draws, in the window's redraw, what icons cannot show: slider and progress fills, colour swatches, canvas commands, scroll bars inside lists, card grounds, picture widgets and tree rows;
6. turns each Wimp_Poll event into one `decl_result`, and gives the poll mask and idle time to poll with next;
7. keeps each node's run-time properties, settable and readable by node id;
8. places panes (toolbars and side panes) against their owner window;
9. shows surfaces as nested child windows that the program draws in or that an engine's page fills;
10. opens window menus, icon bar menus, pop-up menus and dialogue submenus;
11. runs save boxes by the RISC OS data transfer protocol, by file or by memory;
12. receives dropped files and other tasks' saves, and runs the clipboard;
13. answers interactive help requests from the help text in the spec;
14. carries out press, get and set requests sent by other tasks as script messages;
15. scrolls the innermost scrolling view under the pointer for the mouse wheel and for keys;
16. provides the ColourPicker dialogue to every program;
17. measures and lays out every window again when the theme changes;
18. carries out a window's links and models (BOX's `links.c`): sets, presses and reports that the spec declares between its nodes, and named values that several nodes show.

## 4. Requirements

- **K13-R01** Declaritive shall make every window, icon and drawing of a declared window in the calling program's own process, through libriscos (HLD-R08).
- **K13-R02** Declaritive shall read a spec with BOX's unchanged `json.c`, `spec.c` and `layout.c`, so that one spec gives the same layout on BOX and on ROSLIN.
- **K13-R03** Each `decl_*` call shall return either NULL or an error block whose number is `0xC0380` plus a reason code.
- **K13-R04** `decl_create()` shall fail with error `0xC0383` when the process has not started Declaritive as a Wimp task.
- **K13-R05** A spec that the reader rejects shall give error `0xC0382` with the reader's message, and shall leave no Wimp window or icon behind.
- **K13-R06** `decl_dispatch()` shall give `DECL_EV_NOTOURS` for every event that does not concern one of Declaritive's windows, menus, transfers or messages.
- **K13-R07** Every event that `decl_dispatch()` gives shall carry the poll mask and the idle time that Declaritive needs for its next poll.
- **K13-R08** A relayout that wants the same icons in the same roles shall move and resize the existing icons rather than delete and recreate them.
- **K13-R09** The Declaritive SWIs `0xC0380` to `0xC038C` shall be veneers over the `decl_*` calls and shall hold no window state of their own (HLD-R14).
- **K13-R10** On Linux, Declaritive_Dispatch shall return its block and its three strings in memory below 2 GB (HLD-R15) whenever the process can map memory there. It shall give the strings as whole pointers in R2-R4 always. A block word that cannot hold its string's address shall be 0, never a truncated address.
- **K13-R10a** A 64-bit program or language binding shall take the event's strings from R2-R4, never from the block's words 2-4.
- **K13-R11** A script message `0x53D10` shall be answered with a reply `0x53D11` whose `your_ref` is the request's `my_ref`.
- **K13-R12** Declaritive shall refuse incoming data by memory once its buffer reaches 256 MB.
- **K13-R13** Declaritive shall trust a sender's size estimate for its first buffer only when the estimate is above 0 and below 16 MB.
- **K13-R14** On the scrap-file path, Declaritive shall read and remove only the scrap file that it named itself, never a path named in the incoming message.
- **K13-R15** A save box shall refuse a save to a name that holds no `/`, `.` or `:`, unless the window allows a leaf name.
- **K13-R16** A wheel event that comes less than 40 cs after the previous one shall scroll only the view that the gesture already scrolls.
- **K13-R17** A surface bound to an engine shall show the engine's page, and the engine shall keep its document while the program keeps the window (HLD-R17).
- **K13-R18** Declaritive shall lay out every window again when it receives the theme-changed message `0x53D00`.
- **K13-R19** A help reply shall carry at most 235 characters of text.
- **K13-R20** Deleting a window shall clear every reference to it held by a save, a paste, a menu, a drag, the input focus or the ColourPicker.
- **K13-R21** The ColourPicker shall be usable by any Wimp task, including one that did not call `decl_initialise()`.
- **K13-R22** Every Declaritive test suite shall be named in `tests/suites.tab` (HLD-R28).
- **K13-R82** A link shall fire when its trigger takes a new value, whether by the user, `decl_set()`, `decl_patch()`, a press or another link, and not when a property is set to the value it has.
- **K13-R83** In one chain each link shall fire at most once, and a chain shall stop eight links deep; the call that started it shall then return error `0xC038A`, "links too deep at ID".
- **K13-R25** An event that a link makes shall reach the program after the event that started the chain, with `DECL_RF_LINKED` set.
- **K13-R26** A change by the user of a node bound to a model shall give one `DECL_EV_MODEL` event in place of the node's change event, and every other node bound to the model shall show the new value.
- **K13-R27** `decl_set_ex()` with `DECL_SET_QUIET` shall fire no link.
- **K13-R28** Deleting a window shall drop the events its links have queued.
- **K13-R29** The node types `rich-text`, `code` and `drawing` shall be drawn controls in a surface's child window, as the tree is, meeting `docs/DECL-CONTROLS.md` DC-R10 to R20, DC-R30 to R37 and DC-R50 to R56; the tree shall meet DC-R01 to R07.
- **K13-R30** An event about a part of a node (a tree's row moved, opened, closed or sorted by; a drawing's item dragged; a selection in rich text) shall carry `DECL_RF_PART`, and links and models shall not take it as the node's value (DC-R08).
- **K13-R31** A Set and a link's Set shall compare a property's whole value before and after, however long, and an event's value shall be given whole (a rich text's text).
- **K13-R32** Every press of `rich-text` and `drawing` shall also be a Set of `do`, and a Set's copy or paste shall reach the clipboard as a key's would.
- **K13-R33** Where a surface's spec says `"wheel": true`, the wheel over that surface shall be given to the program as a pointer event of the surface's, whose value is `wheel LX LY` (LX lines across and LY up, as Declaritive counts them) and whose place is the pointer's in the surface, and nothing shall be scrolled. The Wimp's own scroll bars shall still scroll the window, and a surface without the key shall behave as before.
- **K13-R34** A `properties` pane shall cut nothing at any width it can have and in any desktop font: labels and values wrap, buttons flow, and one item wider than the pane's first width is shortened with its whole text in its help (`docs/PANES.md`; SPEC.md, "Properties panes").
- **K13-R35** A `properties` pane at a window's side shall have a vertical scroll bar, with a size icon that sets its width, when its rows are taller than it and not else. Its outer edge shall be dragged for its width, and its inner edge, which takes the room from a resizable window, or covers more of one it is folded in over; the pointer shall be `ptr_autoscrh` over each. Each new width shall be a change event `ID.width` with `DECL_RF_PART`, and `width` shall be readable and settable, `0` being the font's own.
- **K13-R36** Where a surface names a `painter`, what it shows shall be drawn by the function that the program registered for that name, in each redraw of the surface and at no other time, with the box of the whole surface and the surface's id. `redraw` shall have all of it, or the part named, drawn again.
- **K13-R37** `decl_load` shall make a window from a file of layouts (type Glazier, &A8B), named in RISC OS or Linux form, with or without its type's suffix. The file shall hold one window's spec, or several in `{"windows": [...]}`, of which the caller names one by its id; with none named, the only or the first is made. If the file cannot be read, is not JSON or has no such window, then nothing shall be made, and the error shall name the file and what is wrong, with a JSON fault's line and column. A name that begins with `<Name$Dir>.` while `Name$Dir` is not set shall be taken from the directory of the program's own file.
- **K13-R38** A text or heading with `"wrap": true` shall have as many lines as its words take at the width its container gives it, and what follows it shall be placed below them at every width of the window, when the window opens included.
- **K13-R39** Rows with `"columns": "shared"` in one container shall have the same columns: each as wide as its widest cell in any of those rows, and the room left over shared by the greatest weight in each.
- **K13-R40** A row with a label in a form shall have its label in the form's first column and its children in the second.
- **K13-R41** A table's column with a `width` shall have that width, or its title's if that is wider, and a cell that does not fit shall end in `...`. The room left over shall go to the columns with a `grow`, else to the last.
- **K13-R42** A spec that uses none of `wrap`, `chars`, a column's `width`, `grow` and `align`, `"columns": "shared"`, a row's `label` and a badge's `label` with its `text` shall be laid out as before they were added.
- **K13-R43** When a window names a picture that begins `rs_` and the Wimp's pool has none of that name, Declaritive shall load its own set, `Resources:$.Resources.Declaritive.ToolsV`.
- **K13-R44** A menu item's event shall have the name in its `event`, or else its id.
- **K13-R45** When a save box that was opened by `decl_open()` with flag bit 2 closes, the caret shall go back to where it was before, if it is still in the box.
- **K13-R46** A surface, a tree, a rich text and a drawing in a window's pane shall be drawn and worked as they are in the window itself, and their events shall be the window's. A key that they do not use shall be the window's too.
- **K13-R47** In a window made in design mode (`decl_create`'s flag 2) no control shall act, take the caret or change, and each click shall be given to the program as a pointer event named `design` with its place on the screen.
- **K13-R48** `decl_design_at` shall say, for a point of the screen, the innermost node there by its path in the spec, and where a thing let go there would go: in which layout, before which child, or beside which node.
- **K13-R49** When a window that its close icon closed is opened again by the program, the caret shall go back to where it was in it. Setting `focus` to 1 on a field, a surface or a drawn control shall give it the caret.
- **K13-R50** `decl_design_mark` shall frame each node whose path it is given, up to eight.
- **K13-R51** `decl_design_cut` shall name each control whose words do not fit in the window at its size, with the words, and shall say if the window scrolls. What the user puts in a field, a list or a table is not looked at.
- **K13-R52** A table's Get `cell:ROW,COLUMN` shall be the text of that cell, both counted from 0.
- **K13-R53** The groups of a properties pane with `"columns": "shared"` shall have one column of labels and one of option buttons.
- **K13-R54** Setting `focus` to 1 on an open window (the id `""`) shall give the caret to the first field or rich text in it that can be typed in, its work area's before its panes', or else to the window itself. `field` shall do so only if there is such a node. A window that has the caret shall keep it where it is, and `focus` read from a window shall say whether it has it.
- **K13-R55** A window opened with flag bit 3 shall leave the caret where it is.
- **K13-R56** A save box shall show the picture that the Filer has for its file type: `file_xxx` when the Wimp's pool has none for the type as the box is made.
- **K13-R57** Tabs with `"wrap": true` that do not fit their width shall go to as many rows as they take, and if none has a `content` in the spec there shall be no page under them. An empty one is a page.
- **K13-R58** Get `at:X,Y` of tabs shall be the value of the tab at that place of the screen, or empty.
- **K13-R73** Get `value` of an `input` or a `textarea` shall be the whole text, however long it is.
- **K13-R74** The text that Get gives shall be a copy: a program may hand it to Set, for the same control or for another, and Set shall store it whole.
- **K13-R75** If a program sets the `value` of an `input` to more than the 255 characters that a field holds, then the field shall have the first 255 of them.
- **K13-R76** A pane that goes in over its window shall take that much of the window, and the body shall be arranged in what is left, so that no part of the body is under the pane. That is a foot pane where the screen has no room for it under the window, and a side pane where it has none beside the window. If the body could not then be as high as it must be, the foot pane shall give way: it shall not be shown until there is room. Side panes that would leave the body less than its least width shall lie over it. The pane's height is taken off once: a surface with an `extent` ends where the body ends.
- **K13-R77** A window that can be resized, or that has a foot pane, shall be wholly on the screen, with its title bar, its scroll bars and its size icon, when the program opens it, when the program sets its `size`, after the screen's mode has changed, and after a change of theme whose taller furniture leaves no room for the foot pane that was under it, or takes its title off the top. At a change of theme a window that the user or the program has put too low for its foot pane, so that the pane is in over it, shall stay where it is. That is judged by where the window was put, not by where the pane is when the theme's message comes: the new furniture is on the screen before the message, and the pane may have been placed by it since. One that can be resized shall be made narrower and shorter if the screen is smaller than it, though never less than its least size, and then it shall be moved. A window with a foot pane shall be far enough above the icon bar for the pane to go under it, and shorter for that, while the window can be that short. Where the user then drags a window is the user's: it may go over the icon bar or off the screen's side, as any window may.
- **K13-R79** Set of a window's `grow` to `DH` shall move the foot of a window that is open and can be resized `DH` OS units down, or up if `DH` is below 0, and leave its top: no lower than the icon bar, and never shorter than the window can be. Get of a window's `box` shall give its visible area on the screen as `X0 Y0 X1 Y1`, or the empty text while it is closed. Set of a tool button's `sprite` shall show the new picture at once.
- **K13-R78** Get of a node's `onscreen` shall give where the node is on the screen, as `X0 Y0 X1 Y1` in OS units, whether that part of its window is seen or not, and the empty text while the node is not shown. A list's, a tree's and a drawn control's box has its scroll bars inside it. It is for a test that tells whether a control is wholly in its window.
- **K13-R59** A `tiles` node shall be as docs/DECL-CONTROLS.md section 4 has it (DC-R60 to DC-R66).
- **K13-R60** A toolbar whose text or tabs wrap shall be as high as they are at the window's width, and what is under it shall begin below it, when the window is resized too.
- **K13-R61** A `document` node shall be as docs/DECL-CONTROLS.md section 11 has it (DC-R101 to DC-R109).
- **K13-R62** A `gradient` node shall be as docs/DECL-CONTROLS.md section 12 has it (DC-R110 to DC-R114).
- **K13-R63** A `row` with a label, as one of a properties pane's rows, shall be one control: its label in the column of labels, and its children beside it on one line. A slider shall take the room that a field beside it leaves. Rows set again with the same ids there shall keep the slider and the field, and the field being typed in its text.
- **K13-R64** A slider shall follow the pointer from the press that begins its drag. The Wimp's own drag event, which comes after that press and has its place, shall not move it back.
- **K13-R65** A tree or a drawn control that is not shown shall not take a key. A key that comes for its window shall be the window's, as one the control does not use: a key typed as the control was hidden comes for that window still, and must not be lost to what cannot be seen. In a window that is closed, nothing shall take it.
- **K13-R66** A `size-grip` node shall be as docs/DECL-CONTROLS.md section 13 has it (DC-R119 to DC-R122): a resizable window with `toggleSize` shall have no scroll bar across and no size icon, and a drag with Select on a size-grip shall resize its window as the size icon's drag did.
- **K13-R67** A `code` node with `"syntax": "markdown"` and without `indents` shall have Markdown's keys as docs/DECL-CONTROLS.md has them: Return in a list item begins the next item with its mark, and ends the list in an item with nothing in it (DC-R123); Tab, Shift-Tab and Return in a table's rows go from cell to cell and from row to row, add a row in the last cell, never break a row, and leave the table from a last row with nothing in it (DC-R124); Tab and Shift-Tab in a diagram's fence go from one box's words to the next's (DC-R126). In a fence, with no syntax, and with Ctrl-Tab, they shall be as they always were.
- **K13-R68** A `code` node's Set `replace` shall take `"select": "FROM TO"`, what is selected after the change in the text as it then is, and Undo and Redo shall keep it (DC-R125).
- **K13-R69** A `code` node with `"offerEvents": true` shall say `EVENT.chosen` when Up or Down changes the item chosen in its list at the caret (the index in the number, the item's text in the value), and the same with -1 when Escape or a click outside the list closes it; without it, as before (DC-R153).
- **K13-R70** The shared completion (`apps/ideshell/complete.hpp`, [section 5.8](#58-completion-over-the-code-control)) shall drop an answer whose question is no longer the one asked, show an answer's items in the order given without filtering them again, and put an item in, with every change it brings, as one change of the text that one Undo takes back.
- **K13-R71** The clipboard shall go through libriscos's `riscos_clip.h`: a window's `clipboard` (RISC OS Latin-1) and a drawn control's copy (UTF-8) shall each be offered as UTF8, Text, HTML and, when it holds a tab, CSV, each made correctly from it; a window's `paste` shall give RISC OS Latin-1, a drawn control's UTF-8, whatever the holder gave (`docs/CLIPBOARD.md` CB-R2, CB-R3).
- **K13-R72** A window's `pastetypes` shall make its next `paste` ask for those types, best first, and the paste event shall give the data whole, its length as the number and its type as `x`.
- **K13-R84** Where a surface's spec says `"f12": true`, F12 alone or with Shift or Ctrl shall be given to the program as a key event of the surface's, and shall not be passed on by Declaritive.
- **K13-R80** Where a surface's spec says `"drops": "text"`, Message_Dragging with text over it shall be claimed, and the text shall be its `drop` event, in UTF-8 when the sender has it. A surface's `dropped` shall be the place of the last drop event's data on it as `X Y`, in a press's units, or empty (`docs/DECL-CONTROLS.md` DC-R166).
- **K13-R81** Where a surface's spec says `"history": true`, Ctrl-Shift-V shall be passed on with `wimp_process_key()` and shall not be a key event (DC-R167).

## 5. Interfaces provided

### 5.1 The C API

`declaritive/declaritive.h` declares the calls below. Each returns NULL on success or a pointer to an error block (see [errors](#10-errors-and-failure)). A handle is Declaritive's own window number, which counts up from 1 and is not a Wimp window handle.

| Call | What it does |
|---|---|
| `decl_initialise(flags, name, *task)` | Calls `wimp_initialise()` with `name`, or `"Declaritive"` when `name` is NULL, and starts Declaritive for the task. `flags` is ignored. |
| `decl_closedown()` | Deletes the task's windows, icon bar icons and menus, then calls `wimp_close_down()`. |
| `decl_create(flags, spec, *handle, *wimp)` | Makes a window from a spec and gives its handle and its Wimp window handle. It opens the window centred when the spec says `open: true`, unless `flags` bit 0 is set. Bit 1 makes the window in design mode, for a layout editor: clicks in it are `design` pointer events and do nothing else. |
| `decl_load(flags, file, id, *handle, *wimp)` | Makes a window from a file of layouts, as `!Glazier` makes them. `file` is a RISC OS name or a Linux one. `id` names the window wanted; NULL or `""` is the file's only or first. |
| `decl_load_spec(file, id, *spec)` | Gives that window's spec as text, for `decl_update()` and `decl_validate()`. |
| `decl_delete(handle)` | Deletes a window, its panes, its surfaces and its icon bar icon. |
| `decl_open(handle, flags)` | Opens a window. Bit 0 centres it. Bit 1 opens it at the pointer. Bit 2 asks for it as a menu, which on ROSLIN opens it at the pointer with the caret in a save box's name field. Bit 3 leaves the caret where it is: without it, a window that was not open and has a field takes the caret there. |
| `decl_close(handle)` | Closes a window and its panes and surfaces. |
| `decl_dispatch(ev, *out)` | Takes every event from `wimp_poll()` and gives back a result (see [section 5.2](#52-the-result)). |
| `decl_paint(ev)` | Answers a redraw and does nothing else: no event is made, and a result in hand stays good. It returns 0 if the window is not Declaritive's. It is for `wimp_draw_due()` |
| `decl_poll(*raw, *out)` | Polls with the mask and idle time that the last dispatch asked for, then dispatches. `raw` receives the event as it came. |
| `decl_set(handle, id, prop, value)` | Sets a property of a node, a menu item or the window. The id `""` means the window. A node's `text` or `label` set to what it is already does nothing: no layout and no redraw. |
| `decl_get(handle, id, prop, *value, *num)` | Reads a property as text and as a number. On an error it gives `""` and 0. |
| `decl_patch(handle, json)` | Sets many properties at once from an object of the form `{id: {prop: value}}`. |
| `decl_update(handle, spec)` | Replaces the window's body, menu and tick from a new spec, and keeps the new spec text. |
| `decl_validate(spec)` | Reads a spec and reports whether it is valid, without making a window. |
| `decl_handles(handle, id, *wimp, *icon)` | Gives the Wimp window (the pane's, for a node in a pane) and the first control icon of a node: the second icon when the node has a label. For a surface it gives the surface's child window. With the id `""` it gives the window and icon -1. |
| `decl_press(handle, id, value, *out)` | Does what a user's click on a node or menu item would do, at once, and gives the event it makes. |
| `decl_find_window(name, *handle)` | Finds a window by its spec id, or by a decimal handle. When several windows share an id, the lowest handle wins. |
| `decl_menu_over(*handle, id, max)` | Gives the item of this task's open menu that the pointer is over, the one lit at the deepest level, named as a choice of it would be (`DECL_EV_MENU`'s name), and the window whose menu it is. Returns 0 if no menu of the task's is open, nothing in it is lit, or it is a drop-down's. |
| `decl_register_painter(name, fn, ctx)` | Registers a painter for picture widgets and surfaces (see [section 5.5](#55-picture-painters)). |
| `decl_set_ex(handle, id, prop, value, flags)` | `decl_set()`, with `DECL_SET_QUIET` in `flags` to fire no link. `decl_set()` is `decl_set_ex()` with 0. |
| `decl_model_set(handle, name, value, flags)` | Sets a model: every node bound to it shows the value, its links fire, and the program has a `DECL_EV_MODEL` event unless `flags` has `DECL_SET_QUIET`. A handle of 0 names the task's first window, for `task.` models. |
| `decl_model_get(handle, name, *value)` | Reads a model's value. |
| `decl_links(handle, *text)` | The window's models and links, a line each, with how often each link has fired. |
| `decl_design_at(handle, x, y, *spot)` | Design mode: the node at a place on the screen, and where a new one would go. |
| `decl_design_mark(handle, path, *bar)` | Design mode: frames the node at a path, or at several, and shows a spot's bar. |
| `decl_design_cut(handle, out, max)` | Lists the words of any window that do not fit at its size. |
| `decl_clip()` | Gives the task's clipboard, an `ro_clip` (see [section 8.8](#88-data-arriving)). |
| `decl_document_pictures(read)` | Gives the `document` control a reader for pictures other than PNG. |

`declaritive/decl_3d.h` declares the calls of the 3D view, `decl_3d_*` ([M36](../minor/M36-3d-view.md)). `declaritive/decl_recover.hpp` (C++) and `declaritive/decl_keep.h` (C) are for programs that keep a copy of work that is not saved, and offer it back after a fault (`docs/UNSAVED.md`).

### 5.2 The result

`decl_result` is what the program receives from each dispatch.

| Field | Meaning |
|---|---|
| `kind` | The event kind (table below) |
| `window` | The Declaritive handle of the window |
| `name` | The event's name: the node's `event` key if it has one, otherwise the default name of the kind |
| `id` | The node's id |
| `value` | The event's text: a button's text, `1` or `0`, the option chosen, the text typed, a path, or the data itself |
| `number` | A number: the buttons, the index chosen, the value, a file type or a length |
| `x`, `y` | Coordinates, or for a drop, the length and the drop's sort |
| `mask` | The Wimp_Poll mask to poll with next |
| `idle_ms` | When the mask allows null events, the time to wait for one, in milliseconds; 0 means do not wait |
| `flags` | `DECL_RF_LINKED` (1): the event was made by a link. `DECL_RF_PART` (2): it is about a part of the node, such as a row opened or an item moved, and not its value |

The strings are valid until the next Declaritive call.

| Kind | Number | Default name | Meaning |
|---|---|---|---|
| `DECL_EV_NOTOURS` | -1 | | The event is the program's own |
| `DECL_EV_NONE` | 0 | | Declaritive handled the event, and there is nothing for the program |
| `DECL_EV_CLICK` | 1 | `click` | A button, link, image, tile or list row was activated |
| `DECL_EV_CHANGE` | 2 | `change` | A control's value changed |
| `DECL_EV_SUBMIT` | 3 | `submit` | Return was pressed in a field |
| `DECL_EV_MENU` | 4 | the item's id | A menu item was chosen |
| `DECL_EV_CLOSE` | 5 | `close` | The window's close icon was clicked |
| `DECL_EV_ICONBAR` | 6 | the spec's icon bar event name | The icon bar icon was clicked with SELECT or ADJUST. The value is `select` or `adjust`, and the number is the buttons. |
| `DECL_EV_QUIT` | 7 | `quit` | Message_Quit arrived, or a menu item with id `quit` was chosen |
| `DECL_EV_DROP` | 8 | `drop` | A file or another task's data arrived |
| `DECL_EV_TICK` | 9 | `tick` | The window's tick fell due. The value and the number are the monotonic time in centiseconds. |
| `DECL_EV_KEY` | 10 | `key` | A key in a window that takes keys, or in a surface. The number is the key code. |
| `DECL_EV_CANVAS` | 11 | `canvas` | A click on a canvas |
| `DECL_EV_POINTER` | 12 | `pointer` | Pointer activity in a surface |
| `DECL_EV_RESIZE` | 13 | `resize` | A surface changed size |
| `DECL_EV_SAVE` | 14 | the save box's event name | A save box's save is to be written |
| `DECL_EV_PASTE` | 15 | `paste` | Pasted text has arrived. The number is its length. |
| `DECL_EV_MODEL` | 16 | the model's name | A model changed. The id is its name and the value its new value. |
| `DECL_EV_FRAME` | 17 | `start`, `draw` or `stopped` | A 3D view that was opened with no functions is to be set up or drawn, or has stopped (`declaritive/decl_3d.h`) |

### 5.3 The Declaritive SWIs

`libriscos/swix.c` answers sixteen SWIs for BBC BASIC and RISC OS C programs. Each calls one `decl_*` function. The SWI layer specification describes [the dispatch block](K05-swi-layer.md#74-the-declaritive_dispatch-block).

| SWI | Number | Registers in | Registers out |
|---|---|---|---|
| Declaritive_Initialise | `0xC0380` | R0 flags, R1 name | R0 task, R1 0, R2 poll word 0 |
| Declaritive_CloseDown | `0xC0381` | | |
| Declaritive_Create | `0xC0382` | R0 flags, R1 spec | R0 handle, R1 Wimp window |
| Declaritive_Delete | `0xC0383` | R0 handle | |
| Declaritive_Open | `0xC0384` | R0 handle, R1 flags | |
| Declaritive_Close | `0xC0385` | R0 handle | |
| Declaritive_Dispatch | `0xC0386` | R0 reason, R1 block | R0 kind, R1 block, R2 name, R3 id, R4 value, R5 number, R6 window, R7 mask, R8 when to poll again |
| Declaritive_Set | `0xC0387` | R0 handle, R1 id, R2 property, R3 value | |
| Declaritive_Get | `0xC0388` | R0 handle, R1 id, R2 property | R0 value, R1 number |
| Declaritive_Update | `0xC0389` | R0 handle, R1 spec | |
| Declaritive_Patch | `0xC038A` | R0 handle, R1 patch | |
| Declaritive_Validate | `0xC038B` | R0 spec | |
| Declaritive_Handles | `0xC038C` | R0 handle, R1 id | R0 Wimp window, R1 icon |
| Declaritive_ModelSet | `0xC0390` | R0 handle, R1 model, R2 value, R3 flags (bit 0: no model event) | |
| Declaritive_ModelGet | `0xC0391` | R0 handle, R1 model | R0 value |
| Declaritive_Load | `0xC0392` | R0 flags, R1 file, R2 window's id (0 or empty: the only or first) | R0 handle, R1 Wimp window |

Declaritive_Dispatch dispatches the event that the last Wimp_Poll kept, with its reason replaced by R0. Its block is eleven 32-bit words: kind, window, the addresses of name, id and value, number, x, y, mask, the time to poll again, and the flags (bit 0: made by a link). The time is a monotonic time in centiseconds with bit 0 set, or 0 when the program should call Wimp_Poll rather than Wimp_PollIdle. The three strings follow the block in the same allocation, below 2 GB.

The block's words 2-4 are for a 32-bit-clean program (HLD-R15) and for BBC BASIC, whose addresses are its own. R2-R4 give the same strings as whole 64-bit pointers. Every 64-bit caller reads them there: the C header's `dk_poll`, and through it the Dylan binding, and the Lua, Python and Mojo bindings. The low ring is mapped at 1 GB, or at the next free 256 MB step below 2 GB. When nothing below 2 GB can be mapped (the Mac host), the ring is on the heap and the block's words 2-4 are 0 (K13-R10).

[Mojo](../minor/M09-dev-tools.md) has its own SWI table in `apps/mojo/mojo_os.c`, which also answers Declaritive_Find (`0xC038E`).

### 5.4 The spec format

A spec is a JSON object of type `window`. Its main keys are `title`, `body` (the node tree), `menu` or `menuBar`, `iconbar`, the panes `toolbar`, `left`, `right` and `bottom`, `tick` (in centiseconds), `resizable`, `closable`, `keys`, `open`, `width`, `height` and `padding`. A spec of type `save-as` makes a save box.

BOX's reader knows these node types:

- containers: `stack`, `row`, `grid`, `form`, `card`, `toolbar`, `tabs`, `properties`, `cards`;
- furniture: `divider`, `spacer`, `text`, `heading`, `link`, `badge`, `image`;
- controls: `button`, `checkbox` (also `switch` and `option`), `radio-group`, `input`, `number-input`, `slider`, `progress`, `select`, `list-box`, `textarea`, `table`, `tool-button`, `colour`, `tile`;
- drawn areas: `canvas` and `surface`.

ROSLIN adds node types of its own, which are translated before BOX's reader sees the spec (see [section 8.1](#81-creating-a-window)):

- the picture widgets `picture`, `picture-card`, `picture-grid`, `sections`, `swatches`, `lamp`, `icon-button` and `parts-bar`;
- `fold`, a heading that shows or hides its content;
- `view3d`, a surface that the program draws in with OpenGL ES 3.0 or fills with a scene ([M36](../minor/M36-3d-view.md));
- `sprite-row`, a row of a sprite, a text and further children;
- `tree`, a tree of rows with columns;
- the drawn controls `rich-text`, `code`, `document`, `drawing`, `tiles`, `gradient` and `size-grip` (`docs/DECL-CONTROLS.md`), and `html`, in a program that links it.

ROSLIN also reads these extra keys:

| Key | On | Meaning |
|---|---|---|
| `fit` | window | The window is as tall as its contents and has no size icon |
| `scrollbar: false` | window | The window has no vertical scroll bar |
| `toggleSize: true` | window | The toggle-size icon, and the screen for the window's extent. No scroll bar across and no size icon: a `size-grip` in what it shows is its size icon |
| `minWidth: n` | window | The least width, in OS units, that the window can be given, though its toolbar or foot pane is wider and is then cut off at the window's edge. For a program that hides some of its buttons in a narrow window: it hears of the new size only after the window has it |
| `plain: true` | window | The work area filled with its colour alone, without the theme's tile: extra flags bit 0 |
| `large: true` | window | Large type, for a box that asks for a hardware key's PIN |
| `menuTitle` | window | The title of the window's menu |
| `scrolls` | surface | The surface's page scrolls with the window |
| `across` | surface | With `scrolls`, `false` leaves out the window's scroll bar across, for a page always as wide as the window (!Terminal's) |
| `fixed` | surface | The surface stays in place while the window scrolls |
| `input: "keys"` | surface | A bound surface passes only keys and the pointer to its engine |
| `input: "none"` | surface | A bound surface passes nothing to its engine, and its pointer events give `dclick X,Y` for a double click: the program speaks to the engine itself (!NZap, one engine for many views) |
| `painter: NAME` | surface | The program draws it, with the function it registered for the name ([section 5.5](#55-picture-painters), K13-R36) |
| `wheel: true` | surface | The wheel over the surface is the program's own: a pointer event `wheel LX LY` at the pointer's place, and nothing scrolled (K13-R33) |
| `f12: true` | surface | F12, alone or with Shift or Ctrl, is a key event of the surface's (K13-R84) |
| `drops: "text"` | surface | Text dragged over the surface is claimed, and is a drop event (K13-R80) |
| `history: true` | surface | Ctrl-Shift-V is passed on, for the clipboard's history (K13-R81) |
| `samples: N` | view3d | Samples a pixel for smooth edges, 0 to 8; 4 if it is not given ([M36](../minor/M36-3d-view.md)) |
| `ground: "#RRGGBB"` | card or group with an id | The colour drawn behind the card |

`docs/ui/WIDGETS.md` and `docs/ui/TREE.md` describe the picture widgets and the tree for program authors.

### 5.5 Picture painters

A picture in a spec may be `{"painter": NAME, "arg": TEXT}`. `decl_register_painter()` registers a function of type `decl_painter_fn`, which is called in the window's redraw with the picture's box in paint coordinates (OS units with y going up) and draws with the `wimp_paint_*` calls. Registering a name again replaces the painter. A NULL function removes it. An empty name gives error `0xC0385` with the text "a painter needs a name". This error is a fixed block of `decl_pic.cpp`, not the shared error block. One painter, `gear`, is built in. A picture that names an unknown painter is drawn as a grey box.

A surface with `"painter": NAME` is drawn the same way, with the surface's id as the argument and the whole surface (its extent, if it scrolls) as the box. It is cleared to white first, and its canvas commands and caret are drawn over it. Set `painter` gives it another, `""` none, and Set `redraw` draws it again: `"X Y W H"` a part, in OS units from its top left with y going down, or `""` all of it. A surface whose painter is unknown stays white.

### 5.6 Script messages

Another task can drive a Declaritive window with the message `DECL_MSG_SCRIPT` (`0x53D10`). Its data is text fields separated by NUL bytes:

| Verb | Fields after the verb | Reply on success |
|---|---|---|
| `press` | window, id, value | `ok`, the event's name, the event's value |
| `get` | window, id, property | `ok`, the value |
| `set` | window, id, property, value | `ok` |

The window field is a window id or a decimal handle. A `get` with no property reads `value`. The reply is the message `DECL_MSG_SCRIPT_REPLY` (`0x53D11`), sent to the requester with `your_ref` set to the request's `my_ref`. A failure, including a window that cannot be found, gives `error` and the error's text. Fewer than three fields give `error`, `too few fields`. An unknown verb gives `error`, `not known` and the verb. A `set` with fewer than five fields is treated as an unknown verb.

A press also reaches the program as the event it makes, as a real click would. Tests and automation drive the desktop's panels in this way.

### 5.7 The ColourPicker

`libriscos/riscos_colourpicker.h` declares the RISC OS ColourPicker calls, and `declaritive/decl_picker.c` implements them:

| Call | What it does |
|---|---|
| `colourpicker_open_dialogue()` | Opens a dialogue of type 0 (normal), 1 (menu), 2 (toolbox) or 3 (submenu) and gives its handle |
| `colourpicker_close_dialogue()` | Closes a dialogue |
| `colourpicker_update_dialogue()` | Changes a dialogue's colour, model, title or flags, as its flag bits say |
| `colourpicker_read_dialogue()` | Reads a dialogue's state |
| `colourpicker_on_drag()` | ROSLIN's own: gives a function to call when the patch that shows the colour is dragged, so that a colour can be dropped on something |

The dialogue sends these messages to the task that opened it, which is the task it runs in:

| Message | Number | When |
|---|---|---|
| ColourPicker_ColourChoice | `0x47700` | OK is clicked with SELECT or ADJUST |
| ColourPicker_ColourChanged | `0x47701` | The colour changes, as the button type in the dialogue's flags asks (see [the dialogue](#813-the-colourpicker-dialogue)) |
| ColourPicker_CloseDialogueRequest | `0x47702` | A normal or toolbox dialogue is to close: OK or Cancel was clicked with SELECT, or its close icon was clicked |
| ColourPicker_ResetColourRequest | `0x47704` | Cancel is clicked with ADJUST |

A menu or submenu dialogue sends no CloseDialogueRequest. It closes itself and forgets its state instead.

Each dialogue is a Declaritive window with the id `colourpicker`, `colourpicker2` and so on, so script messages can drive it.

- **K13-R23** The RGB pane shall show the Wimp's sixteen colours as two rows of eight swatches under the fields (RISC OS's Picker has them as its icons `rgb_RGB_COLOUR0` to `_15`), and choosing one shall set the dialogue's colour to it and tell the task as a change.
- **K13-R24** Where a dialogue offers None, the current-colour patch shall be crosshatched while None is chosen (RISC OS's Picker tiles its `Crosshatch` sprite), and the patch shall be redrawn as soon as None is ticked or cleared.

### 5.8 Completion over the code control

`apps/ideshell/complete.hpp` is a header, in C++, beside `ideshell.hpp`, for `!BASIC`'s editor (`docs/BASIC-EDITOR.md` 7), the Task window and `!BeefIDE` (`docs/BEEFIDE.md` 4.1). It has no language in it: the program says which characters
open the list, and answers. It works over a `code` node by its Set and Get (`offer`, `replace`, `caret`, `range`, `place`); the node
should have `"offerEvents": true` (K13-R69).

| Part | What it is |
|---|---|
| `ideshell::Item` | One item: `text` (shown), `detail` (beside it), `kind`, `insert` (what it puts in; `""` is `text`; it may hold newlines), `from` and `to` (the characters it replaces; -1 for the question's word, from its start to the caret), `caret` (where the caret goes, from the start of `insert`; -1 its end), `more` (other changes, each an `ideshell::Edit` of `from`, `to` and `text` in the text as it was asked), `help` (the line of help while it is chosen) |
| `ideshell::Question` | What is asked: `id`, `caret`, `from` and `word` (the word before the caret), `before` (the line to the caret), `line` and `col` (from 1), `typed` (the character that asked; 0 when asked by a key) |
| `ideshell::Completion(window, id)` | The list at the caret of the node `id`. The program sets `opens(before, ch)` (does this character open the list), and may set `word_start(before)` (where the word begins; letters, digits and `_` by default) and `continues(ch)` (does it go on with the word in an open list) |
| `ask` | The answerer, given each `Question`. It calls `answer(id, items)` then or later, from any event: a language server's reply, another process's line |
| `answer(id, items)` | Shows the items, in their order, the first chosen. Returns false, and changes nothing, when `id` is not the question now asked: the caret moved on and asked again, the list was closed, an item was put in. No items closes the list |
| `typed()` | Called on each change event of the node. A character that `continues` the word of an open (or asked) list asks again; one that `opens` asks; anything else closes the list |
| `request()` | Asks whatever was typed (Ctrl-Space) |
| `chosen(index)` | The node's `EVENT.chosen`; -1 closes. It calls `on_chosen(item)`, `nullptr` when the list has closed: the line of help follows it |
| `choose(index)` | The node's `EVENT.offer`: the item put in. Its own change and its `more` are made as one `replace` over the span from the first to the last, so one Undo takes it all back; the caret goes where the item says. `on_done(item)` follows |
| `close()`, `open()`, `asking()`, `current()`, `items()` | Close and drop what is still to come; whether the list shows; the question waiting (0 none); the item chosen; the items |
| `ideshell::match(typed, name)` | How well what is typed names a name, -1 for not at all: its beginning as typed, then in any case, then the beginnings of its parts (`gfn` names `GetFileName`, `wcw` names `Wimp_CreateWindow`); a shorter name before a longer one. For an answerer that has a table |
| `ideshell::rank(typed, items, most)` | The items that `match`, best first |
| `ideshell::Help`, `help_content(h)`, `show_help(window, id, h)` | The line of help: a text and the part of it marked (the argument being written), as a rich text's content with the part in the style `mark` |

## 6. Interfaces required

| From | What Declaritive uses |
|---|---|
| [The Wimp client](K03-libriscos-wimp.md) | Task calls (`wimp_initialise()`, `wimp_close_down()`, `wimp_poll()`, `wimp_poll_idle()`); window and icon calls (create, open, open nested, close, delete, state, extent, title, force redraw, `wimp_redraw()` with a paint function); menus, sub-windows and menu windows; the icon bar; the caret and the pointer; `wimp_send_message()`, `wimp_ram_fetch()` and `wimp_ram_transmit()`; drags, solid drags and DragASprite; text and font measurement; the `wimp_paint_*` calls; `wimp_register_pre_filter()` and `wimp_register_post_filter()` |
| [The Wimp protocol](K02-wimp-protocol.md) | The mirror (window outlines, modifier keys, the icon bar's task map) and the event layout, including the extended Scroll_Request |
| [wimpd](K01-wimpd.md) | Clicks reported as the buttons pressed (4, 2 or 1) whatever the icon's button type; the wheel sent as Scroll_Request in lines times 4; icons drawn in the theme; the theme-changed broadcast `0x53D00` |
| [The OS layer](K04-libriscos-os.md) | `ro_leaf_name()` for a save's leaf name |
| [ROSAPPS](K14-rosapps.md) | `rosapps_bind()`, `rosapps_session_of()`, `rosapps_info()` and `rosapps_send()`, to show an engine's page in a surface and pass it input |
| [The look](K10-gfx-look.md) | `riscos::paint_look()` for the theme's highlight colour and scroll bar width in the tree; Skia for picture-widget pixels and PNG pictures, which are painted with `wimp_paint_pixels()`; `riscos::paint_canvas()` for the tree's scaled icons |
| [The SWI layer](K05-swi-layer.md) | The SWI table, its low memory ring below 2 GB, and the event kept by Wimp_Poll |
| BOX's Declaritive checkout | `json.c`, `spec.c`, `layout.c` and their headers, compiled unchanged |
| [Build and test](K20-build-test.md) | The Makefile rules, `tests/suites.tab` and the runners |
| Linux and libc | `clock_gettime(CLOCK_MONOTONIC)`, `getpid()`, `getenv("TMPDIR")` for the scrap and memory-transfer files, `sched_yield()`, `nanosleep()` and standard files |

## 7. Data structures

### 7.1 Nodes and windows

The node and window structures are BOX's, from `decl.h`.

A **node** (`decl_node`) is one element of the spec tree. It holds its type, its flags, its id, its event name, its text, label, value, help, sprite and options, and its children. Layout fills in its boxes: the node's box, its label's box and its control's box, in OS units from the top left of the work area with y going down. Declaritive records the node's icons in `icon[]`, with each icon's role in `irole[]` and an argument in `iarg[]`. A role says what the icon shows, such as a label, a field, a list row, a tab or a scroll track. The argument is the option, line, row or column, and a table cell uses row times 64 plus column. A surface node also holds its child window, its bound engine session and its last size.

A **window** (`decl_window`) holds its Declaritive handle, its Wimp handle, its task, its id and title, its flags, its sizes, its tick, its save-box fields, its body and menu, its icon bar icon and menu, a map from icon to node, its four panes, and, for a pane, its owner and side. Panes share their owner's handle.

ROSLIN adds two side records, kept in lists by node and by window:

| Record | Fields |
|---|---|
| `surface_extra` | `scrolls`, `fixed`, `keys_only`, the page size and pixels per millimetre, the program's caret, the extent, the viewport, `drawn`, `whole`, `outer` and the card ground colour |
| `window_extra` | the menu title, the `at` position, `menufirst` and its position, `fit` and whether it scrolls, the `size` and `nobars`, `leafok`, and `no_scroll` |

### 7.2 The task record

A `decl_task` holds all per-task state:

- the list of windows;
- the open menu: its kind (`MK_NONE`, `MK_WINDOW`, `MK_ICONBAR` or `MK_SELECT`), window, node and the chain of menu blocks;
- a slider or thumb drag, a surface drag and pointer tracking for bound surfaces;
- the save box transfer: references, the acknowledged path, the memory-transfer state and the kept temporary file;
- the outgoing transfers for a save and for the clipboard, and one incoming transfer;
- the clipboard text and the paste state;
- the window and node that opened a ColourPicker;
- the wheel gesture's owner and the time of the last wheel event;
- the field that has the caret, when it reports each change;
- buffers for event strings and for `decl_get()`;
- the queue of operations and the poll word.

One process is one task, so the list normally holds one record.

### 7.3 Transfers

| Structure | Fields |
|---|---|
| `ram_out` | The data, the offset reached and the reference of the last RAMTransmit |
| `ram_in` | The kind (`IN_DROP` or `IN_PASTE`), the kept DataSave message, the buffer, its length and capacity, the amount asked, the fetch reference, whether anything was fetched, the acknowledgement reference, and the window, node id and file type the data is for |

### 7.4 Kept text

- `spec_copy` keeps the spec text of each window by handle, so that help can be read from it later.
- `menu_help` keeps menu-item help set at run time, by handle and item id. The id `\001iconbar` holds the icon bar menu's help.

### 7.5 Widget state

| Structure | Where | Contents |
|---|---|---|
| `Pic` | `decl_pic.cpp` | A picture widget's kind, a copy of its spec, its items (value, title, help, shows, picture), the selection, the grid's parameters, card fields, swatches, a lamp's or fold's state, and parts |
| `Tree` | `decl_tree.cpp` | Columns, header, multiple selection and menu flags, row height, indent, visible rows, the rows by id, the roots, the list of rows shown, the cursor and anchor, the sort key and direction, the vertical scroll, the child window and its size, and the text typed so far |
| `RichText` | `decl_richtext.cpp` | The styles and the sets of them used, the text as code points with a set for each, the paragraphs and their lines, the marks, the caret and anchor, the edits to undo and redo, and the text cut or copied in the task with its styles by name |
| `Drawing` | `decl_drawing.cpp` | The items in drawing order, the tags' actions, the extent, the background, the item last clicked, the item being dragged, and how many items the last redraw drew |
| `Row` | `decl_tree.cpp` | Id, cells, a number (a bar's fraction or a sort value), icon, help, colour, open, lazy, bold, shaded and selected flags, parent, children, depth and index in the shown list |
| `Col` | `decl_tree.cpp` | Key, title, width, alignment, kind, whether it sorts, and its place |
| `picker` | `decl_picker.c` | A dialogue's handle, Declaritive window, Wimp window, type, flags, id, title, model, component values, RGB colour, the None state and whether a drag is under way |

### 7.6 The operations queue

A `decl_op` is one queued operation: `OP_SET`, `OP_PATCH`, `OP_UPDATE` or `OP_PRESS`, with a window and three strings. The queue runs on the next null or poll-word event. It is filled only by `ds_press()`, which neither `declaritive.h` nor the SWI table calls, so a ROSLIN program's queue stays empty.

## 8. Behaviour

### 8.1 Creating a window

1. `ds_create()` finds the task record for the current task, and makes one if the task has none. When the process has no current task, because neither `decl_initialise()` nor `ds_adopt()` has run, it fails with error `0xC0383`.
2. `pic_translate()` parses the spec and rewrites ROSLIN's node types. A widget without an id is given the id `pic-N`.
   - Each picture widget becomes a `canvas` of its natural size that carries a `pic` object, and keeps the keys `event`, `hidden`, `enabled`, `disabled`, `grow`, `help` and `visible`. A picture grid, a `sections` list and a parts bar without a width are aligned to fill unless the spec gives an alignment.
   - A `fold` becomes a stack (`ID/fold`) of a canvas (`ID`) and its content. The content keeps its own id, or is given `ID/content`.
   - A `sprite-row` becomes a row of an image (`ID/sprite`), a text (`ID/text`) and the children.
   - A `tree` becomes a `surface` that carries a `tree` object, aligned to fill unless the spec says otherwise.
   - A window with `fit: true` loses any `resizable` key and has `resizable` set to false.
3. BOX's `decl_read_window()` reads the translated text, or the original text when the spec is not JSON. If it fails, the call fails with error `0xC0382` and the reader's message.
4. `note_extras()` reads ROSLIN's extra keys. The picture widgets and trees attach their state to their nodes by id. Nodes named by sections and folds are shown or hidden.
5. `create_wimp_window()` lays the window out (see [section 8.2](#82-layout-and-window-size)), works out its size and creates the Wimp window. It then calls `make_icons()`, which walks the node tree in order and makes the icons, so that a box lies under what it holds. Last, it creates each pane's window and icons.
6. Declaritive makes the icon bar icon if the spec asks for one.
7. If step 5 or step 6 fails, Declaritive deletes the main window's icons and Wimp window, frees the window and returns the error.
8. The window gets the next handle, its tick is scheduled, and the spec text as given is kept.
9. If the spec says `open: true` and `flags` bit 0 is clear, the window opens centred. If this open fails, the call returns the error and the window stays made but closed.

```mermaid
sequenceDiagram
    participant P as Program
    participant A as decl_api.c
    participant W as decl_wimp.c
    participant T as pic_translate
    participant R as BOX spec.c and layout.c
    participant L as libriscos
    P->>A: decl_create(flags, spec)
    A->>W: ds_create
    W->>T: translate ROSLIN node types
    T-->>W: spec of BOX node types
    W->>R: decl_read_window
    R-->>W: node tree
    W->>R: layout and arrange
    W->>L: wimp_create_window
    W->>L: wimp_create_icon for each part
    W->>L: pane windows and their icons
    W-->>A: handle, Wimp handle
    A-->>P: NULL or error
```

### 8.2 Layout and window size

Layout uses BOX's `decl_layout_window()` and `decl_arrange_window()`, with the Style Guide sizes from `decl.h`. Text is measured with `wimp_text_width()`. Headings use Homerton.Bold at 14 points, found with `wimp_font_find()`.

1. Panes are laid out first.
2. A grid shows at most its columns times 256 children. The columns are clamped to 1 to 32. Further children are hidden.
3. Arrangement repeats up to three passes, because a picture grid's height depends on its width.
4. The window's visible width is the larger of its width and its least width.
5. The visible height depends on the window's kind:
   - a fit window is as tall as its contents, unless the contents are taller than the screen less 200 OS units, in which case the window is that tall and has a scroll bar and a size icon;
   - a resizable window whose spec gives a height takes that height, but no less than its least height, and is otherwise as tall as its contents;
   - a resizable window's height is then capped at the screen height less 128 OS units;
   - other windows take the larger of the spec's height and their contents' height.
6. A new window is centred on the screen.

A fit window with a pane is laid out as an ordinary window.

The window flags are `0x80000000`, `0x02` and `0x04000000`, with `0x01000000` unless the window is a save box. A closable window adds `0x02000000`. A resizable window adds `0x20000000`, `0x10000000` and `0xC000`. A window that scrolls a document page adds `0x40000000` and `0x08000000`. A window given a `size` that fits on the screen drops `0x40000000`, `0x20000000`, `0x10000000` and `0x08000000`. A window with `scrollbar: false` drops `0x10000000` (the vertical scroll bar) and adds `0x40000000`, a horizontal scroll bar that carries the size icon. A window with `toggleSize` adds `0x08000000` and drops `0x40000000` and `0x20000000`: it has no scroll bar across, whose thumb would say there is more to see where the extent is the screen's, and so no size icon, which that bar carried. A `size-grip` in what it shows is its size icon (K13-R66). Declaritive sets `0x10` (auto-redraw) unless some node needs drawing, and `0x1000` when the window takes keys. The colour bytes are `{7, 2, 7, 1, 3, 1, 12, 0x82}`. The last byte is the extra flags: bit 1 asks for RISC OS 5's extended scroll requests, and bit 7 asks for the wheel in lines. A window with `plain` adds bit 0, which the look reads as no tile: the work area is filled with its colour alone.

A pane's window has the flags `0x80000000` and `0x20`, with `0x10` unless a node needs drawing, the same colour bytes, no title, and an extent of the screen's size. The toolbar is opened nested across the top of its owner. The side and bottom panes are opened beside the owner's outline when the screen has room, and inside its visible area when it has not.

A **relayout** lays the window out again after a change. A non-structural relayout only moves and resizes icons and refreshes their texts and states. It falls back to a structural relayout, which deletes and recreates every icon, when the icons wanted differ in number, role or argument from those that exist, or when a new text does not fit in the icon's 256-byte buffer. The caret is put back after a structural relayout.

When a resizable window's size changes, the window is arranged for the new size and its icons are moved to it, as in a non-structural relayout; then its child windows and panes are placed and all of it is redrawn. This is the same for an Open_Window_Request and for a `size` the program sets, whether the window is open or is next opened. The edge round a tree, a list or a code control is an icon of the window, so it moves with the control inside it.

A window whose furniture must change, such as a fit window that gains or loses a scroll bar, or a sized window that gains or loses its bars, is remade. Its Wimp handle then changes, and `get wimp` gives the new one.

### 8.3 Dispatching an event

`decl_dispatch()` first checks for a script message (section 8.10). Otherwise it copies the event's words into a block of 64 `int`s, because dispatch writes replies into the block, and calls `ds_dispatch()`. It then records the next mask and time, fills the result, and offers the result to the ColourPicker's hook, which may take it.

`ds_dispatch()` handles each reason as follows:

| Reason | Handling |
|---|---|
| Null and poll word | A pasted text that is ready is given as `DECL_EV_PASTE`. Queued operations run. A poll word event that is not Declaritive's own gives `DECL_EV_NOTOURS`. On a null event Declaritive then gives an owed resize event, follows a surface drag, reports the pointer to bound surfaces when no surface drag is under way, follows a slider drag or thumb drag, checks every 10 cs a field that reports each change, and gives the first window tick that is due as `DECL_EV_TICK`. Each step that makes an event ends the handling. |
| Redraw | Its own window is drawn with `wimp_redraw()` and Declaritive's paint function. A tree's child window is drawn by `tree_paint()`. Another surface draws its canvas commands and the program's caret, or is cleared. |
| Open request | A pane places all panes of its owner. A window is clamped to its least size, arranged again, given its extent and reopened, with its surfaces and panes placed. Its icons are rebuilt if its size changed. A tree's child window updates the tree's scroll. |
| Close request | The panes and surfaces close, and the result is `DECL_EV_CLOSE`. |
| Mouse click | An icon bar click opens the icon bar menu (MENU) or gives `DECL_EV_ICONBAR` with `select` or `adjust`. A click in a window goes to `click()` (section 8.4). A tree or surface click goes to the tree or the surface. |
| User drag box | A save drag ends with a drop, or a surface drag ends. |
| Key pressed | The key goes to `key()`, the tree or the surface (section 8.5). |
| Menu selection | The menu's chosen item is turned into an event. |
| Scroll request | The wheel is handled (see [section 8.11](#811-wheel-scrolling)). |
| Gain and lose caret | A surface redraws its caret, and a field that reports changes gains or loses the focus. |
| Messages | Memory transfers are handled first, then the clipboard, then Quit, DataSaveAck, ColourChoice, theme changed, MenuWarning, MenusDeleted, DataLoad and HelpRequest. A message that comes back unanswered goes only to the memory transfers and the clipboard. |

`ds_poll_wants()` then works out the next poll mask. Null events are enabled when operations are queued, a drag is under way, a resize is owed, a paste is ready, or a window's tick, a field that reports changes, or a bound surface wants one. Bound surfaces are polled every 5 cs, which is 20 times a second. The mask always excludes pointer entering and leaving.

`decl_api.c` works the mask and the next time out again after each event, and also after a window is made, after `decl_open()`, and after `decl_set()` of a `tick`, so that a window's tick made before the program's first poll gets its null events. It turns the next time into `idle_ms` as the difference from the present time times 10, capped at 2,000,000,000 ms. `decl_poll()` calls `wimp_poll()` when the mask excludes null events or `idle_ms` is 0, and `wimp_poll_idle()` otherwise.

```mermaid
flowchart TD
    Poll["wimp_poll event"]
    Script{"script message 0x53D10?"}
    Reply["carry out, reply 0x53D11"]
    Copy["copy to int blk[64]"]
    Disp["ds_dispatch"]
    Ours{"Declaritive's?"}
    Not["DECL_EV_NOTOURS"]
    Hook{"picker hook takes it?"}
    None["DECL_EV_NONE"]
    Ev["named event, mask, idle_ms"]
    Poll --> Script
    Script -- yes --> Reply
    Script -- no --> Copy --> Disp --> Ours
    Ours -- no --> Not
    Ours -- yes --> Hook
    Hook -- yes --> None
    Hook -- no --> Ev
```

### 8.4 A click on an icon

wimpd reports a click as the buttons pressed, whatever the icon's button type (see [wimpd](K01-wimpd.md)). `wimp_buttons()` converts SELECT and ADJUST on icons of button types 5 to 11 into RISC OS's single-click code, the buttons times 256. A MENU click opens the window's menu, or the menu of a pane's owner, at the pointer's x less 64, when there is a menu.

Otherwise Declaritive finds the node from the icon, and ignores the click if the node or an ancestor is disabled. It then acts by the icon's role:

| Role | Result |
|---|---|
| Button, link, image | `DECL_EV_CLICK` with the text (a link gives its value) |
| Tool button | In a group, selects it and releases the others, with `DECL_EV_CHANGE` and the id. A toggle button flips, with `DECL_EV_CHANGE` 1 or 0, and shows or hides the node it names. Any other tool button gives `DECL_EV_CLICK` with its text or id. |
| Colour swatch, hex or pick | Opens the ColourPicker as a menu |
| Checkbox | Toggles, `DECL_EV_CHANGE` |
| Radio | `DECL_EV_CHANGE` with the option's value and its index. A click on the option already chosen gives no event. |
| Number arrows | Steps the value, with ADJUST stepping the other way, `DECL_EV_CHANGE` |
| Slider well | Starts a drag that null events follow, with `DECL_EV_CHANGE` whenever the value moves |
| Select display or pop-up | Opens a pop-up menu to the right of the control |
| List or table row | A double click gives `DECL_EV_CLICK`. A single click selects, `DECL_EV_CHANGE` with the row's value or id and its index. A drag gives nothing. |
| Tree column title | Sorts the tree by that column |
| Scroll arrows and track | Scroll by a line or a page, or start a thumb drag |
| Tile | `DECL_EV_CLICK` with the tile's value or id |
| Tab | Selects the tab and lays the window out again, `DECL_EV_CHANGE` |
| Canvas | A picture widget's click, or `DECL_EV_CANVAS` with value `"x,y"`, the coordinates in `x` and `y` and the button in `number` |
| Save box icon, OK, Cancel | Starts a save drag, saves, or closes the box |

### 8.5 Keys

`key()` handles a key press in one of Declaritive's windows:

1. In a save box, Return means OK and Escape means Cancel.
2. Return in a colour field reads `#RRGGBB` and gives `DECL_EV_CHANGE`.
3. Return gives `DECL_EV_CLICK` on the default button, with `number` 4, if there is one. Otherwise it gives `DECL_EV_SUBMIT` for the field.
4. Escape gives `DECL_EV_CLICK` on the cancel button, with `number` 4, if there is one.
5. With the caret in a field, Tab (`0x18A`, or 9) and Down (`0x18E`) move the caret to the next writable field, and Shift-Tab (`0x19A`) and Up (`0x18F`) move it to the previous one. The fields wrap round. At most 64 fields take part, and the move needs at least two.
6. Page Up (`0x19F`) and Page Down (`0x19E`) scroll by a page, and Ctrl-Up (`0x1AF`) and Ctrl-Down (`0x1AE`) scroll to an end. The first view around the caret that can move does, and then the window.
7. In a window with `keys: true`, any other key gives `DECL_EV_KEY` with the code in `number` and the node's id, or the window's id when the caret is in no node. In other windows it is passed on with `wimp_process_key()`.

A key in a surface goes to the surface's engine and gives `DECL_EV_KEY`, except F12 alone or with Shift or Ctrl (`0x1CC`, `0x1DC`, `0x1EC` and `0x1FC`), which are passed on with `wimp_process_key()`. A surface whose spec says `"f12": true` gets those too, and its program passes on the ones it does not use (K13-R84). A surface whose spec says `"history": true` never gets Ctrl-Shift-V, which is passed on and opens the clipboard's history (K13-R81).

A key for the window of a tree or a drawn control that is not shown is handled by `key()`, as one the control does not use (K13-R65). In a window that is closed it is dropped.

### 8.6 Setting a property

`ds_set()` reads the value as JSON for the properties that take structures (`options`, `rows`, `columns`, `items`, `parts`, `colours`, `picture`, `update`, `children:*` and `add*`), and as text for the rest. Then:

1. If the id is `""`, or is the window's own id and no node has that id, the property is a window property: `title`, `clipboard`, `paste`, `pastetypes` (types for the next `paste`, best first: names such as `UTF8`, `HTML` or `PNG`, MIME types, or file types in hexadecimal, separated by spaces or commas; `docs/CLIPBOARD.md` 3), `saved` (on a save box only), `unsaved` (how many documents the task has not saved: while it is above 0, Message_PreQuit is objected to and the program gets a quit event with the id `prequit`; the event's number is 1 for the desktop's shutdown; setting it to 0 lets that go on, `agree` lets it go on with the work unsaved, and `-1` gives it up), `iconhelp`, `tick`, `menutitle`, `menufirst`, `openmenu` (`"X Y"` on the screen, or `""` for where MENU was last clicked over a surface), `leafok`, `at "X Y"`, `size "W H"` or `scroll "SCX SCY"`. Any other name gives error `0xC0385`.
2. Otherwise Declaritive looks for the node in the body and the panes. If there is none, it looks for a menu item in the window menu and then the icon bar menu. A menu item's properties are `checked`, `enabled`, `disabled`, `text`, `items` and `help`, and any other name on a menu item is accepted and ignored. If there is neither a node nor an item, the call fails with error `0xC0386`, "no node ID in window WID".
3. A properties pane's `rows` update the values in place when the rows have the same shape, skipping the field being typed in, and rebuild the rows when they do not.
4. A surface's `page`, `caret`, `commands`, `painter`, `redraw`, `input`, `extent`, `drawn` and `whole` go to the surface. `bind` binds an engine (section 8.9).
5. A tree's properties go to the tree, and a picture widget's to the picture widget.
6. Any other property goes to BOX's `decl_set_prop()`. A positive result asks for a relayout, 0 for a redraw, and a negative result gives error `0xC0385`, "ID has no property P".
7. A tool button checked in a group releases the others. A list or table selection is scrolled into view.
8. When a step asked for a relayout, the pane or window that holds the node is laid out again, by moving icons where it can (see [section 8.2](#82-layout-and-window-size)).

`size "W H"` that fits within the screen width less 16 and the screen height less 200 OS units removes the window's scroll bars and size icon. A size that does not fit keeps the bars, and each dimension that exceeds the room less 40 is cut to the room less 40. The window is remade when the presence of the bars changes.

`decl_patch()` sets each property of each id in turn, in the same way. A string value is passed as text, `true` and `false` as `1` and `0`, and any other value as its JSON. The first error stops the patch.

`ds_get()` reads properties as follows:

- With the id `""`, a window gives `title`, `open`, `id`, `scroll "SCX SCY"`, `box "X0 Y0 X1 Y1"` (K13-R79), `menutitle` and `wimp`. Any other name gives error `0xC0385`.
- Any node gives `onscreen`, its box on the screen (K13-R78).
- A menu item gives `help`, `checked`, `enabled` and `text`.
- A surface gives `caret "X Y H"`, `page "W H PPMM"` and `extent "W H PP"`.
- A tree gives its own properties, and `title:N` gives the box of column N's title as `"X Y W H"`.
- A picture widget gives its own properties, and any other node gives BOX's `decl_get_prop()` properties.

### 8.7 Save boxes

A save box is a window of type `save-as`, with an icon to drag, a name field, OK and Cancel.

1. OK or Return checks the name. A name with no `/`, `.` or `:` is refused with the error box "To save, drag the icon to a directory display.", unless `leafok` is set and the name is not empty. `ro_save_name()` then makes the name whole: "Home.Letters.Staff" is in the disc Home, and "Letters.Staff" is in Home when the directory is there and not where the program runs. A name in a directory that is not there (`ro_save_place()`) is refused with "There is no directory 'NAME'", and the box stays open; with `leafok`, a name that may be a leaf name with a `.` or `/` in it is let by. Otherwise the result is `DECL_EV_SAVE` with the path as value.
2. Dragging the icon starts DragASprite when solid drags are on and the icon has a sprite, and a box drag of type 5 otherwise. Cancel or Escape closes the box.
3. At the drop, Declaritive sends Message_DataSave to the window or icon under the pointer, with the leaf name of the typed name (`Untitled` when it has none), the save's file type, and an estimated size of 0. A drop on the box itself or on no window sends nothing. A drop on an icon bar icon sends the message to the task that owns the icon, found in the mirror's icon bar map. The leaf is converted with `ro_leaf_name()` to the form the desktop shows.
4. On Message_DataSaveAck, Declaritive puts the path in the name field, unless the receiver marked it unsafe with a size of -1, and gives `DECL_EV_SAVE` with the path as value and the acknowledged size as number. The program writes the file and sets `saved`.
5. If the receiver asks by Message_RAMFetch instead, Declaritive gives `DECL_EV_SAVE` with a temporary file `$TMPDIR/roslin-ram-PID-N` as the value and -1 as the number. When the program sets `saved`, Declaritive reads that file, removes it and sends the data in parts by Message_RAMTransmit, one part to each RAMFetch. It keeps a copy in case a late DataSaveAck asks for a file instead, and then writes the copy to the acknowledged path and sends Message_DataLoad.
6. When `saved` follows an acknowledged save, Declaritive sends Message_DataLoad to the receiver as a recorded message.
7. Setting `saved` always closes the box, or the menu that holds it.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Dragging : drag the icon
    Dragging --> Sent : drop#58; DataSave sent
    Idle --> Writing : OK with a full path
    Sent --> Acked : DataSaveAck
    Sent --> ByMemory : RAMFetch
    Acked --> Writing
    ByMemory --> Writing
    Writing --> Closed : program sets saved#58; DataLoad or first RAMTransmit sent
    Closed --> [*]
```

The later parts of a memory transfer go out after the box has closed, each in answer to the receiver's next RAMFetch. A part that does not fill the receiver's buffer is the last.

### 8.8 Data arriving

**A dropped file.** Message_DataLoad on a window, an icon bar icon or a surface gives `DECL_EV_DROP` with the pathname as value, the file type as number and `y` 0. The event's id is the node under the pointer, or the window's id. Declaritive sends Message_DataLoadAck.

**Text dragged to a typed control.** Message_Dragging with text over a field, a rich text or a source text that can be typed in is answered with Message_DragClaim; the Message_DataSave that follows is fetched, and its text put in at the pointer as a paste is, with no drop event (`docs/DECL-CONTROLS.md` 14, DC-R161 to DC-R165).

**Another task's save.** Message_DataSave with `your_ref` 0 to a window that is not a save box, to an icon bar icon or to a surface starts a memory transfer:

1. Declaritive sends Message_RAMFetch into a buffer of the estimated size plus 1 byte, when the estimate is above 0 and below 16 MB, and of 4096 bytes otherwise.
2. Each Message_RAMTransmit that fills the buffer doubles the buffer and fetches again. When the buffer has reached 256 MB, Declaritive stops, frees the data and shows "Not enough memory for the data."
3. If the first RAMFetch comes back unanswered, Declaritive replies with Message_DataSaveAck naming its own scrap file, `$TMPDIR/roslin-scrap-PID`, with size -1. On the following DataLoad it sends Message_DataLoadAck, reads that file and removes it. A later RAMFetch that comes back unanswered ends the transfer with no event.
4. When the data is complete, the result is `DECL_EV_DROP` with the data as value, its length in `x`, `y` 1 and the file type as number. The window and node are looked up again by handle and id, and the data is dropped if the window has gone.

`TMPDIR` defaults to `/tmp` when it is unset or empty.

**Paste.** The clipboard is libriscos's `riscos_clip.h` (K03 8.10a), one `ro_clip` a task, which `decl_clip()` gives the program and which sees every message before Declaritive's own transfers. Setting `paste` on a window asks for type `0xFFF` (RISC OS Latin-1), or for the types `pastetypes` set, which last for one paste. A drawn control's paste asks for UTF8, then `0xFFF`. The task's own offer is used if it holds the clipboard; otherwise the library broadcasts Message_DataRequest and fetches the data as K03 8.10a says. What came is converted to the first type asked for that it can be made into. The data, or nothing when nobody answered, is given as `DECL_EV_PASTE` on the next null or poll-word event, with the data as value (a zero after it), its length as number and its type as `x` (0 when nothing came).

```mermaid
stateDiagram-v2
    [*] --> None
    None --> Fetching : DataSave#58; RAMFetch sent
    Fetching --> Fetching : RAMTransmit filled buffer#58; double and fetch
    Fetching --> Done : short RAMTransmit
    Fetching --> Refused : buffer at 256 MB
    Fetching --> Scrap : first RAMFetch bounced#58; DataSaveAck with scrap path
    Fetching --> Refused : later RAMFetch bounced
    Scrap --> Done : DataLoad#58; read and remove scrap
    Done --> [*] : drop or paste event
    Refused --> [*]
```

**The clipboard.** Setting `clipboard` offers the text, which is RISC OS Latin-1, made UTF-8, by `ro_clip_offer_text()`: as UTF8, `0xFFF`, HTML and, with a tab in it, CSV, so that each program gets it in the form it asks for. A drawn control's copy (`rich-text`, `code`) is UTF-8 and is offered the same way. The library broadcasts Message_ClaimEntity with flags 4 and Message_ClipboardOffer, answers other tasks' DataRequests and drops the offer when another task claims the clipboard (K03 8.10a). A program offers other formats, or formats made only when asked, through `decl_clip()`.

### 8.9 Surfaces and engines

A **surface** is a node shown as a nested child window. The program draws in it, or binds it to a ROSAPPS engine's page.

1. Each shown surface gets a child window with flags `0x80000000`, no frame (title foreground colour 255), an extent of 8192 by 8192 OS units and work-area button type 10. Icon 0 covers it. A tree's surface adds a vertical scroll bar (`0x10000000`) and extra flags `0x82`.
2. `place_surfaces()` opens it nested in its parent window. Fixed and scrolling surfaces are linked to the parent's visible area. A surface that is hidden, has no size, or whose window is closed has its child window closed.
3. A scrolling surface makes the parent window's extent include the page, at 2 OS units to a pixel, and its child window scrolls with the window.
4. A bound surface calls `rosapps_bind()` at the surface's size in pixels, with `18000/25.4/2` pixels per millimetre unless the program gives a page size and resolution with `page`, or a viewport resolution with `extent`. A surface smaller than 8 by 8 pixels is not bound. The engine draws its page into shared memory, and wimpd shows it in the child window (see [ROSAPPS](K14-rosapps.md)).
5. A bound surface passes input to the engine as text lines, in page pixels: `press`, `dclick`, `drag` or `release X Y MODS` (Shift 1, Ctrl 2, Alt 4, ADJUST 8), `key CODE MODS`, and `pointer X Y`, or `pointer -1 -1` when the pointer leaves. A Latin-1 key from `0xA0` to `0xFF` is sent with `0x200000` added. With `input: "keys"` only keys and the pointer go to the engine.
6. The program also receives `DECL_EV_POINTER` with the value `press X,Y`, `move X,Y`, `release X,Y` or `menu X,Y`, in OS units from the surface's top left, `DECL_EV_KEY`, and `DECL_EV_RESIZE` with `size W,H` in OS units and the child window in `number`. The resize event comes on the next null event after the size changes, and the surface is bound again at that moment. A tree's surface gives no resize event.
7. MENU over a surface opens the window's menu. With `menufirst` set, or when the window has no menu, MENU gives a pointer `menu` event with number 2 instead, and the program can open the menu later by setting `openmenu`.

```mermaid
sequenceDiagram
    participant P as Program
    participant D as Declaritive
    participant E as ROSAPPS engine
    participant W as wimpd
    P->>D: set surface bind
    D->>E: rosapps_bind at surface size
    E-->>W: page drawn in shared memory
    W->>D: click in child window
    D->>E: press X Y MODS
    D->>P: DECL_EV_POINTER press X,Y
    W->>D: open request: new size
    W->>D: null event
    D->>E: bind again at new size
    D->>P: DECL_EV_RESIZE size W,H
```

### 8.10 Script messages

1. `script()` takes a message or recorded message whose action is `0x53D10`.
2. It splits the data, of the message size less 20 bytes, at NUL bytes into at most five fields.
3. It finds the window with `decl_find_window()`.
4. A `press` calls `decl_press()`, which acts at once. A `get` calls `decl_get()`. A `set` with five fields calls `decl_set()`.
5. It builds a reply of up to three NUL-terminated parts, cut to fit the message, rounds its size up to a multiple of 4, and sends it to the requester as an ordinary message.
6. It gives `DECL_EV_NONE`, with the poll mask and idle time worked out afresh, because a `set` of `paste` needs a null event.

`press()` acts by the node's type:

| Type | Press |
|---|---|
| Button, link, image | A click |
| Tile | A click with the tile's value or id |
| Tool button | As a click. A value first sets a toggle button's state, outside a group. |
| Colour | No value opens the ColourPicker. A value sets the colour and gives a change. |
| Checkbox | A toggle, or the value given |
| Radio group, select, list, tabs, table | Chooses the option given. With no value, a list or table gives a click with its current value, and the others do nothing. |
| Input, textarea | A submit, after setting the value given |
| Number input, slider | A change, after setting the value given |
| Canvas | A picture widget's press, or `DECL_EV_CANVAS` at `"x,y"` |
| Tree | A row id, `open ID`, `close ID` or `sort KEY` |

When no node has the id, menu item ids, `close` and `iconbar` can also be pressed. A menu item gives `DECL_EV_MENU`, or `DECL_EV_QUIT` for the id `quit`. `close` closes the window with `DECL_EV_CLOSE`. `iconbar` gives `DECL_EV_ICONBAR` with the value given, or `select`. A press that does nothing on an existing node gives `DECL_EV_NONE`.

### 8.11 Wheel scrolling

1. A Scroll_Request in which either direction has a low bit set comes from the Wimp's own scroll bars: 1 is a line and 2 is a page, and only the vertical direction has pages. Otherwise the directions are wheel lines times 4, and are divided by 4. With Shift held, vertical scrolling becomes horizontal.
2. Declaritive collects at most 12 candidate views: up to 10 scrolling nodes under the pointer, innermost first (list, table, textarea, scrolling picture grid, tree), then the window, then a pane's owner. Over a surface, the candidates are the surface's scrolling ancestors.
3. If a gesture has an owner and the previous wheel event came less than 40 cs before, only the gesture's owner scrolls, even if it cannot move.
4. Otherwise the first candidate that moves scrolls and becomes the gesture's owner.
5. Before any of that: when the pointer is over a surface whose spec says `"wheel": true` and the request is the wheel (rule 1's second kind), the surface is not a candidate. Declaritive gives the program a pointer event of the surface's, `wheel LX LY` with the lines rule 1 counts (Shift's sideways form included) and with the pointer's place in the surface as its `x` and `y`, as `press` and `move` carry theirs, and nothing is scrolled (K13-R33). A request from the scroll bars is not the wheel, and scrolls as before.

A window's line is 32 OS units, and its page is its visible height less 32 OS units. A node's line is one of its rows, and its page is the rows it shows less one. Nodes do not scroll sideways.

### 8.12 Interactive help

Message_HelpRequest is answered with Message_HelpReply (`0x503`), with the help text found first in this order:

1. over a pop-up menu, the field's help or an ancestor's;
2. over another menu, the item's help set at run time, then the item's help in the kept spec;
3. over a tree's child window, the row's help, then the tree's and its ancestors';
4. over a picture widget, the help of the part under the pointer, then the node's or an ancestor's;
5. over another icon of a window, the node's help or the nearest ancestor's;
6. over the icon bar icon, `iconhelp` set at run time, then the spec's `iconbar.help`;
7. last, the window's own `help` from the kept spec.

When no text is found, Declaritive sends no reply.

### 8.13 The ColourPicker dialogue

1. `colourpicker_open_dialogue()` needs a current task, and fails with `WE_NO_TASK` without one. If the task did not call `decl_initialise()`, `ds_adopt()` starts Declaritive in it. The first use installs the result hook and Wimp_Poll pre- and post-filters.
2. The picker builds a spec: a slice canvas of 256 by 256 OS units in 16 by 16 cells, a model radio group of RGB, CMYK and HSV, a grid of a slider and a number field for each component (0 to 100 %, hue 0 to 359 degrees), a patch canvas of 200 by 56 OS units, a None checkbox shown only when the block asks for it, and Cancel and OK. The title defaults to `Colour picker`.
3. The dialogue is created closed and then opened. A menu dialogue opens with `wimp_create_menu_window()`. A submenu dialogue opens with `wimp_create_sub_window()`, or with `wimp_create_menu_window()` if that fails. A normal or toolbox dialogue is placed with its top left at the block's position, kept at least 8 OS units from the screen's sides, at most 48 below its top, and with its foot at least 140 above its bottom.
4. The post-filter sends events for the dialogue's window, and script messages that name it, into `decl_dispatch()`. The result hook takes every result of a dialogue's window and turns it into the picker's actions: a model change, a component change, a slice click, OK, Cancel and close (see [the messages](#57-the-colourpicker)). OK first takes any value typed in a field without Return.
5. ColourChanged follows the button type in bits 2 and 3 of the dialogue's flags. Type 1 sends it at each change outside a drag, and once when a slider drag ends, which the pre-filter detects. Type 2 sends it at every change, with flag bit 1 set during a drag, and again when the drag ends. Type 0 never sends it.
6. The pre-filter also forgets a menu or submenu dialogue whose window has closed, and asks for null events while a slider is dragged in a task that Declaritive was started in by `ds_adopt()`.
7. When a Declaritive colour node or swatch strip opened the picker, ColourChoice without the None flag updates it and gives `DECL_EV_CHANGE` with `#RRGGBB` and the colour as `&BBGGRR00` in `number`.

### 8.14 Theme changes

When the message `0x53D00` arrives, libriscos holds the new look. Declaritive measures and lays out every window again, then gives `DECL_EV_NOTOURS` so that the program can also act on the message.

### 8.15 Lifecycles

```mermaid
stateDiagram-v2
    [*] --> Read : decl_create
    Read --> Made : Wimp window and icons made
    Made --> Open : decl_open or open#58; true
    Open --> Closed : decl_close or close icon
    Closed --> Open : decl_open
    Open --> Open : relayout, update, remade with a new Wimp handle
    Made --> Deleted : decl_delete
    Open --> Deleted : decl_delete
    Closed --> Deleted : decl_delete
    Deleted --> [*]
```

A task starts with `ds_initialise()` or `ds_adopt()`, and ends with `ds_closedown()`, which frees the windows and calls `wimp_close_down()`. `ds_task_gone()` frees the records without Wimp calls.

A tree whose node is freed becomes an orphan. The next tree made with the same id inherits its open rows, selection, sort, scroll and cursor. At most 16 orphans are kept.

## 9. Concurrency and resources

Declaritive is single-threaded and works within one process. One process is one Wimp task. All state lives in file-level static variables in `decl_wimp.c`, `decl_pic.cpp`, `decl_tree.cpp`, `decl_picker.c` and `decl_api.c`, and none of it is locked. A program must call Declaritive from one thread.

The only state shared with another process is wimpd's mirror, which Declaritive reads and never writes (HLD-R02). The mirror is guarded by a [seqlock](../glossary.md#s). Declaritive retries a read up to 100,000 times. After 64 tries it yields the processor, and after 1000 tries it sleeps 50 µs between tries. It reads window outlines, the modifier keys and the icon bar's task map in this way.

A flag stops `place_panes()` from recursing when a pane's relayout places panes again. The event block given to `ds_dispatch()` is a copy, because dispatch writes replies into it.

Strings given in a `decl_result` or by `decl_get()` are valid until the next Declaritive call. The error block is one static block, valid until the next call.

Declaritive holds these resources for each window: one Wimp window, its icons, a child window for each shown surface, a window for each pane, an icon bar icon if asked for, and the kept spec text. It holds temporary files only during a transfer.

## 10. Errors and failure

Each call returns NULL or a pointer to one static error block, which `ds_error()` fills. Its number is `0xC0380` plus a reason, and its text is made with `vsnprintf()` into 252 bytes. The painter registry's error is a separate fixed block with the same layout.

| Reason | Number | Texts |
|---|---|---|
| 1 | `0xC0381` | "Declaritive has no room for a task", "Declaritive has no room for a window's icons", "Declaritive has no room" |
| 2 | `0xC0382` | The spec reader's message; "the patch is not JSON: ..."; "a patch is an object of ids"; "a properties pane's rows are a JSON list"; "a properties row: ..."; "the commands are not JSON" |
| 3 | `0xC0383` | "Declaritive_Create is for a Wimp task: call decl_initialise first" |
| 4 | `0xC0384` | "Declaritive window N not known"; "no Declaritive window called X"; "Declaritive window N has no Wimp window" |
| 5 | `0xC0385` | "no property named"; "a window has no property P"; "ID has no property P"; "ID cannot have its P set to that"; "size is W H"; "scroll is SCX SCY"; "page is W H PPMM"; "extent is W H [PPMM]"; "a painter needs a name" |
| 6 | `0xC0386` | "no node ID in window WID"; "press what? Give a node's or a menu item's id"; "no node or menu item ID in window WID" |
| 9 | `0xC0389` | "WHAT: libriscos error N", for a failed libriscos call, including "Wimp_Poll: libriscos error N" from `decl_poll()` |

The SWI layer copies the error into its own block before it returns it.

Failure handling:

- A create that fails while making the window, its icons, its panes or its icon bar icon deletes the main Wimp window and its icons and frees the window. A create whose final open fails returns the error and keeps the window.
- A failed icon rebuild during dispatch is not reported. A relayout's error is returned only from `decl_set()`, `decl_patch()` and `decl_update()`.
- A late or unmatched DataSaveAck, RAMFetch or RAMTransmit is ignored, because each transfer checks the message's reference against the one it recorded.
- Deleting a window clears every reference to it held by a save, a paste, a menu, a drag, the focus or the ColourPicker.
- A drop whose data completes after its window changed looks the window and node up again by handle and id.

The user sees two error boxes: "To save, drag the icon to a directory display." and "Not enough memory for the data."

The ColourPicker calls return libriscos's codes `WE_BAD_REQUEST`, `WE_NO_TASK`, `WE_NO_ROOM` and `WE_BAD_HANDLE`. A failure to make the dialogue's window is printed to standard error as `colourpicker: TEXT`.

## 11. Configuration

### 11.1 Build

- The build variable `DECL` names BOX's Declaritive checkout, `BOX/src/declaritive` by default. `json.c`, `spec.c` and `layout.c` are compiled from `$(DECL)/module/c`, with `$(DECL)/module/h` on the include path.
- `declaritive/decl_pic.cpp` and `declaritive/decl_tree.cpp` are in `LIB_SRC` and are compiled as C++20 with Skia.
- `declaritive/decl_wimp.c`, `declaritive/decl_api.c` and `declaritive/decl_picker.c` are compiled as C11.
- All of them go into `out/<target>/lib.a`, which every program links.
- The C examples `!Find` and `hello` are built from the checkout. The BBC BASIC examples from `$(DECL)/examples/basic` and `declaritive/examples` are staged into `!BASIC.Examples`.

### 11.2 Spec switches

A spec configures each window with the keys in [section 5.4](#54-the-spec-format). A program can change these window settings at run time with `decl_set()`: `menufirst`, `leafok`, `at`, `size`, `grow` (K13-R79), `scroll`, `tick`, `menutitle` and `iconhelp`.

### 11.3 Environment

| Variable | Use |
|---|---|
| `TMPDIR` | The directory of the scrap file and the memory-transfer files, `/tmp` when unset |
| `ROSLIN_SWI_TRACE` | Makes the SWI layer print its SWI calls, each Wimp_Poll event and each Wimp_ReportError to standard error |

## 12. Security

- Incoming data by memory is held in a buffer that grows to at most 256 MB. The sender's size estimate sets the first buffer only when it is below 16 MB (K13-R12, K13-R13).
- On the scrap-file path Declaritive reads and removes only `$TMPDIR/roslin-scrap-PID`, the file it named, never the path in the DataLoad message. A sender therefore cannot make Declaritive delete an arbitrary file (K13-R14).
- A save box writes to the path in the receiver's DataSaveAck. This trust is part of RISC OS's data transfer protocol.
- Any task can press, get and set any Declaritive window of a process with script messages. The messages are not authenticated. This is how panels are tested and automated.
- Message fields are read with `strnlen()` bounded by the message's size less 20 bytes. The ColourPicker's filter matches window ids exactly.
- The SWI layer's dispatch block lies in a ring below 2 GB, valid until the ring wraps.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Icon text | 256 bytes |
| Icon validation string | 128 bytes |
| Event name, id, value | 64, 160 and 1024 bytes |
| `decl_get()` buffer | 1024 bytes |
| Help reply | 236 bytes, 235 characters |
| Menu title | 12 characters; `Menu` when empty; a pop-up is titled by its label or `Choose` |
| Menu item | text width plus 48 wide, 44 OS units high |
| Grid | columns clamped to 1 to 32; at most columns times 256 children shown |
| Table | 16 columns |
| Icon argument (option, row, tab index) | 32767 |
| Fields cycled by Tab | 64 |
| Wheel candidate views | 12 |
| Incoming data | first buffer from the estimate below 16 MB, otherwise 4096 bytes; refused at 256 MB |
| Picture pixel cache | cleared above 400 entries; a rendered side from 1 to 4096 pixels |
| Tree orphans | 16 |
| Mirror read retries | 100,000 |

| Time | Value |
|---|---|
| Wheel gesture | 40 cs |
| Field change check | every 10 cs |
| Bound surface pointer | every 5 cs |
| Tree type-to-find | 1000 ms |
| Idle wait cap | 2,000,000,000 ms |

The Style Guide sizes come from BOX's `decl.h`. Among them are a gap of 8, padding of 16, a label of 44, a button of 52, a field of 52 by 200, an option of 44, a list row of 44, a tab of 52 and a scroll bar of 40 OS units. A resizable window can be made no shorter than 240 OS units, or than its contents when they are shorter. A resizable window with a toolbar or `scrollbar: false`, and a pane, can be made no shorter than its contents. A list shows (height - 8)/44 rows, a table one fewer for its header, and a textarea (height - 12)/40 lines.

The tree keeps its rows by id in a hash map and paints only the visible rows. Its row height is at least 24 (default 44), its indent 32, and its visible rows 8 by default. A tree's surface defaults to a width of 2 × 4 + 40 plus each column's width (280 when unset), and a height of 8, plus 44 for a header, plus the visible rows times the row height. Rows changed by id with `update` are drawn again only when they are in view.

## 14. Verification

| Suite | Program | Covers |
|---|---|---|
| `decltest` | `tests/decltest.cpp` | The widgets of `gfx/scenes/widgets.json` laid out and drawn in each theme, compared with pictures from BOX; events from the pointer and keys for a button, checkbox, radio group, field with Return, select pop-up, list box, tab, slider, toolbar, window menu and close icon; `decl_set()` and `decl_get()`; the picture widgets; refusal of an oversized HVIF icon and sprite; a grid of 400 rows. K13-R01, R02, R06, R07, R08, R18 |
| `decltest` | `tests/decltest.cpp`, `painted_surface` | A surface drawn by the program's painter: opened, a part and all of it drawn again, another painter, none. K13-R36 |
| `decltest` | `tests/decltest.cpp`, `foot_and_theme` | The theme changed under a window as tall as the screen, with a foot pane and a view with an `extent`: the pane is under the window, the title on the screen, and the view as long as the window; and put low by the user, the window stays and the view ends at the pane. The same with the theme's message read late, after an open request, other words in the pane, or a move has had the pane placed by the new furniture. `rosappstest` does it with a document open in !Publish, !Folio, !Trace, !Movies, !Present, !Palette and !Shell. K13-R76, R77 |
| `decltest` | `tests/decltest_get.inc` | A text longer than the buffer of the one who reads it, from a field, a text area and a rich text: whole, copied into buffers of four sizes, handed to Set, and in the reply to a script. K13-R73 to R75 |
| `decltest` | `tests/decltest_design.inc` | Design mode: what is at a point, clicks on every kind of control, the marks, what is cut, and a table's cell. K13-R47, R48, R50 to R52 |
| `decltest` | `tests/decltest_layouts.inc` | The layouts of rr10, at two widths, and the standard pictures. K13-R38 to R41, R43, R44. BOX's `tests/run.sh` holds every older layout as it was: R42 |
| `decltest` | `tests/decltest_load.inc` | A window from a file: alone and among several, by its id, the name without its type, a save box, and each fault. K13-R37 |
| `tests/declpython.py` | `apps/python3/decl_python.c`, `declaritive.py` | Python's module, run as a task |
| `decltest` | `tests/decltest_wheel.inc` | The wheel over a list, table, textarea, picture grid and tree on a page taller than its window; a scrolling surface larger than its window; gesture ownership; Shift and sideways scrolling; no scrolling of a view the pointer is not over. K13-R16. A surface with `"wheel": true` is given the wheel as its own pointer event, `wheel LX LY`, at the pointer's place in it, three lines down and Shift's three across, with nothing scrolled; a plain surface without the key still scrolls its window and gives no event. K13-R33 |
| `decltest` | `tests/decltest_tree.inc` | Two trees, with columns, sorting, a bar column, a lazy parent and multiple selection, driven by pointer, keys, wheel and properties; a timing with 10,000 rows |
| `decltest` | `tests/decltest_links.inc` | Links and models: a click and presses firing links (copy, negation, format, table, condition, the window's title), a Set firing them and a quiet Set not, a link's change event after its cause and marked, a press made by a link, two nodes bound to a model giving one model event, `decl_model_set` with and without its event, a loop ending, a chain stopped eight deep, the listing, a bad link refused by its place, a deleted window's queued events dropped. K13-R25 to R28, R82, R83 |
| `decltest` | `tests/decltest_panes.inc`, `fills` | A fill's rows as the ROSAPPS applications have them: a stop chosen, dragged through old answers and taken off the strip; a slider dragged while the rows are set again, with its number following, and a number typed. K13-R62, R63, R64 |
| `decltest` | `tests/decltest_panes.inc` | A properties pane of !Present's: nothing cut, scrolled by the wheel and Tab, its bar only when needed, widened and narrowed by its size icon and by each edge, the pointer's shape there, its rows changed with the caret in a field; the same in Archimedes' font and Homerton Bold 13; with `DECLTEST_PANES=DIR`, all 440 panes pictured. K13-R34, R35 |
| `wimpbasic-fit` | `tests/wimpbasictest.cpp`, `run_fit` | !WimpBASIC on the MacBook Air's screen (1440 by 900 pixels) and five more of its modes, from 800 by 500 to 2880 by 1800: after each change of mode, as its window opens, with the side views wide, made small, made larger than the screen, moved to the screen's foot, and dragged by its size icon and its title bar, the program with its scroll bars is inside the window, on the screen and under no pane, and the window with its title bar is on the screen. K13-R76 to R78 |
| `wimpbasic-lower` | `tests/wimpbasictest.cpp`, `run_lower` | !WimpBASIC's tabs at the foot hidden and shown by the button, the menu and Ctrl-F7: the window takes their room and gives it back, and the button's picture changes. K13-R79 |
| `tests/panes/run.sh` | `tests/panes/panes.cpp` | Every application's panes laid out on the Mac in three fonts at three widths; run by `make test`. K13-R34 |
| `widgettest` | `tests/widgettest.cpp` | The controls of `docs/DECL-CONTROLS.md` driven by the pointer and keys: a drawing's items clicked by shape (a hollow rect, a line's width, a star's even-odd hole), dragged, raised, lowered, tagged, redrawn by their damage only, scrolled by the wheel; rich text typed (Latin-1 keys), moved through by the cursor keys, selected by a drag, a double click and Shift-click, cut and pasted with its styles, pasted as UTF-8 from the clipboard, undone and redone, styled by press, marks moved by inserts, a long text laid out one paragraph at a key, read-only, bound to a model; the tree's rows dragged before a row and into one, a drop into a descendant refused, a drop on another tree, a press on a selected row, its selection a model's, rows from a model by a link; the C++ layer. K13-R29 to R32 |
| `oberonwimptest` | `tests/oberonwimptest.cpp` | Which window has the caret when one opens, by the user and by itself; a save box of a type that has no picture, its icon dragged. K13-R54 to R56 |
| `rosapps-controls` | `tests/rosappstest.cpp` | BASIC's examples Notes, Board and Outline dropped on !BASIC and driven, Outline's row by the pointer. K13-R32 |
| `pickertest` | `tests/pickertest.cpp` | The ColourPicker for a plain task (sliders, a slider drag, a typed value, a slice click, ColourChoice and ColourChanged), then for `!Appearance` driven by script messages. K13-R11, R21 |
| `tcl-decl` | `tests/rosappstest.cpp`, `tests/rosappstest_tclshell.inc` | Declaritive windows from Tcl: a script's window clicked, its menu chosen, typed into and closed, and a save box's icon dragged to a viewer; `declaritive::text`, `draw` and `tree`. K13-R15 |
| `rosapps-examples` | `tests/rosappstest.cpp` | Declaritive's unchanged C examples `!Find` and `hello` through the SWIs on the boxes. K13-R09, R10 |
| `rosapps-sysinfo` | `tests/rosappstest.cpp` | Declaritive's unchanged Mojo example `!SysInfo`. |
| `rosapps-mojowimp` | `tests/rosappstest.cpp`, `tests/mojocontrols.mojo` | Mojo's `RichText`, `Drawing`, `Tree` and `Window.press`. K13-R29 |

`tests/suites.tab` names `decltest` (180 s on the host, 600 s on a box), `widgettest` (480 s and 400 s), `rosapps-controls` (300 s and 400 s), `pickertest` (300 s and 300 s), `rosapps-examples` (300 s on a box), `rosapps-sysinfo` (300 s on a box) and `tcl-decl` (600 s on a box) (K13-R22). `tests/run-host.sh`, `tests/run-box.sh` and `tests/gate.sh` run them (see [build and test](K20-build-test.md)).

No suite checks the memory transfer limits (K13-R12, K13-R13) or the scrap-file rule (K13-R14) on their own, nor a tree's rows saved to another task as text (DC-R05) or a drawing item's help (DC-R36).

## 15. Known limitations

- ROSLIN's Declaritive lacks three features of BOX's module: `*IconSprites` of the tool sprites, opening a window as a true menu (Open flag bit 2 opens it at the pointer), and the scrap file's type.
- The SWI table stops at Declaritive_Handles (`0xC038C`). Declaritive_Press, Declaritive_Find and Declaritive_Enumerate (`0xC038D` to `0xC038F`) are not answered, except Find in Mojo's own table.
- Declaritive_Validate reads its spec from R0 on ROSLIN, where BOX's module reads R1.
- Declaritive_Set has no flags: a quiet Set is `decl_set_ex()`'s alone. A model's change is not yet a picture widget's or a tree's value, and `maxWidth` and `maxHeight` are kept only by stacks and rows. A link targets windows of its own task only.
- The drawn controls (K13-R29) are ROSLIN's own: BOX's module has no `rich-text` or `drawing`. Rich text has no images, tables or ruler; a drawing has no curves, dashes or rotation; a tree's drag to another task gives text, not rows.
- Declaritive_Initialise gives its poll word as 0. There is no work queued from other tasks, and `decl_press()` acts at once.
- C examples that keep addresses in `int`s need memory below 2 GB, which the Mac host cannot give, so they run only on Linux.
- The tree's rows are all one height. Its cells are one line, cut with an ellipsis. Its columns cannot be resized. It has no editing in place. Its sort mark is `^` or `v` in the title text.
- A picture grid's scroll bar is Declaritive's, scrolling by rows, not the window's. File pictures are sprite files or PNG only. Painters draw in screen pixels. A properties pane's rows cannot be picture widgets.
- A field whose text exceeds 256 bytes forces a structural relayout. An option, row or tab whose index exceeds 32767 gets no icon.
- `ds_dispatch()` ignores most layout errors raised while it handles an event.
- A fit or sized window whose furniture must change is recreated, and its Wimp handle changes.
- On a screen under 1024 pixels wide !Glazier's two side panes still lie over its tree: there is no room for all three, and K13-R76 leaves them so. A window that cannot be resized, and has no foot pane, is not moved onto the screen by K13-R77.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), and its [layers](../01-high-level-design.md#5-architecture-in-layers) and [kinds of program](../01-high-level-design.md#12-the-kinds-of-program)
- [The glossary](../glossary.md)
- [wimpd](K01-wimpd.md), which draws the icons and sends the events
- [The Wimp protocol](K02-wimp-protocol.md), for the mirror and the event layout
- [The Wimp client](K03-libriscos-wimp.md), through which Declaritive makes every window and icon
- [The OS layer](K04-libriscos-os.md), for leaf names and `$TMPDIR`
- [The SWI layer](K05-swi-layer.md), which answers the Declaritive SWIs
- [The look](K10-gfx-look.md), for the theme and Skia drawing
- [ROSAPPS](K14-rosapps.md), whose shell uses Declaritive and binds engines to surfaces
- [BBC BASIC](K15-bbc-basic.md), which calls the Declaritive SWIs through `SYS`
- [Build and test](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md), [Appearance and Display](../minor/M02-appearance-display.md), [Network settings and the Keyring](../minor/M03-network-keyring.md), [Help](../minor/M04-help.md), [Music](../minor/M12-music.md) and [the desktop gadgets](../minor/M13-gadgets.md), which are Declaritive programs
- [The language runtimes](../minor/M08-languages.md) and [the development tools](../minor/M09-dev-tools.md), which give Declaritive to scripts
- `docs/ui/WIDGETS.md` and `docs/ui/TREE.md`, the program authors' guides to the picture widgets and the tree
