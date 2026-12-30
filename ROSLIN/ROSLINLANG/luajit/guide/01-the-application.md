# The application

Lua on ROSLIN is the application `!LuaJIT`. This chapter describes what is inside it, what it sets up when the desktop first sees it, the `*LuaJIT` command and the Lua file type.

## The application directory

A RISC OS [application directory](../glossary.md#a) is a directory whose name starts with `!`. The desktop shows it as a single icon, and a double-click on it runs the application. `!LuaJIT` contains these files:

| File | What it is |
|---|---|
| `!Boot` | An [Obey file](../glossary.md#o) that the Filer runs when it first sees the application. It defines the command and the file type. |
| `!Run` | An Obey file that a double-click on `!LuaJIT` runs. It opens the prompt in a task window. |
| `!SpritesV` | The application's own icon, as a vector icon file (type &A6F). The command `IconSprites <LuaJIT$Dir>.!Sprites` loads it, because ROSLIN loads a `!SpritesV` file beside the `!Sprites` file that is named. |
| `Sprites` | The icon for Lua files, `file_18c`. |
| `luajit` | The program: [NewLua](../glossary.md#n), which runs LuaJIT 2.1's language, with the `riscos` library and Tk built in, as a static 64-bit Linux program. |
| `newlua` | The compiler that [*LuaJIT -build](#luajit--build) runs. |
| `lib/declaritive.lua` | The [Declaritive](../glossary.md#d) module, for desktop windows. |
| `lib/gamepane.lua` | The [game pane](../glossary.md#g) module. |
| `lib/tk.lua` | The [Tk](../riscos/07-tk.md) module, for Tk's windows. The part of it written in C is inside `luajit`. |
| `lib/gamepad.lua`, `lib/scene3d.lua`, `lib/gamekit.lua` | Modules for game controllers, for 3D scenes in a Declaritive window, and for what games share, such as scores and replays. |
| `lib/jit` | The modules of LuaJIT's that the options `-jp` and `-b` use. |

The `lib` directory is the first place that `require` searches for a module. The [modules chapter](../language/11-modules.md) describes the search.

## What !Boot sets up

`!Boot` runs once, when the Filer first displays the directory that holds `!LuaJIT`. It obeys these commands:

```text
Set LuaJIT$Dir <Obey$Dir>
IconSprites <LuaJIT$Dir>.Sprites
IconSprites <LuaJIT$Dir>.!Sprites
Set Alias$LuaJIT <LuaJIT$Dir>.luajit %%*0
Set Alias$@RunType_18C <LuaJIT$Dir>.luajit %%*0
Set File$Type_18C Lua
```

The commands have these effects:

1. `LuaJIT$Dir` is a [system variable](../glossary.md#s) that holds the application's directory.
2. The two `IconSprites` commands load the icons for Lua files and for the application.
3. `Alias$LuaJIT` defines the `*LuaJIT` command. An [alias](../glossary.md#a) is a command defined as text. `%*0` stands for all the words typed after the command.
4. `Alias$@RunType_18C` is the command that runs a file of type &18C when you double-click it.
5. `File$Type_18C` gives the type its name, `Lua`.

## The Lua file type

A [file type](../glossary.md#f) is RISC OS's 12-bit number for the kind of a file. Lua files are type &18C, named `Lua`. On ROSLIN a file's type is kept in a suffix on its Linux name, so a Lua file called `Hello` is stored as `Hello,18c`. The desktop hides the suffix and shows the Lua icon.

ROSLIN also treats a file whose Linux name ends in `.lua` as type &18C, so a file called `main.lua` is shown as a Lua file without a suffix.

To create a new Lua file, save a text file from any editor and set its type to `Lua`, for example with the Filer's Set type menu entry or with the command `*SetType Hello Lua`.

## The *LuaJIT command

### *LuaJIT

```text
*LuaJIT [script [argument ...]]
```

`*LuaJIT` runs the program `<LuaJIT$Dir>.luajit` with the words that follow it.

| Operand | Meaning |
|---|---|
| `script` | The Lua file to run. It can be a RISC OS name or a Linux path. |
| `argument` | Words passed to the script, in its `arg` table and as its `...`. |

With no script, `*LuaJIT` starts the [interactive prompt](03-the-prompt.md).

With a script, `luajit` performs these steps:

1. It converts the name to a Linux path, so that `Examples.Lua.Hello` and `/home/user/Hello,18c` both work.
2. If no file has that name, it tries the name with `,18c`, then `,fff`, then `,feb` added, and uses the first that exists. A RISC OS name carries no type suffix, so this step finds `Hello,18c` when you type `Hello`.
3. It loads the file. A syntax error stops it here.
4. It runs the file's main chunk with the arguments in `arg` and in `...`.

When the script ends normally, `luajit` exits with status 0. When the script cannot be loaded, or raises an error that nothing catches, `luajit` prints `LuaJIT: ` and the error message on standard error, and exits with status 1.

```text
*LuaJIT Hello one two
```

**Options.** `luajit` accepts the options of upstream LuaJIT's `luajit`, before the script's name, and one ROSLIN option, `-p`:

| Option | What it does |
|---|---|
| `-e chunk` | Runs the Lua text `chunk`. |
| `-l name` | Requires the module `name` before the script runs (as `require "name"`; no global is set). |
| `-j cmd` | A compiler command. `-joff`, `-jon` and `-jflush` call `jit.off`, `jit.on` and `jit.flush`, and `-jp` profiles the program (`jit.p`). LuaJIT's `-jv` and `-jdump` report traces, which NewLua does not make, so they stop with `unknown luaJIT command or jit.* modules not installed` and status 1. |
| `-O[opt]` | Accepts LuaJIT's optimisation settings, such as `-O3` and `-Ohotloop=100`, as [jit.opt.start](../library/12-jit.md#jitoptstart) does. They are checked, and have no effect. |
| `-b ...` | Saves a script in the form that `string.dump` gives (`jit.bcsave`): `-b in.lua out.bc` saves it, and `*LuaJIT out.bc` runs it. The file contains the script's text, so it does not hide the source. LuaJIT's `-bl`, which lists bytecode, fails with `module 'jit.bc' not found`, because there is no bytecode to list. The rest of the line belongs to this option. |
| `-p` | Loads the script without running it. A syntax error is printed with the file and line, on standard output, and the status is 1. A file that loads prints nothing. `!Code` checks a file this way. |
| `-i` | Starts the prompt after the script has run. The version is printed first, as by `-v`. |
| `-v` | Prints a line that starts with the version, `LuaJIT 2.1 (NewLua)`, followed by the copyright. |
| `-E` | Accepted, but has no effect because `LUA_INIT` is never read. |
| `--` | Ends the options, so the next word is the script even if it starts with `-`. |
| `-` | Reads the script from standard input. |

```text
*LuaJIT -joff Examples.Lua.Hello
*LuaJIT -e "print(jit.version)"
*LuaJIT -p Hello
```

The modules that `-jp` and `-b` use are in `!LuaJIT.lib.jit`. The environment variable `LUA_INIT` is not read.

See also: [Running programs](02-running-programs.md), [the prompt](03-the-prompt.md), [arg](../library/01-basic-functions.md#arg).

### *LuaJIT -build

```text
*LuaJIT -build script [-o program] [option ...]
```

`*LuaJIT -build` compiles a script into a program of its own, a static 64-bit Linux program that runs without `!LuaJIT`. It runs the compiler `<LuaJIT$Dir>.newlua`, which links the program with ROSLIN's SDK, so the SDK must be present.

- The program has the script's name without `.lua` or `,18c`, or the name that `-o` gives.
- A module that the script requires by a literal name, such as `require "declaritive"`, is compiled into the program when it is found beside the script or in `!LuaJIT.lib`. The `riscos` library, and Tk for `require "tk"`, are linked in when the script or a module requires them.
- Any further options go to NewLua. `--debug` keeps what `debug.getlocal` and `debug.sethook` need.

```text
*LuaJIT -build Hello -o HelloProg
```

Errors: `usage: *LuaJIT -build script [-o program] [newlua's options]` when no script is named.

## The program's start-up

Before it runs anything, `luajit` prepares the Lua state:

1. It opens LuaJIT's standard libraries: the basic functions, `coroutine`, `package`, `table`, `io`, `os`, `string`, `math`, `debug`, `bit` and `jit`. The `ffi`, `string.buffer`, `table.new` and `table.clear` modules are built in and load with `require`.
2. It registers the `riscos` library in `package.preload`, so that `require "riscos"` loads it. The library is not a global until you require it.
3. It inserts `<dir>/lib/?.lua;` at the front of `package.path`, where `<dir>` is the directory of the `luajit` program. When the program was started without a directory in its name, it reads `LuaJIT$Dir` instead.
4. It builds the global table `arg`.

`package.cpath`, the search path for C modules, keeps LuaJIT's default. The program is linked statically, so it cannot load C modules from shared libraries.

## The just-in-time compiler

`!LuaJIT` runs a script from its text at once, and compiles the busy parts of it to machine code while it runs. This is the same on ARM (`aarch64`) and Intel (`x86_64`) machines, and `jit.status()` returns `true` on both. `*LuaJIT -joff` runs a script without that compiling.

The compiler is NewLua's and not LuaJIT's, which `!LuaJIT` used until rr14. [The jit library](../library/12-jit.md) describes how it works and what LuaJIT's own controls do here.

## Related applications

Several other parts of ROSLIN run Lua programs:

- A [task window](../glossary.md#t) gives `*LuaJIT` a terminal. `!LuaJIT`'s `!Run` opens one with the prompt.
- [GraphTask](../riscos/06-graphtask-and-vdu.md) gives a program a RISC OS screen in a window.
- [!GamePane](../riscos/05-gamepane.md) runs a program on the game pane.
- [Tk](../riscos/07-tk.md) gives a program windows made of Tk's widgets. Tk's scripts are `!Tcl`'s.
- [!Code](04-editing-and-debugging.md) edits, runs and debugs Lua files.
- Declaritive's example `!Units` is a desktop application written in Lua.
