# The picture, and slow computers

The games adjust the picture to the computer by themselves. On most computers you do not need to change anything.

## The light picture

L changes between the full picture and the light picture. It works at any time, also while the game is paused, and the choice is remembered separately for each game. The light picture has:

- fewer trees and people in the distance, and simpler shapes
- detailed shadows over a smaller area round you
- less smoothing of slanted edges
- fewer snowflakes, in !WinterGames

The game itself is the same. The marks, the waves and the courses do not change, so a medal is worth as much with either picture.

On a Raspberry Pi the games start with the light picture.

## The window's size

S changes the window through these widths: 800, 1,048, 1,200, 1,440, 1,600 and 1,920. The game omits those that do not fit on your screen. It starts at 1,200, and each game remembers its own size.

## If a game is not smooth

Try these in this order:

1. **Wait a few seconds.** At the start the game measures the computer and reduces the picture if it needs to. The first seconds can be uneven while it does so.
2. **Press L** for the light picture. It helps most when many things are in view.
3. **Press S** until the window is smaller. This helps most on a computer with a large, sharp screen.
4. **Close other windows that are moving**, such as a video or another game. They use the same graphics processor.
5. **On a laptop, connect the power supply.** On Intel computers ROSLIN keeps the graphics processor fast during a game only when the computer is not running on its battery.

If a game shows only a few pictures each second whatever you do, its picture is probably being drawn by the main processor, because the graphics processor could not be used. !WinterGames manages 6 or 7 pictures a second in that way on a Raspberry Pi 400, which is too slow to play. A 2018 Mac mini manages 43 to 45 in !Kerbtide.

## What to expect

| Computer | What we have seen |
|---|---|
| Raspberry Pi 400, 4 GB | From rr38 the four games are drawn at a steady 30 pictures a second, with more detail than before |
| Raspberry Pi 5 | All four at a steady 30 |
| Mac mini 2018 | All four at 60 a second, with a few late pictures |
| MacBook Pro 2019 | All four at 60 a second, and sharper than on the mini |
| MacBook Air M4 | !WinterGames and !Surftide at 58 to 60 a second. |

[Four games, one bay and a mountain](../making/01-how-they-work.md) explains how the games decide what to draw.
