# Externals

A Gleam program can call any Erlang function, and use any Erlang type, by declaring it as **external**. This is how Gleam reaches Erlang's own libraries, and how ROSLIN's services reach sockets, files and the service manager. This chapter describes external functions and types, writing your own Erlang module beside the Gleam code, and how Gleam's values look to Erlang.

## External functions

```gleam
@external(erlang, "erlang", "integer_to_binary")
fn int_to_string(n: Int) -> String

@external(erlang, "io", "put_chars")
pub fn put_chars(text: String) -> Nil

@external(erlang, "os", "getenv")
fn getenv_charlist(name: Charlist) -> Dynamic
```

`@external(erlang, "MODULE", "FUNCTION")` before a function with no body declares that calling it calls `MODULE:FUNCTION` with the same arguments. Its parameters and return type must be annotated, because the compiler cannot see into Erlang and takes the annotations as true. If they are wrong, the program misbehaves at run time, so choose Erlang functions whose arguments and results match Gleam's types, or write a small Erlang function that makes them match.

An external function can be public or private. It can also have a Gleam body, which is used on targets the attribute does not name. On ROSLIN the Erlang function is always used.

## External types

A type with no constructors is an **external type**. Gleam code can pass its values around, but cannot look inside them.

```gleam
/// A socket from Erlang's gen_tcp
pub type Socket

@external(erlang, "gen_tcp", "close")
pub fn close(socket: Socket) -> Nil
```

`gleam_erlang`'s `Pid`, `Reference` and `Port` are external types of this kind.

## An Erlang module of your own

When an Erlang function does not take or return Gleam's types directly, write a small Erlang module beside the Gleam code, in `src`, whose functions do. By convention its name ends in `_ffi`. The build tool compiles it with the rest.

`src/notes_ffi.erl`:

```erlang
-module(notes_ffi).
-export([getenv/2, read_file/1, now_seconds/0]).

%% A variable of the environment, or Default.
getenv(Name, Default) ->
    case os:getenv(binary_to_list(Name)) of
        false -> Default;
        Value -> unicode:characters_to_binary(Value)
    end.

%% {ok, Text} for a UTF-8 file, or {error, nil}.
read_file(Path) ->
    case file:read_file(Path) of
        {ok, Bin} -> {ok, Bin};
        {error, _} -> {error, nil}
    end.

now_seconds() -> erlang:system_time(second).
```

`src/notes/env.gleam`:

```gleam
@external(erlang, "notes_ffi", "getenv")
pub fn getenv(name: String, default: String) -> String

@external(erlang, "notes_ffi", "read_file")
pub fn read_file(path: String) -> Result(String, Nil)

@external(erlang, "notes_ffi", "now_seconds")
pub fn now_seconds() -> Int
```

Erlang's `os:getenv/1` takes and returns character lists, while a Gleam `String` is a binary, so the Erlang function converts. `file:read_file/1` returns `{error, enoent}` and other atoms, which the Erlang function converts to `{error, nil}` to fit `Result(String, Nil)`. A function that might return a binary that is not UTF-8 should check it, with `unicode:characters_to_binary/1`, before returning it as a `String`.

## How Gleam values look in Erlang

| Gleam | Erlang |
|---|---|
| `Int` | An integer |
| `Float` | A float |
| `String` | A UTF-8 binary, `<<"text"/utf8>>` |
| `Bool` | `true` or `false` |
| `Nil` | `nil` |
| `List(a)` | A proper list |
| `#(a, b)` | A tuple `{A, B}` |
| `BitArray` | A bit string |
| `fn(a) -> b` | A fun of one argument |
| `Ok(x)`, `Error(e)` | `{ok, X}`, `{error, E}` |
| A variant with fields, `Name(a, b)` | `{name, A, B}`, the constructor's name in `snake_case` |
| A variant without fields, `Name` | The atom `name` |
| `Dict(k, v)` | A map |
| `Option(a)`: `Some(x)`, `None` | `{some, X}`, `none` |
| `Dynamic` | Any term |
| `Atom` (from `gleam_erlang`) | An atom |
| `Charlist` (from `gleam_erlang`) | A list of character codes |
| `Pid`, `Reference`, `Port` | A pid, a reference, a port |

An Erlang function that returns `{ok, Value}` or `{error, Reason}` can therefore be declared as returning `Result(Value, Reason)` directly, if `Value` and `Reason` fit Gleam types. Erlang's atoms, such as `enoent`, can be received as a custom type with variants of those names:

```gleam
pub type FileError {
  Enoent
  Eacces
  Eisdir
}

@external(erlang, "file", "read_file")
fn read_file(path: String) -> Result(BitArray, FileError)
```

This works only if the Erlang function can return no atom outside the list. Otherwise a `case` on the value meets an atom that it does not expect. Take an unknown reason as `Dynamic`, or convert it in your own Erlang module.

Erlang's `ok`, which many functions return for success, is not `Nil`. A function that returns `ok` is declared as returning an external type, or wrapped in Erlang to return `nil`, as `!Backup`'s and `!Hello`'s modules do.

## Calling Gleam from Erlang

Erlang code calls a Gleam function by its Erlang name: `gleam/list`'s `map` is `gleam@list:map/2`, and the project's `notes/store`'s `save` is `notes@store:save/1`. A Gleam function passed to Erlang as a fun is called like any other fun.

## See also

- [Files and the Erlang side](../riscos/02-files-and-the-erlang-side.md)
- [Modules and imports](07-modules-and-imports.md#how-modules-are-named-in-erlang)
