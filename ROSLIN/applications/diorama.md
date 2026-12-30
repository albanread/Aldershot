# !Diorama

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Diorama**

!Diorama makes 3D scenes from simple shapes, with colours, materials, light and movement. Use it for a picture, for a model to print, or for a scene that a program of yours will show. You need no experience of 3D.

![!Diorama: a sun, the Earth and the Moon on a blue floor](pictures/diorama.jpg)

## How to start

1. Open !Diorama from the Editors tab of !Launch, and click its icon. A floor appears, with the sun on it.
2. Double-click **Ball** among the shapes at the left.
3. Find **Gold** among the looks, below the shapes, and drag it onto the ball.
4. Drag the ball to move it along the floor. Drag the floor itself to look from another side, and turn the wheel to go nearer.
5. Double-click **Box**, and then **Glass**. A look that you double-click goes to what is chosen.
6. Click the lamp and ball on the toolbar. The scene is drawn again with true reflections. It grows finer if left alone. Click again to go back.
7. Press F3, and drag the icon to a Filer window to save.

## Common tasks

| To do this | Do this |
| --- | --- |
| Turn a thing, or change its size | press T or S, and drag the handles; M brings the arrows back |
| Give an exact place or size | type it in the properties at the right |
| Choose several things | click the others with ADJUST |
| Join them | Ctrl-G |
| Put a photograph round a thing | drag the picture onto it |
| Make something go round | in its properties, set **Goes** to In a circle, and click the arrow on the toolbar |
| Make a finished picture | MENU > `File > Traced picture` |

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-Z, Ctrl-Y | undo, do again |
| Ctrl-D | another the same |
| G | stand it on the ground |
| F | look at what is chosen |
| 0, 1, 2, 3 | look from a corner, the front, the side, above |
| Escape | choose nothing |

## Files

A scene is saved as a Scene3D file. !Diorama also takes in models as glTF, OBJ or STL, and writes OBJ, and STL for a 3D printer.

## Advice

- **Press G after you change a size.** It puts the thing back on the floor, or on what is under it.
- **Drag one thing onto another in the list to join their movement.** A moon dragged onto a planet goes wherever the planet goes.
- **If you are lost, press Escape and then F.** You see the whole scene.
- **Stop the movement before you edit.** While the scene plays or is being traced, a drag only changes your view.
- **Name what a program will use.** A program finds a thing by its name, to move it or to know that it was clicked.
- **Decide what 1 means.** A new box is 1 each way. Call it a metre or an inch, and keep to it.

## More

- [Making a scene by hand](../ROSLINLANG/declaritive/controls/14-making-a-scene.md) makes an orrery and a teapot, step by step.
- `File > A program that shows it` writes one in Python, BBC BASIC or C++. [3D views](../ROSLINLANG/declaritive/controls/13-3d-views.md) says what it can then do.
- [!Glazier](glazier.md) puts a scene in a window. [!Orrery](examples.md#orrery) is an example program.
