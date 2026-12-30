# !Turtle

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Turtle**

Turtle graphics is a way to learn programming by drawing: you steer a turtle around a sheet, and it leaves a line behind it. !Turtle shows the demonstrations that come with Python, with the program on the left and its picture on the right.

![!Turtle: a star of many colours](pictures/turtle.jpg)

## How to start

1. Open !Turtle from the Languages tab of !Launch.
2. Press MENU over its window, and choose `Examples > yinyang`. The program appears on the left.
3. Click **START**. The turtle draws on the right. **STOP** ends it, and **CLEAR** empties the sheet.
4. Read the program while it draws, and follow the turtle line by line.

`Examples` has nineteen. `rosette` and `peace` are short ones to read. `nim` is a game against the computer, `colormixer` has three turtles to drag, and `paint` lets you draw with the mouse.

## Write your own

1. Open [!IDLE](idle.md), and choose `File > New File` from its menu.
2. Type this.

```python
import turtle
t = turtle.Turtle()
for i in range(36):
    t.circle(80)
    t.left(10)
turtle.done()
```

3. Press F5 and save it as `rings.py`. A window opens and the turtle draws thirty-six circles.

## Advice

- **Do not name your program `turtle.py`.** Python then imports your file in place of its own, and nothing works.
- **Change an example in !IDLE.** What you type over the program in !Turtle does not change what **START** draws. In !IDLE, choose `File > Open Module...`, type `turtledemo.yinyang`, save it under your own name with `File > Save As...`, and press F5.
- **Speed the turtle up.** `t.speed(0)` is the fastest, and `t.speed(1)` is slow enough to follow.
- **Make the letters larger to show a class.** `Fontsize`, on the menu, enlarges the program text.
- **Keep `turtle.done()` as the last line.** It holds the window open when the drawing is finished.

## More

- [Turtles and windows in Python](../ROSLINLANG/python3/riscos/06-tkinter.md)
- [The Python book](../ROSLINLANG/python3/README.md)
- [!Logo](logo.md) is the language that the turtle came from.
