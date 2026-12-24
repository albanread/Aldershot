# Shipping an application

A desktop program is handed on as an application directory, which is a directory whose name starts with `!` and which contains the program and everything it needs. This chapter describes the directory, the files in it, how a C program finds its own files, file types and run actions, settings, and what to check before giving an application to someone else. Programming for ROSLIN's chapter on application directories describes the same files for every language.

## The application directory

| File | Type | Purpose |
|---|---|---|
| `!Boot` | Obey, &FEB | Run when the Filer first shows the application. It sets the application's variables and loads its icons, and claims its file types |
| `!Run` | Obey, &FEB | Run by a double-click on the application, or on a file it owns. It sets the variables, loads the icons and starts the program |
| `!Sprites` | Sprite, &FF9 | The icons: `!name`, and `sm!name` for the small one, `name` being the application's name in lower case without the `!` |
| `!RunImage` | | The program, built by the SDK |
| `!Help` | Text, &FFF | Optional: the text that Help on the Filer's menu shows |
| `Messages`, `Templates`, other files | | Optional: whatever the program reads |

On a ROSLIN disc an Obey file's Linux name ends `,feb`, a sprite file's `,ff9` and a text file's `,fff`, giving `!Run,feb`, `!Sprites,ff9` and `!Help,fff`. The program, `!RunImage`, is a Linux program and needs no suffix.

A C program's application has these `!Boot` and `!Run` files, as the `c-wimp` template and `!Code`'s Build for the desktop create them:

```
| !Boot for !Tea
Set Tea$Dir <Obey$Dir>
IconSprites <Tea$Dir>.!Sprites
```

```
| !Run for !Tea
Set Tea$Dir <Obey$Dir>
IconSprites <Tea$Dir>.!Sprites
Run <Tea$Dir>.!RunImage %*0
```

A line starting `|` is a comment. `<Obey$Dir>` is the directory of the Obey file being obeyed, so the application works wherever it is placed. `%*0` passes on everything `!Run` was given, which is the file that was double-clicked or dropped on the application's icon. The program finds it in `argv[1]`.

Always start an application by its `!Run`, not its `!RunImage`. A program run by itself has no `Tea$Dir`, and its icon bar icon has no picture, because `IconSprites` has not loaded it. `!Code`'s Ctrl-F5 does this for a project that contains an application.

`WimpSlot` lines, which RISC OS programs have in their `!Run` to ask for memory, are accepted and ignored, because on ROSLIN a program is a Linux process with its own memory.

## Icons

`!Sprites` contains the application's icons, in RISC OS's sprite format. The templates and Build for copy the SDK's default icons (`/roslin/sdk/roslin/lib/app-sprites,ff9`), renamed for the application. Draw your own over them with `!Paint`, keeping the names. A sprite's name is at most 12 characters, so an application whose icons are found by name has a name of at most 9 characters (`sm!` and nine).

`IconSprites <Tea$Dir>.!Sprites` also loads `!Sprites22`, if it exists, in place of `!Sprites`, for high-resolution screens, and vector icons from `!SpritesV`, which are drawn at any size.

## Finding the application's own files

A program finds its files through its application's variable, which `!Run` sets. `ro_host_path()` (`riscos_os.h`) converts a RISC OS name with variables into a Linux path for `fopen`:

```c
#include <stdio.h>

#include "riscos_os.h"

/* Opens a file inside the application, by its leaf name. */
FILE *open_resource(const char *leaf)
{
    char name[256], path[1024];
    snprintf(name, sizeof name, "<Tea$Dir>.%s", leaf);
    ro_host_path(name, path, sizeof path);
    if (!path[0]) return NULL;
    return fopen(path, "r");
}
```

`ro_file_path()` does the same and also finds a file whose Linux name has a type suffix, so `<Tea$Dir>.Messages` finds `Messages,fff`. `os_read_var("Tea$Dir", buf, size)` (`riscos_wimp.h`) reads the variable itself, as a Linux path. See [Files, names and types](../riscos/03-files-names-and-types.md).

## Settings

A program keeps its settings in its own directory inside the user's Choices directory, which the system variable `Choices$Write` names as a Linux path:

```c
#include <stdio.h>
#include <sys/stat.h>

#include "riscos_wimp.h"

/* The path of this application's settings file, made ready to write. */
int choices_file(char *out, size_t n)
{
    char dir[512];
    if (os_read_var("Choices$Write", dir, sizeof dir) != 0 || !dir[0]) return -1;
    snprintf(out, n, "%s/Tea", dir);
    mkdir(out, 0755);                       /* (it may be there already) */
    snprintf(out, n, "%s/Tea/Choices", dir);
    return 0;
}
```

Never write inside the application directory, because it may be in the system's Apps, which cannot be written, or shared by several users.

## File types

A document the application saves has a file type. On ROSLIN a file's type is the suffix of its Linux name, so `Notes,fff` is Text. `ro_set_type()` sets a file's type by renaming it, and `ro_save_path()` returns the name to save to for a type. See [file types](../riscos/03-files-names-and-types.md#file-types).

An application that has its own type names it and claims its double-click in its `!Boot`. Here `XXX` stands for the type's three hexadecimal digits:

```
Set Tea$Dir <Obey$Dir>
Set File$Type_XXX TeaLog
Set Alias$@RunType_XXX Run <Tea$Dir>.!Run %%*0
IconSprites <Tea$Dir>.!Sprites
```

`%%*0` becomes `%*0` when the variable is set, and the file's name when the action runs. Supply the type's icon in `!Sprites` as `file_xxx` and `small_xxx`, with the type's digits in lower case. Choose a type that no other application on the machine uses. Programming for ROSLIN lists those of ROSLIN's own applications.

While the program runs, a file dropped on its window or icon, or double-clicked, reaches it as a message. This is a `drop` event in Declaritive, or `Message_DataLoad` or `Message_DataOpen` for a task on the Wimp's calls.

## Where applications go

| Place | What it is |
|---|---|
| Any directory in your home | Your own applications. The Filer boots an application in your home when it first shows it |
| The system's Apps | ROSLIN's applications. It is part of the system and cannot be written |
| A project, as `Home.projects.c.Tea.!Tea` | While it is being written |

An application found elsewhere, on a disc that is not one of the trusted places, has only its icons loaded until it is run, and its `!Boot` runs when the application is first run. One saved from the network into `Downloads` is not run at all until it is moved out.

## Before handing it on

- Build it without `-g` and with `-O2` for a smaller, faster `!RunImage`, or keep `-g` if you want the debugger to be useful on the other machine.
- A program is built for one processor. An application built on an AArch64 machine runs on every AArch64 ROSLIN machine, and one built on an x86-64 machine runs on every x86-64 one. To support both, build it on a machine of each kind and hand on the two copies.
- The program is static. It contains the C library, libc++ and ROSLIN's libraries, and needs nothing installed on the other machine except ROSLIN.
- Its licence depends on what it contains. A desktop program contains ROSLIN's libraries (MIT), Skia (BSD), FreeType (FTL), libpng and zlib (their own permissive licences), musl (MIT) and LLVM's libraries (Apache 2.0 with LLVM's exceptions), all of which allow it to be given away or sold. A program on Boost carries Boost's licence too, and one on OpenSSL carries OpenSSL's.
- Copy the whole directory, or pack it into one archive to send it.

## See also

- [Tutorial: a desktop application](07-tutorial.md)
- [!Code](05-code-ide.md#build-for)
- [Files, names and types](../riscos/03-files-names-and-types.md)
