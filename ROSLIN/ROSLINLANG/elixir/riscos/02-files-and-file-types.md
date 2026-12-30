# Files and file types

RISC OS names files with `.` between components and gives each a **file type**. ROSLIN keeps files on Linux discs and carries the type in the name. Elixir's `File` and `Path` see only the Linux side. This chapter explains how the two correspond, how a program reads and sets a type, and how it reaches a file's RISC OS access.

## Names

| | RISC OS | Linux |
|---|---|---|
| Separator | `.` | `/` |
| Home | `Home`, `HostFS::Home.$` | `/home` |
| An extension | `notes/txt` | `notes.txt` |
| A file type | Held separately | A `,xxx` suffix, or the extension |
| Case | Ignored in look-ups | Significant |

| RISC OS name | Linux path |
|---|---|
| `Home.Documents.Notes` | `/home/Documents/Notes,fff`, a Text file |
| `Home.projects.elixir.notes.lib.notes/ex` | `/home/projects/elixir/notes/lib/notes.ex` |
| `Home.Notebooks` | `/home/Notebooks` |

Names typed after `*Elixir` are passed to the program as typed, so type Linux paths there. A double-clicked script is given its Linux path.

A program that shows a RISC OS name for a path under Home can construct one:

```elixir
def riscos_name("/home/" <> rest) do
  parts =
    rest
    |> String.split("/", trim: true)
    |> Enum.map(fn part ->
      part = String.replace(part, ".", "/")
      Regex.replace(~r/^(.+),[0-9a-fA-F]{3}$/, part, "\\1")
    end)

  Enum.join(["Home" | parts], ".")
end

def riscos_name(path), do: path
```

`riscos_name("/home/Documents/notes.txt")` returns `"Home.Documents.notes/txt"`.

## File types

ROSLIN decides an object's type from its Linux name and kind, in this order:

1. A directory whose name starts with `!` and has more than one character is an application, &2000. Any other directory is &1000.
2. A name of at least 5 characters ending in a comma and three hexadecimal digits has that type.
3. An extension in ROSLIN's table gives its type.
4. An executable file is a Linux program, &FE6.
5. Anything else is Data, &FFD.

| Extension | Type |
|---|---|
| `ex`, `exs` | &A68, Elixir |
| `livemd` | &A6A, LiveMD |
| `gleam` | &A69, Gleam |
| `txt`, `json`, `toml`, `yaml`, `log`, `conf` | &FFF, Text |
| `md` | &A8C, Markdown |
| `html`, `htm` | &FAF, HTML |
| `csv` | &DFE, CSV |
| `png`, `jpg`, `gif`, `svg` | &B60, &C85, &695, &AAD |

An Elixir module must keep the name `NAME.ex` for `mix` to compile it, which also gives it the Elixir type. A script may be named `NAME.exs`, or anything with `,a68`.

### Setting a type

A program sets a file's type by its name:

```elixir
File.write!("/home/Documents/report,fff", "Total: 42\n")
File.rename!("/home/Documents/data", "/home/Documents/data,dfe")    # now CSV
```

## File access

RISC OS gives each file five access attributes: owner read, owner write, locked, public read and public write. ROSLIN keeps them in the Linux mode bits. What those cannot express, chiefly the locked bit, is kept in a one-byte extended attribute, `user.riscos.attr`:

| Bit | Value | Attribute |
|---|---|---|
| 0 | 1 | Owner read |
| 1 | 2 | Owner write |
| 3 | 8 | Locked |
| 4 | 16 | Public read |
| 5 | 32 | Public write |

A file its owner may write is never locked. A file its owner may not write is locked if it has no attribute byte, and otherwise takes its locked and write bits from the byte. A new file's access is &13.

`File.stat/1` returns the mode bits, and `File.chmod/2` sets them. Elixir and Erlang have no functions for extended attributes, so `!Erlang`'s emulator has ROSLIN's own NIF, `riscos_file`, linked into it. Its Erlang half is not part of `!Erlang`, so a project carries it as `src/riscos_file.erl`, which `mix` compiles with the Elixir code:

```erlang
-module(riscos_file).
-export([get_attr/1, set_attr/2]).
-on_load(init/0).

init() -> erlang:load_nif("riscos_file", 0).

get_attr(_Path) -> erlang:nif_error(not_loaded).
set_attr(_Path, _Byte) -> erlang:nif_error(not_loaded).
```

The NIF is found by the module's name, which must be `riscos_file`. The path given to `load_nif` is ignored.

```elixir
:riscos_file.get_attr("/home/Documents/letter")   # {:ok, 8}, :none, or {:error, reason}
:riscos_file.set_attr("/home/Documents/letter", 0x13)   # :ok, or {:error, reason}
```

Both take the path as a binary, so an Elixir string can be passed unchanged. `:none` means the file has no attribute byte. The reason is an atom, which is `:enotsup` on a file system that keeps no extended attributes, such as FAT, exFAT or most shares, or a POSIX error's name such as `:enoent` or `:eacces`.

`File.cp/2` copies a file's bytes and its mode bits, but not the attribute byte, so a program that must keep the whole access copies the byte too:

```elixir
def copy_with_access(from, to) do
  File.cp!(from, to)
  case :riscos_file.get_attr(from) do
    {:ok, byte} -> :riscos_file.set_attr(to, byte)
    :none -> :ok
  end
end
```

## See also

- [IO, File and Path](../library/07-io-file-path.md)
