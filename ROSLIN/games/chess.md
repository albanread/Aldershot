# !Chess

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the games](README.md) › **!Chess**

Chess in a window, against the computer or somebody beside you. The computer's moves come from the open source engine Stockfish, at ten levels from gentle to very strong.

![A game against the computer on the solid board in !Chess](pictures/chess.jpg)

## How to start

1. Open !Chess. Its icon appears on the icon bar. Click it for the board.
2. You have White. Drag a piece, or click it and then its square. The squares it may go to are marked.
3. The computer answers.

Begin at level 1 if you are new to chess. The game is set to level 3 at first.

## Controls

| Key or mouse | What it does |
| --- | --- |
| SELECT, drag or click and click | move a piece |
| ADJUST, drag | turn the solid board |
| Ctrl-Z | take back your move and its answer |
| H | show a move |
| F | see the board from the other side |
| V | the flat board or the solid one |
| Ctrl-N | a new game |
| F3 | save the game |

## The menu

| Menu | What is in it |
| --- | --- |
| Game | New game, Undo, Hint, Swap sides, Flip board, Promote to |
| Players | White, Black, Two players, Engine against engine |
| Level | 1 to 10 |
| Clock | none, or 5, 10 or 30 minutes each |

## The line under the board

While the computer thinks, the line shows how many moves deep it looks, who is ahead, and the best play it sees. The number is in pawns and always from White's side: +1.0 means that White is about a pawn ahead, and a minus means that Black is.

## Advice

- **Change one level at a time.** The level sets both the strength and the time: level 1 thinks for a tenth of a second and level 10 for a whole one, at full strength. When you win twice in a row, go up one.
- **Before every move, ask what the last one attacks.** Most games between beginners are lost by a piece left where it can be taken for nothing.
- **Bring out your knights and bishops first, then castle.** Do not move one piece again and again while the others stay at home.
- **Use Undo to learn.** When the number under the board falls suddenly, your last move was the mistake. Take it back and look for the reason.
- **Ask for a hint after you have chosen your move, not before.** Then compare the two.
- **Choose the piece before you promote.** A pawn that reaches the far side becomes what Promote to says. Set it before you make the move if you want a knight.
- **Watch the engine play itself.** Engine against engine, at a middle level, is a good way to see how a won game is finished.

## Settings worth knowing

A game is saved as text in PGN, which other chess programs read. To open one, drop the file on the board. You then play on for the side whose turn it is. !Chess asks before it throws away a game that you have not saved.

Players of another board game may like [!Go](go.md).
