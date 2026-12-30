# Files, names and types

ROSLIN's files are Linux files, and a C program reads and writes them with the standard library, by Linux paths. The desktop shows them as RISC OS does, by RISC OS names, each with a file type. `riscos_os.h` gives a program both views. It converts RISC OS names to Linux paths and back, reads and sets file types, reads access attributes, and runs files as the Filer runs them. This chapter describes those calls.

```c
#include "riscos_os.h"
```

A program that includes `riscos_os.h` is linked with `libroslin.a`. Calls that can fail return 0 on success, or -1 with the error's text written into a buffer that the caller supplies (`err`, `n`).

## Two kinds of name

| | RISC OS name | Linux path |
|---|---|---|
| Separator | `.` | `/` |
| A dot in a leaf | `/` | `.` |
| A file's type | Not in the name | A `,xxx` suffix, or the extension |
| The user's home | `Home` | `$HOME`, such as `/home` |
| A variable | `<Tea$Dir>.Messages` | |
| A path variable | `Tea:Messages` | |
| Example | `Home.projects.c.Tea.main/c` | `/home/projects/c/Tea/main.c` |

The C library takes Linux paths. Everything the desktop shows the user, and every name in a `*` command, is a RISC OS name. A name that a user types into a save box, or that comes from an Obey file, must be converted to a Linux path before `fopen`.

## Converting names

```c
void ro_host_path(const char *in, char *out, size_t n);
```

`ro_host_path` converts a name in RISC OS form or Linux form to a Linux path. It expands `<Var>` with the variable's value, and resolves a path variable (`Tea:Messages`, where `Tea$Path` is a list of prefixes) to the first prefix that contains the file. A `^` in a name is the directory above the one before it, so `<Tea$Dir>.^.Cups` is beside the application. A Linux path is returned unchanged. A name too long for `out` is returned as `""`, and is never truncated.

```c
int ro_file_path(const char *in, char *out, size_t n);
```

`ro_file_path` does the same and also finds the file when its Linux name has a type suffix, so `<Tea$Dir>.Messages` finds `Messages,fff`. It returns 0 if the file exists, and otherwise -1 with `ro_host_path`'s result.

```c
void ro_riscos_name(const char *in, char *out, size_t n);
void ro_canonical_name(const char *in, char *out, size_t n);
```

`ro_riscos_name` converts a Linux path back to RISC OS form, so `/tmp/dir/Note,fff` becomes `$.tmp.dir.Note`. `ro_canonical_name` returns the full name with its filing system and disc, as OS_FSControl 37 does. For example, a file in the home is `HostFS::Home.$.Documents.Note`.

```c
void ro_leaf_name(const char *leaf, char *out, size_t n);
```

`ro_leaf_name` returns a Linux leaf as the desktop shows it, without its `,xxx` and with `.` shown as `/`.

```c
void ro_host_file(const char *in, int type, char *out, size_t n);
```

`ro_host_file` returns the Linux path of a file that a RISC OS program names, as in a Wimp message. For a file that exists, the path has its `,xxx` suffix. For one that does not exist yet, it is the name under which a file of `type` would be saved.

```c
#include <stdio.h>

#include "riscos_os.h"

int main(int argc, char **argv)
{
    const char *name = argc > 1 ? argv[1] : "Home.Documents";
    char path[1024], back[1024];
    ro_host_path(name, path, sizeof path);
    ro_riscos_name(path, back, sizeof back);
    printf("%s\n  is the Linux path %s\n  and the RISC OS name %s\n", name, path, back);
    return 0;
}
```

## File types

A file type is a number from &000 to &FFF that identifies what a file contains. The Filer shows each type with its own icon, and double-clicking a file runs its type's run action. ROSLIN keeps a file's type in its Linux name, by the rules of BOX's HostFS:

- a name ending `,xxx`, three hexadecimal digits, has the type &xxx, and the desktop does not show the suffix;
- otherwise the extension gives the type, as MimeMap maps them: `.txt`, `.c`, `.h`, `.cpp` are Text (&FFF), `.png` is PNG, and so on;
- an executable file with neither is &FE6 (UNIX Ex), and anything else &FFD (Data);
- a directory is &1000, and an application directory &2000.

```c
#define FT_DIRECTORY   0x1000
#define FT_APPLICATION 0x2000
#define FT_TEXT        0xFFF
#define FT_DATA        0xFFD
#define FT_OBEY        0xFEB
#define FT_UNIXEX      0xFE6
#define FT_ABSOLUTE    0xFF8
```

| Call | Does |
|---|---|
| `int ro_file_type(const char *path)` | A file's type, from its Linux path, or -1 if the file does not exist |
| `int ro_set_type(const char *path, int type, char *newpath, size_t n, char *err, size_t en)` | Sets a file's type by renaming it: a `,xxx` is added, changed or removed. `newpath` receives the new path |
| `void ro_save_path(const char *dir, const char *leaf, int type, char *out, size_t n)` | The Linux path at which to save a file of this type in `dir`, from its desktop leaf name: `,xxx` is added when the leaf does not give the type. This is the name for Message_DataSaveAck |
| `void ro_type_name(int type, char *out, size_t n)` | The type's name: `File$Type_XXX`, else the built-in name, else `&xxx` |
| `int ro_type_from_name(const char *name)` | A type from a name (`Text`) or hexadecimal (`fff`, `&FFF`); -1 if neither |
| `void ro_type_sprite(const char *path, int type, int small, char *out, size_t n)` | The sprite the Filer shows for a file: `file_xxx`, `small_xxx`, `directory`, an application's `!name` |
| `int ro_typed_in(const char *dir, const char *leaf, int nocase, char *out, size_t n)` | Finds `leaf` with a `,xxx` suffix in `dir`; 1 with the name in `out`, or 0 |

This example saves a file with its type, as a RISC OS program does with OS_File 10:

```c
#include <stdio.h>

#include "riscos_os.h"

/* Saves text in dir as leaf, typed Text (&FFF). Returns 0, or -1. */
int save_text(const char *dir, const char *leaf, const char *text)
{
    char path[1024];
    ro_save_path(dir, leaf, FT_TEXT, path, sizeof path);
    FILE *f = fopen(path, "w");
    if (!f) return -1;
    fputs(text, f);
    return fclose(f) == 0 ? 0 : -1;
}
```

This example reads the type of each file in a directory:

```c
#include <dirent.h>
#include <stdio.h>

#include "riscos_os.h"

int main(int argc, char **argv)
{
    const char *dir = argc > 1 ? argv[1] : ".";
    DIR *d = opendir(dir);
    if (!d) { perror(dir); return 1; }
    struct dirent *e;
    while ((e = readdir(d))) {
        if (e->d_name[0] == '.') continue;
        char path[1024], shown[256], type[64];
        snprintf(path, sizeof path, "%s/%s", dir, e->d_name);
        ro_leaf_name(e->d_name, shown, sizeof shown);
        ro_type_name(ro_file_type(path), type, sizeof type);
        printf("%-30s %s\n", shown, type);
    }
    closedir(d);
    return 0;
}
```

## Access attributes

RISC OS's access attributes are kept as BOX's HostFS keeps them, in the file's Linux mode and, for what the mode cannot express, in the extended attribute `user.riscos.attr`. A locked file has no write bits.

| Bit | Name | Meaning |
|---|---|---|
| &01 | `AT_OWNER_READ` | The owner may read |
| &02 | `AT_OWNER_WRITE` | The owner may write |
| &08 | `AT_LOCKED` | Locked: it may not be deleted or written |
| &10 | `AT_PUBLIC_READ` | Others may read |
| &20 | `AT_PUBLIC_WRITE` | Others may write |

| Call | Does |
|---|---|
| `int ro_access(const char *path)` | The attributes, or -1 if the file does not exist |
| `int ro_set_access(const char *path, int attr, char *err, size_t n)` | Sets them |
| `void ro_access_text(int attr, char *out, size_t n)` | As `*Ex` shows them: `LWR/wr` |

## Running files

| Call | Does |
|---|---|
| `int ro_run(const char *path, const char *args, char *err, size_t n)` | Runs a file by its type, as `*Run` does: an application by its `!Boot` and `!Run`, an Obey file line by line, a program as a separate task, anything else by its type's run action |
| `int ro_run_as(const char *path, int type, const char *args, char *err, size_t n)` | Runs a file as if it had this type |
| `int ro_filer_run_as(...)` | As the Filer runs it on a double-click |
| `int ro_boot(const char *appdir, char *err, size_t n)` | Boots an application, as the Filer does when it first shows it |
| `int ro_icon_sprites(const char *name)` | `*IconSprites`: loads a sprite file into the desktop's icons |

A file that came from the network into `Downloads` is not run, booted or obeyed until the user moves it out. `ro_run` refuses with `This came from the network. Move it out of Downloads before you run it.`

## The current directory

A program's current directory is its Linux working directory. In a task window, `*Dir` changes the directory in which the commands typed after it, and the programs they start, run. ROSLIN does not keep RISC OS's own current directory and library, and the OS_FSControl calls that set them do nothing, so a program names the files it works on by full names, or by names relative to its working directory.

## See also

- [System variables and commands](04-system-variables-and-commands.md)
- [Shipping an application](../guide/08-shipping-an-application.md)
- [Linux calls](../library/05-linux-calls.md)
