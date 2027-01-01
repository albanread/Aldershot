# File names and file types

RISC OS and Linux name files differently, and RISC OS gives every file a **file type**, a 12-bit number that identifies the kind of file. ROSLIN keeps files on ordinary Linux discs and records the RISC OS information in the Linux names and attributes. Erlang's file functions see only the Linux side. This chapter explains how the two sides correspond, how to read and set a file's type and access from Erlang, and how to name Erlang's own files.

## Two ways of naming a file

| | RISC OS name | Linux path |
|---|---|---|
| Separator between components | `.` | `/` |
| The root of a disc | `$` | `/`, or the disc's directory |
| Your home directory | `HostFS::Home.$`, shown as `Home` | `/home` |
| An extension | `notes/txt` | `notes.txt` |
| A file type | Stored separately from the name | A `,xxx` suffix on the name, or the extension |
| Case | Ignored when a name is looked up | Significant |

`file`, `filelib` and `filename` take only Linux paths. When you type a name after `*Erl` or `*Escript`, the program receives it exactly as you typed it, so type a Linux path there.

| RISC OS name | Linux path |
|---|---|
| `Home.Documents.Notes` | `/home/Documents/Notes,fff` (a Text file) |
| `Home.projects.erlang.notes` | `/home/projects/erlang/notes` |
| `Home.Services.!Wiki` | `/home/Services/!Wiki` |
| `<Erlang$Dir>.bin.erl` | The `bin/erl` inside `!Erlang` |

ROSLIN turns a RISC OS name into a Linux path by expanding system variables, replacing each `.` between components with `/` and each `/` in a leaf with `.`, and, when a component does not exist, looking it up again without regard to case or type suffix. Erlang has no function for this. A program that shows a name to a RISC OS user can construct one from a path under Home:

```erlang
%% A RISC OS name for a Linux path under /home, or the path itself.
riscos_name("/home/" ++ Rest) ->
    Parts = [drop_suffix(string:replace(P, ".", "/", all)) || P <- string:split(Rest, "/", all), P =/= ""],
    lists:flatten(lists:join(".", ["Home" | Parts]));
riscos_name(Path) -> Path.

drop_suffix(Part) ->
    S = lists:flatten(Part),
    case lists:reverse(S) of
        [A, B, C, $, | Front] when length(Front) > 0 ->
            case lists:all(fun(X) -> lists:member(X, "0123456789abcdefABCDEF") end, [A, B, C]) of
                true -> lists:reverse(Front);
                false -> S
            end;
        _ -> S
    end.
```

`riscos_name("/home/Documents/notes.txt")` returns `"Home.Documents.notes/txt"`.

## File types

A file type is a number from &000 to &FFF, written in RISC OS in hexadecimal with `&` in front. The Filer shows each type with its own icon and runs each with its own run action.

ROSLIN determines an object's type from its Linux name and kind, in this order:

1. A directory whose leaf starts with `!`, and has more than one character, is an application, &2000. Any other directory is &1000.
2. A leaf of at least 5 characters that ends in a comma and three hexadecimal digits has that type.
3. A leaf whose extension is in ROSLIN's table has the table's type.
4. An executable file is a Linux program, &FE6.
5. Any other file is Data, &FFD.

These are some of the entries in ROSLIN's table that Erlang programs meet:

| Extension | Type | Name |
|---|---|---|
| `txt`, `json`, `toml`, `yaml`, `log`, `conf`, `cfg`, `ini`, `c`, `h`, `erl`, `hrl` | &FFF | Text |
| `md` | &A8C | Markdown |
| `gleam` | &A69 | Gleam |
| `ex`, `exs` | &A68 | Elixir |
| `livemd` | &A6A | LiveMD |
| `html`, `htm` | &FAF | HTML |
| `xml` | &F80 | XML |
| `csv` | &DFE | CSV |
| `png`, `jpg`, `gif`, `svg` | &B60, &C85, &695, &AAD | Images |
| `zip`, `tar` | &A91, &C46 | Archives |

### Erlang files

A source file, `NAME.erl`, and a header file, `NAME.hrl`, are Text by their extensions, and a double-click opens them in the text editor. `erlc` and `c/1` need the name `MODULE.erl`, with nothing after the extension, and an editor saves it so. (Before ROSLIN rr39 an editor saved it as `NAME.erl,fff`: set such a file's type to Text again, in the Filer's menu or with `*SetType`, and the `,fff` goes.)

`beam`, `app` and `escript` are not in the table, so these files are Data, &FFD, to the Filer. A script is easier to work with on the desktop with the name `NAME,fff` or `NAME.txt`, a Text file that opens on a double-click. Run it with `*Escript`: `escript` reads any name.

### Reading a file's type

```erlang
%% The RISC OS type of a path, as ROSLIN decides it, or undefined if it is not there.
file_type(Path) ->
    case file:read_file_info(Path) of
        {ok, #file_info{type = directory}} ->
            case filename:basename(Path) of
                [$! | [_ | _]] -> 16#2000;
                _ -> 16#1000
            end;
        {ok, #file_info{mode = Mode}} ->
            Leaf = filename:basename(Path),
            case re:run(Leaf, "^.+,([0-9a-fA-F]{3})$", [{capture, all_but_first, list}]) of
                {match, [Hex]} -> list_to_integer(Hex, 16);
                nomatch ->
                    case string:lowercase(filename:extension(Leaf)) of
                        ".txt" -> 16#FFF;
                        ".gleam" -> 16#A69;
                        ".ex" -> 16#A68;
                        ".exs" -> 16#A68;
                        ".html" -> 16#FAF;
                        ".csv" -> 16#DFE;
                        _ when Mode band 8#100 =/= 0 -> 16#FE6;
                        _ -> 16#FFD
                    end
            end;
        {error, _} -> undefined
    end.
```

It needs `-include_lib("kernel/include/file.hrl").` Extend the extension table as your program needs.

### Setting a file's type

A file's type changes when its suffix changes, so a program sets a type through the name, either by renaming a file or by choosing the name of a new one.

```erlang
ok = file:write_file("/home/Documents/report,fff", ["Total: ", integer_to_list(42), "\n"]),
ok = file:rename("/home/Documents/data", "/home/Documents/data,dfe").   % now CSV
```

## Access attributes

RISC OS gives each object five **access attributes**: owner read (R), owner write (W), locked (L), public read (r) and public write (w). ROSLIN keeps them in the Linux mode bits. What the mode bits cannot express, chiefly the locked bit, is kept in a one-byte extended attribute named `user.riscos.attr`.

| Bit | Value | Attribute |
|---|---|---|
| 0 | 1 | Owner read |
| 1 | 2 | Owner write |
| 3 | 8 | Locked |
| 4 | 16 | Public read |
| 5 | 32 | Public write |

A new file's access is owner read and write and public read, the byte &13.

`file:read_file_info/1` returns the mode bits, and `file:change_mode/2` sets them. Erlang's `file` module has no functions for extended attributes, so ROSLIN adds the `riscos_file` module below. `file:copy/2` and `file:rename/2` keep or lose the attribute as Linux does, so a rename within a disc keeps it and a copy does not.

## The riscos_file module

`riscos_file` reads and sets a file's `user.riscos.attr` byte. Its two functions are a NIF, written in C, which is linked into `!Erlang`'s emulator. The Erlang half of the module is not part of `!Erlang`, so a program that uses it includes the module in its own source, as `src/riscos_file.erl`:

```erlang
-module(riscos_file).
-export([get_attr/1, set_attr/2]).
-on_load(init/0).

init() -> erlang:load_nif("riscos_file", 0).

get_attr(_Path) -> erlang:nif_error(not_loaded).
set_attr(_Path, _Byte) -> erlang:nif_error(not_loaded).
```

Because the NIF is linked into the emulator, `erlang:load_nif/2` finds it by the module's name, and the path given to it is ignored. The module must be named `riscos_file`. ROSLIN's `!Backup` service contains exactly this file.

### riscos_file:get_attr/1

```erlang
riscos_file:get_attr(Path) -> {ok, Byte} | none | {error, Why}
```

Reads the attribute byte of `Path`, a binary or an iolist. `none` means the file has no attribute byte, which is usual for a file that has never been locked or had its access set by the desktop. A symbolic link's own attribute is read, not its target's.

### riscos_file:set_attr/2

```erlang
riscos_file:set_attr(Path, Byte) -> ok | {error, Why}
```

Sets the attribute byte of `Path` to `Byte`, an integer from 0 to 255. It does not change the mode bits. To change a file's access as the desktop does, set both.

### Errors

Both functions raise `badarg` for a path that is empty, contains a zero byte or is too long, or a byte out of range. Otherwise they return `{error, Why}` with one of these atoms:

| Why | Meaning |
|---|---|
| `enotsup` | The file system keeps no extended attributes: FAT, exFAT, most network shares, and a `tmpfs` built without them |
| `enoent` | There is no such file |
| `eacces`, `eperm` | Permission is denied |
| `erofs` | The file system is read-only |
| `enospc`, `edquot` | There is no room for the attribute |
| `enametoolong`, `enotdir`, `eloop` | The path is not usable |
| `eio` | The disc failed |
| `einval` | Any other error |

Both run on a dirty I/O scheduler, as Erlang's own file operations do, so a slow disc does not hold up other processes.

### Example

```erlang
%% Whether the attribute byte says locked. The whole answer needs the mode bits too.
byte_says_locked(Path) ->
    case riscos_file:get_attr(unicode:characters_to_binary(Path)) of
        {ok, Byte} -> Byte band 8 =/= 0;
        none -> false;
        {error, _} -> false
    end.

%% Copies a file with its RISC OS access, where the destination can keep it.
copy_with_access(From, To) ->
    {ok, _} = file:copy(From, To),
    {ok, #file_info{mode = Mode}} = file:read_file_info(From),
    ok = file:change_mode(To, Mode),
    case riscos_file:get_attr(From) of
        {ok, Byte} ->
            case riscos_file:set_attr(To, Byte) of
                ok -> ok;
                {error, enotsup} -> {kept_apart, Byte}
            end;
        none -> ok
    end.
```

ROSLIN reads a file's access from both places. Owner read and public read come from the mode bits. A file its owner may write is never locked, and has owner write, with public write from its mode. A file its owner may not write is locked if it has no attribute byte, and otherwise takes locked, owner write and public write from the byte.

A program that copies to a disc that keeps no attributes, as `!Backup` does to a FAT stick, must store the byte elsewhere so that it can be restored later.

## See also

- [Files](../library/06-files.md)
- [The environment and processes](03-environment-and-processes.md)
