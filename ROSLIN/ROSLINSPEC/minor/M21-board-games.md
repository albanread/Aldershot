# M21 Board games: !Chess and !Go

!Chess and !Go are ROSLIN's board games. !Chess plays chess against Stockfish, and !Go plays the game of Go against GNU Go. Either can also be a board for two people at one machine. Each is two programs: a front end, which is a Wimp [task](../glossary.md#t) with one [Declaritive](../key/K13-declaritive.md) window, and an engine, which is a program of its own spoken to over a pipe. The two front ends share a small library in `apps/boardgames/`: the link to the engine and a software renderer for the boards.

## 1. Purpose

This document specifies the two front ends, the shared library, and the build of the two engines. It describes how a front end starts and speaks to its engine, how it keeps the rules of its game, how it draws its board, what files it reads and writes, and how the engines are built from pinned inputs.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `apps/boardgames/engine.h`, `engine.cpp` | 45, 145 | `bg::LineEngine`: an engine as a child process, spoken to in lines |
| `apps/boardgames/raster.h`, `raster.cpp` | 101, 384 | `bg::Canvas`: pixels, anti-aliased polygons, a 3D scene with a depth buffer |
| `apps/boardgames/spec.md` | 354 | The games' own specification, with its requirements B1.1 to B8.3 |
| `apps/chess/chess.h`, `chess.cpp` | 91, 730 | The rules of chess, FEN, SAN and PGN, in namespace `ch` |
| `apps/chess/chessview.h`, `chessview.cpp` | 48, 416 | The flat and solid boards and their pieces, in namespace `cv` |
| `apps/chess/chessapp.cpp` | 885 | !Chess's front end |
| `apps/go/go.h`, `go.cpp` | 71, 440 | The rules of Go and SGF, in namespace `gg` |
| `apps/go/goview.h`, `goview.cpp` | 25, 138 | The Go board |
| `apps/go/goapp.cpp` | 708 | !Go's front end |
| `apps/chess/chess.mk` | 57 | The build rules of both games |
| `apps/chess/pins.txt`, `apps/go/pins.txt` | 5, 4 | The engines' pinned inputs |
| `apps/chess/patches/l3-unknown-cpus.patch`, `apps/go/patches/gg-sort-empty.patch` | | ROSLIN's changes to the engines |
| `tools/build-chess-engines.sh` | 151 | Builds an engine from its pinned inputs |
| `tools/boardgame-notices.py` | 50 | Writes an engine's `NOTICES` file |
| `apps/chess/!Run,feb`, `!Boot,feb`; `apps/go/!Run,feb`, `!Boot,feb` | 4 each | The Obey files |

The following terms are used throughout.

- An **engine** here is a game-playing program, not a [ROSAPPS engine](../glossary.md#e). It has no page and no shell. It reads commands on its standard input and writes answers on its standard output.
- **UCI** is the Universal Chess Interface, the line protocol that Stockfish speaks.
- **GTP** is the Go Text Protocol, version 2, the line protocol that GNU Go speaks.
- **FEN** is the one-line notation for a chess position. **SAN** is standard algebraic notation for a chess move, such as `Nf3`. **PGN** is the text format for a chess game.
- **SGF** is the Smart Game Format, the text format for a game of Go.
- A **search** is one request for a move: a `go` command to Stockfish or a `genmove` or `reg_genmove` command to GNU Go.

## 2. Context

```mermaid
flowchart LR
    Filer["Filer"] -- "!Run" --> FE["!RunImage: chessapp or goapp"]
    FE -- "Declaritive window" --> Wimpd["wimpd"]
    FE -- "commands on stdin" --> Eng["Engine: Stockfish 19 or GNU Go 3.8"]
    Eng -- "answers on stdout" --> FE
    FE -- "OS_File, save box" --> Files["PGN or SGF text files"]
    Pins["pins.txt and caches/chess"] --> Build["tools/build-chess-engines.sh"]
    Build --> Eng
```

The front ends are ROSLIN's own code under the MIT licence. Stockfish is under GPL-3.0 and GNU Go is under GPL-3.0 or later. No part of an engine is linked into a front end, into libriscos or into any other ROSLIN program. The front end starts the engine as a child process and speaks to it only by its protocol on a pipe. Each application directory carries the engine's `NOTICES` and its whole source.

Each front end keeps the rules of its game itself. Every move is checked by the front end, whoever makes it. Loading, saving and undo therefore work when the engine is not running.

## 3. Behaviour

### 3.1 Start-up

1. The user runs `!Chess` or `!Go`. `!Run,feb` sets `Chess$Dir` or `Go$Dir`, runs `IconSprites` on the application's sprites, and runs `!RunImage` with its arguments. `!Boot,feb` sets the same variable and loads the sprites. Neither application claims a file type.
2. The front end finds its directory from `Chess$Dir` or `Go$Dir`, converted with `ro_host_path()`. Without the variable it uses the directory of `/proc/self/exe`.
3. It joins the desktop with `decl_initialise()` and creates its window, its Info window and a save box of file type &FFF from JSON specs. The window has an icon bar icon, a tick of 20 centiseconds and key input.
4. It starts the engine (section 3.2). If that fails, the players become "Two players" and the status line says that the engine cannot start, with the reason.
5. It starts a new game. Each argument that does not begin with `-` is loaded as a game, and the window is opened.

The window holds, top to bottom: each side's name and clock, the board as a Declaritive surface, a status line, the engine's line, and a hidden `state` text node.

### 3.2 The engine link

`bg::LineEngine::start()` checks that `<dir>/Engine` is executable and makes two pipes. The child:

1. puts itself in a process group of its own;
2. on Linux, asks to be killed when its parent dies (`PR_SET_PDEATHSIG` with `SIGKILL`), and exits at once if the parent has already gone;
3. takes the pipes as its standard input and output, and `/dev/null` as its standard error;
4. closes descriptors 3 to 255 and runs `Engine`.

The front end makes its end of the engine's output non-blocking. It watches that descriptor with a [poll word](../glossary.md#p) (`wimp_poll_word()`). When the descriptor is readable the word is set, and the front end reads every whole line the engine has written. A line not yet ended waits for the next read. The desktop never waits for the engine.

Each search has a number. A new game, a load, an undo or a new search raises the number. An answer is acted on only when it belongs to the latest search. An answer to an overtaken search is ignored.

When the user quits, the front end sends `quit` and calls `stop(2000)`. `stop()` waits up to 2 seconds for the engine to end, in steps of 20 ms. It then sends `SIGTERM` to the engine's process group, and then `SIGKILL`, and reaps the engine. It always sends `SIGKILL` to the group at the end, to end anything the engine started.

### 3.3 !Chess

At start the front end sends Stockfish `setoption name Hash value 32`, its skill level, `ucinewgame` and `isready`.

- **Rules.** `chess.cpp` knows every legal move: castling, en passant, promotion and the rule that no move may leave the mover's king in check. It ends the game on checkmate, stalemate, the third repetition of a position, the fifty-move rule, and too little material to mate. A position's key for repetition is its FEN without the move clocks.
- **Moving.** A piece is moved by dragging it with Select to its square, or by clicking it and then its square. A pawn that reaches the last rank becomes the piece chosen in Game > Promote to, which is the queen at first.
- **The engine's turn.** The front end sends the game as a `position` command, then `go movetime T`. It plays the engine's `bestmove` on the board as if the user had made it.
- **Level.** Level L, from 1 to 10, sets Stockfish's `Skill Level` to (L - 1) x 20 / 9, rounded. The move time is 100 x L milliseconds. The level starts at 3.
- **Hint.** Hint sends `go movetime 1000` and marks the answer on the board without playing it.
- **Undo.** Undo takes back the last move. While the side to move is the engine's, and the players are not "Engine against engine", it takes back another, so that it is the user's turn again.
- **The engine's line.** An `info` line with a depth, a score and a principal variation becomes text: the score in pawns from White's side, or which side mates in how many, then at most ten moves of the variation in SAN. The line is shown on the window's tick.
- **Views.** The flat board is drawn as polygons. The solid board is a 3D scene drawn with the shared renderer's depth buffer and perspective camera. The renderer also finds the square under the pointer through the perspective. In the solid board, dragging with Adjust turns the board. Flip board turns either view to the other end.

### 3.4 !Go

- **Rules.** `go.cpp` keeps the board, captures, the ko point and suicide. A move that is not legal is refused with the reason. The board is 9, 13 or 19 lines, 9 at first, and the komi is 6.5.
- **Keeping the engine in step.** Before each search the front end sends `boardsize`, `clear_board`, `komi`, `level` and then a `play` command for each set-up stone and each move of the game. It then sends `genmove`, or `reg_genmove` for a hint. The engine's position is therefore rebuilt from the front end's game each time, and undo needs no command of the engine's.
- **The end.** Pass is a menu item and the key P. Resign ends the game. After two passes the front end asks the engine for `final_score`. Without an engine, `area_result()` counts each side's stones and surrounded points, with the komi. After each engine move the front end asks for `estimate_score` and shows it in the engine's line.

### 3.5 Menus and keys

Both windows' menus have Info, Save as, Game, Players, Level (1 to 10), Clock (None, 5, 10 or 30 minutes a side) and Quit. !Chess's Game menu has New game, Undo, Hint, Swap sides, Flip board and Promote to, and its View menu has Flat board and Solid board. !Go's Game menu has New game, Undo, Hint, Pass, Resign, Swap sides and Board size. The Players menu offers "You play White", "You play Black", "Two players" and "Engine against engine". The engine's items are shaded when there is no engine.

| Key | !Chess | !Go |
|---|---|---|
| F3 | Opens the save box | Opens the save box |
| Ctrl-Z | Undo | Undo |
| Ctrl-N | New game | New game |
| H | Hint | Hint |
| F | Flip board | |
| V | The other view | |
| P | | Pass |

### 3.6 Clocks

With a clock chosen, each side has that many minutes. The side to move's clock runs. The front end keeps each position's time left for both sides, so that undo gives back the time each side had. A side whose time runs out loses.

### 3.7 Files

- A game is saved through the save box as text of file type &FFF: PGN for chess and SGF for Go.
- A file dropped on the window or on the icon bar icon, or given as an argument, is loaded. !Chess reads a PGN file's first game. !Go reads an SGF file's main line with its board size, komi and set-up stones. A move in the file that is not legal stops the load with an error box, and the game on the board is kept.
- Quit, Message_PreQuit, a new game, another board size and a game opened all ask the question about work that is not saved (K03, section 8.11), while the game has moves that were not saved and has not ended.

### 3.8 The state node

Each window keeps a hidden text node, `state`, for the test suites to read through [script messages](../key/K13-declaritive.md#810-script-messages). For !Chess it holds `fen`, `moves`, `turn`, `result`, `engine`, `level`, `view`, `hint`, `board` and `status` fields separated by `|`. For !Go it holds `size`, `moves`, `turn`, `result`, `engine`, `level`, `captures`, `hint`, `board`, `saved` and `status`, and a second hidden node, `points`, holds the board as rows of `.`, `X` and `O`.

### 3.9 Building an engine

`tools/build-chess-engines.sh ENGINE TARGET OUT` builds `stockfish` for !Chess or `gnugo` for !Go, for `aarch64` or `x86_64`.

1. It reads each line of the application's `pins.txt`: a file, its SHA-256, the URL it came from and its licence. Each file must be in `CHESS_CACHE` (the tree's `caches/chess`) with that hash. Nothing is fetched.
2. It applies each patch in the application's `patches/` folder, and stops if one does not apply whole.
3. For Stockfish it checks that the neural network the source names is in the cache and that its name carries the first 12 digits of its own SHA-256. It builds with Stockfish's Makefile, `zig c++` for the musl target, `ARCH=armv8` or `x86-64-sse41-popcnt`, and a fixed `SOURCE_DATE_EPOCH`. The network is built into the program.
4. For GNU Go it first builds the whole of GNU Go once for the build machine, because its pattern compilers must run there and write C. A directory used as a lock lets only one build do this at a time. It then compiles the same objects, the generated C among them, with `zig cc` for the target, and links them statically.
5. It checks that `Engine` is a static program.
6. It writes `Source/` with the pinned tarballs unchanged, the build script, the pins file and the patches. It runs `tools/boardgame-notices.py`, which writes `NOTICES`: each input's URL, hash and licence, the licence and author files its tarball carries, and the head of each patch.

`apps/chess/chess.mk` copies the front end to `!RunImage`, and `Engine`, `NOTICES` and `Source/` into `!Chess` or `!Go`. It adds the application's vector icon with `tools/appicons.py`.

## 4. Requirements

- **M21-R01** No part of Stockfish or GNU Go shall be linked into a front end or any other ROSLIN program. A front end shall reach its engine only through its protocol on a pipe. (HLD-R01)
- **M21-R02** Each application directory shall carry, beside `Engine`, its `NOTICES` and its corresponding source in `Source/`.
- **M21-R03** The engine build shall refuse an input whose SHA-256 differs from its pin, and a patch that does not apply, and shall fetch nothing.
- **M21-R04** The engine shall run in a process group of its own, with its standard error discarded, and on Linux shall be killed when the front end dies.
- **M21-R05** The front end shall read the engine's answers without blocking, through a poll word on the pipe. (HLD-R06)
- **M21-R06** The front end shall act only on the answer to its latest search.
- **M21-R07** On quit, the front end shall send `quit`, wait up to 2 seconds, and then end the engine's process group with `SIGTERM` and `SIGKILL`.
- **M21-R08** The front end shall check every move against its own rules, whoever makes it, and shall refuse a move that is not legal.
- **M21-R09** When the engine cannot be started, the front end shall say why, play as a board for two people and shade the engine's menu items.
- **M21-R10** A move in a loaded file that is not legal shall stop the load with an error, and the game on the board shall be kept.
- **M21-R11** Nothing shall discard a game that has unsaved moves and has not ended, the desktop's shutdown included, without asking.
- **M21-R12** The front end shall draw its board in its own process, into its window's surface. (HLD-R08)
- **M21-R13** Undo shall give back to each side the clock time it had before the moves taken back.

## 5. Interfaces

### 5.1 Provided: programs

| Program | Arguments | Purpose |
|---|---|---|
| `!Chess.!RunImage` (`chessapp`) | `[FILE]` | The desktop program. FILE is a PGN game. |
| `chessapp --selftest` | | The rules', the files' and the renderer's tests. Prints `ALL PASSED` or `SELFTEST FAILED` and the count. |
| `chessapp --pictures DIR` | | The same tests, and the two views written as `DIR/flat.ppm` and `DIR/solid.ppm`. |
| `!Go.!RunImage` (`goapp`) | `[FILE]`, `--selftest` | The same for Go. FILE is an SGF game. |
| `make chess-selftest` | | Runs both self-tests on the build machine. |

### 5.2 Provided: the shared library

| Interface | Purpose |
|---|---|
| `bg::LineEngine::start(exe, argv, why)` | Starts an engine. Returns false with the reason in `why`. |
| `send(line)` | Sends one line. A line end is added. |
| `lines()` | Returns the whole lines read since the last call, and sets `ended()` when the pipe closes. |
| `read_fd()`, `running()`, `ended()`, `pid()` | The descriptor to watch and the engine's state. |
| `stop(grace_ms)` | Ends the engine as section 3.2 describes. |
| `bg::Canvas` | A canvas of `0xAARRGGBB` pixels, top row first, with a depth buffer. It draws anti-aliased polygons and depth-buffered triangles, and inverts the camera to find a point on the board under the pointer. |

### 5.3 Used

| Component | What is used |
|---|---|
| [Declaritive](../key/K13-declaritive.md) | The window, the surface, the menus, the save box, the icon bar icon, drops, keys, ticks and script messages |
| [libriscos: the Wimp client](../key/K03-libriscos-wimp.md) | `wimp_poll_word()` on a descriptor, painting the surface, `wimp_report_error_ex()` |
| [libriscos: the OS layer](../key/K04-libriscos-os.md) | `ro_host_path()` for RISC OS names |
| [Build and test](../key/K20-build-test.md) | zig for the musl targets, `tools/appicons.py`, the suites |

## 6. Configuration and files

| Item | Meaning |
|---|---|
| `Chess$Dir`, `Go$Dir` | The application's directory, set by `!Run` and `!Boot` |
| `CHESS_CACHE` | Where the engine build finds its pinned inputs |
| `CHESS_JOBS` | The engine build's parallel jobs, 4 by default |
| `!Chess.Engine`, `!Go.Engine` | Stockfish 19 and GNU Go 3.8, static musl programs |
| `NOTICES`, `Source/` | The engine's notices and source |

The engines' inputs are `sf_19.tar.gz` and the network `nn-1a298aa575a0.nnue` for Stockfish, and `gnugo-3.8.tar.gz` for GNU Go. `l3-unknown-cpus.patch` stops Stockfish aborting when the processor's cache list names processors it does not know, as in a box given the host's processor. `gg-sort-empty.patch` stops GNU Go sorting an empty list, which is undefined behaviour.

## 7. Errors and limits

| Condition | Result |
|---|---|
| `Engine` missing or not executable | The status line says that the engine cannot start; the board is for two players |
| The engine ends by itself | The status line says that the engine has stopped; the board is for two players and the engine's items are shaded |
| An illegal move by the user | The move is refused and the status line says why |
| An illegal move in a file | An error box names the move; the game on the board is kept |
| An input missing or with the wrong hash | The engine build stops naming the file |
| A stale GNU Go host-build lock | Cleared after 600 one-second waits |

The engine's line shows at most ten moves. The level is 1 to 10. A Go board is 9, 13 or 19 lines.

## 8. Verification

The suites are rows of `tests/suites.tab`, run by `rosappstest` in a box. See [a row of the suites table](../key/K20-build-test.md#71-a-row-of-testssuitestab).

| Suite | What it checks |
|---|---|
| `rosapps-chess` | !Chess started, its icon clicked, the board drawn, moves by click and by drag, one refused, the engine answering, a hint, undo, the game saved as PGN by the save box, a PGN file dropped and loaded, the solid board drawn in perspective and flipped, Quit, and no engine left running, nor after the program is killed |
| `rosapps-go` | !Go started, the board drawn, a stone played and answered, one refused, a hint, undo, a pass answered, the game saved as SGF, an SGF file with a capture dropped and loaded, Quit, and no engine left running, nor after the program is killed |

The suites are in `tests/rosappstest_chess.inc`. The self-tests check move generation against published counts, SAN, FEN and PGN each way and the end-of-game rules for chess; captures, suicide, ko, area counting and SGF each way for Go; and the renderer for both.

## 9. Known limitations

- The komi is always 6.5, and there are no handicap stones.
- Games are saved as text files of type &FFF, so a double-click on one opens a text editor, not the game.
- Promote to, turning the solid board, the clocks, Swap sides and Engine against engine are not driven by the suites.
- On the Mac host the engines, which are Linux programs, are not run.
- The engines are built for the two Linux targets only. GNU Go's pattern compilers run on the build machine.

## 10. Related documents

- [High-level design](../01-high-level-design.md), especially [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program)
- [Glossary](../glossary.md)
- [Declaritive: declared windows](../key/K13-declaritive.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [Arcade games](M22-arcade-games.md)
- `apps/boardgames/spec.md`, the games' own specification
