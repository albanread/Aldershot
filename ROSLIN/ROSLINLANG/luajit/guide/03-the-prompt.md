# The prompt

`*LuaJIT` with no script starts an interactive prompt, often called a REPL (read, evaluate, print loop). You type a line of Lua, and LuaJIT runs it immediately and prints any result. The prompt is the quickest way to try an expression, test a library function or explore a SWI.

## Starting and leaving the prompt

Double-click `!LuaJIT` to open the prompt in a new task window named `LuaJIT`. The window closes when the prompt ends. You can also type `*LuaJIT` at the `*` prompt of any task window.

The prompt starts with this line:

```text
LuaJIT 2.1 on ROSLIN.  os.exit() leaves.
```

The prompt ends when you call `os.exit()`, when you press Ctrl-D on an empty line, which ends the input, or when you press Escape, which interrupts `luajit`.

## Typing a line

The prompt is `> `. Each line is handled in these steps:

1. The line is first compiled as `return LINE`. If that succeeds, it is an expression, and its values are printed.
2. Otherwise the line is compiled as a statement and run. A statement prints nothing unless it calls `print`.
3. If the statement is not finished, the prompt changes to `>> ` and the next line is added to it. A statement is unfinished when the only syntax error is that the text ended too soon, as after `for i = 1, 3 do`.
4. If the line has any other error, the message is printed, and the prompt returns.

```lua
> 1 + 2
3
> "Lua", 5.1, nil
Lua	5.1	nil
> for i = 1, 3 do
>> print(i * i)
>> end
1
4
9
```

Values are converted with `tostring` and separated by tab characters. An expression that produces no values, such as a call to a function that returns nothing, prints nothing.

### Each line is a chunk

Each finished line, or group of continued lines, is compiled as a separate chunk. A `local` variable lasts only until the end of its chunk, so it does not exist on the next line:

```lua
> local x = 10
> print(x)
nil
> y = 10
> print(y)
10
```

Use global variables at the prompt, or put the lines that share a local into one `do ... end` block.

### Errors at the prompt

An error is printed and the prompt continues. A runtime error names the chunk `stdin` and the line within the chunk:

```lua
> print(undefined.field)
stdin:1: attempt to index global 'undefined' (a nil value)
> error("stop")
stop
```

`error("stop")` prints no position because the prompt runs the line as `return error("stop")`, a tail call, and a tail call leaves no line to report.

## Editing the line

In a task window the line is typed with the same line editor as the `*` prompt. You can move anywhere in the line and edit it, and you can recall the lines you typed earlier.

| Key | What it does |
|---|---|
| Left, Right | Move one character. |
| Shift-Left, Shift-Right | Move one word. |
| Ctrl-Left, Ctrl-Right | Move to the start or the end of the line. |
| Home, End | Move to the start or the end of the line. |
| Backspace | Delete the character before the cursor. |
| Delete | Delete the character at the cursor, or the one before it at the end of the line. |
| Shift-Copy | Delete the word at the cursor. |
| Ctrl-Copy | Delete to the end of the line. |
| Ctrl-U | Clear the line. |
| Up, Down | Recall the line before or after in the history. |
| Ctrl-Up, Ctrl-Down | Recall the oldest line, or return to the line being typed. |
| Insert | Switch between inserting and overtyping. |
| Tab | Insert a tab character. Names are not completed. |
| Return | Enter the line, wherever the cursor is. |
| Escape | Interrupt `luajit`. It installs no handler for the interrupt, so the prompt ends. |
| Ctrl-D | On an empty line, end the input, which ends the prompt. |

The history keeps up to 200 lines for as long as the prompt runs. An empty line, and a line that repeats the one before, are not kept.

When the prompt does not run in a task window, for example when its input comes from a file or a pipe, it prints the prompt and reads plain lines without the editor.

## Limits

| Limit | Value |
|---|---|
| One line typed | 4096 bytes |
| The text of an unfinished statement, all its lines together | 65536 bytes. When a line would make it longer, the text kept so far is discarded. |

## Using the prompt to explore

The prompt is a good place to try the `riscos` library:

```lua
> riscos = require "riscos"
> riscos.version
riscos 1.00 (the box's LuaJIT, from RiscLua 8.6)
> riscos.sys("OS_ReadMonotonicTime")
68472127	0	0	0	0	0	0	0
> for name, kind in riscos.dir("<LuaJIT$Dir>") do print(name, kind) end
```

`riscos.sys` returns all eight registers, so the prompt prints them all. The [riscos library](../riscos/01-the-riscos-library.md) describes the results.

See also: [running programs](02-running-programs.md), [os.exit](../library/07-os.md#osexit).
