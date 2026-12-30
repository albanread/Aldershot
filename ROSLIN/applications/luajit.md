# !LuaJIT

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!LuaJIT**

Lua is a small, quick scripting language. A program is a text file, and there is nothing to build before it runs. !LuaJIT gives you a prompt to try things at, and runs Lua files, including programs with windows of their own. [!Units](units.md) and [!Graph](graph.md) are written in it.

![!LuaJIT: tables and strings at the prompt](pictures/luajit.jpg)

## How to start

1. Open !LuaJIT from the Languages tab of !Launch. A task window opens with a `>` prompt.
2. Type `6 * 7` and press Return. The answer is `42`.
3. Type `os.exit()` to leave.

Now make a program with a window.

1. Open [!Edit](edit.md) and press MENU on its icon bar icon. Go to `Create`, type `Lua` in the last entry, and press Return.
2. Type this in the window that opens.

```lua
local ui = require "declaritive"
local app = ui.app("Counter")
local count = 0
local win = app:window{ id = "counter", title = "Counter",
  ui.stack{
    ui.heading{ id = "value", text = "0" },
    ui.button{ text = "Add one", event = "up", default = true } } }
app:on("up", function()
  count += 1
  win:set("value", "text", tostring(count))
end)
app:run()
```

3. Press F3, name it `Counter`, and drag the icon to a Filer window.
4. Double-click the file. Each click on **Add one** raises the number. Close the window to end the program.

## Where to run a program

| Program | How to run it |
| --- | --- |
| It opens a window | Double-click the file |
| It prints text | Save it in Home, press Ctrl-F12 for a task window, and type `LuaJIT Hello`, if that is its name |
| It draws as BBC BASIC does | Drop it on [!GraphTask](graphtask.md) |
| It is a game | Drop it on [!GamePane](gamepane.md) |

## Files

Lua files have the type Lua, and a name that ends in `.lua` counts as one too. `LuaJIT -build Counter`, typed in a task window, makes a program that runs without !LuaJIT. It needs ROSLIN's SDK.

## Advice

- **Do not double-click a program that prints.** It has no window to print in, so you see nothing. Run it from a task window.
- **Leave out `local` at the prompt.** Each line is a piece on its own, so `local x = 10` is forgotten by the next line. `x = 10` is kept.
- **Write `local` everywhere in a file.** A name without it belongs to the whole program, and a misspelt one makes a new variable without a word.
- **Count from 1.** The first thing in a Lua table is `t[1]`, and `#t` is how many there are.
- **Check a file before you run it.** `LuaJIT -p Counter` names the line with the mistake. In [!Code](code.md), Ctrl-Shift-B does the same, and F8 goes to the line.
- **Escape ends the prompt.** Copy anything that you want to keep into a file first.

## More

- [The Lua book](../ROSLINLANG/luajit/README.md) has the language, its libraries and the desktop.
- [Lua on ROSLIN](../languages/Lua/README.md) is a short article.
- `Documents.Samples.Examples.Lua`, in Home, has programs to read. `Survey` calls the system by its SWIs.
