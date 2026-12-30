# File names and file types

RISC OS and Linux name files differently, and RISC OS gives every file a **file type**, a 12-bit number that identifies the kind of file. ROSLIN keeps files on ordinary Linux discs and records the RISC OS details in the Linux names and attributes. Python sees only the Linux side. This chapter explains how the two sides correspond, so that a Python program can read and set a file's type, its access attributes and its date stamp as RISC OS shows them.

## Two ways of naming a file

| | RISC OS name | Linux path |
|---|---|---|
| Separator between components | `.` | `/` |
| The root of a disc | `$` | `/`, or the disc's directory |
| A disc | `HostFS::Home.$` | `$HOME`, the home directory |
| An extension | `notes/txt` | `notes.txt` |
| A file type | Held separately from the name | A `,xxx` suffix on the name, or the extension |
| Case | Ignored when a name is looked up | Significant |

Python's functions, `open()`, `os` and `pathlib`, take only Linux paths. When a Python program is given a file by a double-click, by a drag onto `!GraphTask` or `!GamePane`, or by `!Code`, it receives the Linux path. When you type a name after `*Python3`, it receives the name exactly as you typed it, so type a Linux path there.

### How ROSLIN turns a RISC OS name into a Linux path

ROSLIN converts a RISC OS name to a Linux path in these steps:

1. It expands any system variables in angle brackets, such as `<Python3$Dir>`.
2. A name that starts with a path variable, such as `Boot:`, is looked up through that variable, `Boot$Path`.
3. A Linux path that exists is used unchanged.
4. A disc name, `FS::Disc.$`, becomes that disc's directory. The disc `Home` is the home directory. ROSLIN also names a disc for each ordinary mounted file system, by its leaf. `$` alone is `/`.
5. Each `.` becomes `/`, where the result is a directory.
6. In the leaf, `/` becomes `.`, so `readme/txt` becomes `readme.txt`.
7. A component that does not exist is matched again without regard to case, and the leaf also without regard to its type suffix.

The reverse conversion removes the type suffix and shows each `.` in a Linux name as `/`.

| RISC OS name | Linux path |
|---|---|
| `HostFS::Home.$.Documents.Notes` | `/home/Documents/Notes,fff` (with `/home` as the home directory) |
| `$.tmp.out` | `/tmp/out` |
| `HostFS::Home.$.Projects.game/py` | `/home/Projects/game.py` |
| `<Python3$Dir>.bin.python3` | The `bin/python3` inside `!Python3` |

Python has no function for this conversion. A program that needs to show a RISC OS name for a path can build one itself:

```python
import os

def riscos_name(path, home=os.path.expanduser("~")):
    """A RISC OS name for a Linux path under the home directory."""
    path = os.path.abspath(path)
    rel = os.path.relpath(path, home)
    if rel.startswith(".."):
        disc, rel = "HostFS::Host.$", path.lstrip("/")
    else:
        disc = "HostFS::Home.$"
    parts = [p.replace(".", "/") for p in rel.split("/") if p not in (".", "")]
    if parts:
        parts[-1] = parts[-1].rsplit(",", 1)[0] if "," in parts[-1][-4:] else parts[-1]
    return ".".join([disc] + parts)

print(riscos_name(os.path.expanduser("~/Documents/notes.txt")))   # HostFS::Home.$.Documents.notes/txt
```

## File types

A file type is a number from &000 to &FFF, written in RISC OS in hexadecimal with `&` in front. Each type has a name, such as `Text` or `Python`, and the Filer shows each type with its own icon and runs each with its own run action.

### How ROSLIN decides a file's type

ROSLIN decides the type of an object from its Linux name and kind, in this order. A symbolic link is followed first, so a link takes the type of what it points to.

1. A directory whose leaf starts with `!`, and has more than one character, is an application, &2000. Any other directory is &1000.
2. A leaf of at least 5 characters that ends in a comma and three hexadecimal digits has that type. The digits are lower case when ROSLIN writes them, and are read in either case.
3. A leaf whose extension is in ROSLIN's table of extensions has the table's type. The extension is matched in lower case.
4. An executable file is a Linux program, &FE6.
5. Any other file is Data, &FFD.

| Extension | Type | Name |
|---|---|---|
| `py` | &A73 | Python |
| `txt`, `c`, `h`, `json`, `sh` | &FFF | Text |
| `md` | &A8C | Markdown |
| `html` | &FAF | HTML |
| `png` | &B60 | PNG |
| `jpg` | &C85 | JPEG |
| `pdf` | &ADF | PDF |
| `zip` | &A91 | Archive |
| `tcl` | &A6D | Tcl |
| `lua` | &18C | Lua |
| `bas` | &FFB | BASIC |
| `xml` | &F80 | XML |
| `csv` | &DFE | CSV |
| `gif` | &695 | GIF |
| `svg` | &AAD | SVG |
| `wav` | &FB1 | WAVE |
| `mp3` | &1AD | AMPEG |
| `mid` | &FD4 | MIDI |
| `opus` | &A65 | Opus |

The table shows the most common entries. ROSLIN's own table has more, for example `htm`, `jpeg`, `tar`, `yaml`, `toml`, `ogg` and `flac`.

A Python program may also meet these types:

| Type | Name | What it is |
|---|---|---|
| &FEB | Obey | A file of `*` commands |
| &FF9 | Sprite | A RISC OS sprite file |
| &AFF | DrawFile | A Draw file of vector graphics |
| &FF8 | Absolute | A RISC OS program of ARM code |
| &FE6 | UNIX Ex | A Linux program |

### Reading a file's type

```python
import os, re

EXTENSIONS = {"py": 0xA73, "txt": 0xFFF, "c": 0xFFF, "h": 0xFFF, "md": 0xA8C, "json": 0xFFF,
              "sh": 0xFFF, "html": 0xFAF, "png": 0xB60, "jpg": 0xC85, "pdf": 0xADF,
              "zip": 0xA91, "tcl": 0xA6D, "lua": 0x18C, "bas": 0xFFB, "xml": 0xF80, "csv": 0xDFE,
              "gif": 0x695, "svg": 0xAAD, "wav": 0xFB1, "mp3": 0x1AD, "mid": 0xFD4, "opus": 0xA65}

def file_type(path):
    """The RISC OS type of a path, as ROSLIN decides it, or None if it does not exist."""
    if not os.path.exists(path):          # ROSLIN follows symbolic links
        return None
    leaf = os.path.basename(path.rstrip("/"))
    if os.path.isdir(path):
        return 0x2000 if leaf.startswith("!") and len(leaf) > 1 else 0x1000
    m = re.fullmatch(r".+,([0-9a-fA-F]{3})", leaf)
    if m:
        return int(m[1], 16)
    stem, dot, ext = leaf.rpartition(".")
    if dot and stem and ext.lower() in EXTENSIONS:
        return EXTENSIONS[ext.lower()]
    if os.access(path, os.X_OK):
        return 0xFE6
    return 0xFFD

print(f"&{file_type(os.path.expanduser('~/wordcount.py')):03X}")     # &A73
```

### Setting a file's type

A file's type changes when its suffix changes, so a program sets a type by renaming the file:

```python
import os

def set_type(path, ftype):
    """Gives the file the type ftype by its ,xxx suffix, and returns the new path."""
    head, leaf = os.path.split(path)
    if len(leaf) >= 5 and leaf[-4] == "," and all(c in "0123456789abcdefABCDEF" for c in leaf[-3:]):
        leaf = leaf[:-4]
    new = os.path.join(head, f"{leaf},{ftype:03x}")
    os.rename(path, new)
    return new

p = set_type("/home/output", 0xFFF)      # now /home/output,fff, a Text file
```

When a program writes a new file, it gives it a type by choosing its name:

```python
with open("/home/Documents/report,fff", "w", encoding="utf-8") as f:
    f.write("Total: 42\n")
```

A Python module must not have a type suffix, because the import system looks only for names that end in `.py`. A name such as `tools.py` already has the type Python from its extension.

## Access attributes

RISC OS gives each object five **access attributes**: owner read (R), owner write (W), locked (L), public read (r) and public write (w). ROSLIN keeps them in two places: the Linux mode bits, and an extended attribute of one byte named `user.riscos.attr`, masked to its low 6 bits.

| Bit | Value | Attribute |
|---|---|---|
| 0 | 1 | Owner read |
| 1 | 2 | Owner write |
| 3 | 8 | Locked |
| 4 | 16 | Public read |
| 5 | 32 | Public write |

ROSLIN reads the attributes in these steps:

1. For a directory with the extended attribute, the attributes are read from the attribute byte.
2. Otherwise owner read comes from the mode bit `S_IRUSR`, and public read from `S_IROTH`.
3. A file that its owner may write has owner write, public write if `S_IWOTH` is set, and is never locked.
4. Any other object without the extended attribute is locked.
5. A file that its owner may not write, with the extended attribute, takes locked, owner write and public write from the attribute byte.

When ROSLIN sets the attributes of a file, it sets `S_IRUSR` for owner read, `S_IRGRP` and `S_IROTH` for public read, and, unless the file is locked, `S_IWUSR` for owner write and `S_IWGRP` and `S_IWOTH` for public write. It always writes the extended attribute. It never changes a directory's mode bits.

A Python program can read the attributes in the same way:

```python
import os, stat

def access(path):
    """ROSLIN's access attributes of a path, as a RISC OS string such as 'WR/r'."""
    st = os.stat(path)
    try:
        xattr = os.getxattr(path, "user.riscos.attr")[0] & 0x3F
    except OSError:
        xattr = None
    if stat.S_ISDIR(st.st_mode) and xattr is not None:
        bits = xattr
    else:
        bits = (1 if st.st_mode & stat.S_IRUSR else 0) | (16 if st.st_mode & stat.S_IROTH else 0)
        if st.st_mode & stat.S_IWUSR:
            bits |= 2 | (32 if st.st_mode & stat.S_IWOTH else 0)
        elif xattr is None:
            bits |= 8
        else:
            bits |= xattr & (8 | 2 | 32)
    owner = ("L" if bits & 8 else "") + ("W" if bits & 2 else "") + ("R" if bits & 1 else "")
    public = ("w" if bits & 32 else "") + ("r" if bits & 16 else "")
    return f"{owner}/{public}"

print(access("/home/Documents/report,fff"))     # WR/r
```

To lock a file so that RISC OS programs will not change it, remove the owner's write permission. Python itself honours only the Linux permissions, so a locked file raises `PermissionError` when a Python program opens it for writing.

```python
import os, stat
p = "/home/Documents/report,fff"
os.chmod(p, os.stat(p).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
```

## Date stamps

RISC OS dates a file by a 5-byte count of centiseconds since 00:00 on 1 January 1900, kept in the file's load and execution addresses. ROSLIN derives these from the Linux modification time and the file type:

| Value | How it is derived |
|---|---|
| Date in centiseconds | `(mtime + 2208988800) * 100`, where `mtime` is in seconds since 1970 |
| Load address | `0xFFF00000 \| type << 8 \|` the top byte of the date |
| Execution address | The low 32 bits of the date |

2208988800 is the number of seconds from 1900 to 1970.

```python
import os

def riscos_stamp(path, ftype):
    """The load and execution addresses that RISC OS shows for a file."""
    cs = (int(os.stat(path).st_mtime) + 2208988800) * 100
    load = 0xFFF00000 | (ftype & 0xFFF) << 8 | (cs >> 32) & 0xFF
    exec_ = cs & 0xFFFFFFFF
    return load, exec_

load, exe = riscos_stamp("/home/wordcount.py", 0xA73)
print(f"{load:08X} {exe:08X}")
```

To convert a RISC OS time back to a Python `datetime`:

```python
from datetime import datetime, timedelta, timezone

def from_riscos(centiseconds):
    return datetime(1900, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=centiseconds * 10)

print(from_riscos((1_700_000_000 + 2208988800) * 100))    # 2023-11-14 22:13:20+00:00
```

## Application directories

An application directory, such as `!Python3`, is an ordinary Linux directory whose name starts with `!`. Python treats it as a directory, so `os.path.isdir()` returns `True` and `os.listdir()` lists its `!Boot`, `!Run` and other contents. Obey files inside it, such as `!Run,feb`, carry the type suffix `,feb`.

## Downloads

ROSLIN refuses to run any file of a type that runs code, including Python files, while it is inside the `Downloads` directory, which is `Downloads` in the home directory, judged by its real path. Files that a Python program saves there, or unpacks from an archive there, cannot be run from the Filer until they are moved out.

## See also

- [Files and paths](../library/12-files-and-paths.md)
- [The environment and processes](03-environment-and-processes.md)
- [Modules and packages](../language/09-modules-and-packages.md)
