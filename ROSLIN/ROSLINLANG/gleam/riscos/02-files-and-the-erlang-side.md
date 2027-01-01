# Files and the Erlang side

`gleam_stdlib` has no module for files or the environment. A Gleam program on ROSLIN reaches them through Erlang, with its own small Erlang module and external functions, as ROSLIN's own services do. This chapter describes how RISC OS names and file types map onto the Linux paths that Erlang takes, provides a module of file functions to copy, describes `riscos_file`, ROSLIN's NIF for a file's access byte, and shows how to read the environment.

## File names and types

RISC OS names files with `.` between components and keeps a **file type** separately from the name. ROSLIN stores files on Linux discs and carries the type in the name, as a `,xxx` suffix of three hexadecimal digits or an extension in ROSLIN's table. Erlang, and therefore Gleam, sees only Linux paths.

| RISC OS name | Linux path |
|---|---|
| `Home.Documents.Notes` | `/home/Documents/Notes,fff`, a Text file |
| `Home.projects.gleam.notes` | `/home/projects/gleam/notes` |
| `Home.Services.!Notes` | `/home/Services/!Notes` |

ROSLIN decides a file's type in this order: a directory whose name starts with `!` is an application; a name ending in `,xxx` has that type; an extension in ROSLIN's table gives its type; an executable file is a Linux program, &FE6; anything else is Data, &FFD. Some entries of the table:

| Extension | Type |
|---|---|
| `gleam` | &A69, Gleam |
| `txt`, `json`, `toml`, `log` | &FFF, Text |
| `md` | &A8C, Markdown |
| `html` | &FAF, HTML |
| `csv` | &DFE, CSV |
| `ex`, `exs` | &A68, Elixir |
| `png`, `jpg` | &B60, &C85 |

A program therefore gives a file its type through its name:

```gleam
write_text("/home/Documents/report,fff", "Total: 42\n")
```

A Gleam source file must be named `NAME.gleam`, with no suffix, because the compiler looks only for that ending. The extension gives it the type &A69. An Erlang file beside it is `NAME.erl`, which is Text, so a double-click opens it in the text editor.

## A module of file functions

This Erlang module, kept as `src/files_ffi.erl` in a project, provides the common file operations in a form that fits Gleam's types. `!Backup`'s `backup_ffi.erl` is a larger module of the same kind.

```erlang
-module(files_ffi).
-export([read_text/1, write_text/2, append_text/2, list_dir/1, delete/1, exists/1, why/1]).

%% {ok, Text} or {error, Why}, with Why a string such as <<"enoent">>.
read_text(Path) ->
    case file:read_file(Path) of
        {ok, Bin} ->
            case unicode:characters_to_binary(Bin) of
                Text when is_binary(Text) -> {ok, Text};
                _ -> {error, <<"not UTF-8 text">>}
            end;
        {error, Why} -> {error, why(Why)}
    end.

write_text(Path, Text) -> result(file:write_file(Path, Text)).
append_text(Path, Text) -> result(file:write_file(Path, Text, [append])).
delete(Path) -> result(file:delete(Path)).

list_dir(Path) ->
    case file:list_dir(Path) of
        {ok, Names} -> {ok, lists:sort([unicode:characters_to_binary(N) || N <- Names])};
        {error, Why} -> {error, why(Why)}
    end.

exists(Path) -> filelib:is_file(Path).

result(ok) -> {ok, nil};
result({error, Why}) -> {error, why(Why)}.

why(Why) -> unicode:characters_to_binary(io_lib:format("~p", [Why])).
```

The Gleam side is `src/files.gleam`:

```gleam
@external(erlang, "files_ffi", "read_text")
pub fn read_text(path: String) -> Result(String, String)

@external(erlang, "files_ffi", "write_text")
pub fn write_text(path: String, text: String) -> Result(Nil, String)

@external(erlang, "files_ffi", "append_text")
pub fn append_text(path: String, text: String) -> Result(Nil, String)

@external(erlang, "files_ffi", "list_dir")
pub fn list_dir(path: String) -> Result(List(String), String)

@external(erlang, "files_ffi", "delete")
pub fn delete(path: String) -> Result(Nil, String)

@external(erlang, "files_ffi", "exists")
pub fn exists(path: String) -> Bool
```

The errors are POSIX names such as `enoent` (no such file), `eacces` (permission refused), `enospc` (the disc is full) and `erofs` (read-only). A program that must tell them apart returns a custom type instead, as [Externals](../language/10-externals.md#how-gleam-values-look-in-erlang) shows.

The package `simplifile`, from Hex, provides a fuller set of file functions in Gleam, if the program can fetch packages.

## The environment

`os:getenv/1` takes and returns Erlang strings, which are lists, so an Erlang function converts them:

```erlang
-module(env_ffi).
-export([getenv/2]).

getenv(Name, Default) ->
    case os:getenv(binary_to_list(Name)) of
        false -> Default;
        Value -> unicode:characters_to_binary(Value)
    end.
```

```gleam
@external(erlang, "env_ffi", "getenv")
pub fn getenv(name: String, default: String) -> String

let state = getenv("SERVICE_STATE", ".")
```

A Gleam program on ROSLIN meets these variables:

| Variable | Value |
|---|---|
| `HOME` | `/home`, or a service's state folder |
| `ROSLIN_TASKWINDOW` | `1` in a task window |
| `SERVICE_NAME`, `SERVICE_DIR`, `SERVICE_STATE`, `SERVICE_HOME`, `LISTEN_FDS`, `SERVICE_NOTIFY` | Set by the service manager; see [Writing a service](03-writing-a-service.md#what-the-manager-gives-it) |

## The riscos_file module

RISC OS gives each file five **access attributes**: owner read, owner write, locked, public read and public write. ROSLIN keeps them in the Linux mode bits. What those cannot express, chiefly the locked bit, is kept in a one-byte extended attribute named `user.riscos.attr`:

| Bit | Value | Attribute |
|---|---|---|
| 0 | 1 | Owner read |
| 1 | 2 | Owner write |
| 3 | 8 | Locked |
| 4 | 16 | Public read |
| 5 | 32 | Public write |

Erlang's `file` module has no functions for extended attributes, so `!Erlang`'s emulator has ROSLIN's own NIF, `riscos_file`, linked into it. Its Erlang half is not part of `!Erlang`, so a program that uses it includes this module in its `src`, as `riscos_file.erl`, exactly as `!Backup` does:

```erlang
-module(riscos_file).
-export([get_attr/1, set_attr/2]).
-on_load(init/0).

init() -> erlang:load_nif("riscos_file", 0).

get_attr(_Path) -> erlang:nif_error(not_loaded).
set_attr(_Path, _Byte) -> erlang:nif_error(not_loaded).
```

The NIF is found by the module's name, so the module must be named `riscos_file`, and the path given to `load_nif` is ignored.

| Function | Returns |
|---|---|
| `riscos_file:get_attr(Path)` | `{ok, Byte}`; `none` if the file has no attribute byte; or `{error, Why}` |
| `riscos_file:set_attr(Path, Byte)` | `ok`, or `{error, Why}` |

`Path` is a binary, so a Gleam `String` is passed unchanged. `Why` is an atom, either `enotsup` when the file system keeps no extended attributes (FAT, exFAT, most shares) or a POSIX error's name. Both functions run on a dirty I/O scheduler.

`none` and `ok` are atoms that fit no Gleam type, so wrap the calls in Erlang:

```erlang
-module(access_ffi).
-export([attr/1, set_attr/2]).

%% {ok, Byte} or {error, nil}.
attr(Path) ->
    case riscos_file:get_attr(Path) of
        {ok, B} -> {ok, B};
        _ -> {error, nil}
    end.

%% {ok, nil}, or {error, Why} as a string.
set_attr(Path, Byte) ->
    case riscos_file:set_attr(Path, Byte) of
        ok -> {ok, nil};
        {error, Why} -> {error, atom_to_binary(Why)}
    end.
```

```gleam
@external(erlang, "access_ffi", "attr")
pub fn attr(path: String) -> Result(Int, Nil)

@external(erlang, "access_ffi", "set_attr")
pub fn set_attr(path: String, byte: Int) -> Result(Nil, String)

/// Whether the attribute byte says locked. The whole answer needs the mode bits too.
pub fn byte_says_locked(path: String) -> Bool {
  case attr(path) {
    Ok(byte) -> int.bitwise_and(byte, 8) != 0
    Error(Nil) -> False
  }
}
```

ROSLIN reads a file's access from both places. Owner read and public read come from the mode bits. A file its owner may write is never locked, and has owner write, with public write from its mode. A file its owner may not write is locked if it has no attribute byte, and otherwise takes locked, owner write and public write from the byte. A new file's access is owner read and write and public read, &13. `!Backup`'s `backup_ffi.erl` has an `access/1` function that works out the whole byte this way. `!Backup` keeps the byte on each copy where the backup disc allows it, and in a list beside the copies where it does not, as [!Backup, a service in Gleam](04-the-backup-service.md#keeping-file-access) shows.

## See also

- [Externals](../language/10-externals.md)
- [Writing a service](03-writing-a-service.md)
