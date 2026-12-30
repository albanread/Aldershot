# !Logo

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Logo**

Logo is the language of the turtle, a pen that moves and turns as you tell it. You can draw a star in the first minute, and behind the turtle is a whole language of words, lists and procedures. ROSLIN's Logo is our own and follows Berkeley Logo (UCBLogo), so books and programs for that Logo suit this one.

![!Logo: a rosette of squares, and the lines that drew it](pictures/logo.jpg)

## How to start

1. Open !Logo from the Languages tab of !Launch. Its window has the turtle's picture at the top and a `?` below it, where you type.
2. Type `repeat 5 [forward 100 right 144]` and press Return. The turtle draws a star.
3. Now teach it a word of your own. Type these lines, with Return after each.

```logo
to star :size
repeat 5 [forward :size right 144]
end
clearscreen
repeat 12 [star 100 right 30]
```

4. Type `star 200`. The size is yours to choose each time.
5. Press MENU over the window, and choose `File > Save`. The file holds the procedures you have made.

## Common tasks

| To do this | Do this |
| --- | --- |
| Run a ready made program | `Examples`, then a part and a program |
| Read an example before it runs | `Read it first`, in the example's submenu |
| Change a procedure | type `edit "star`, change it, and press Ctrl-F2 |
| See the picture alone | `Screen > Full screen` |
| See the names of your procedures | type `pots` |
| Use the picture in a document | `File > Export Picture as Draw...` |

## Keys

| Key | What it does |
| --- | --- |
| Up, Down | bring back the lines you typed before |
| Escape | stop a program, or clear the line |
| Ctrl-F2 | in the editor, define what is there |
| Escape | in the editor, leave it and change nothing |

## Files

A Logo file is text. A double-click runs it, and so does a drop on the window. The picture is saved as a Draw file, whose lines stay sharp at any size, or as a sprite.

## Advice

- **Use the editor to change a procedure.** If you type `to star` a second time, Logo answers that it is already defined. `edit "star` replaces it.
- **Bring the turtle back to where it began.** A procedure that ends in the place and direction it started from can be used inside any other. For a closed shape, the turns add up to 360.
- **Stop the recursion first.** In a procedure that calls itself, write the line that ends it, such as `if :size < 8 [stop]`, before the rest. Escape rescues you if you forget.
- **Mind the quotes and colons.** `"size` is the word, `:size` is its value, and a bare `size` is a procedure to run.
- **Begin with Polygons, Tree and Words among the examples.** Each opens with notes on how it works, and leaves its procedures for you to try with other numbers.
- **Write longer programs in !Code.** `Workspace > Edit all in !Code` opens all your procedures there, and each save there defines them here.

## More

- [The Logo book](../ROSLINLANG/logo/README.md) teaches the language and lists every word of it.
- [Logo on ROSLIN](../languages/Logo/README.md) is a short article.
- [!LogoIDE](logoide.md) makes programs with windows and buttons, in Logo.
- [!Turtle](turtle.md) has turtle graphics in Python.
