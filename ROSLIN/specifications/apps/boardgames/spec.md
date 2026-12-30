# !Chess and !Go: specification

!Chess and !Go are ROSLIN's board games: chess, and the game of Go, each
played against an open-source engine or between two people at one
machine. They are built the way ROSLIN builds an application with an
engine, **two processes and one protocol**, as !Nvim is:

```
!Chess.!RunImage   the front end: a Wimp task, one Declaritive window with
                   the board, the clocks and the engine's line
!Chess.Engine      Stockfish 19, its own program, spoken to in UCI over a
                   pipe on its stdin and stdout

!Go.!RunImage      the front end, the same shape, the Go board
!Go.Engine         GNU Go 3.8, its own program, spoken to in GTP over a pipe
```

Nothing of either engine is linked into a front end. The front ends are
ROSLIN's own code (MIT), and keep the rules of each game themselves, so
that a move is checked, a game is read and written, and undo works whether
or not the engine is running. The look is our own: the boards, the pieces
and the stones are drawn by our code, and copy no other program's.

This document says what each part shall do, one behaviour to a
requirement, in the "shall" form ROSLIN's specifications use (EARS). A
requirement is named by its section and number, B3.4 for section 3's
fourth.

## 1. The engines: what we use, and why

### 1.1 Chess: Stockfish (recommended, used)

| | |
|---|---|
| version | Stockfish 19 (tag `sf_19`, 5 September 2026) |
| licence | GPL-3.0 (`Copying.txt`) |
| source | `https://github.com/official-stockfish/Stockfish/archive/refs/tags/sf_19.tar.gz`, 291,206 bytes |
| network | `nn-1a298aa575a0.nnue`, 98,511,183 bytes, from `https://tests.stockfishchess.org/api/nn/nn-1a298aa575a0.nnue`; its name is the first 12 digits of its own SHA-256, which the build checks |
| protocol | UCI, lines on stdin and stdout |
| build | C++17, no libraries; static against musl with `zig c++`; ARCH `armv8` (aarch64, NEON) and `x86-64-sse41-popcnt` (x86_64: every Intel Mac we run, the 2013 Mac Pro included) |
| size | about 100 MB a CPU, almost all of it the network, which is built into the program |
| patch | `apps/chess/patches/l3-unknown-cpus.patch`: in a box given the host's CPU (QEMU `-cpu host`), the L3 cache's sibling list names the host's CPUs, which Stockfish's NUMA code then looked up and aborted on |

Stockfish is the strongest open-source chess engine, small to build, and
needs nothing but a C++ compiler. Its `Skill Level` (0 to 20) and a move
time per level give the levels a person can beat.

### 1.2 Go: GNU Go (recommended, used now)

| | |
|---|---|
| version | GNU Go 3.8 (19 February 2009, the last release) |
| licence | GPL-3.0 or later (`COPYING`) |
| source | `https://ftp.gnu.org/gnu/gnugo/gnugo-3.8.tar.gz`, 3,200,454 bytes |
| network | none: its knowledge is pattern databases compiled into it |
| protocol | GTP 2, lines on stdin and stdout |
| build | C89; its pattern compilers (`mkpat`, `mkeyes`, `uncompress_fuseki`, `joseki`, `mkmcpat`) run on the build machine and write C, which is then built static against musl with `zig cc` for each CPU |
| size | about 7 MB a CPU |
| patch | `apps/go/patches/gg-sort-empty.patch`: `gg_sort` of an empty list is undefined behaviour, which clang -O2 turns into an assertion on the first `genmove` |

GNU Go plays at about 5 to 8 kyu: a fair game for a beginner and a club
player alike, at once, on any machine, with no network file to fetch.

### 1.3 Go: KataGo (recommended later, not used yet)

KataGo (MIT, `https://github.com/lightvector/KataGo`, v1.18.2 of
30 August 2026) is far stronger, and its analysis (win rate, score lead,
ownership) is what a Go player wants from a hint. It needs: the Eigen
library for a CPU build (MPL-2.0, header-only, about 2.7 MB), zlib, and a
network file from `https://katagotraining.org/networks/` (from 10 MB for a
small b10 network to about 100 MB for b18); and it is slow without a GPU
in a box. It also speaks GTP, with its own `kata-analyze`, so the front
end's engine link (section 3) takes it without change. Stage 5 (section 9)
adds it as a second engine the user may choose, once its downloads are
agreed.

### 1.4 The engines' licences in ROSLIN

- B1.1 Each engine shall be a program of its own, `Engine` in its
  application directory, which the front end starts as a child process
  and speaks to only by its protocol on a pipe. Nothing of an engine shall
  be linked into a front end, into libriscos or into any other ROSLIN
  program.
- B1.2 Each application directory shall carry, beside its engine, a file
  `NOTICES` that names the engine, its version, where its source came from
  with its SHA-256, and its licence's whole text, as the engine's tarball
  carries it.
- B1.3 Each application directory shall carry the engine's corresponding
  source, `Source/` with the pinned tarball unchanged and the build script
  that made the engine from it, so that the source goes wherever the
  program goes (GPL-3.0 section 6).
- B1.4 The engines' inputs shall be pinned by SHA-256 in
  `apps/chess/pins.txt` and `apps/go/pins.txt` (the form of
  `apps/nvim/pins.txt`), and the build shall refuse an input whose hash
  differs. The build shall need no network.
- B1.5 ROSLIN's NOTICE shall name both engines among the GPL programs kept
  as programs of their own.

## 2. Scope

| part | source |
|---|---|
| the engine link: a child process, lines each way | `apps/boardgames/engine.cpp`, `.h` |
| the renderer: pixels, polygons, a 3D scene with a depth buffer | `apps/boardgames/raster.cpp`, `.h` |
| the clocks | in each front end |
| chess's rules, FEN, SAN, PGN | `apps/chess/chess.cpp`, `.h` |
| the chess pieces, flat and solid | `apps/chess/chessview.cpp`, `.h` |
| !Chess's front end | `apps/chess/chessapp.cpp` |
| Go's rules, SGF | `apps/go/go.cpp`, `.h` |
| the Go board and its stones | `apps/go/goview.cpp`, `.h` |
| !Go's front end | `apps/go/goapp.cpp` |
| the engines' build | `tools/build-chess-engines.sh`, `apps/chess/pins.txt`, `apps/go/pins.txt` |
| the build rules, for both games | `apps/chess/chess.mk` |
| the tests | each front end's `--selftest` (rules, files, renderer, on the Mac); the box suites `rosapps-chess` and `rosapps-go` (`tests/rosappstest_chess.inc`) |

## 3. The engine link (both)

- B3.1 The front end shall start its engine when it starts, in a process
  group of its own, with a pipe on its stdin and one on its stdout, and
  with the engine killed if the front end dies (`PR_SET_PDEATHSIG`).
- B3.2 The front end shall send one command a line and read the engine's
  answers a line at a time, without blocking the desktop: the engine's
  pipe is watched by a poll word, and a line not yet whole waits.
- B3.3 While the engine is thinking, the desktop shall go on: the window
  redraws, its menus open, and the clocks run.
- B3.4 When the user quits, the front end shall ask the engine to quit
  (`quit`), wait up to two seconds, and then end its process group.
- B3.5 If the engine cannot be started, or ends by itself, the front end
  shall say so in the status line and go on as a board for two people;
  the engine's menu items shall be shaded.
- B3.6 An answer to a command that was overtaken (a move taken back, a new
  game, a game loaded while the engine was thinking) shall be ignored: each
  search is numbered, and only the latest one's answer is acted on.

## 4. The window (both)

- B4.1 The application shall put its icon on the icon bar when it starts.
  SELECT on the icon shall open the game's window; MENU shall give Info and
  Quit.
- B4.2 The window shall show, top to bottom: the two players' names and
  clocks with the side to move marked, the board, a status line (whose
  move, check, the result) and the engine's line (section 7).
- B4.3 The board shall be drawn to fit the window: resizing the window
  shall draw the board at the largest size that fits, square.
- B4.4 The window's menu shall have: Info; Save as (a save box); Game
  (New game, Undo, Hint, Swap sides; and in !Chess Flip board and Promote
  to, in !Go Pass, Resign and Board size); Players (You play White
  or Black, Two players, Engine against engine); Level (1 to 10, the
  current one ticked); Clock (None, 5, 10, 30 minutes a side); View
  (!Chess only: Flat board, Solid board); Quit.
- B4.5 Keys with the caret in the board shall be: F3 the save box, Ctrl-Z
  Undo, Ctrl-N New game, H Hint; in !Chess, F Flip board and V the
  other view; in !Go, P Pass.
- B4.6 A file dropped on the window or the icon bar icon shall be loaded
  if it is a game in the application's format, and refused with an error
  box saying why if it is not.
- B4.7 A file given to `!Run` (a double-click on a game file) shall be
  loaded when the window opens.
- B4.8 The save box shall save the game as text (file type `fff`) in the
  application's format: dragged to a directory display, or with a full
  pathname typed and OK.
- B4.9 Quit with a game in progress that has not been saved shall ask,
  with Discard, Cancel and Save (docs/UNSAVED.md), and so shall New game and
  opening another game; Quit with a game saved, or finished, or not
  begun shall not ask.
- B4.10 The window shall say what it shows in a hidden `state` node, for
  the box suites to read with Declaritive's scripting (section 8).

## 5. !Chess

### 5.1 The rules

- B5.1 !Chess shall know every legal move: castling (not out of, through
  or into check, and only with king and rook unmoved), en passant (on the
  move after the double step only), promotion to queen, rook, bishop or
  knight, and no move that leaves the mover's king in check.
- B5.2 A move that is not legal shall be refused: the piece goes back to
  its square and the status line says "That move is not legal".
- B5.3 !Chess shall say check, and end the game on checkmate, stalemate,
  the third repetition of a position, the fifty-move rule, or too little
  material to mate (king against king, king and one minor piece against
  king, kings and bishops all on one colour).
- B5.4 A pawn that reaches the last rank shall become the piece chosen in
  Game > Promote to (Queen, the default; Rook; Bishop; Knight).

### 5.2 Playing

- B5.5 A piece shall be moved by dragging it with SELECT to its square, or
  by clicking it and then clicking its square. While a piece is picked up,
  the squares it may go to shall be marked.
- B5.6 The last move's two squares shall be marked, and a king in check
  shall be marked.
- B5.7 When it is the engine's turn, the front end shall send the game's
  moves (`position startpos moves ...`, or `position fen ...` for a game
  set up from a FEN) and `go movetime T`; the engine's `bestmove` shall be
  played on the board as if the user had made it.
- B5.8 Level L (1 to 10) shall be Stockfish's `Skill Level` (L - 1) x 20 /
  9, rounded, with a move time of 100 x L milliseconds; level 10 is full
  strength at one second a move.
- B5.9 Hint shall ask the engine for its best move in the position (`go
  movetime 1000`), without playing it, and mark the move on the board and
  say it in the status line in SAN ("Hint: Nf3").
- B5.10 Undo shall take back the last move, and, when the engine made that
  move in answer to the user's, the user's move too, so that it is the
  user's turn again. Undo shall go back as far as the game's first move.
- B5.11 Swap sides shall give the engine the side the user had, and the
  engine shall move if it is now its turn.

### 5.3 The two views

- B5.12 The flat board shall be eight by eight squares in two tones, with
  the files a to h and ranks 1 to 8 written at its edges, and the pieces
  drawn as our own outlined shapes: White's light with a dark edge, Black's
  dark with a light edge.
- B5.13 The solid board shall be drawn in three dimensions by our own
  software renderer: the board as a slab with its squares, seen in
  perspective from behind the side whose move it is from the user's side,
  and each piece a solid of revolution (the knight with a head of its own),
  shaded by one light, hidden surfaces removed by a depth buffer.
- B5.14 In the solid board, moves shall be made as in the flat board: the
  square under the pointer is found through the perspective, and a picked
  up piece follows the pointer over the board.
- B5.15 In the solid board, dragging with ADJUST shall turn the board
  about its centre, and the view shall keep that angle until Flip board or
  a new game.
- B5.16 Flip board shall turn either view to the other side's end.

### 5.4 PGN

- B5.17 Save shall write the game as PGN (the PGN standard's export
  format): the seven tag pairs (Event, Site, Date, Round, White, Black,
  Result), a FEN and SetUp tag for a game not from the usual start, then
  the moves in SAN with move numbers, wrapped at 79 characters, and the
  result.
- B5.18 Load shall read a PGN file's first game: its tags, its moves in
  SAN (with or without check marks, annotations `!?`, comments `{}` and
  `;`, variations `()` and numeric annotation glyphs, which are skipped),
  and its result; a move that is not legal in the position shall stop the
  load with an error box naming the move and its number, and leave the
  game that was on the board.
- B5.19 A game saved and loaded again shall be the same game: the same
  moves, the same position, the same result.
- B5.20 After a game is loaded, a person playing against the engine shall
  play on as the side to move, so that the engine does not move at once
  (likewise in !Go).

## 6. !Go

- B6.1 !Go shall play on a board of 9, 13 or 19 lines (Game > Board size;
  9 to start), with komi 6.5 by default, Black first.
- B6.2 A stone shall be placed by clicking an empty point; a point where a
  stone may not go (occupied, suicide, or retaking a ko at once) shall be
  refused, saying why.
- B6.3 Stones left without liberties by a move shall be taken off, and the
  captures counted for each side.
- B6.4 Pass shall be a menu item and a key (P). Two passes in a row shall
  end the game, and the engine's count (`final_score`) shall be shown as
  the result ("B+3.5"); with no engine, the area count of the stones and
  the empty points each side surrounds alone.
- B6.5 Resign shall end the game with the other side the winner.
- B6.6 When it is the engine's turn, the front end shall send `play` for
  each move made since its last, then `genmove`; the engine's answer, a
  point or `pass` or `resign`, shall be played on the board.
- B6.7 Level L (1 to 10) shall be GNU Go's `level L`.
- B6.8 Hint shall ask for the engine's move without playing it
  (`reg_genmove`) and mark that point.
- B6.9 Undo shall take back the last move (and the engine's answer before
  it, as B5.10), on the board and in the engine (`undo`).
- B6.10 The engine's line shall show its estimate of the score
  (`estimate_score`) after each of its moves.
- B6.11 The board shall be drawn in our own look: a wooden board, its lines
  and star points, stones lit from the top left with a soft shadow, the
  last move marked, coordinates A to T (no I) and 1 to N at its edges.
- B6.12 Save shall write SGF (FF[4], GM[1]): SZ, KM, the players, the
  result, then each move as `;B[cd]`, a pass as `B[]`.
- B6.13 Load shall read an SGF file's main line: SZ, KM, AB and AW setup
  stones, and the moves; a move that is not legal shall stop the load as
  B5.18.

## 7. The clock and the engine's line (both)

- B7.1 With a clock set, each side shall have that time for the game; the
  side to move's clock shall run, to the second, and stop when it moves.
- B7.2 A side whose time runs out shall lose ("White's time is up"), unless
  the other side cannot win (chess: too little material, then a draw).
- B7.3 Undo shall give back to each side the time it had before the move
  taken back.
- B7.4 The engine's line shall show what the engine is thinking while it
  thinks: for chess, the depth, the score in pawns from White's view (or
  "mate in N"), and the principal variation in SAN, at most ten moves; for
  Go, as B6.10.
- B7.5 The engine's line shall be updated at most five times a second.

## 8. The tests

- B8.1 Each front end shall have a `--selftest`, run on the Mac by make:
  for chess, move generation counted from five positions (perft, against
  the published counts), SAN, FEN and PGN each way, the end-of-game rules;
  for Go, captures, suicide, ko, area counting and SGF each way; for both,
  the renderer (a polygon and a depth-buffered triangle drawn to known
  pixels).
- B8.2 The box suites `rosapps-chess` and `rosapps-go` shall play as a
  person plays, in an Arm box and an Intel box: the application started
  from its `!Run`; its icon on the icon bar; its window and board drawn
  (pixels); a new game started; moves made by clicking and by dragging,
  and one refused; the engine answering; a hint; undo; the game saved by
  the save box and the file checked; a game file dropped on the window and
  loaded; for chess, the solid view drawn (the board in perspective: its
  far rank narrower than its near one); Quit; and no engine left running.
- B8.3 Each check in the suites shall be able to fail: an engine that never
  answers, a board not drawn, a move not refused, a file not written, a
  view not changed and an engine left running each fail one.

The `state` node's text is, for !Chess:
`fen=FEN|moves=N|turn=w|result=*|engine=idle|level=L|view=2d|hint=-|board=X,Y,S|status=TEXT`,
and for !Go:
`size=N|moves=N|turn=b|result=-|engine=idle|level=L|captures=B,W|hint=-|board=X,Y,S|saved=1|status=TEXT`, with the board in a second hidden node, `points`,
where `board` is the board's top left and a square's (or a line's
spacing's) size in OS units from the surface's top left, and `points` is
the board as rows of `.`, `X` (Black) and `O` (White), joined by `/`.

## 9. Stages

1. The specification, the engines built for both CPUs, the front ends
   with the rules, both views, the files, the clock, the suites. (Done.)
2. Walked on a real machine, a workflow for each menu entry, with screen
   dumps.
3. Engine against engine, and a game's moves listed in a pane beside the
   board, each clickable to go back to that position.
4. The solid board on the GPU, through ROSLIN's GL presenter, when the
   software renderer is too slow on a large window.
5. KataGo as !Go's second engine (1.3), chosen in Choices, once its
   downloads are agreed.
6. File types of their own for PGN and SGF, so that a double-click opens
   them.

## 10. What the code does not keep yet

Stage 1 is done. What it does not yet keep, or keeps without a suite to
prove it:

- B4.8: games are saved as text (`fff`), so a double-click on one opens
  !Edit, not the game (stage 6).
- B5.4 (the Promote to menu), B5.15 (ADJUST turning the solid board),
  B5.16 in the flat board, B7 (the clocks), Swap sides and Engine against
  engine are in the code but not driven by the suites; the self-test covers
  promotion in SAN and PGN.
- B5.13: the knight's solid is a lathed foot with an extruded head, plainer
  than the other pieces.
- B6.1: the komi is 6.5 always; there is no menu to change it, nor for
  handicap stones.
- B8.2 is met in the boxes only: on the Mac the engines (Linux programs)
  are not run, and the parts say SKIP.
- Stage 2, the walk on a real machine, is not done.
