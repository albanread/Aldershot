# Editing and debugging

A Lua program is plain text, so any text editor can write one. This chapter describes how to edit and run Lua in `!Code`, ROSLIN's development environment, and in the other editors, and how to find the cause of an error.

## Choosing an editor

| Editor | What it provides for a Lua file |
|---|---|
| `!Code` | Syntax colouring, indenting, Run in a task window, GraphTask or the game pane, projects. |
| `!StrongED` | A text editor with modes for many languages. Shift-double-click a Lua file to open it in the editor. |
| `!NZap` | An editor with Zap's keys. Ctrl-2 checks a Lua file, Ctrl-Shift-E runs it, and Ctrl-1 moves to the next error. |
| `!Edit` | A plain text editor. |

Whichever editor you use, save the file with type Lua (&18C), or with a name that ends in `.lua`, so that the desktop runs it with `!LuaJIT`.

## Lua in !Code

`!Code` recognises a Lua file by its type &18C, by the ending `.lua`, or by a parent directory called `lua`. It then provides these features for the file:

- It colours keywords, strings, numbers and comments. A long bracket, `[[ ... ]]` or `--[[ ... ]]`, may run over many lines and is coloured as one string or comment.
- It indents the line after one that ends in `then`, `do` or `{`, or that starts a `function`.
- Its comment command inserts `-- ` at the start of each selected line.

### A new Lua project

Choose New project, then Lua. `!Code` creates a project whose main file is `main.lua,18c`, with a short program that greets the world and prints three squares. Edit it, then press Ctrl-F5 to run it.

### Running a file

| Command | Key | What it runs |
|---|---|---|
| Run | Ctrl-F5 | `*LuaJIT <file>`, in a separate task started by `!Code`. The output appears in the Output pane. |
| Build | Ctrl-Shift-B | `luajit -p`, which loads the file without running it. |

`!Code` saves the file before it runs it.

Build checks the file's syntax without running it. A syntax error is printed with the file and its line, and `!Code` marks the line as a problem, which F8 moves to. A file that loads prints nothing. At the command line `*LuaJIT -p <file>` performs the same check. From the prompt, `loadfile` compiles a file and returns `nil` and the syntax error if there is one:

```lua
> print(loadfile(os.getenv("HOME") .. "/Documents/Hello,18c"))
function: 0x7f53a8c0
```

`loadfile` takes a Linux path, as all of Lua's own file functions do. The [files chapter](../riscos/03-files-and-paths.md) explains the two kinds of name.

### Where Run runs the program

The Project menu, or Run in on the Project pane, chooses where Run runs a program: in the task window, in GraphTask, in the game pane, or on the desktop, as a double-click in the Filer runs it. Choose GraphTask for a program that draws with VDU codes, and GamePane for a program that uses the [gamepane module](../riscos/05-gamepane.md). The choice is kept with the project.

### Errors in the output

When a run stops with an error, LuaJIT prints the file's Linux path, the line number and the message:

```text
LuaJIT: /home/user/Projects/Greet/main.lua,18c:7: attempt to compare number with nil
```

A path longer than 60 characters is shortened from the front, with `...` in its place. `!Code` recognises either form, and marks the line in the file as a problem, which F8 moves to.

### The debugger

F5 on a Lua file saves it and starts the debugger, `roslin-dap`, which runs the file under a driver, `LuaDebug`, with the file's breakpoints. The driver uses `debug.sethook` to stop at each line. It stops at the first line, at breakpoints, by steps and where an uncaught error is raised, and shows the frames and their locals. F1 on a name shows its value, and F6 pauses a running script. The program's output appears in the Output pane. A program that reads its standard input cannot be given any while it is debugged. This is the same on ARM and on Intel machines.

## Finding errors without a debugger

The `debug` library and a few habits find most errors.

### Print a traceback

`debug.traceback` returns the chain of calls that led to the current point. Use it as the message handler of `xpcall` to see where an error came from:

```lua
local function risky(n)
  return 10 / n + nil
end

local ok, msg = xpcall(risky, debug.traceback, 2)
if not ok then print(msg) end
```

The message is followed by `stack traceback:` and one line for each function in the chain, the innermost first.

### Check arguments early

A function that checks its arguments reports the error where the mistake is made, not where it does harm:

```lua
local function area(w, h)
  assert(type(w) == "number", "area: width must be a number")
  assert(type(h) == "number", "area: height must be a number")
  return w * h
end
```

### Catch misspelt globals

A misspelt variable name is a global with the value `nil`. This metatable on the global table turns a read of an unknown global into an error:

```lua
setmetatable(_G, {
  __index = function(_, name)
    error("unknown global '" .. tostring(name) .. "'", 2)
  end
})
```

Put it after the lines that define your globals. The [metatables chapter](../language/08-metatables.md) explains `__index`.

### Trace each line

`debug.sethook` calls a function at every line. A hook sees only the chunk whose text names `sethook` and the chunks loaded after it, so put these lines at the start of the script, before it requires its modules:

```lua
debug.sethook(function(event, line)
  io.stderr:write(debug.getinfo(2, "S").short_src, ":", line, "\n")
end, "l")
```

See also: [the debug library](../library/09-debug.md), [errors](../language/09-errors.md), [the jit library](../library/12-jit.md).
