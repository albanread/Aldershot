# M41 !Diorama, the maker of 3D scenes

!Diorama makes the scenes that [the 3D view](M36-3d-view.md) shows, by hand. It is to a scene what !Glazier is to a window. This chapter specifies the application. The design, with the reasons for it, is `docs/DIORAMA.md`, and the user's guide is the Declaritive book's chapter [Making a scene by hand](../../ROSLINLANG/declaritive/controls/14-making-a-scene.md).

## 1. Purpose

Someone who writes no program wants a picture with depth: a plan of a room, a model of a machine. Someone who does write one wants to place things by eye and not by numbers.

| Path | Content |
|---|---|
| `apps/diorama/diorama.cpp` | The application: windows, files, save boxes, its end |
| `apps/diorama/maker.hpp` | One scene being made |
| `apps/diorama/turns.hpp`, `programs.hpp` | Turns and places; the programs it writes |
| `apps/diorama/Layout,a8b` | Its windows |
| `tools/diorama-parts.py` | The pictures of its shapes, looks and tools |

- A **thing** is a shape or a group in the scene, a **look** what it seems to be made of.
- What is **chosen** has the handles and the properties.
- An **aside** is a mark of the editor's in the view, such as where a lamp is.

## 2. Context

```mermaid
flowchart LR
    U[the user] --> D["!Diorama"]
    D -->|"decl_scene_*"| S["the 3D view's scene (M36)"]
    D -->|"Scene3D, &A62"| F[(a file)]
    G["!Glazier: Edit the scene"] -->|opens| F
    F --> P["a program, in any language"]
```

## 3. Behaviour

1. A scene has one window: the shapes, the looks and the tree of things on the left, the scene in the middle, the properties on the right. Several may be open.
2. The scene shown is the only copy. A change is made to it, and its text before the change is kept for Undo, with the names that the editor has for the things.
3. A shape dropped on the view stands on what is under it. A look dropped on a thing, or double-clicked, is given to it and to all within it.
4. A click chooses the outermost group, a second click the thing within. ADJUST adds and takes away. A thing is dragged along its level, by steps of the grid; a sheet only by its handles. A drag beside the things turns the view.
5. Dragged onto another in the tree, a thing goes within it and stays where it is in the scene.
6. A click on the shapes, the list or the toolbar leaves the keys with the scene, so that Escape, F and the others work after it. A thing that is added has its properties shown from its name.
7. While the scene plays, or its light is followed, the mouse changes nothing but the view.
8. A new scene's camera is the user's view, until it is put somewhere. A loaded scene's is its own.
9. A picture dropped on a thing is put over it. A model is read by `roslin-model` in its cell (M36). A scene opens in a window of its own.
10. It writes a Scene3D file, a traced picture, an STL or OBJ model, and a program in Python, BBC BASIC or C++.
11. While a scene has changes that are not saved, a copy of it is written to `Choices/Diorama.Recovery` once nothing has changed for five seconds, and at least each minute. If the application is stopped by a fault, its next start offers the copy, to open, to leave for later or to delete. A save, Discard and a quit that has asked remove it. The user's own file is written only by a save (`docs/UNSAVED.md`).

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M41-R01 | A scene shall look the same in a program as it does here, traced or not. | |
| M41-R02 | A file that is opened and saved with no change shall be the same, byte for byte. | |
| M41-R03 | Nothing of the editor's own shall be in a file, a traced picture or a model. | |
| M41-R04 | Every change of the scene shall be undone and done again. Looking round shall not count as a change. | |
| M41-R05 | What is typed in a property shall be taken before any other command is obeyed. | |
| M41-R06 | Whatever the mouse does to a thing's place, turn or size shall be possible by typing. | |
| M41-R07 | A file from elsewhere shall be read as M36 reads it, and a damaged one refused in words. | HLD-R23 |
| M41-R08 | Closing a window, or the desktop, with something unsaved shall ask. | |
| M41-R09 | While !Diorama has a scene that is not saved, it shall keep a copy of it in Choices, and shall offer the copy after it has stopped without a proper end. | |

## 5. Files

`Home.Choices.Diorama` has the panes' widths, as lines of "name value": `pane.side`, `pane.props`.

`Home.Choices.Diorama/Recovery` has the copies of scenes that are not saved. Only its owner can read it.

## 6. Verification

`dioramatest`, on the Mac and in the boxes, works it by the pointer and the keys, reads the files that it makes, and follows the book's chapter step by step. The part `making` of `scene3dtest` tests what it asks of the 3D view. `recover-diorama` tests R09: it kills !Diorama with unsaved work and starts it again.

## 7. Known limitations

- A scene of 250,000 triangles moves at 60 pictures a second on the MacBook Pro, and one of 2,000,000 on the 2013 Mac Pro. ARM machines and the Mac mini have not been measured.
- The programs that it writes are Python, BBC BASIC and C++. The other languages load the same file (M36).
- Movement is turning and one path for each thing. There is no timeline.
- A mesh cannot be changed point by point.
- The outline of a turned shape is on one drawing, with no grid.

## 8. Related documents

- `docs/DIORAMA.md`, `docs/VIEW3D.md` section 11
- [The 3D view](M36-3d-view.md)
