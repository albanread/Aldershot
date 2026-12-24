# The jit library

The `jit` library controls the just-in-time compiler and reports facts about the build. Its functions are LuaJIT's. `!LuaJIT` is built on [NewLua](../glossary.md#n), whose compiler works differently, so some of them are accepted and do nothing. The library is a global table, `jit`, and `require "jit"` returns the same table. Two further built-in modules, `jit.util` and `jit.profile`, are loaded with `require`. Of the modules that LuaJIT writes in Lua, `jit.p` and `jit.bcsave` are in `!LuaJIT.lib.jit`, and `*LuaJIT`'s options `-jp` and `-b` use them. `jit.v`, `jit.dump` and `jit.bc` report traces and bytecode, which NewLua does not have, and are not supplied.

## The compiler on ROSLIN

NewLua turns a script into a simple form that it can run at once, called quick code. When a function has been called 300 times, or a loop has gone round 2,000 times, it gives that function or loop to LLVM, which compiles it to machine code on a separate thread. The program goes on in quick code until the machine code is ready, and then uses it.

This is the same on ARM (`aarch64`) and Intel (`x86_64`) machines, and the compiler is on at start-up on both. A program behaves the same whether it is on or off, apart from its speed. A chunk that asks for [local variables or hooks](09-debug.md) stays in quick code.

| Function or value | Purpose |
|---|---|
| [jit.on](#jiton), [jit.off](#jitoff) | Turn compilation on or off |
| [jit.flush](#jitflush) | Accepted, with no effect |
| [jit.status](#jitstatus) | Whether the compiler is on |
| [jit.opt.start](#jitoptstart) | Check LuaJIT's optimisation settings, with no effect |
| [jit.security](#jitsecurity) | LuaJIT's security settings |
| [jit.attach](#jitattach) | Accepted, with no effect |
| [jit.version](#jitversion), [jit.version_num](#jitversion_num), [jit.os](#jitos), [jit.arch](#jitarch) | Facts about the build |
| [jit.util](#jitutil) | Inspect functions |
| [jit.profile](#jitprofile) | The sampling profiler |

### jit.on

```lua
jit.on()
jit.on(func [, recursive])
jit.on(true [, recursive])
```

With no argument, turns the compiler on for the whole program. With a function or `true`, which in LuaJIT choose single functions, it does nothing.

### jit.off

```lua
jit.off()
jit.off(func [, recursive])
jit.off(true [, recursive])
```

With no argument, turns the compiler off for the whole program. Nothing more is given to it until `jit.on()`, but code that is already compiled stays in use. With a function or `true` it does nothing.

```lua
jit.off()      -- nothing more is compiled from here on
```

### jit.flush

```lua
jit.flush()
jit.flush(func [, recursive])
jit.flush(trace)
```

In LuaJIT, discards compiled code. Here it is accepted and does nothing.

### jit.status

```lua
jit.status()
```

Returns `true` when the compiler is on and `false` when it is off. LuaJIT returns the names of processor features and optimisation flags after it, and NewLua does not.

```lua
print(jit.status())      --> true
jit.off()
print(jit.status())      --> false
```

### jit.opt.start

```lua
jit.opt.start(...)
```

Sets the optimisations of LuaJIT's own compiler. NewLua's compiler does not have these settings. The arguments are checked, so that a program written for LuaJIT runs, and then have no effect. Each argument is one of these:

| Argument | Meaning in LuaJIT |
|---|---|
| a level, such as `0` or `3` | A set of optimisations |
| `"flag"`, `"+flag"` or `"-flag"` | Turn a flag on or off. The flags are `fold`, `cse`, `dce`, `fwd`, `dse`, `narrow`, `loop`, `abc`, `sink`, `fuse` and `fma`. |
| `"param=value"` | Set a parameter. The parameters are `maxtrace`, `maxrecord`, `maxirconst`, `maxside`, `maxsnap`, `minstitch`, `hotloop`, `hotexit`, `tryside`, `instunroll`, `loopunroll`, `callunroll`, `recunroll`, `sizemcode` and `maxmcode`. |

Errors: `unknown or malformed optimization flag 'name'`.

### jit.security

```lua
jit.security(name)
```

Returns the setting of one of LuaJIT's security options: `"prng"`, `"strhash"`, `"strid"` or `"mcode"`. It returns 1 for each, for a program that asks. Nothing in NewLua follows these settings.

Errors: `bad argument #1 to 'security' (invalid option 'x')`.

### jit.attach

```lua
jit.attach(handler [, event])
```

In LuaJIT, attaches `handler` to an event of the virtual machine, such as the start of a trace. NewLua has no such events, so the call is accepted and the handler is never called.

### jit.version

The version string, `"NewLua 0.2 (LuaJIT 2.1's dialect)"`.

### jit.version_num

The version of LuaJIT that the language follows, as a number, `20199`.

### jit.os

The operating system the program is built for: `"Linux"` on ROSLIN.

### jit.arch

The processor: `"arm64"` on an ARM machine, `"x64"` on an Intel one.

```lua
print(jit.version, jit.os, jit.arch)   --> NewLua 0.2 (LuaJIT 2.1's dialect)  Linux  arm64
```

## jit.util

```lua
local util = require "jit.util"
```

`jit.util` inspects functions. It is intended for tools. In LuaJIT it also reads bytecode and traces. NewLua has neither, so those functions are present and return nothing. In the entries below, `util` is the table that `require "jit.util"` returns.

#### jit.util.funcinfo

```lua
util.funcinfo(func [, pc])
```

Returns a table that describes the function `func`. For a Lua function its fields are `linedefined`, `lastlinedefined`, `currentline`, `params`, `upvalues`, `isvararg`, `source` and `loc`. `pc` has no effect, and `currentline` is the line where the function starts. For any other function its fields are `addr`, the code's address, and `upvalues`, with `ffid`, the number of a built-in function, when it is one of the standard library's.

```lua
local util = require "jit.util"
local info = util.funcinfo(function(a, b) return a + b end)
print(info.params, info.isvararg)   --> 2  false
```

#### jit.util.funcuvname

```lua
util.funcuvname(func, i)
```

Returns the name of upvalue `i` of `func`, counting from 0.

#### jit.util.traceinfo

`util.traceinfo`, `util.traceir`, `util.tracek`, `util.tracesnap`, `util.tracemc`, `util.traceexitstub` and `util.ircalladdr`, which describe LuaJIT's traces, and `util.funcbc` and `util.funck`, which read a function's bytecode, return nothing.

## jit.profile

```lua
local profile = require "jit.profile"
```

The profiler samples the program at intervals of the processor time it uses and calls a function with each sample, which shows where the time is spent. It sees only code from a chunk whose text contains `jit.profile`, or from one loaded after such a chunk. `*LuaJIT -jp` loads LuaJIT's own report, `jit.p`, before the script.

#### profile.start

```lua
profile.start(mode, callback)
```

Starts the profiler. `mode` is a string of options:

| Option | Meaning |
|---|---|
| `f`, `l` | In LuaJIT, sample by function or by line. Accepted, with no effect. |
| `i` followed by a number | The sample interval in milliseconds, 10 by default |

`callback(thread, samples, vmstate)` is called with the coroutine that was running, the number of samples since the last call, and the letter `N`, which in LuaJIT means compiled code. LuaJIT gives other letters for its other states, and NewLua always gives `N`.

#### profile.stop

```lua
profile.stop()
```

Stops the profiler.

#### profile.dumpstack

```lua
profile.dumpstack([thread,] format, depth)
```

Returns a string that describes the stack of `thread`, for use in the callback. `format` holds `l` for the module and line, `f` for the function name, `F` for the function name with its module, `p` to keep full paths, and `Z` to omit the separator at the end. Other characters are copied. `depth` is the number of levels, and a negative depth lists them from the outermost.

```lua
local profile = require "jit.profile"
local counts = {}
profile.start("li1", function(th, samples)
  local where = profile.dumpstack(th, "l", 1)
  counts[where] = (counts[where] or 0) + samples
end)
local s = 0
for i = 1, 3e7 do s = s + math.sin(i) end
profile.stop()
for where, n in pairs(counts) do print(where, n) end
```

See also: [the application](../guide/01-the-application.md#the-just-in-time-compiler), [debug.sethook](09-debug.md#debugsethook).

## Speed

These times were measured before `!LuaJIT` was built on NewLua, when its program was LuaJIT itself. They are kept as a record of what LuaJIT's compiler gave on the two processors, and do not show the speed of `!LuaJIT` now. They are `!LuaJIT`'s benchmarks (the suite `luajit-bench`, `tests/bench/luajit/bench.lua`): `!Logo`'s seven tests and BOX's three, each run ten times in one go. Each time is the median of three runs, in seconds, measured in a box on 10 December 2026. The Intel box ran on the 2019 Mac Pro and the ARM box on the Mac Studio. "Before" is the earlier `luajit`, whose Intel program was built without the compiler, "with" is the compiler on, and "-joff" is the same program with the compiler off.

| Test | Intel before | Intel with | Intel -joff | Intel gain | ARM before | ARM with | ARM -joff |
|---|---:|---:|---:|---:|---:|---:|---:|
| calls (`fib(32)`) | 1.181 | 0.261 | 1.096 | 4.5x | 0.135 | 0.138 | 0.496 |
| lists (merge sort of a list) | 7.376 | 6.327 | 7.363 | 1.2x | 2.729 | 2.833 | 3.133 |
| loops (200 cubed) | 0.249 | 0.083 | 0.250 | 3.0x | 0.027 | 0.027 | 0.325 |
| reals (Mandelbrot, 200 by 200) | 0.163 | 0.027 | 0.189 | 6.1x | 0.017 | 0.016 | 0.194 |
| sieve (below 2,000,000) | 0.714 | 0.214 | 0.686 | 3.3x | 0.269 | 0.252 | 0.416 |
| sort (shell sort of 200,000) | 2.406 | 0.686 | 2.376 | 3.5x | 0.298 | 0.289 | 2.331 |
| words (strings) | 0.711 | 0.183 | 0.744 | 3.9x | 0.103 | 0.087 | 0.367 |
| boxfib (`fib(30)`) | 0.370 | 0.081 | 0.363 | 4.6x | 0.038 | 0.039 | 0.159 |
| boxsieve | 0.686 | 0.211 | 0.689 | 3.3x | 0.260 | 0.261 | 0.402 |
| boxdict (200,000 string keys) | 0.674 | 0.516 | 0.628 | 1.3x | 0.204 | 0.172 | 0.239 |

On Intel, LuaJIT's compiler made these programs 3.1 times as fast as before, by their geometric mean. The two that gained least, `lists` and `boxdict`, spend their time allocating memory and hashing strings, which compiled code does not speed up much. On ARM, which already had the compiler, "before" and "with" were the same program. The times include starting `luajit`.
