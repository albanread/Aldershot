# Input, output and formatting

The `io` module reads and writes through **I/O devices**: standard input and output, open files, and any process that implements the I/O protocol. `io_lib` produces the same formatted text as a value instead of writing it. This chapter describes both, and the directives of format strings.

## I/O devices

Every function in `io` takes an optional first argument, the device. Without it, the device is the calling process's **group leader**, which for a program in a task window is the terminal. A device can be:

- `standard_io`, the group leader;
- `standard_error`, the terminal's error stream;
- a pid returned by `file:open/2`, or an atom registered for one;
- `user`, the emulator's own terminal process.

## Writing

| Function | Does |
|---|---|
| `format(Format, Args)`, `format(Dev, Format, Args)` | Writes formatted text |
| `fwrite/1,2,3` | The same as `format` |
| `put_chars(Dev, Chars)` | Writes chardata unchanged |
| `nl()`, `nl(Dev)` | Writes a line end |
| `write(Term)` | Writes a term in Erlang syntax |

```erlang
io:format("~s is ~p years old~n", ["Ada", 36]).
io:format(standard_error, "warning: ~s~n", [Msg]).
io:put_chars(["one", $\s, <<"two">>, "\n"]).
```

## Reading

| Function | Returns |
|---|---|
| `get_line(Prompt)` | The next line, with its line end, or `eof` |
| `get_chars(Prompt, N)` | The next N characters |
| `read(Prompt)` | `{ok, Term}` for a term typed with a full stop, `eof`, or `{error, ...}` |
| `fread(Prompt, Format)` | `{ok, Values}` read by a format such as `"~d ~s"` |
| `getopts()`, `setopts(Opts)` | The device's options: `binary`, `{encoding, unicode}`, `echo` |
| `columns()`, `rows()` | The terminal's size, or `{error, enotsup}` |

`io:setopts([binary])` makes `get_line/1` return a binary.

## Format directives

A format string contains text and directives that start with `~`. Each directive takes one argument from the list, except `~n` and `~~`, which take none, and `~P`, `~W`, `~X` and `~x`, which take two. The full form is `~F.P.PadModC`, where `F` is the field width, `P` the precision, `Pad` the padding character, `Mod` a modifier, and `C` the control letter. Each part can be omitted, and `*` takes it from the argument list.

| Directive | Writes |
|---|---|
| `~p` | A term, laid out to fit the line, as the shell prints it |
| `~P` | The same, to a depth given by the next argument |
| `~w` | A term in plain Erlang syntax, on one line |
| `~W` | The same, to a depth |
| `~s` | A string, binary or atom, as text |
| `~ts` | The same, allowing any Unicode characters |
| `~c` | A character |
| `~B` | An integer in a base, 10 by default: `~.16B` |
| `~X` | As `~B`, with the prefix that the next argument gives |
| `~#` | As `~B`, with the base before it: `16#FF` |
| `~b`, `~x` | As `~B` and `~X`, lower case |
| `~f` | A float, with 6 decimals by default: `~.2f` |
| `~e` | A float in exponent form |
| `~g` | A float as `~f` or `~e`, whichever suits |
| `~i` | Nothing; skips an argument |
| `~n` | A line end |
| `~~` | A `~` |

The modifier `t` lets `~p`, `~P`, `~s`, `~w` and `~W` write Unicode, and `l` stops `~p` from printing lists of integers as strings. `k` writes map keys in sorted order.

```erlang
io:format("~8.2f|~-8s|~3..0B~n", [3.14159, "left", 7]).
%     3.14|left    |007
io:format("~p~n", [#{name => "Ada", tags => [a, b, c]}]).
%  #{name => "Ada",tags => [a,b,c]}
io:format("~ts~n", [<<"Grüße"/utf8>>]).
%  Grüße
io:format("~lp~n", [[104, 105]]).
%  [104,105]
```

A negative field width aligns to the left. `~s` given a deep list writes it flattened.

## io_lib

`io_lib` produces text instead of writing it:

| Function | Returns |
|---|---|
| `format(Format, Args)` | The formatted text, as chardata |
| `write(Term)`, `print(Term)` | A term as text, plainly or as `~p` lays it out |
| `fread(Format, String)` | Values read from a string |
| `printable_list(L)`, `printable_unicode_list(L)` | Whether a list is printable text |

```erlang
Text = lists:flatten(io_lib:format("~p", [{a, 1}])),   % "{a,1}"
Bin = iolist_to_binary(io_lib:format("~5..0B", [42])). % <<"00042">>
```

`unicode:characters_to_binary(io_lib:format("~ts", [...]))` returns a UTF-8 binary.

## Unicode on the terminal

A task window's terminal accepts UTF-8. The emulator writes Unicode to it when it knows that the terminal accepts it, which is when `LANG`, `LC_CTYPE` or `LC_ALL` names a UTF-8 locale. Otherwise characters above 255 written with `~ts` are shown as escape codes. `io:setopts([{encoding, unicode}])` sets it for the current device.

The emulator flag `+pc unicode` makes the shell print lists of any Unicode codes as strings, whereas by default only Latin-1 ones are.

## See also

- [Files](06-files.md), for reading and writing files
- [Task windows](../guide/04-task-windows.md#output)
