# !Cards

!Cards plays card games. Klondike, Spider, FreeCell, Pyramid and Golf are for one player. Gin Rummy and Cribbage are for two, and you play them against the computer or against another person at the same table. You can also add games that you or somebody else has written.

## The first five minutes

1. Open `Apps.Games` and double-click !Cards, then click its icon on the icon bar. The window shows all the games.
2. Click **Klondike**. The cards are dealt.
3. Press F1 to read how it is played. The rules stay open beside the table for as long as you want them.
4. Drag a card onto one that is a rank higher and of the other colour. If the card may not go there, it returns.
5. Click the stock, at the top left, to turn a card over.
6. Click **Hint** when you cannot see a move, and **Undo** when you regret one.

![Klondike, a few moves after the deal](../pictures/cards-01.jpg)

## Common tasks

### Moving cards

There are three ways to move a card, and you can use whichever suits you:

- **Drag it.** The cards that lie on it come too, if the rules let them move together. A pile that accepts the card is outlined while the card is over it.
- **Click it, then click where it goes.**
- **Double-click it**, or click it with Adjust. It goes to where it fits best.

You never have to wait for a card to land before you make the next move.

### Playing with the keys

The arrow keys move an outline from card to card. Return picks a card up or puts it down. While you hold a card, Tab moves to the next pile that accepts it, and Escape puts it back. Shift-Return sends a card to where it fits best. D turns a card from the stock.

### Choosing how hard it is

Click **New game with...**. Each game has its own choices, such as one, two or four suits in Spider. They are kept for the next game of that kind.

### Playing a deal again

Every deal has a number, which is shown in the window's title. To play it again, or to give it to a friend, type the number in **New game with...**. The same number is the same deal on every machine.

### Playing against another person

Click **New game with...** and choose **Another person at this table**. After each turn all the cards are covered, and the table waits until the next player clicks **I am ready**. The table then turns round, so your own cards are always nearest to you.

### Playing against the computer

The computer cannot see your cards. It chooses from its own hand and from what has been shown, as you do.

### Leaving a game and coming back

Close the window, choose another game or shut the computer down. The game on the table is kept, one for each kind, and continues when you choose it again. However, a new deal replaces it.

### Making the cards easier to read

Choose **Choices...** from the menu. **A colour for each suit** makes clubs green and diamonds blue. You can also choose the backs, the colour of the table and the speed at which the cards move. A larger window has larger cards, and they are always sharp.

### Seeing how you have done

**Scores...** on the menu shows the games you have played and won, your best score and how many you have won in a row. A game that you leave for a new deal after making a move counts as played. Games between two people are not counted.

### Adding a game

A game is one short text file. Drop it on !Cards, and it is dealt at once and appears with the others from then on. To change it, choose **Your own games** and **Open their folder** from the menu, edit the file and choose **Read them again**. If there is a mistake in it, !Cards tells you which line it is in.

To write a game, hold Shift and double-click !Cards to open it as a directory, and read `Adding`. It makes a whole game step by step, and needs no experience of programming.

A game's file can do nothing except play cards, so a game from a stranger cannot harm your files.

## Buttons and menus

| Button | Key | What it does |
| --- | --- | --- |
| Games | Ctrl-G | shows all the games |
| New game | Ctrl-N | deals the same game with other cards |
| New game with... | Ctrl-O | deals with choices of your own |
| Undo, Redo | U, R | takes back a move, or makes it again |
| Hint | H | shows a move that you could make |
| Finish | F | does the tidying, when only that is left |

The other buttons, at the foot of the window, belong to the game. Gin Rummy has Pass, Knock and Sort, for example.

In a game for two you cannot undo a move that showed you a card or ended your turn.

## Files

!Cards keeps the game on the table, your choices and your scores in `Choices.Cards`. Your own games are in `Choices.Cards.Games`.
