# Running programs

A Lua program is a text file. This chapter describes the ways to run one on ROSLIN, how the program receives its arguments, where its output goes, and how it ends.

## The ways to run a program

| Way | What happens | Where the output goes |
|---|---|---|
| `*LuaJIT file` in a task window | `luajit` runs the file in that task window. | The task window. |
| Double-click a Lua file | The run action `Alias$@RunType_18C` runs `luajit` with the file. | Nowhere visible, because no window is opened for it. |
| Drop a Lua file on `!GraphTask` | GraphTask runs `luajit` with the file and draws its output as VDU codes. | The GraphTask window. |
| `*GraphTask LuaJIT file` | GraphTask opens a window and runs the command in it. | The GraphTask window. |
| Drop a Lua file on `!GamePane` | The game pane runs `luajit` with the file. | The game pane, through the `gamepane` module. |
| Run in `!Code` | `!Code` runs `*LuaJIT file` in a separate task. | `!Code`'s Output pane. |

A double-click suits a program that opens its own windows, such as a [Declaritive](../riscos/04-declaritive.md) program. A program that prints text should run in a task window, where you can see what it prints.

## What happens when a program starts

`luajit` prepares the Lua state, finds the file and runs it. If there is no file name, it starts the prompt instead.

```mermaid
flowchart TD
    A["*LuaJIT name args"] --> B["Open the standard libraries"]
    B --> C["Preload the riscos library"]
    C --> D["Put the lib directory first on package.path"]
    D --> E["Fill the arg table"]
    E --> F{"Name given?"}
    F -- no --> G["Interactive prompt"]
    F -- yes --> H["Convert a RISC OS name to a Linux path"]
    H --> I["Try the name, then with ,18c ,fff and ,feb"]
    I --> J["Load and run the main chunk"]
    J --> K{"Error?"}
    K -- no --> L["Exit status 0"]
    K -- yes --> M["Print LuaJIT: message, exit status 1"]
```

## Running a program in a task window

A [task window](../glossary.md#t) is a desktop window that acts as a terminal. It has a `*` prompt at which you type commands. To run a program in one:

1. Press Ctrl-F12 to open a task window.
2. Type `*LuaJIT` followed by the program's name and any arguments, then press Return.

```text
*LuaJIT Hello
*LuaJIT HostFS::Home.$.Documents.Hello one two
*LuaJIT /home/user/scripts/count.lua 10
```

The name can be a RISC OS name or a Linux path. A RISC OS name can be relative to the current directory, which `*Dir` sets. `luajit` tries the name as given, then with `,18c`, `,fff` and `,feb` added, so a text file or an Obey file can be run as Lua too.

## The arg table

When a program starts, the global `arg` holds the command line:

| Index | Value |
|---|---|
| `arg[-1]` | The `luajit` program, as it was started. |
| `arg[0]` | The script's name, as it was typed. |
| `arg[1]` ... `arg[n]` | The arguments after the script's name. |

`#arg` is the number of arguments. The main chunk also receives the arguments as its `...`, so `local name = ...` gives the first one.

```lua
-- Count: prints the numbers from 1 to the first argument
local n = tonumber(arg[1]) or 5
for i = 1, n do
  print(i)
end
```

Run as `*LuaJIT Count 3`, it prints 1, 2 and 3. With no argument it counts to 5.

## Output

`print`, `io.write` and `io.stdout` write to the program's standard output. `io.stderr` writes to standard error. In a task window both appear in the window. Standard output is buffered, so call `io.stdout:flush()` to make text appear before a long calculation or before reading a key.

A program can also write through RISC OS with `riscos.sys("OS_Write0", text)` and the other VDU calls. The [GraphTask chapter](../riscos/06-graphtask-and-vdu.md) describes the difference this makes when a program draws.

## Input

`io.read` and `io.lines` read the program's standard input. In a task window this is the keyboard, and the line you type is passed to the program when you press Return.

```lua
io.write("What is your name? ")
io.stdout:flush()
local name = io.read("*l")
print("Hello, " .. (name or "stranger"))
```

`io.read` returns `nil` at the end of the input. In a task window Ctrl-D at the start of a line ends the input.

## How a program ends

A program ends in one of these ways:

| Way | Exit status |
|---|---|
| The main chunk reaches its end. | 0 |
| `os.exit()` or `os.exit(true)` | 0 |
| `os.exit(n)` | `n` |
| `os.exit(false)` | 1 |
| An error that nothing catches. `luajit` prints `LuaJIT: <message>` on standard error. | 1 |
| The file cannot be found or has a syntax error. `luajit` prints `LuaJIT: <message>`. | 1 |
| Escape is pressed while it runs in a task window. | The program is stopped by the interrupt signal. |

RISC OS keeps the exit status of the last program in the system variable `Sys$ReturnCode`. An Obey file can test it with `*If`.

### Error messages

An error message names the chunk and the line where the error was raised:

```text
LuaJIT: /home/user/Documents/Hello,18c:4: attempt to call global 'pritn' (a nil value)
```

The chunk's name is the Linux path of the script, after the RISC OS name has been converted and any type suffix found. A name longer than 60 characters is shortened from the front, with `...` in its place. The [errors chapter](../language/09-errors.md) describes the messages and how to catch them.

### Escape

In a task window, Escape sends the program the interrupt signal. `luajit` installs no handler for it, so Escape stops a running program immediately, wherever it is. Files the program had open are closed by the system, but output still in Lua's buffers is lost.

The [prompt](03-the-prompt.md) installs no handler either, so Escape at the prompt ends `luajit` and the prompt with it.

## Running a program in GraphTask

GraphTask gives a program a RISC OS screen in a desktop window. It reads what the program writes as VDU codes, the byte stream from which RISC OS draws text and graphics. Use it for programs that draw with `OS_Plot`, set colours or move the text cursor.

There are two ways to start one:

- Drop the Lua file on `!GraphTask`'s icon or window. GraphTask finds `!LuaJIT/luajit` beside it in the same directory of applications and runs the file.
- Type `*GraphTask LuaJIT file` at any `*` prompt. GraphTask opens a new window and runs the command in it.

GraphTask and `!GamePane` choose the program that runs a dropped file by the type in its Linux name, the `,18c` suffix. A file that is Lua only because its name ends in `.lua`, such as `main.lua`, is not run as Lua there. Set its type to Lua first, so that it is stored as `main.lua,18c`.

The [GraphTask chapter](../riscos/06-graphtask-and-vdu.md) shows how a Lua program draws.

## Running a program on the game pane

`!GamePane` shows a 640 x 360 picture for games. Drop a Lua file on `!GamePane` to run it there. As with GraphTask, the file must be stored with the `,18c` suffix. The program draws with the [gamepane module](../riscos/05-gamepane.md). A program that is not running in a pane receives the error `GamePane_Attach: this program is not in a game pane: drag it onto !GamePane or !GraphTask` when it calls `gp.attach()`.

## Running a program from another program

A Lua program can run a `*` command, including another Lua program, through RISC OS:

```lua
local riscos = require "riscos"
local ok, err = riscos.sys("OS_CLI", "LuaJIT Count 3")
if not ok then print("failed: " .. err) end
```

`os.execute` and `io.popen` run a Linux command line instead. The [os library](../library/07-os.md) describes them.

See also: [the application](01-the-application.md), [the prompt](03-the-prompt.md), [the io library](../library/06-io.md).
