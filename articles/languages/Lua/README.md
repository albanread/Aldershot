# Lua

*24 December 2026*

## Introduction

Lua is a small, fast scripting language, made to be built into other
programs. ROSLIN's Lua is LuaJIT's dialect, run by NewLua, our own
compiler, with RiscLua's RISC OS library and our own libraries for
Declaritive windows, Tk and the game pane. It is the
application !LuaJIT, and two of ROSLIN's applications, !Units and !Graph,
are written in it.

This article covers:

- the language and where it came from;
- how ROSLIN builds and runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Lua was created in 1993 at the Pontifical Catholic University of Rio de
Janeiro (PUC-Rio), by Roberto Ierusalimschy, Luiz Henrique de Figueiredo
and Waldemar Celes, for configuring and scripting engineering programs.
Its name is Portuguese for "moon".

- It has one data structure, the table, which serves as array, record,
  dictionary, object and module.
- Functions are values, with closures and coroutines.
- The whole implementation is a small library of portable C, easily
  embedded in a larger program and given that program's functions.

Lua is used for scripting in many games and game engines, in Adobe
Lightroom, in Neovim, and in network software. LuaJIT, a just-in-time
compiler for Lua 5.1 written by Mike Pall from 2005, made it one of the
fastest dynamic languages. RiscLua brought Lua to RISC OS, with a library
for calling the operating system.

---

## 2 Lua in ROSLIN

| | |
| --- | --- |
| Applications | !LuaJIT; !Units and !Graph are written in Lua |
| Command | `*LuaJIT` (a prompt), `*LuaJIT FILE`, `*LuaJIT -build FILE` (a program of its own) |
| File type | &18C `Lua` |
| Runs as | NewLua: compiled to machine code as it runs, on `aarch64` and `x86_64` |
| Licence | NewLua: MIT OR Apache-2.0, with parts of its library ported from LuaJIT and Lua, MIT. RiscLua's library: MIT. ROSLIN's own parts: MIT OR Apache-2.0 |

NewLua is ours, written in Rust. !LuaJIT keeps its name and its command,
but up to rr14 it ran on LuaJIT itself, and since then on NewLua. The language
is the one LuaJIT 2.1 runs: Lua 5.1, with some features of Lua 5.2 and 5.3,
the `bit`, `ffi` and `jit` libraries, and some newer syntax, such as `+=`
and `continue`. A script starts at once, as machine code from a quick
compiler, and LLVM compiles again what runs most. The language is the same
on both processors. `*LuaJIT -build` makes a script into a program of its
own, with the SDK.

Lua's libraries on ROSLIN:

- **`riscos`**, from RiscLua: SWIs, memory, system variables and files.
  ROSLIN answers its calls with its own library, `libriscos`.
- **`declaritive`**: desktop windows built from tables.
- **`tk`**: Tk's windows, from a Tcl interpreter held inside.
- **`gamepane`**: drawing on the game pane, and VDU output for !GraphTask.
- **`gamepad`** and **`scene3d`**: game controllers, and scenes in 3D.

Double-clicking a Lua file runs it; `*LuaJIT` alone gives a prompt in a
task window. !Code checks Lua files before they run, and has a debugger
for them, which turns the JIT off while it steps.

The manual, [*Lua (LuaJIT) on
ROSLIN*](../../../ROSLIN/ROSLINLANG/luajit/README.md), covers the
application, the language and its libraries, and a part on RISC OS and
ROSLIN: the `riscos` library, SWIs, files, Declaritive, the game pane,
!GraphTask and Tk.

---

## 3 What it is good for

- Scripts that drive other programs, Lua's first purpose.
- Small desktop utilities, written in a page with `declaritive`: !Units
  converts measures, and !Graph is a graphing calculator.
- Games and drawing on the game pane.
- Fast numerical work, since it is compiled.

---

## 4 An example

From the manual: a counter in a Declaritive window, with a menu.

```lua
local ui = require "declaritive"
local app = ui.app("Counter")
local count = 0
local win = app:window{ id = "counter", title = "Counter",
  menu = { ui.item("reset", "Reset"), ui.separator, ui.item("quit", "Quit") },
  ui.stack{
    ui.heading{ id = "value", text = "0" },
    ui.row{
      ui.button{ text = "-1", event = "down" },
      ui.button{ text = "+1", event = "up", default = true } } } }
local function show() win:set("value", "text", tostring(count)) end
app:on("up", function() count += 1; show() end)
app:on("down", function() count -= 1; show() end)
app:on("reset", function() count = 0; show() end)
app:run()
```

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![!LuaJIT's prompt in a task window](lua-prompt.png)

*!LuaJIT's prompt in a task window.*

![The program above](lua-counter.png)

*The program above.*

![!Units, written in Lua](lua-units.png)

*!Units, written in Lua.*

![!Graph, a graphing calculator written in Lua](lua-graph.png)

*!Graph, a graphing calculator written in Lua.*
