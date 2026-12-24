# Making a scene by hand

`!Diorama` makes 3D scenes with the mouse. You drag shapes into a view, give them colours and materials, and say what moves. The result is a file that any program with Declaritive can show, in any language, and that a window made in `!Glazier` shows with no program at all.

This chapter makes two scenes. The first is an orrery, in which the Earth goes round the Sun and the Moon round the Earth. The second is a teapot. Each takes about ten minutes. Then it shows how a program uses them.

## The window

Double-click `!Diorama` in Apps, in the folder Editors. Then click SELECT on its icon on the icon bar. A new scene has a floor, and the sun shines on it.

![!Diorama with a few things in the scene](../pictures/diorama.png)

| Where | What |
|---|---|
| Left, above | the shapes, and below them the looks, such as gold and glass |
| Left, below | the things in the scene, by name, and its light and camera |
| Middle | the scene |
| Right | the properties of what is chosen |

To look from another side, drag on the floor or beside it. Turn the wheel to go nearer. The toolbar's cubes look from a corner, the front, the side and above.

A length of 1 is whatever you say it is: a metre, an inch, or the distance to the Sun. A new box is 1 each way.

## An orrery

**The floor.** Click `Floor` in the list at the left. Among its properties, set **Colour** to `#1C2840` and press Return. A field that you click has a caret. Ctrl-U clears it.

**The Sun.** Double-click **Ball** among the shapes. A ball appears in the middle of the scene, and it is chosen. Set these properties, with Return after each:

| Property | To |
|---|---|
| Name | `Sun` |
| Across | `0` |
| Up | `1.2` |
| Forward | `0` |
| Wide | `1` |
| Colour | `#FFC24A` |

*All together* is ticked for a ball, so High and Deep follow Wide. Without the tick the ball would become an egg.

Now find **Glowing** among the looks, below the shapes, and double-click it. A look goes to whatever is chosen. You can also drag it onto a thing.

**The Earth.** Double-click **Ball** again, and set:

| Property | To |
|---|---|
| Name | `Earth` |
| Across | `2.5` |
| Up | `1.2` |
| Forward | `0` |
| Wide | `0.6` |
| Colour | `#3C78C8` |
| Goes | In a circle |
| Seconds | `12` |

*Goes* is under Movement, and its button shows the choices. A line in the scene shows the way that the Earth will go. Things go round the middle of the scene, which is where the Sun is.

**The Moon.** Double-click **Ball** once more:

| Property | To |
|---|---|
| Name | `Moon` |
| Across | `3.2` |
| Up | `1.2` |
| Forward | `0` |
| Wide | `0.18` |
| Colour | `#D8D4C8` |

Then drag `Moon` onto `Earth` **in the list**. The Moon stays where it is, but it is now *within* the Earth: it goes wherever the Earth goes, and its place is measured from the Earth. Set *Goes* to In a circle and *Seconds* to `3`. It circles the Earth, since that is the middle of what it is within.

**The brass.** The arm that carries the Earth is a tube on its side. Double-click **Tube**, and set:

| Property | To |
|---|---|
| Name | `Arm` |
| Rolled | `90` |
| Wide, Deep | `0.05` |
| High | `5` |
| Across, Up, Forward | `0`, `1.2`, `0` |
| Turns | Round, like a top |
| Seconds for once | `12` |

It turns once in the time that the Earth takes, and so stays with it. Add two more tubes, a `Post` 0.12 wide and 0.8 high, and a `Foot` 0.9 wide and 0.12 high, both at Across 0 and Forward 0. For each, click *Stand it on the ground* on the toolbar. Give all three the look **Brass**.

To see all of it, click the floor, then press Escape and **F**. Escape chooses nothing, and F looks at what is chosen, or at everything if nothing is.

Click the arrow on the toolbar to set it going. Click it again to stop, and everything returns to where it began. Nothing can be changed while it moves.

![The orrery](../pictures/diorama-orrery.png)

Press F3, type a name, and drag the icon to a directory display. A scene's file has a type of its own, Scene3D, and a double-click opens it here.

## A teapot

Begin a new scene, and double-click a shape for each of these. An entry left empty is as it comes.

| Shape | Name | Across | Up | Wide | High | Deep | Also |
|---|---|---|---|---|---|---|---|
| Ball | `Pot` | 0 | | 1.3 | 1 | 1.3 | first take the tick from *All together*, and at the end click *Stand it on the ground* |
| Ball | `Lid` | 0 | 0.96 | 0.56 | 0.2 | 0.56 | |
| Ball | `Knob` | 0 | 1.1 | 0.14 | 0.14 | 0.14 | then tick *All together* again |
| Ring | `Handle` | -0.7 | 0.55 | 0.8 | | | *Tipped* 90 |
| Rod | `Spout` | 0.8 | 0.3 | 0.9 | | | |
| Ring | `Foot` | 0 | 0.09 | 0.8 | | | |

Forward is 0 for all of them.

Now make one thing of the six. Click `Pot` in the list with SELECT and the other five with ADJUST. Click **Make a group** on the toolbar, and set the group's name to `Teapot`. It moves as one from now on, and a look goes to every part of it: double-click **Enamel**.

![The teapot](../pictures/diorama-teapot.png)

A click in the scene chooses the whole group. A second click chooses the part that is under the pointer.

### Turned shapes and rods

**Turned** makes what a potter's wheel or a lathe makes. *Its outline...* in its properties opens a drawing of half of it, from the middle outwards. Drag a point and the shape follows. *Another point* adds one after the chosen point.

A **Rod** goes smoothly through its points, which show in the scene as small balls. Click one, then drag it by its arrows. *Its ends meet* makes a loop of it.

## Light, and a picture

`Sunlight`, `Sky and mist` and `Camera` are at the end of the list. Click one to see its properties. A handle in the scene moves the Sun. Drag a **Lamp** from the shapes for a light nearer by. A scene can have four.

The lamp and ball on the toolbar shows the scene by following the light. Reflections are then true, glass bends what is behind it, and shadows are soft. The picture grows finer while you do nothing.

![The teapot, by following the light](../pictures/diorama-traced.png)

To keep one, click `Camera`, set its size under *Traced picture*, and click *Make the picture...*. It is made of what the scene's camera sees. That is what you see, until you click *Put it where I am*, which leaves the camera there while you look elsewhere.

## In a program

A window shows a scene file by naming it:

```json
{ "type": "view3d", "id": "view", "width": 640, "height": 480, "scene": "<MyApp$Dir>.Orrery" }
```

In `!Glazier` choose the 3D view and drop the scene's file on the window: its name goes in **Scene file**. You can type the name there too. *Edit the scene...* below it opens the scene here.

To change it while the program runs, find a thing by its name. A thing within another has a path:

```python more
scene = scene3d.Scene(win, "view")
scene.find("Sun").colour(1, 0.2, 0.1)
scene.find("Earth/Moon").show(False)
```

`!Diorama` writes a first program for you: click MENU, then File, *A program that shows it*, in Python, BBC BASIC or C++. [3D views](13-3d-views.md) has everything that a program can do with a scene.

| Keep in the scene's file | Keep in the program |
|---|---|
| shapes, places, looks and names | what a click does |
| light, sky and the camera | what the user may move |
| movement that goes on for ever | movement that depends on something |

## Keys

| Key | |
|---|---|
| F3 | save |
| Ctrl-Z, Ctrl-Y | undo, and do again |
| Ctrl-D | another the same |
| Ctrl-G, Ctrl-U | make a group, undo the group |
| M, T, S | handles to move, turn or size |
| G | stand it on the ground, or on what is below it |
| F | look at what is chosen |
| 0, 1, 2, 3, 4 | look from a corner, the front, the side, above, or through the camera |
| Delete, Escape | delete, choose nothing |

## See also

- [3D views](13-3d-views.md), for the scene in a program
- [What !Glazier is](../glazier/01-what-glazier-is.md), for the window round it
