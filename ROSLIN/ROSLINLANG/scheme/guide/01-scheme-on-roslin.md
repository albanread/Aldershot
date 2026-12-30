# Scheme on ROSLIN

Scheme on ROSLIN is Chez Scheme 10.4.1, a complete implementation of the R6RS standard with many extensions, presented as a desktop application called `!Scheme`. This chapter describes the application: what it contains, how to start it, and how it fits into the desktop. The [IDE chapter](02-the-ide.md) describes its window, and [Running programs](03-running-programs.md) describes the other places a program can run.

## The parts of `!Scheme`

`!Scheme` is an [application directory](../glossary.md#a), which is a directory whose name starts with `!` and which the Filer shows as one icon. It contains these parts.

| Part | What it is |
|---|---|
| `!Boot` | An [Obey file](../glossary.md#o) that the Filer runs when it first sees the application. It sets up the `*Scheme` command and the file type. |
| `!Run` | The Obey file run when you double-click the application. It starts the front end. |
| `!RunImage` | The front end: a RISC OS task, a program that owns windows on the desktop. It creates the `!Scheme` window, menus and save box, and passes your actions to the engine. |
| `Engine-aarch64` or `Engine-x86_64` | The engine: a 64-bit Linux program that contains Chez Scheme, with its two boot files built in, and the editor and REPL. There is one file for each kind of processor. |
| `Scheme` | The Scheme tree: `init.ss`, the `lib` directory of modules, the `demos` directory of example programs, and the `fonts` the IDE draws with. |
| `Samples` | The programs of the window's Samples menu: `Primes`, `Queens` and `Words`. |
| `!Help` | A short guide, which Help... on the icon's menu opens. |
| `!Sprites` | The icons of the application and of Scheme files. |

The front end and the engine are separate processes. The front end is a Wimp task like any other desktop program. The engine draws the editor and the REPL into a picture that the front end shows, and it evaluates your Scheme code. The two communicate in lines of text. [How Scheme reaches RISC OS](../riscos/01-how-scheme-reaches-riscos.md) describes the arrangement in full.

```mermaid
flowchart LR
    U["You"] -->|"keys, mouse, menus"| F["!RunImage: the front end"]
    F -->|"one line per action"| E["Engine: Chez Scheme and the IDE"]
    E -->|"the picture, status, titles"| F
    E -->|"evaluates"| S["Your Scheme program"]
    S -->|"window requests"| F
```

## Starting `!Scheme`

To start `!Scheme`:

1. Open the directory that holds `!Scheme` in the Filer. The Filer runs `!Boot`, which sets up the command and the file type.
2. Double-click `!Scheme`. Its icon appears on the icon bar, and its window opens with a buffer called `untitled` and the REPL below it. The buffer holds a few lines of comment about the keys and a small definition to try.
3. Wait for the REPL to show `Chez Scheme Version 10.4.1 on ROSLIN — ready.` The toolbar's status then reads `Ready`.

Clicking the icon bar icon opens the window again after it has been closed. The icon's menu, opened with the middle mouse button (MENU), contains Info, which shows the program's name, purpose and version, Help..., which opens `!Help`, and Quit.

If the engine cannot be started, an error box shows `The Scheme engine could not be started`, with the engine's path and an error number, and the window stays open without an engine.

## Scheme source files

Scheme source files have the [file type](../glossary.md#f) &ED1, which RISC OS calls `EdSProg`. On ROSLIN a file type is kept in a `,xxx` suffix on the Linux file name, so a Scheme file saved from `!Scheme` is stored as `name,ed1`. A file whose name ends in `.ss` or `.scm` is also treated as Scheme source by the run targets.

`!Boot` sets the run action of &ED1 files to `!Scheme`'s `!Run`, with the file's name. Double-clicking a Scheme file therefore starts a new copy of `!Scheme`, with its own window and engine, and opens the file in its editor. To open a file in a `!Scheme` that is already running, drag the file onto its window, and it opens in a new tab.

## The `*Scheme` command

`!Boot` also defines the `*Scheme` command, as an [alias](../glossary.md#a) that runs the engine as an ordinary command, without a window:

```
*Scheme --eval "(display (* 6 7))"
*Scheme --load /tmp/hanoi.ss
*Scheme
```

With `--eval` the engine evaluates the expression, with `--load` it evaluates the file's forms, and with no option it reads forms from the keyboard. [Running programs](03-running-programs.md#the-scheme-command) describes the command in full.

## The system variables

`!Boot` and `!Run` set these RISC OS [system variables](../glossary.md#s).

| Variable | Value |
|---|---|
| `Scheme$Dir` | The `!Scheme` directory. |
| `Alias$Scheme` | The `*Scheme` command: `Run <Scheme$Dir>.Engine-<arch> %*0`, where `<arch>` is `aarch64` or `x86_64`. |
| `File$Type_ED1` | `EdSProg`, the name of file type &ED1. |
| `Alias$@RunType_ED1` | `Run <Scheme$Dir>.!Run %*0`, the run action of Scheme files. |

When the variable `Scheme$Dump` contains a Linux path, the front end appends to that file a record of every line sent to and from the engine and every event. It is a tool for finding faults.

## Choices

The window's colours are light or dark, chosen from the View menu. The choice is saved in `<Choices$Write>.Scheme.Choices` as a line `theme light` or `theme dark`, and read when `!Scheme` starts. The default is light.

## The Scheme tree

The engine finds the Scheme tree by looking beside its own file for a directory called `Scheme` that contains `lib`. The environment variable `SCHEME_DIR` overrides the search. At start-up the engine defines [`scheme-box-dir`](../library/20-roslin-library.md#scheme-box-dir) as the tree's path, puts its `lib` directory first in [`library-directories`](../language/08-libraries-and-modules.md#library-directories), and loads `init.ss`, which defines [`load-module`](../library/20-roslin-library.md#load-module) and the other procedures of the [ROSLIN library](../library/20-roslin-library.md).

| Path in the tree | Contents |
|---|---|
| `init.ss` | The start-up file. |
| `lib/riscos.ss` | SWI calls: [SWIs from Scheme](../riscos/03-swis.md). |
| `lib/declaritive.ss` | Windows: [Declaritive windows](../riscos/04-declaritive-windows.md). |
| `lib/gamepane.ss` | The game pane: [The game pane](../riscos/05-game-pane.md). |
| `lib/json.ss`, `lib/csv.ss`, `lib/cli.ss`, `lib/user-app-cursor.ss` | The data libraries: [JSON](../library/21-json.md), [CSV](../library/22-csv.md), [command-line options](../library/23-cli.md) and [cursors](../library/24-user-app-cursor.md). |
| `demos/` | `hello.ss`, `hanoi.ss`, `bench.ss`, `files.ss`, `swis.ss` and `decl-hello.ss`. |
| `fonts/` | The DejaVu fonts that the IDE draws text with. |
