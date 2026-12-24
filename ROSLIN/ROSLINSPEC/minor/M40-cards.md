# M40 !Cards, card games

!Cards plays card games for one player and for two, and is the framework that they are written with. This chapter specifies the program and what a game's file may do. The design, with the reasons for it, is `docs/CARDS.md`. How to write a game is `docs/CARDS-GUIDE.md`.

## 1. Purpose

| Path | Content |
|---|---|
| `apps/cards/cards.cpp`, `kept.hpp`, `Layout,a8b` | The application: its windows, and what it keeps |
| `apps/cards/src/` | The engine: the table, the pack, and Lua with the kit |
| `apps/cards/Games/` | The games, one file each |

- A **game** is a text file in Lua. Its **key** is the file's leaf name.
- A **step** is one thing that a player did, as a line of text.
- A **deal** is a game's key, its options and a number, the seed.

## 2. Context

```mermaid
flowchart LR
    U[the user] --> A["!Cards"]
    G["!Cards.Games, read-only"] --> A
    O["Choices.Cards.Games, the user's own"] --> A
    A <-->|"lines and descriptors"| E["the engine, in a cell"]
    E -->|"a picture"| A
    A --> C["Choices.Cards"]
```

## 3. Behaviour

1. The application opens each game's file and gives its descriptor to the engine. A user's game with the key of one of ours takes its place.
2. The engine reads each file and says what it holds, or why it cannot be used.
3. A deal gives the same cards from the same key, options and seed, on every machine. The same steps then give the same position.
4. After every step the engine sends the game as it is to be kept: the deal, the steps and a check. The application writes it to `Choices.Cards`. When the game is resumed the steps are played again, and it is refused if the check differs.
5. A step changes the rules' state at once. The table moves the cards afterwards, and does not delay the next step.

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M40-R01 | A game shall be added by one text file, with nothing compiled. | |
| M40-R02 | A game's file shall have no access to files, commands, a network or more than 200 MB of memory. A function of it that runs for more than one second shall be stopped, or eight for the computer's choice. | HLD-R23 |
| M40-R03 | A mistake in a game's file shall be said in words, with its line, and shall leave the position as it was. | |
| M40-R04 | While the computer or a hint chooses, reading a card that its player cannot see shall be an error. | |
| M40-R05 | When two people share a table, no hand shall be shown between turns until the next player has said that they are ready. | |
| M40-R06 | A game for one player can be undone to its beginning. A game for two cannot be undone past a card that was revealed or a turn that has passed. | |
| M40-R07 | Every action shall be possible with the keys alone. | |
| M40-R08 | The pack, its court cards and its backs shall be our own drawings. | |

## 5. Tests

| Suite | What |
|---|---|
| `cards-engine` | R02 to R06, the rules of each game, the table at six sizes and its movement |
| `cards` | The application by its windows, the pointer and the keys: R01, R03, R05, and part of R07 |
