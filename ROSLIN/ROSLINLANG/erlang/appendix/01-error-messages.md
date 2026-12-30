# Error messages

This appendix lists the messages an Erlang program on ROSLIN commonly produces: the shell's reports of exceptions, the compiler's errors and warnings, crash reports, and the messages of `!Erlang`'s own programs.

## Exceptions in the shell

The shell prints an uncaught exception as `** exception CLASS: DESCRIPTION`, with the function and arguments where it is known.

| Printed | Reason | Usual cause |
|---|---|---|
| `no match of right hand side value V` | `{badmatch, V}` | A match with `=` failed, such as `{ok, X} = {error, enoent}` |
| `no function clause matching M:F(Args)` | `function_clause` | No clause of the function matched its arguments |
| `no case clause matching V` | `{case_clause, V}` | No clause of a `case` matched |
| `no true branch found when evaluating an if expression` | `if_clause` | No guard of an `if` was true |
| `no try clause matching V` | `{try_clause, V}` | No `of` clause of a `try` matched |
| `no else clause matching V` | `{else_clause, V}` | No `else` clause of a `maybe` matched |
| `bad argument` | `badarg` | A built-in function was given a wrong argument; the following lines identify it |
| `an error occurred when evaluating an arithmetic expression` | `badarith` | Arithmetic on a non-number, or division by zero |
| `undefined function M:F/A` | `undef` | The module is not on the code path, the function is not exported, or its name or arity is wrong |
| `bad function V` | `{badfun, V}` | A term that is not a fun was called |
| `fun ... called with N arguments`, or for a fun made at the prompt `interpreted function with arity N called with M arguments` | `{badarity, ...}` | A fun was called with the wrong number of arguments |
| `bad map: V` | `{badmap, V}` | A map operation on a non-map |
| `bad key: K` | `{badkey, K}` | A key that is not in the map |
| `bad record R: V` | `{badrecord, V}` | A record operation on a term that is not that record |
| `no such process or port` | `noproc` | A call to, or link with, a process that has ended |
| `a system limit has been reached` | `system_limit` | Too many atoms, processes, ports or open files |
| `exception throw: V` | `{nocatch, V}` | A value was thrown and not caught |
| `exception exit: R` | `R` | The process was ended by `exit(R)` |

## gen_server and supervisor errors

| Printed | Meaning |
|---|---|
| `exit: {timeout,{gen_server,call,[...]}}` | A `gen_server:call/2` received no reply within 5 seconds |
| `exit: {noproc,{gen_server,call,[...]}}` | The server called is not running, or its name is wrong |
| `exit: {{Reason, Stack},{gen_server,call,[...]}}` | The server ended while handling the call |
| `{error,{already_started,Pid}}` | A server with that name is already running |
| `{error,{shutdown,{failed_to_start_child,Id,Reason}}}` | A supervisor's child failed in its `start_link`, so the supervisor did not start |
| `reached_max_restart_intensity` | In a supervisor report: children ended too often, and the supervisor gave up |

## Crash reports

When a process that is not linked to anything, or an OTP process, ends abnormally, the logger prints a report:

```
=ERROR REPORT==== 22-Nov-2026::14:05:09.104 ===
Error in process <0.97.0> with exit value:
{badarith,[{erlang,'/',[1,0],[{error_info,#{module => erl_erts_errors}}]},
           {shapes,ratio,2,[{file,"shapes.erl"},{line,12}]}]}
```

The exit value is the reason followed by the stack trace, with the most recent call first. The division was performed at `shapes.erl` line 12.

## Compiler messages

`erlc` and `c/1` print `FILE:LINE:COLUMN: MESSAGE`, with the source line and a mark under the position:

| Message | Meaning |
|---|---|
| `syntax error before: X` | The text up to `X` cannot be read; often a missing `,`, `;` or `.` on the line before |
| `variable 'X' is unbound` | `X` is used before it is bound |
| `variable 'X' is unused` | A warning: `X` is bound and not used; name it `_X` if that is intended |
| `variable 'X' exported from 'case'` | A warning: `X` is bound inside a `case` and used after it |
| `variable 'X' shadowed in 'fun'` | A warning: a fun's argument has the name of a variable outside |
| `function f/1 undefined` | A call to a local function that does not exist |
| `function f/1 is unused` | A warning: a function that is neither exported nor called |
| `head mismatch` | The clauses of one function have different names or arities, often from a `.` where a `;` was intended |
| `illegal guard expression` | A guard calls a function that guards may not call |
| `record r undefined` | The record is not defined in this module or its include files |
| `can't find include file "x.hrl"` | The include file is not in the directories searched; give `-I` |
| `Module name 'x' does not match file name 'y'` | The `-module` attribute and the file's name differ |
| `undefined callback function f/1 (behaviour 'gen_server')` | A warning: a required callback is missing |
| `matches using '=' are not allowed in comprehension qualifiers` | A match among a comprehension's generators and filters; see [Pattern matching](../language/03-pattern-matching.md#comprehensions-and-patterns) |
| `'catch ...' is deprecated; ...` | A warning: `catch` as an expression. Use `try ... catch ... end` |
| `exporting variables out of a subexpression` | A warning, new in OTP 29: a variable bound inside an argument is used afterwards |

## Starting the emulator

| Message | Meaning |
|---|---|
| `File 'Erl' not found` | The Filer has not seen `!Erlang`, so `*Erl` is not defined |
| `erl: no erts-* in DIR` | `!Erlang` is incomplete: its `erts-17.1.1` directory is missing |
| `erl: cannot read DIR` | `!Erlang`'s directory cannot be read |
| `{"init terminating in do_boot",...}` | Something given by `-s`, `-run` or `-eval` failed while the system started; the rest of the message says what |
| `Protocol 'inet_tcp': register/listen error: econnrefused` | A node was given a name, and could not reach `epmd`; give `-start_epmd false` and `-erl_epmd_port` on ROSLIN |
| `Crash dump is being written to: erl_crash.dump...done` | The emulator ended with an internal error or `halt(String)` |

## erl-shipment

| Message | Meaning |
|---|---|
| `usage: erl-shipment DIR [ARGS...]` | No directory was given |
| `erl-shipment: DIR is not a Gleam erlang-shipment (no entrypoint.sh)` | The directory has no `entrypoint.sh` |
| `erl-shipment: no PACKAGE= in DIR/entrypoint.sh` | The script names no package, or the name contains characters other than lower-case letters, digits and `_` |
| `erl-shipment: cannot read DIR` | The directory cannot be listed |

## Running other programs

| Error | Meaning |
|---|---|
| `os:cmd/1` or `open_port({spawn, ...})` fails | Both need `/bin/sh`, which ROSLIN does not have; use `{spawn_executable, Path}` |
| `{error, enoent}` from `open_port({spawn_executable, ...})` | The path is wrong; use `os:find_executable/1` |
| `{nif_not_loaded, ...}` or `not_loaded` | A module's NIF is not linked into the emulator; on ROSLIN only `crypto`'s, `asn1`'s and `riscos_file`'s are |
