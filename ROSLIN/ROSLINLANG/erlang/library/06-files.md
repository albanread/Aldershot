# Files

The `file` module reads, writes and describes files and directories. `filename` works on file names as text, and `filelib` adds functions built on both. All three take Linux paths. [File names and file types](../riscos/02-file-names-and-types.md) explains how they relate to RISC OS names and file types.

## Reading and writing whole files

| Function | Returns |
|---|---|
| `file:read_file(Name)` | `{ok, Binary}` with the whole file, or `{error, Reason}` |
| `file:write_file(Name, Data)` | `ok`, after writing an iolist or binary over the file |
| `file:write_file(Name, Data, [append])` | `ok`, after adding to the end |
| `file:consult(Name)` | `{ok, Terms}`, reading Erlang terms each ended by `.` |
| `file:read_file_info(Name)` | `{ok, #file_info{}}`, or `{error, Reason}` |

```erlang
{ok, Bin} = file:read_file("/home/Documents/notes.txt"),
Lines = binary:split(Bin, <<"\n">>, [global]),
ok = file:write_file("/home/Documents/count.txt", [integer_to_list(length(Lines)), "\n"]).
```

`file:consult/1` reads a file of terms, the usual form for a program's own settings:

```erlang
%% settings.config
{folder, "/home/Documents/Notes"}.
{keep, 30}.
```

```erlang
{ok, Settings} = file:consult("settings.config"),
proplists:get_value(keep, Settings).    % 30
```

## Opening files

`file:open(Name, Modes)` returns `{ok, IoDevice}`. The modes are a list of:

| Mode | Meaning |
|---|---|
| `read`, `write`, `append`, `exclusive` | How it is opened; `write` truncates, `exclusive` fails if the file exists |
| `binary` | Reads return binaries instead of lists |
| `{encoding, utf8}` | The file's text is UTF-8, for `io` functions |
| `raw` | Opened by the calling process alone, without a file server process, which is faster, but only that process can use it |
| `read_ahead`, `{delayed_write, Size, Delay}` | Buffering |
| `compressed` | Reads and writes gzip |

| Function | Does |
|---|---|
| `file:read(Dev, N)` | Reads up to N bytes; `{ok, Data}` or `eof` |
| `file:read_line(Dev)` | Reads a line; `{ok, Line}` or `eof` |
| `file:write(Dev, Data)` | Writes an iolist |
| `file:pread(Dev, Pos, N)`, `file:pwrite(Dev, Pos, Data)` | Reads or writes at a position |
| `file:position(Dev, Pos)` | Moves: `{bof, N}`, `{cur, N}`, `{eof, N}` |
| `file:sync(Dev)` | Writes the file's data to the disc |
| `file:close(Dev)` | Closes it |

The `io` functions also take an open file: `io:format(Dev, ...)`, `io:get_line(Dev, "")`.

```erlang
count_lines(Path) ->
    {ok, Dev} = file:open(Path, [read, binary, read_ahead]),
    try count(Dev, 0) after file:close(Dev) end.

count(Dev, N) ->
    case file:read_line(Dev) of
        {ok, _} -> count(Dev, N + 1);
        eof -> N
    end.
```

A file is closed when the process that opened it ends.

## Directories

| Function | Does |
|---|---|
| `file:list_dir(Dir)` | `{ok, Names}`, the leaf names, in no order |
| `file:make_dir(Dir)`, `file:del_dir(Dir)` | Creates or removes one directory |
| `file:del_dir_r(Dir)` | Removes a directory and everything in it |
| `file:get_cwd()`, `file:set_cwd(Dir)` | The current directory |
| `filelib:ensure_dir(Name)` | Creates every directory above `Name` |
| `filelib:ensure_path(Dir)` | Creates `Dir` and every directory above it |
| `filelib:wildcard(Pattern)`, `filelib:wildcard(Pattern, Cwd)` | The names that match `*`, `?`, `[a-z]`, `{a,b}` and `**` |
| `filelib:fold_files(Dir, Regexp, Recursive, Fun, Acc)` | A fold over the files whose names match |
| `filelib:is_dir(Name)`, `filelib:is_file(Name)`, `filelib:is_regular(Name)` | Tests |
| `filelib:file_size(Name)`, `filelib:last_modified(Name)` | Its size and date |

```erlang
filelib:wildcard("/home/Documents/*.txt")
filelib:wildcard("src/**/*.erl")
```

## Changing files

| Function | Does |
|---|---|
| `file:copy(Source, Dest)` | Copies a file's bytes; `{ok, BytesCopied}` |
| `file:rename(Old, New)` | Renames, or moves within a disc |
| `file:delete(Name)` | Deletes a file |
| `file:make_link(Existing, New)`, `file:make_symlink/2`, `file:read_link/1` | Links |
| `file:change_mode(Name, Mode)` | Sets the mode bits |
| `file:change_time(Name, Mtime)` | Sets the modification time |
| `file:write_file_info(Name, Info)` | Sets several at once |

`file:copy/2` copies only the bytes. A file's RISC OS access byte, kept in an extended attribute, is not copied; see [File names and file types](../riscos/02-file-names-and-types.md#access-attributes).

## File information

`file:read_file_info/1,2` returns a `#file_info{}` record, defined in `kernel/include/file.hrl`:

| Field | Holds |
|---|---|
| `size` | The size in bytes |
| `type` | `regular`, `directory`, `symlink`, `device`, `other` |
| `access` | `read`, `write`, `read_write` or `none`, for this process |
| `mtime`, `atime`, `ctime` | Times, as `{{Y, M, D}, {H, Mi, S}}`, or as seconds with `[{time, posix}]` |
| `mode` | The Linux mode bits |
| `uid`, `gid`, `links` | The owner, the group and the number of links |

```erlang
-include_lib("kernel/include/file.hrl").

size_of(Path) ->
    {ok, #file_info{size = Size}} = file:read_file_info(Path),
    Size.
```

`file:read_link_info/1` describes a link itself instead of what it points to.

## File names

`filename` works on names as text, without looking at the disc:

| Function | Returns |
|---|---|
| `join(Parts)`, `join(Dir, Name)` | A name from its parts |
| `split(Name)` | Its parts |
| `basename(Name)`, `basename(Name, Ext)` | The last part, with or without an extension |
| `dirname(Name)` | All but the last part |
| `extension(Name)` | The extension, with its `.` |
| `rootname(Name)` | The name without its extension |
| `absname(Name)` | The name made absolute from the current directory |
| `nativename(Name)` | The name in the operating system's form |

```erlang
filename:join(["/home", "Documents", "notes.txt"])   % "/home/Documents/notes.txt"
filename:extension("notes.txt")                      % ".txt"
filename:basename("/home/Documents/notes.txt", ".txt")  % "notes"
```

A name can be a string or a binary. Functions given a binary return binaries.

## Errors

The file functions return `{error, Reason}` with a POSIX error as an atom:

| Reason | Meaning |
|---|---|
| `enoent` | There is no such file or directory |
| `eacces` | Permission is denied |
| `eexist` | The file already exists |
| `eisdir`, `enotdir` | A directory where a file was expected, or the reverse |
| `enospc` | The disc is full |
| `erofs` | The file system is read-only |
| `ebusy` | The file is in use |
| `enotempty` | A directory to remove is not empty |

`file:format_error(Reason)` returns a sentence describing each.

## See also

- [File names and file types](../riscos/02-file-names-and-types.md)
- [Input, output and formatting](05-io-and-formatting.md)
