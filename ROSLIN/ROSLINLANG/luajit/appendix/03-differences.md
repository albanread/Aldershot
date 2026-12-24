# Differences from other Luas

Lua comes in several versions and implementations. This appendix describes how the Lua of `!LuaJIT` differs from standard Lua 5.1, from later versions of Lua, from the upstream `luajit` program, and from RiscLua, the Lua of RISC OS. It is useful when you port code from elsewhere.

## Compared with Lua 5.1

`!LuaJIT` runs LuaJIT's language, which follows Lua 5.1 and runs Lua 5.1 programs. It adds:

| Addition | Described in |
|---|---|
| `goto` and labels | [statements](../language/06-statements.md#goto) |
| `continue` | [statements](../language/06-statements.md#continue) |
| `const` | [statements](../language/06-statements.md#const) |
| Bitwise operators `&`, `\|`, `~`, `<<`, `>>`, `~>>` and unary `~` | [operators](../language/05-operators.md#bitwise-operators) |
| `!`, `&&`, `\|\|` and `!=` for `not`, `and`, `or` and `~=` | [operators](../language/05-operators.md#logical-operators) |
| The conditional operator `?:` | [operators](../language/05-operators.md#conditional-operator) |
| The nil-coalescing operator `??` | [operators](../language/05-operators.md#nil-coalescing-operator) |
| Safe navigation `?.` | [operators](../language/05-operators.md#safe-navigation-operator) |
| Compound assignment `+=` and the others | [statements](../language/06-statements.md#compound-assignment) |
| Short function expressions `\|x\| -> x * x` | [functions](../language/07-functions.md#short-function-expressions) |
| Underscores and binary in numbers, `1_000` and `0b101` | [lexical structure](../language/01-lexical-structure.md#numbers) |
| 64-bit integer and imaginary literals, `1LL`, `1ULL`, `1i` | [lexical structure](../language/01-lexical-structure.md#numbers) |
| Escapes `\x`, `\u{}` and `\z` | [lexical structure](../language/01-lexical-structure.md#escape-sequences) |
| UTF-8 in names | [lexical structure](../language/01-lexical-structure.md#names) |
| `load` with a mode and an environment, and `loadstring` as its alias | [basic functions](../library/01-basic-functions.md#load) |
| `xpcall` passing arguments | [basic functions](../library/01-basic-functions.md#xpcall) |
| `math.log` with a base | [math](../library/05-math.md#mathlog) |
| `string.rep` with a separator, `%q` that can be read back, `%a`, and `%g` in patterns | [string](../library/02-string.md) |
| `table.move`, `table.new`, `table.clear` | [table](../library/04-table.md) |
| `io.read` formats with or without `*`, and `"L"` | [io](../library/06-io.md#read-formats) |
| `os.exit(true)` and `os.exit(code, close)` | [os](../library/07-os.md#osexit) |
| `coroutine.isyieldable`; yielding across `pcall` and metamethods | [coroutine](../library/08-coroutine.md) |
| `package.searchpath` | [package](../library/10-package.md#packagesearchpath) |
| `debug.upvalueid`, `debug.upvaluejoin`, `getinfo` field `u` with `nparams` and `isvararg` | [debug](../library/09-debug.md) |
| The libraries `bit`, `jit`, `ffi` and `string.buffer` | [library reference](../library/11-bit.md) |
| A better random number generator with the same results everywhere | [math](../library/05-math.md#random-numbers) |

The words `continue` and `const` are soft keywords, and `goto` is a keyword only before a name, so 5.1 programs that use them as names still work.

## Compared with Lua 5.2, 5.3 and 5.4

`!LuaJIT` does not have the further 5.2 compatibility that LuaJIT can be built with. Code written for later Luas may need these changes:

| Later Lua | In `!LuaJIT` |
|---|---|
| `_ENV` | Not available. Use `setfenv` and `getfenv`, or the fourth argument of `load`. |
| Integers as a subtype of numbers (5.3) | All numbers are doubles. Use 64-bit cdata, `1LL`, for exact 64-bit integers. |
| Floor division `//` | Not available. Use `math.floor(a / b)`. |
| `math.type`, `math.tointeger`, `math.ult`, `math.maxinteger` | Not available. |
| `utf8` library | Not available. Work on bytes, or write the decoding with patterns. |
| `string.pack`, `string.unpack` | Not available. Use the FFI or `string.buffer`. |
| `table.pack`, `table.unpack` | Not available. Use `{...}` with `select("#", ...)`, and `unpack`. |
| `rawlen` | Not available. |
| `__len` on tables, `__pairs`, `__ipairs`, `__gc` on tables | Ignored. |
| Bitwise metamethods `__band` and the others | Not called, because the bitwise operators work on numbers and cdata only. |
| `__lt` and `__le` between values of different types | Not called. |
| `coroutine.running()` in the main program | Returns `nil`, not the main coroutine and `true`. |
| `io.write` and `file:write` returning the file | They return `true`, so calls cannot be chained. |
| `os.execute` returning `true`, `"exit"` and a code | It returns one number, the raw status. |
| `<const>` and `<close>` attributes on locals (5.4) | Not available. Use the `const` statement. |
| Integer `for` loops that cannot overflow (5.4) | `for` loops run on doubles. |
| `string.format("%q", 1/3)` giving a number | It returns a quoted string. |
| Empty statements `;;` and `break` in the middle of a block | Syntax errors. |

## Compared with the upstream luajit program

ROSLIN's `luajit` is a small program built on NewLua, ROSLIN's own compiler for LuaJIT's language. It differs from the `luajit` command that upstream LuaJIT builds in these ways:

- It makes no bytecode and no traces. A script starts at once, and busy functions and loops are compiled by LLVM while it runs. `-jv`, `-jdump` and `-bl`, which report traces and bytecode, are not available, `jit.opt.start` and `-O` have no effect, and most of `jit.util` finds nothing.
- `string.dump` and `-b` give a string or file that holds the source, not bytecode, and bytecode from LuaJIT does not load.
- `debug.getlocal`, `debug.setlocal` and `debug.sethook` work in chunks whose text, or that of a chunk loaded before them, [names them](../library/09-debug.md).
- `t?.a.b` is `nil` when `t` is `nil`, where LuaJIT raises an error.
- The garbage collector is not LuaJIT's, and has [no settings](../library/01-basic-functions.md#collectgarbage).
- It accepts upstream's options (`-e`, `-l`, `-j`, `-O`, `-b`, `-i`, `-v`, `-E`, `--` and `-`), and adds two. `-p` loads the script without running it and prints a syntax error on standard output, and `-build` compiles the script into [a program](../guide/01-the-application.md#luajit--build).
- It does not read `LUA_INIT`.
- It does not catch the interrupt signal, so Escape in a task window stops a program immediately, with no traceback.
- It prints uncaught errors as `LuaJIT: <message>` without a traceback.
- Its prompt prints the value of an expression typed alone, continues unfinished statements with `>>`, and uses the task window's line editor.
- It finds scripts by RISC OS name and tries the type suffixes `,18c`, `,fff` and `,feb`.
- It preloads the `riscos` library and puts `!LuaJIT`'s `lib` directory first on `package.path`.
- Of the modules written in Lua under `jit/`, only those that work without traces and bytecode, such as `jit.p` and `jit.bcsave`, are installed in `!LuaJIT.lib.jit`.
- It is linked statically. C modules cannot be loaded, and `ffi.C` and `ffi.load` cannot find functions.

## Compared with RiscLua

RiscLua is a Lua for RISC OS, based on Lua 5.4 in its later versions. The `riscos` library of `!LuaJIT` comes from it, with these differences:

| RiscLua | `!LuaJIT` |
|---|---|
| Lua 5.4 language and libraries | Lua 5.1 with LuaJIT's extensions, as described above |
| `riscos` functions | The same names: `sys`, `dim`, `dir`, `filetype`, the views `!`, `?` and `$`, and `block` |
| SWIs run by RISC OS itself, on 32-bit registers | SWIs answered by libriscos, with 64-bit registers, so an address register is returned whole |
| String arguments copied to the library's own buffers | String arguments copied for each call, at most 255 bytes |
| Memory views on 32-bit addresses | Memory views on full 64-bit addresses |
| RISC OS file names everywhere | RISC OS names for SWIs and `riscos` functions, and Linux paths for `io`, `os`, `loadfile` and `require` |

The views use full-width addresses, so a program that stores an address in a 32-bit field of a structure, as some RiscLua programs do, loses its top half on ROSLIN. Keep addresses in Lua numbers.

See also: [the application](../guide/01-the-application.md), [limits](02-limits.md).
