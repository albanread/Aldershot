# Lua (LuaJIT) on ROSLIN

Lua is a small, fast scripting language with one data structure, the table, and first-class functions. A Lua program is a text file of statements. It needs no compiling step of its own, because `*LuaJIT` reads the file, compiles it in memory and runs it immediately.

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs. Its Lua is the application `!LuaJIT`. It runs Lua files of [file type](glossary.md#f) &18C, provides an interactive prompt in a [task window](glossary.md#t), and gives programs a `riscos` library that makes RISC OS system calls. Further modules are supplied with it: `declaritive` builds desktop windows from tables, `scene3d` puts 3D scenes in them, `tk` makes windows of Tk's widgets, `gamepane` draws on the game pane, and `gamepad` and `gamekit` are for games.

This manual describes the language, every library that `!LuaJIT` provides, and the ways a Lua program reaches RISC OS and ROSLIN.

## Where this implementation comes from

`!LuaJIT` runs the language of LuaJIT 2.1, Mike Pall's implementation of Lua. The program itself is built on NewLua, ROSLIN's own Lua compiler, which is written in Rust and uses LLVM. It has been so since rr15. Until then `!LuaJIT` was LuaJIT itself, and the application, its command and its file type keep the name. `jit.version` is `NewLua 0.2 (LuaJIT 2.1's dialect)`, and `jit.version_num` is `20199`, the number of the LuaJIT whose language it follows.

NewLua's own code is under the MIT licence or the Apache 2.0 licence, whichever you choose. Parts of its library, such as patterns, `string.buffer`, the FFI and tracebacks, are ported from LuaJIT (Copyright (C) 2005-2026 Mike Pall) and from Lua 5.1 (Copyright (C) 1994-2012 Lua.org, PUC-Rio), both under the MIT licence.

The language is Lua 5.1, with the additions that LuaJIT makes:

- some features of Lua 5.2 and 5.3, such as `goto`, `\x` and `\u{...}` escapes and `table.move`;
- syntax backported from LuaJIT 3.0: bitwise operators, `!`, `&&`, `||` and `!=`, the conditional operator `?:`, safe navigation `?.`, the nil-coalescing operator `??`, compound assignment such as `+=`, `continue`, `const`, short function expressions, and underscores in numbers;
- the libraries `bit`, `ffi`, `jit`, `string.buffer`, `table.new` and `table.clear`.

The RISC OS library `riscos` comes from RiscLua, a Lua for RISC OS under the MIT licence. ROSLIN compiles it unchanged and answers its system calls with its own library, `libriscos`.

NewLua works in the same way on ARM (`aarch64`) and Intel (`x86_64`) processors: a script starts at once, and its busy parts are compiled to machine code while it runs. [The jit library](library/12-jit.md#the-compiler-on-roslin) describes this. `*LuaJIT -build` compiles a script into a program of its own, as [the application](guide/01-the-application.md#luajit--build) describes.

## How this manual is arranged

The manual has five parts. The [glossary](glossary.md) explains the terms that it uses.

### Using Lua (LuaJIT)

- [The application](guide/01-the-application.md): `!LuaJIT`, its files, the `*LuaJIT` command and the Lua file type.
- [Running programs](guide/02-running-programs.md): the ways to start a program, its arguments, its output and its exit status.
- [The prompt](guide/03-the-prompt.md): the interactive prompt in a task window.
- [Editing and debugging](guide/04-editing-and-debugging.md): writing Lua in `!Code` and other editors.
- [A tutorial](guide/05-tutorial.md): an introduction to the language and the RISC OS libraries.

### Language reference

- [Lexical structure](language/01-lexical-structure.md): characters, names, keywords, comments, numbers and strings.
- [Types and values](language/02-types-and-values.md): the eight Lua types and the FFI's `cdata`.
- [Variables and scope](language/03-variables-and-scope.md): globals, locals, constants, upvalues and environments.
- [Expressions](language/04-expressions.md): table constructors, calls, varargs and how values are adjusted.
- [Operators](language/05-operators.md): every operator, with the precedence table.
- [Statements](language/06-statements.md): assignment, blocks, control structures, `goto` and `continue`.
- [Functions](language/07-functions.md): definitions, methods, closures, varargs and short function expressions.
- [Metatables](language/08-metatables.md): metamethods and how they change the behaviour of values.
- [Errors](language/09-errors.md): raising and catching errors, and the form of error messages.
- [Coroutines](language/10-coroutines.md): cooperative threads.
- [Modules](language/11-modules.md): `require`, the search path and writing a module.

### Library reference

- [Basic functions](library/01-basic-functions.md): the global functions.
- [The string library](library/02-string.md) and [string patterns](library/03-patterns.md).
- [The table library](library/04-table.md).
- [The math library](library/05-math.md).
- [The io library](library/06-io.md).
- [The os library](library/07-os.md).
- [The coroutine library](library/08-coroutine.md).
- [The debug library](library/09-debug.md).
- [The package library](library/10-package.md).
- [The bit library](library/11-bit.md).
- [The jit library](library/12-jit.md).
- [The ffi library](library/13-ffi.md).
- [String buffers](library/14-string-buffer.md).

### RISC OS and ROSLIN

- [The riscos library](riscos/01-the-riscos-library.md): `riscos.sys`, memory blocks and the memory views.
- [SWI calls](riscos/02-swi-calls.md): how to call RISC OS, with worked examples.
- [Files and path names](riscos/03-files-and-paths.md): RISC OS and Linux names, file types and system variables.
- [Declaritive windows](riscos/04-declaritive.md): the `declaritive` module.
- [The game pane](riscos/05-gamepane.md): the `gamepane` module.
- [GraphTask and VDU output](riscos/06-graphtask-and-vdu.md): drawing on a RISC OS screen.
- [Tk windows](riscos/07-tk.md): the `tk` module, Tk's widgets, menus and dialogues.

### Appendices

- [Error messages](appendix/01-error-messages.md).
- [Limits](appendix/02-limits.md).
- [Differences from other Luas](appendix/03-differences.md).
- [Keywords and tokens](appendix/04-keywords-and-tokens.md).
- [The character set](appendix/05-character-set.md).

## A first program

Open a task window and type `*LuaJIT`. At the `>` prompt, type a line of Lua and press Return:

```lua
> print("Hello from Lua")
Hello from Lua
> 6 * 7
42
```

A program in a file works the same way. Save these lines in a text file called `Hello`, and set its type to Lua (&18C):

```lua
-- Hello: greets each name given on the command line
local riscos = require "riscos"

print(riscos.version)
if #arg == 0 then
  print("Hello, world")
else
  for i = 1, #arg do
    print("Hello, " .. arg[i])
  end
end
```

Run it from a task window with `*LuaJIT Hello Ann Bob`. It prints the version of the `riscos` library, then one greeting for each name. The [tutorial](guide/05-tutorial.md) continues from here.
