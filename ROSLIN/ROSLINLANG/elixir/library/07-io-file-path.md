# IO, File and Path

`IO` reads and writes devices, `File` works on files and directories, and `Path` on file names. All take Linux paths. [Files and file types](../riscos/02-files-and-file-types.md) explains how they relate to RISC OS names and file types.

## IO

| Function | Does |
|---|---|
| `IO.puts(device \\ :stdio, text)` | Writes text and a line end |
| `IO.write(device \\ :stdio, text)` | Writes text |
| `IO.inspect(value, opts \\ [])` | Writes a value's debugging form, and returns the value; `label:` names it |
| `IO.gets(device \\ :stdio, prompt)` | Reads a line, with its line end, or `:eof` |
| `IO.read(device, :eof)`, `IO.read(device, :line)` | Reads everything, or a line |
| `IO.binread/2`, `IO.binwrite/2` | The same, for bytes |
| `IO.warn(message)` | Writes a warning to standard error, with its location |
| `IO.stream(device, :line)` | The device's lines as a stream |
| `IO.iodata_to_binary(iodata)`, `IO.iodata_length(iodata)` | Joins iodata, or measures it |

`:stdio` is standard output and input, and `:stderr` is standard error. An open file is also a device.

```elixir
[1, 2, 3] |> IO.inspect(label: "before") |> Enum.sum()
IO.puts(:stderr, "warning: no settings")
```

## File

### Whole files

| Function | Returns |
|---|---|
| `File.read(path)`, `File.read!(path)` | `{:ok, binary}` or `{:error, reason}`; or the binary or `File.Error` |
| `File.write(path, data, modes \\ [])`, `File.write!/3` | `:ok`; modes such as `[:append]` |
| `File.exists?(path)`, `File.regular?(path)`, `File.dir?(path)` | Tests |
| `File.stat(path)`, `File.lstat(path)` | `{:ok, %File.Stat{}}`: size, type, access, times, mode |
| `File.touch(path)` | Creates the file, or sets its time |

### Streams and open files

| Function | Returns |
|---|---|
| `File.stream!(path, lines_or_bytes \\ :line, modes \\ [])` | The file as a stream of lines or of chunks |
| `File.open(path, modes)`, `File.open!/2` | An open file, a device |
| `File.open(path, modes, fun)` | Opens, calls `fun` with the device, and closes |
| `File.close(device)` | Closes it |

```elixir
File.stream!("/home/Documents/data.csv")
|> Stream.drop(1)
|> Stream.map(&String.split(String.trim(&1), ","))
|> Enum.count()

File.open!("/home/Documents/out.txt", [:write, :utf8], fn f ->
  IO.puts(f, "first line")
end)
```

Elixir 1.20 deprecates `File.stream!(path, modes, lines_or_bytes)`, with the modes second. The modes are now given last.

### Directories

| Function | Does |
|---|---|
| `File.ls(path)`, `File.ls!(path)` | Lists a directory |
| `File.mkdir(path)`, `File.mkdir_p(path)` | Creates a directory, or every directory on the path to it |
| `File.rmdir(path)` | Removes an empty directory |
| `File.rm_rf(path)` | Removes a directory and everything in it |
| `File.cwd()`, `File.cd(path)` | The current directory |

### Copying and moving

| Function | Does |
|---|---|
| `File.cp(src, dest)`, `File.cp_r(src, dest)` | Copies a file, or a tree |
| `File.rename(src, dest)` | Renames or moves |
| `File.rm(path)` | Deletes a file |
| `File.ln_s(target, link)` | Creates a symbolic link |
| `File.chmod(path, mode)` | Sets the mode bits |

Copies keep the bytes and, with `File.cp_r/3`, the mode. However, a file's RISC OS access byte, which is held in an extended attribute, is not copied. See [Files and file types](../riscos/02-files-and-file-types.md#file-access).

### Errors

The functions without `!` return `{:error, reason}` with a POSIX error as an atom: `:enoent` (no such file), `:eacces` (permission refused), `:eexist` (already exists), `:eisdir`, `:enotdir`, `:enospc` (the disc is full), `:erofs` (read-only). The `!` forms raise `File.Error`, whose message names the error.

## Path

| Function | Returns |
|---|---|
| `Path.join(parts)`, `Path.join(a, b)` | A path from parts |
| `Path.split(path)` | Its parts |
| `Path.basename(path)`, `Path.basename(path, ext)` | The last part |
| `Path.dirname(path)` | All but the last |
| `Path.extname(path)` | The extension, with its dot |
| `Path.rootname(path)` | Without the extension |
| `Path.expand(path)` | Absolute, with `~` and `..` resolved |
| `Path.relative_to(path, from)`, `Path.relative_to_cwd(path)` | Relative |
| `Path.wildcard(glob)` | The paths that match `*`, `**`, `?`, `{a,b}` and `[a-z]` |
| `Path.type(path)` | `:absolute` or `:relative` |

```elixir
Path.join(["/home", "Documents", "notes.txt"])    # "/home/Documents/notes.txt"
Path.extname("notes.txt")                        # ".txt"
Path.wildcard("/home/Documents/*.txt")
```
