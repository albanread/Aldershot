# !Go

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the games](README.md) › **!Go**

The old game of black and white stones, where you surround land and your opponent's stones. You play against the computer, whose moves come from the open source engine GNU Go, or against somebody beside you.

![A game on the small board, with Black to play, in !Go](pictures/go.jpg)

## How to start

1. Open !Go. Its icon appears on the icon bar. Click it for the board.
2. You have Black, and play first. Click where two lines cross to put a stone there.
3. The computer answers with a white stone.

Begin on the board of nine by nine lines, which is what you get at first.

## The rules in short

- You take turns to place one stone. Stones never move.
- Stones of one colour that touch along the lines are a group. A group whose last empty neighbour is filled is taken off the board.
- You may not fill your own last space, and you may not at once retake a single stone and repeat the position. The board refuses such a move and says why.
- When neither side can gain more, both pass. Two passes end the game, and GNU Go counts the land.
- White gets 6.5 points, because Black plays first.

## Controls

| Key or mouse | What it does |
| --- | --- |
| SELECT | place a stone |
| P | pass |
| H | show a move |
| Ctrl-Z | take back your move and its answer |
| Ctrl-N | a new game |
| F3 | save the game |

The menu has the board's size (9, 13 or 19 lines), the players, the level from 1 to 10, the clock, Swap sides and Resign.

## Advice

- **Corners first, then sides, then the middle.** In a corner the edges do half the work of making land. On the small board, play your first stone near the middle, where it helps every side.
- **Keep your stones joined.** Two groups that are cut apart must each live alone. One strong group is worth more than two weak ones.
- **Make two eyes.** A group with two separate empty spaces inside it can never be taken. If a group cannot have two, stop adding stones to it.
- **Count the open neighbours.** A stone with only one left can be taken by the next move. Look for that on both sides before you play.
- **Do not chase a stone for its own sake.** Beginners follow the last move. Ask instead where on the whole board the largest space is.
- **Pass when there is nothing to gain.** If you pass too early you give land away. Look at every border first, and see that each is closed.
- **Watch the estimate.** After its move the computer says who it thinks is ahead. A sudden change shows you which move mattered.

## Settings worth knowing

A new size of board starts a new game. GNU Go is about as strong as a player of 5 to 8 kyu, which is well above a beginner. A game is saved as text in SGF, which other Go programs read. To open one, drop the file on the board.

If you prefer kings and queens, there is [!Chess](chess.md).
