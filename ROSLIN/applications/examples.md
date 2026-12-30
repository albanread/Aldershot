# The example programs

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **The example programs**

These sixteen small programs are on the Examples tab of !Launch. Six are written in Mojo, a compiled language with the look of Python. The other ten draw in three dimensions, and are written in C, C++ and Python. Each is short enough to read in an evening.

## Get the source and change it

For the ten in 3D:

1. Open [!Code](code.md) from the Editors tab.
2. Choose `New from sample` from the Project menu, and choose the program by its name.
3. You have a copy of your own in `projects`, in Home. Its README says how the program is made, and what to try.
4. Press Ctrl-F5 to build it and start it.

You can also read them where they are, in `Documents.Samples.Languages`, in Home. The C and C++ programs are in `c` and `cpp`, and the Python ones in `python`.

The Mojo programs Mandel, Shapes, Window and Workers are in `Documents.Samples.Examples.Mojo`. Copy one to a folder of your own and double-click it. It opens in !Code, and Ctrl-F5 builds and runs it. For Shapes, choose `Run in GraphTask` from the Project menu first. [The Mojo book](../ROSLINLANG/mojo/README.md) teaches the language.

## In all the 3D programs

| To do this | Do this |
| --- | --- |
| Turn the thing, or walk round it | drag with SELECT |
| Come nearer, or go back | the mouse wheel |
| See what else it can do | MENU over the window |
| Bring back a window that you closed | click the icon on the icon bar |

!Fells is the exception: you walk in it, and dragging looks about. A computer that cannot draw 3D pictures says so in the window. [The chapter on 3D views](../ROSLINLANG/declaritive/controls/13-3d-views.md) teaches you to make a picture like these.

## !Mandel

![!Mandel: the Mandelbrot set in bands of colour](pictures/mandel.jpg)

The Mandelbrot set, in a small window. Click with SELECT to go in, twice as near each time, and with ADJUST to come out. It works with whole numbers only, as a program for an early Arm would, so nine steps in is as far as it goes. Click on the edge of the black shape, where the bands crowd together: that is where the detail is. The source is `Mandel.mojo`. For a finer picture see !Workers, below.

## !Shapes

![!Shapes: a house, hills, a star and the sun](pictures/shapes.jpg)

A house under the sun, and a white star that turns as it goes to and fro over them. It draws as a BBC BASIC program does, with circles, rectangles and triangles, in a screen of its own that [!GraphTask](graphtask.md) shows. Press a key to stop it. It also stops by itself after 1,500 frames. The source is `Shapes.mojo`.

## !Window

![!Window: a small window with one line of text](pictures/window.jpg)

The smallest desktop program: a window with one line of text. Close the window and the program ends. The source, `Window.mojo`, is about twenty lines, and shows the loop that every program on the desktop has. Begin with it if you want to write one from the ground up.

## !Workers

![!Workers: the Mandelbrot set against blue](pictures/workers.jpg)

The Mandelbrot set again, larger and in full colour, with the work shared among the computer's processors. The picture fills in rows as they are finished. Click with SELECT to go in at that point, and with ADJUST to come out. The line at the top gives the time that it took, and how many workers there were. You can click again before a picture is finished, and it starts on the new one. The source is `Workers.mojo`: it gives each row to a worker as a job of its own.

## !MojoControls

![!MojoControls: a text editor, counters to drag, and a tree of jobs](pictures/mojocontrols.jpg)

Three larger parts that a window can have: text with styles, a drawing and a tree. Select some of the notes and click **Bold** or **Italic**, and click again to take it away. Drag the red and blue counters about the board, or click one to bring it to the top. Drag a task in the tree to put it in another order, or under the other heading. The line at the foot says each thing that the program was told. Its source is [mojocontrols.mojo](https://github.com/albanread/roslin-source/blob/main/src/ROSLIN/tests/mojocontrols.mojo), in our public repository.

## !MojoLinks

![!MojoLinks: a slider, a field and buttons that follow each other](pictures/mojolinks.jpg)

A slider and a number that show one value: move either and the other follows. A note under them says the volume too, and turning off **Sound** shades both. **Loud** sets the value from the program, and **Read it** reads it back. Most of this is done with no program at all, by links that the window's description contains. Its source is [mojolinks.mojo](https://github.com/albanread/roslin-source/blob/main/src/ROSLIN/tests/mojolinks.mojo), in our public repository.

## !Vase

![!Vase: a blue and white china vase on a wooden table](pictures/vase.jpg)

A glazed pot on a table. `Glaze`, on the menu, has Cobalt, which is blue and white, Celadon and Tenmoku. `Turn to the front` puts the pot back. The pot is one curved line turned about an axis. The source is `vase.c`, and it uses OpenGL directly.

## !Fells

![!Fells: a lake between steep green hills](pictures/fells.jpg)

Hills and lakes to walk in. It walks by itself along the shore until you take over with the cursor keys, or with W, A, S and D. Up and down go forward and back, left and right turn, and A and D step aside. With a game controller, the left stick walks and the right one looks. It begins in the evening, and `Time of day` on the menu has Morning and Noon too. Choose `Walk by itself` to give it back the way. The source is in C, in three parts: the walk, the land and the light.

## !Orrery

![!Orrery: a clockwork model of the planets on a wooden table](pictures/orrery.jpg)

A model of the planets as a clockmaker would build it, with brass wheels to turn them. Click a planet and the line below says how long it takes to go round the sun. **Speed** sets how many days go by in a second. The menu has `Start again` and `Look from the front`. The sizes and distances are not to scale, or you could not see most of the planets. The source is `Orrery.cpp`.

## !Soldiers

![!Soldiers: toy soldiers marching round a pile of letter blocks](pictures/soldiers.jpg)

An officer, two drummers and eight men, all clockwork, on parade round a playroom rug. Click one and he salutes. After a minute and a half the springs run down and they stop: click **Wind them up**. Choose `Go along with them` from the menu to march beside them. The source is `Soldiers.cpp`. It shows how a leg carries its boot, and how a foot stays still on the ground while the soldier passes over it.

## !Teapot

![!Teapot: a white teapot on a wooden stand](pictures/teapot.jpg)

Martin Newell measured his teapot in 1975 to have something to draw, and 3D programs have drawn it ever since. This one is made from his numbers. `Made of` on the menu has China, Copper, Silver, Glass and Squares. Squares show how a flat picture lies on a round pot. Choose `Spin` to stop it turning, and a pot at rest gives the computer no work. The source is `teapot.c`, and is a good first one to read, for a scene does the drawing.

## !Gears

![!Gears: three gear wheels turning together](pictures/gears.jpg)

Three toothed wheels that turn each other. The number at the left is the frames drawn in a second, and it is never more than the screen shows. **Speed** sets how fast the wheels go. At nought they stop, and nothing is drawn. The source is `gears.c`, the shortest of those that use OpenGL directly.

## !StillLife

![!StillLife: a bottle, a glass, a candle and two lemons before a mirror](pictures/stilllife.jpg)

A bottle, a glass of water, a candlestick, two lemons and a steel ball, with a mirror behind them. While you turn it, it is drawn at once. Leave it still, and the way of the light is followed through the glass and off the mirror: the picture is rough at first and grows finer, and the line at the foot says how far it has come. `Light` has Morning, Cloudy noon and Candle. `Save picture` makes a large PNG picture while you go on. The source is `stilllife.c`.

## !ModelView

![!ModelView: a model of a red and white lighthouse](pictures/modelview.jpg)

A viewer for 3D models, and useful in itself. Double-click a glTF, OBJ or STL file, or drop it on the window. `Models` on the menu has a lighthouse, a boat and a bracket to begin with. The line at the foot gives the size, and the name of a part that you click. The slider cuts through the model from the front, which shows whether a part to be printed is hollow. `Save as` writes STL for a 3D printer, OBJ, or a picture. The source is `ModelView.cpp`.

## !Cradle

![!Cradle: Newton's cradle, with five steel balls](pictures/cradle.jpg)

Newton's cradle: five steel balls in a row, each on two wires. Click a ball to lift it and those outside it, and let them go. Lift two, and two fly up at the other end. **Balls** and **Let go** do the same, and **Slowly** shows it at a fifth of its speed. The source is `cradle.py`, in Python. It knows only that balls fall, and what happens when two meet, and the rest follows.

## !Knots

![!Knots: a knot in red glaze, with sliders for its shape](pictures/knots.jpg)

A rope that goes round a ring and through it as many times as you say. Set **Times round** to 2 and **Times through** to 3 for the simplest knot. If both numbers can be divided by the same number, as 4 and 6 can, you have several ropes, linked. There is a slider for the thickness, and lists for the colour and the finish, which may be Rope, Glaze, Brass or Glass. **Tie another** chooses for you. The source is `knots.py`, in Python.

## More

- [The Declaritive book](../ROSLINLANG/declaritive/README.md) is about windows and everything in them, in each language.
- [The article on Mojo](../languages/Mojo/README.md) tells what Mojo is.
- [!CppIDE](cppide.md) runs the C++ programs with F5.
