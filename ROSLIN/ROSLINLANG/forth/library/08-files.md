# Files

The file words of Forth follow the Forth 2012 file-access word set. A file is named by a string, and an open file is known by a file identifier, `fid`, which is a number other than 0. Each word that can fail returns an `ior`, which is 0 for success and a negative number for failure. Pass an `ior` to `throw` to stop the program with an error when the operation fails.

On ROSLIN a file name may be a RISC OS name, such as `<Wimp$ScrapDir>.Notes` or `$.Work.Data`, or a Linux path, such as `/tmp/notes.txt`. How names are found, and the file type that a new file receives, are described in [Files and names](../riscos/02-files-and-names.md).

```forth
: save-greeting ( -- )
  s" <Wimp$ScrapDir>.Greeting" w/o create-file throw >r
  s" Hello from Forth" r@ write-line throw
  r> close-file throw ;    \ prints nothing
```

## Access methods

An access method, `fam`, specifies how a file is opened.

### r/o

```forth
r/o ( -- 1 )
```

The access method for reading only.

```forth
r/o .    \ prints 1
```

See also: [`w/o`](#wo), [`r/w`](#rw).

### w/o

```forth
w/o ( -- 2 )
```

The access method for writing only. `open-file` with `w/o` needs an existing file, and overwrites it from the start without emptying it. Use `create-file` to create a file or to empty one.

```forth
w/o .    \ prints 2
```

See also: [`r/o`](#ro), [`create-file`](#create-file).

### r/w

```forth
r/w ( -- 3 )
```

The access method for reading and writing. The file must exist.

```forth
r/w .    \ prints 3
```

See also: [`r/o`](#ro).

### bin

```forth
bin ( fam -- fam )
```

Marks an access method as binary. Forth does not distinguish between text and binary files, so `bin` returns its argument unchanged.

```forth
r/o bin .    \ prints 1
```

See also: [`r/o`](#ro).

## Opening and closing

### open-file

```forth
open-file ( c-addr u fam -- fid ior )
```

Opens the file named `c-addr u` with the access method `fam`, at its start. The file must exist, and its contents are kept, whatever the access method is.

| Result | Meaning |
|---|---|
| `fid` | The file identifier, or 0 on failure |
| `ior` | 0; -36 for an access method that is not 1, 2 or 3; -62 when the file cannot be opened |

```forth
s" <Forth$Dir>.Examples.Hello" r/o open-file throw value fid    \ needs !Forth: Examples.Hello is a file of the application
\ prints nothing
```

See also: [`create-file`](#create-file), [`close-file`](#close-file).

### create-file

```forth
create-file ( c-addr u fam -- fid ior )
```

Creates the file named `c-addr u`, or empties it if it exists, and opens it for reading and writing. The access method is checked, but the file is always opened for both.

| Result | Meaning |
|---|---|
| `fid` | The file identifier, or 0 on failure |
| `ior` | 0; -36 for a bad access method; -62 when the file cannot be created |

```forth
s" notes.txt" w/o create-file throw constant fid
s" first line" fid write-line throw
fid close-file throw
s" notes.txt" r/o open-file throw constant in
in file-size throw d.    \ prints 11
```

See also: [`open-file`](#open-file), [`delete-file`](#delete-file).

### close-file

```forth
close-file ( fid -- ior )
```

Closes an open file. The `ior` is -63 when `fid` is not an open file.

```forth
s" log.txt" w/o create-file throw constant log
log close-file .    \ prints 0
```

See also: [`open-file`](#open-file).

### flush-file

```forth
flush-file ( fid -- ior )
```

Writes any buffered data to the file. On ROSLIN, data is written straight to the file, so this word has nothing to do. The `ior` is -71 when `fid` is not an open file.

```forth
s" log.txt" w/o create-file throw constant log
s" saved" log write-file throw
log flush-file .  log close-file throw    \ prints 0
```

See also: [`close-file`](#close-file).

## Reading and writing

### read-file

```forth
read-file ( c-addr u1 fid -- u2 ior )
```

Reads up to `u1` bytes into the buffer at `c-addr`. `u2` is the number of bytes read, which is 0 at the end of the file. The `ior` is -64 when the read fails.

```forth
create buf 1024 allot
buf 1024 fid read-file throw .   \ prints 11 — the number of bytes read
```

See also: [`read-line`](#read-line), [`write-file`](#write-file).

### read-line

```forth
read-line ( c-addr u1 fid -- u2 flag ior )
```

Reads one line into the buffer at `c-addr`, which must hold at least `u1` bytes. The line ends at a line feed, which is not stored, and a carriage return immediately before it is also removed. A line longer than `u1` is returned in parts of `u1` bytes.

| Result | Meaning |
|---|---|
| `u2` | The number of bytes stored |
| `flag` | True when a line was read; false at the end of the file |
| `ior` | 0, or -64 when the read fails |

```forth
create line 200 allot
: .lines ( fid -- )
  >r begin line 200 r@ read-line throw while line swap type cr repeat
  drop rdrop ;    \ prints nothing
```

See also: [`read-file`](#read-file), [`write-line`](#write-line).

### write-file

```forth
write-file ( c-addr u fid -- ior )
```

Writes `u` bytes from `c-addr`. The `ior` is -65 when the write fails.

```forth
s" data.txt" w/o create-file throw constant out
s" abc" out write-file throw  out close-file throw
s" data.txt" r/o open-file throw constant in
in file-size throw d.    \ prints 3
```

See also: [`write-line`](#write-line), [`read-file`](#read-file).

### write-line

```forth
write-line ( c-addr u fid -- ior )
```

Writes `u` bytes from `c-addr`, then a line feed (10), which ends a line in a RISC OS text file. The `ior` is -65 when the write fails.

```forth
s" list.txt" w/o create-file throw constant list
s" one" list write-line throw  s" two" list write-line throw
list file-size throw d.    \ prints 8
```

See also: [`write-file`](#write-file), [`read-line`](#read-line).

## Position and size

Positions and sizes are double numbers, as the standard requires. Only the low cell is used, and `0` is the high cell of every position that Forth returns.

### file-position

```forth
file-position ( fid -- ud ior )
```

Returns the current position in the file, in bytes from its start. The `ior` is -67 on failure.

```forth
s" data.txt" w/o create-file throw constant out
s" hello" out write-file throw
out file-position throw d.    \ prints 5
```

See also: [`reposition-file`](#reposition-file).

### reposition-file

```forth
reposition-file ( ud fid -- ior )
```

Moves to the position `ud`. Only the low cell of `ud` is used. The `ior` is -69 on failure.

```forth
0. fid reposition-file throw   \ back to the start
\ prints nothing
```

See also: [`file-position`](#file-position).

### file-size

```forth
file-size ( fid -- ud ior )
```

Returns the size of the file in bytes, without moving the position. The `ior` is -68 on failure.

```forth
fid file-size throw d.   \ prints 11 — the size of the file
```

See also: [`file-position`](#file-position).

## Whole files

### delete-file

```forth
delete-file ( c-addr u -- ior )
```

Deletes the file named `c-addr u`. The `ior` is -66 when the file cannot be found or deleted.

```forth
s" old.txt" w/o create-file throw close-file throw
s" old.txt" delete-file .    \ prints 0
```

See also: [`rename-file`](#rename-file).

### rename-file

```forth
rename-file ( c-addr1 u1 c-addr2 u2 -- ior )
```

Renames the file `c-addr1 u1` to `c-addr2 u2`. The `ior` is -70 on failure.

```forth
s" old.txt" w/o create-file throw close-file throw
s" old.txt" s" new.txt" rename-file .    \ prints 0
```

See also: [`delete-file`](#delete-file).

## Error codes

| ior | Meaning |
|---|---|
| -36 | The access method is not valid |
| -62 | The file could not be opened or created |
| -63 | `close-file` was given a `fid` that is not open |
| -64 | A read failed, or the buffer address was 0 |
| -65 | A write failed, or the buffer address was 0 |
| -66 | `delete-file` failed |
| -67 | `file-position` failed |
| -68 | `file-size` failed |
| -69 | `reposition-file` failed |
| -70 | `rename-file` failed |
| -71 | `flush-file` was given a `fid` that is not open |

An `ior` that is passed to `throw` and not caught ends the run with `exception N`, where `N` is the `ior`.
