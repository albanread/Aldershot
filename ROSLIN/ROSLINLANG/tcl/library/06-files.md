# Files and directories

Tcl's file commands take Linux path names, with `/` between the parts, for example `/home/user/Notes/todo,fff`. On ROSLIN a file also has a RISC OS name, such as `HostFS::Home.$.Notes.todo`. To use one with the commands in this chapter, convert it with [riscos::path](../riscos/02-the-riscos-package.md#riscospath). RISC OS file types, which are kept in a `,xxx` suffix on the Linux name, are read and set with [riscos::file](../riscos/02-the-riscos-package.md#riscosfile). See [Names, files and variables](../riscos/03-names-files-variables.md).

```tcl
set f [open [riscos::path Home.Notes.todo] r]
```

Tcl 9 does not expand `~` in a file name. Use [file home](#file-home) or [file tildeexpand](#file-tildeexpand).

## The file command

### file

```tcl
file subcommand name ?arg ...?
```

An ensemble of operations on file names and files. The subcommands that only work on names, such as `join` and `extension`, do not look at the file system.

#### file atime

```tcl
file atime name ?time?
```

Returns the time the file was last accessed, in seconds since the epoch. With `time`, it sets that time.

See also: [file](#file), [file attributes](#file-attributes).

#### file attributes

```tcl
file attributes name ?option? ?value option value ...?
```

Reads or sets a file's attributes. On Linux they are `-group` (the group's name), `-owner` (the owner's name) and `-permissions` (the mode, as an octal number such as `0644`, or a symbolic form such as `u+x`). With no options, it returns a dictionary of them all.

```tcl
file attributes script.sh -permissions u+x
```

RISC OS access attributes are different. See [riscos::file info](../riscos/02-the-riscos-package.md#riscosfile).

See also: [file](#file), [file atime](#file-atime), [file channels](#file-channels).

#### file channels

```tcl
file channels ?pattern?
```

Returns the names of the open channels, or those that match `pattern`. The same as [chan names](07-channels.md#chan-names).

See also: [file](#file), [file attributes](#file-attributes), [file copy](#file-copy).

#### file copy

```tcl
file copy ?-force? ?--? source ?source ...? target
```

Copies files or directories. With one source, `target` may be a new name. With several, `target` must be a directory. Without `-force`, an existing target is not overwritten.

Errors: `error copying "a" to "b": file already exists`.

See also: [file](#file), [file channels](#file-channels), [file delete](#file-delete).

#### file delete

```tcl
file delete ?-force? ?--? ?pathname ...?
```

Deletes files and empty directories. With `-force`, it deletes directories and their contents. A name that does not exist is not an error.

See also: [file](#file), [file copy](#file-copy), [file dirname](#file-dirname).

#### file dirname

```tcl
file dirname name
```

Returns everything but the last part of `name`. `file dirname /a/b/c` is `/a/b`.

See also: [file](#file), [file delete](#file-delete), [file executable](#file-executable).

#### file executable

```tcl
file executable name
```

Returns 1 if the current user may execute the file.

See also: [file](#file), [file dirname](#file-dirname), [file exists](#file-exists).

#### file exists

```tcl
file exists name
```

Returns 1 if the file or directory exists.

See also: [file](#file), [file executable](#file-executable), [file extension](#file-extension).

#### file extension

```tcl
file extension name
```

Returns the part of the last element from its last dot, such as `.tcl`, or an empty string.

On ROSLIN, a Linux name may end in a file type suffix such as `,a6d`. That is not an extension, so `file extension notes,fff` is empty. A RISC OS name's `/` becomes a `.` in the Linux name, so the RISC OS file `Report/md` is `Report.md`, whose extension is `.md`.

See also: [file](#file), [file exists](#file-exists), [file home](#file-home).

#### file home

```tcl
file home ?user?
```

Returns the home directory of the current user, from the environment variable `HOME`, or of `user`.

On ROSLIN, this is the Linux home directory. Tcl's own files are kept in `<Choices$Write>.Tcl`, which [roshell::home](../riscos/01-the-shell.md#roshellhome) returns.

See also: [file](#file), [file extension](#file-extension), [file isdirectory](#file-isdirectory).

#### file isdirectory

```tcl
file isdirectory name
```

Returns 1 if `name` is a directory. On ROSLIN an application directory, such as `!Tcl`, is a directory.

See also: [file](#file), [file home](#file-home), [file isfile](#file-isfile).

#### file isfile

```tcl
file isfile name
```

Returns 1 if `name` is a regular file.

See also: [file](#file), [file isdirectory](#file-isdirectory), [file join](#file-join).

#### file join

```tcl
file join name ?name ...?
```

Joins the names with `/` into one path. An absolute name discards the parts before it.

```tcl
file join /home user Notes      ;# /home/user/Notes
file join a /b c                ;# /b/c
```

See also: [file](#file), [file isfile](#file-isfile), [file link](#file-link).

#### file link

```tcl
file link ?-symbolic|-hard? linkName ?target?
```

With `target`, it makes `linkName` a link to it, symbolic by default, and returns `target`. Otherwise it returns the name that the symbolic link `linkName` points to.

See also: [file](#file), [file join](#file-join), [file lstat](#file-lstat).

#### file lstat

```tcl
file lstat name ?varName?
```

As [file stat](#file-stat), but for a symbolic link it describes the link itself.

See also: [file](#file), [file link](#file-link), [file mkdir](#file-mkdir).

#### file mkdir

```tcl
file mkdir ?dir ...?
```

Creates each directory, and any missing parents. An existing directory is not an error.

See also: [file](#file), [file lstat](#file-lstat), [file mtime](#file-mtime).

#### file mtime

```tcl
file mtime name ?time?
```

Returns the time the file was last changed, in seconds since the epoch. With `time`, it sets that time.

See also: [file](#file), [file mkdir](#file-mkdir), [file nativename](#file-nativename).

#### file nativename

```tcl
file nativename name
```

Returns `name` in the form the operating system uses. On Linux it is the same as `name`.

See also: [file](#file), [file mtime](#file-mtime), [file normalize](#file-normalize).

#### file normalize

```tcl
file normalize name
```

Returns the absolute form of `name`, with `.` and `..` removed and symbolic links in the directory part followed.

See also: [file](#file), [file nativename](#file-nativename), [file owned](#file-owned).

#### file owned

```tcl
file owned name
```

Returns 1 if the current user owns the file.

See also: [file](#file), [file normalize](#file-normalize), [file pathtype](#file-pathtype).

#### file pathtype

```tcl
file pathtype name
```

Returns `absolute`, `relative` or `volumerelative`.

See also: [file](#file), [file owned](#file-owned), [file readable](#file-readable).

#### file readable

```tcl
file readable name
```

Returns 1 if the current user may read the file.

See also: [file](#file), [file pathtype](#file-pathtype), [file readlink](#file-readlink).

#### file readlink

```tcl
file readlink name
```

Returns the target of the symbolic link `name`.

See also: [file](#file), [file readable](#file-readable), [file rename](#file-rename).

#### file rename

```tcl
file rename ?-force? ?--? source ?source ...? target
```

Renames or moves files and directories, as [file copy](#file-copy) copies them.

See also: [file](#file), [file readlink](#file-readlink), [file rootname](#file-rootname).

#### file rootname

```tcl
file rootname name
```

Returns `name` without its extension. `file rootname notes.txt` is `notes`.

See also: [file](#file), [file rename](#file-rename), [file separator](#file-separator).

#### file separator

```tcl
file separator ?name?
```

Returns the path separator, which is `/`.

See also: [file](#file), [file rootname](#file-rootname), [file size](#file-size).

#### file size

```tcl
file size name
```

Returns the file's size in bytes.

See also: [file](#file), [file separator](#file-separator), [file split](#file-split).

#### file split

```tcl
file split name
```

Returns the parts of `name` as a list. `file split /a/b/c` is `/ a b c`.

See also: [file](#file), [file size](#file-size), [file stat](#file-stat).

#### file stat

```tcl
file stat name ?varName?
```

Returns, or stores in the array `varName`, the file's status: `atime`, `ctime`, `dev`, `gid`, `ino`, `mode`, `mtime`, `nlink`, `size`, `type` and `uid`. Without `varName`, the result is a dictionary.

```tcl
dict get [file stat /etc/hostname] size
```

See also: [file](#file), [file split](#file-split), [file system](#file-system).

#### file system

```tcl
file system name
```

Returns the file system that contains `name`, such as `native` or `zipfs`.

See also: [file](#file), [file stat](#file-stat), [file tail](#file-tail).

#### file tail

```tcl
file tail name
```

Returns the last part of `name`. `file tail /a/b/c.txt` is `c.txt`.

See also: [file](#file), [file system](#file-system), [file tempdir](#file-tempdir).

#### file tempdir

```tcl
file tempdir ?template?
```

Creates a new, empty temporary directory and returns its name. `template` may give the directory in which to create it, a base name, or both.

See also: [file](#file), [file tail](#file-tail), [file tempfile](#file-tempfile).

#### file tempfile

```tcl
file tempfile ?nameVar? ?template?
```

Creates a new temporary file, opens it for reading and writing, and returns the channel. Its name is stored in `nameVar`. `template` may give a directory, a base name and an extension. Without `nameVar`, the file is deleted when it is closed.

```tcl
set ch [file tempfile path /tmp/report.txt]
```

See also: [file](#file), [file tempdir](#file-tempdir), [file tildeexpand](#file-tildeexpand).

#### file tildeexpand

```tcl
file tildeexpand name
```

Returns `name` with a leading `~` or `~user` replaced by the home directory.

```tcl
file tildeexpand ~/Notes      ;# /home/user/Notes
```

See also: [file](#file), [file tempfile](#file-tempfile), [file type](#file-type).

#### file type

```tcl
file type name
```

Returns the kind of file: `file`, `directory`, `characterSpecial`, `blockSpecial`, `fifo`, `link` or `socket`.

See also: [file](#file), [file tildeexpand](#file-tildeexpand), [file volumes](#file-volumes).

#### file volumes

```tcl
file volumes
```

Returns the file system roots. On Linux it is `/`, together with the zipfs root when an archive is mounted.

See also: [file](#file), [file type](#file-type), [file writable](#file-writable).

#### file writable

```tcl
file writable name
```

Returns 1 if the current user may write the file.

See also: [file](#file), [file volumes](#file-volumes).

## Finding files

### glob

```tcl
glob ?options? ?--? pattern ?pattern ...?
```

Returns the names of the files that match the glob patterns, in no particular order. A pattern may use `*`, `?`, `[chars]`, `\x` and `{a,b,c}`, which matches any of the alternatives. A name that starts with `.` is matched only by a pattern that starts with `.`. If nothing matches, the result is an empty list.

| Option | Meaning |
|---|---|
| `-directory dir` | Search in `dir`, and return names that include it |
| `-path prefix` | Search for names that start with `prefix` |
| `-join` | Join the patterns with `/` into one pattern |
| `-tails` | With `-directory` or `-path`, return only the part after it |
| `-types typeList` | Return only names of these kinds: `f` (file), `d` (directory), `l` (link), `p` (pipe), `s` (socket), `b`, `c`, and permissions `r`, `w`, `x` |
| `-nocomplain` | Accepted but has no effect, because an empty result is never an error |
| `--` | The end of the options |

```tcl
glob -directory /tmp *.txt
glob -types d -tails -directory [file home] *
glob {*.{tcl,tm}}
```

On ROSLIN, `glob` takes Linux patterns. To list a directory by its RISC OS name with RISC OS wildcards, use [riscos::file list](../riscos/02-the-riscos-package.md#riscosfile).

See also: [cd](#cd), [pwd](#pwd).

### cd

```tcl
cd ?dirName?
```

Changes the current directory to `dirName`, or to the home directory. It returns an empty string.

On ROSLIN, `cd` and RISC OS's `*Dir` change the same current directory, so the prompt and [pwd](#pwd) follow either. `*Dir` takes RISC OS names. See [The shell](../riscos/01-the-shell.md).

Errors: `couldn't change working directory to "x": no such file or directory`.

See also: [glob](#glob), [pwd](#pwd).

### pwd

```tcl
pwd
```

Returns the current directory as a Linux path. [riscos::name](../riscos/02-the-riscos-package.md#riscosname) converts it to a RISC OS name.

See also: [cd](#cd), [glob](#glob).

## Reading and writing whole files

### readFile

```tcl
readFile filename ?text|binary?
```

Returns the whole contents of the file. In `text` mode, the default, the file is decoded with the system encoding, UTF-8, and line endings are translated. In `binary` mode, the bytes are returned unchanged.

```tcl
set notes [readFile [riscos::path Home.Notes.todo]]
```

See also: [writeFile](#writefile), [foreachLine](#foreachline).

### writeFile

```tcl
writeFile filename ?text|binary? contents
```

Writes `contents` to the file, replacing what was there. No newline is added. It returns an empty string.

```tcl
writeFile /tmp/out.txt "line one\nline two\n"
```

On ROSLIN, a new file written this way has no RISC OS file type suffix. Set one with [riscos::file settype](../riscos/02-the-riscos-package.md#riscosfile).

Errors: `wrong # args: should be "writeFile filename ?mode? data"`. `bad mode "x": must be binary or text`.

See also: [readFile](#readfile), [foreachLine](#foreachline).

### foreachLine

```tcl
foreachLine varName filename body
```

Runs `body` once for each line of the file, with the line, without its newline, in `varName`. The file is closed afterwards, even after an error. [break](../language/05-control-flow.md#break) and [continue](../language/05-control-flow.md#continue) work as in a loop.

```tcl
set n 0
foreachLine line /etc/passwd { incr n }
```

See also: [writeFile](#writefile), [source](#source).

### source

```tcl
source ?-encoding encodingName? fileName
```

Reads the file and runs it as a script in the current scope. The result is the result of the last command, or the value given to [return](../language/06-procedures.md#return) at the file's top level. Tcl reads the file as UTF-8 unless `-encoding` names another encoding. A Control-Z character (`\x1A`) ends the script early.

During the script, [info script](11-introspection.md#info-script) returns the file's name.

```tcl
source [file join [roshell::home] mytools.tcl]
```

Errors: `couldn't read file "x": no such file or directory`.

See also: [foreachLine](#foreachline), [writeFile](#writefile).

## Zip archives

### zipfs

```tcl
zipfs subcommand ?arg ...?
```

Mounts Zip archives as read-only file systems, so that Tcl's file commands, `source` and `open` can read the files inside them. A mounted archive's files are under the root `//zipfs:/`.

| Subcommand | Purpose |
|---|---|
| `mount ?zipfile? ?mountpoint? ?password?` | Mounts an archive. With no arguments, returns the mounts. |
| `mountdata data mountpoint` | Mounts an archive held in memory |
| `unmount mountpoint` | Unmounts an archive |
| `list ?-glob\|-regexp? ?pattern?` | Lists the files in the mounted archives |
| `info file` | The archive, size, compressed size and offset of a mounted file |
| `exists file` | Whether a file exists in a mounted archive |
| `find dir` | Every file below `dir`, recursively |
| `canonical ?mountpoint? file` | A name converted to its full zipfs form |
| `root` | The root of the zipfs file system |
| `mkzip outfile indir ?strip? ?password?` | Creates an archive of a directory |
| `mkimg outfile indir ?strip? ?password? ?infile?` | Creates an archive with a program at its start |
| `lmkzip outfile inlist ?password?` | Creates an archive from a list of file and name pairs |
| `lmkimg outfile inlist ?password? ?infile?` | As `mkimg`, from a list |
| `mkkey password` | Creates the key form of a password |

On ROSLIN, Tcl's own library consists of ordinary files in `!Tcl.lib`, not a mounted archive. The `zipfs` command works on archives that a script mounts.

```tcl
zipfs mount /tmp/tools.zip /tools
source //zipfs:/tools/main.tcl
```

See also: [file](#file), [source](#source), [zlib](08-binary-and-encodings.md#zlib).

## See also

- [Channels](07-channels.md)
- [Names, files and variables](../riscos/03-names-files-variables.md)
- [The riscos package](../riscos/02-the-riscos-package.md)
