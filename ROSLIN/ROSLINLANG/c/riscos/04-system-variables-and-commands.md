# System variables and commands

RISC OS keeps its settings in *system variables*, such as `Tea$Dir` or `Choices$Write`, and is driven by `*` commands, such as `*Set` or `*Filer_OpenDir`. A ROSLIN program reads and sets the same variables and obeys the same commands, through libriscos. This chapter describes the calls, and how they differ from a Linux program's environment and shell.

## System variables

On ROSLIN the window server, `wimpd`, keeps the system variables, and every task sees the same ones. They are not the program's Linux environment, so read them with `os_read_var()`, not `getenv()`.

```c
#include "riscos_wimp.h"
```

| Call | Does |
|---|---|
| `int os_read_var(const char *name, char *buf, size_t n)` | Reads a variable's value into `buf`. Writes `""` and returns `WE_BAD_PATH` if it is not set |
| `int os_set_var(const char *name, const char *value)` | Sets a variable. A value of `NULL` unsets it |
| `int os_set_var_number(const char *name, int32_t value)` | Sets a number variable, as `*SetEval` does |
| `int os_enum_vars(const char *pattern, void (*fn)(const char *name, const char *value, void *ctx), void *ctx)` | Calls `fn` for each variable whose name matches `pattern` (`*` any run of characters, `#` any one, case ignored), in name order |

`kernel.h`'s `_kernel_getenv(name, buffer, size)` reads a variable too, as RISC OS's C library does.

```c
#include <stdio.h>

#include "riscos_wimp.h"

static void show(const char *name, const char *value, void *ctx)
{
    (void)ctx;
    printf("%-24s %s\n", name, value);
}

int main(void)
{
    char sdk[256];
    if (os_read_var("ROSLIN$SDK", sdk, sizeof sdk) == 0)
        printf("The SDK is named: %s\n", sdk);
    os_set_var("Tea$Brew", "4");
    return os_enum_vars("*$Dir", show, NULL);
}
```

The variables are the desktop's, so these calls need the desktop to be running. ROSLIN sets these variables, which a C program may read:

| Variable | Value |
|---|---|
| `<App>$Dir` | An application's directory, set by its `!Boot` and `!Run` |
| `Choices$Write` | The directory where programs keep their settings, as a Linux path |
| `Obey$Dir` | The directory of the Obey file being obeyed |
| `Run$Path` | Where `*Run` looks for a command's name |
| `File$Type_XXX` | The name of file type &XXX |
| `Alias$@RunType_XXX` | The run action of file type &XXX |
| `Alias$<name>` | A command defined by an alias |
| `Sys$ReturnCode` | The return code of the last program a command line ran |
| `GraphTask$Dir`, `GamePane$Dir`, `Code$Dir` | Where `!GraphTask`, `!GamePane` and `!Code` are, once the Filer has seen them |

## The program's environment

A program also has its Linux environment, which `getenv()` reads: `HOME`, `PATH`, `ROSLIN_HOME` (the user's home) and the like. A program receives its environment from the task that starts it. `ROSLIN_SDK` names another SDK, and `ROSLIN_SWILOG` and `ROSLIN_SWI_TRACE` control the [SWI log and traces](../guide/06-debugging.md#the-log-of-missing-swis).

## Commands from C

```c
#include "riscos_os.h"

int os_cli(const char *command, char *err, size_t n);
```

`os_cli` obeys a `*` command line as RISC OS's command line does. The line may be one of the commands ROSLIN answers (`Set`, `If`, `Run`, `Obey`, `IconSprites`, the `Filer_` commands, `*Cat`, `*Copy` and the rest), an alias, or a file to run. `<Var>` is replaced with the variable's value first. It returns 0, or -1 with the error's text in `err`, and `os_cli_errnum()` then returns RISC OS's number for the error.

```c
#include <stdio.h>

#include "riscos_os.h"

int main(void)
{
    char err[256];
    if (os_cli("Filer_OpenDir Home.Documents", err, sizeof err) != 0) {
        fprintf(stderr, "%s\n", err);
        return 1;
    }
    return 0;
}
```

`kernel.h`'s `_kernel_oscli(command)` is RISC OS's C library's equivalent, and the SWI OS_CLI is answered too.

`*Filer_Run`, `*Filer_OpenDir` and the other `Filer_` commands send a message to the Filer, which a program that is not a Wimp task cannot do. In such a program, `*Filer_Run` runs the object itself.

| Call | Does |
|---|---|
| `int os_obey(const char *path, const char *args, char *err, size_t n)` | Runs an Obey file, with its arguments as `%0` to `%9` and `%*0` |
| `void os_gstrans(const char *in, char *out, size_t n)` | Replaces each `<Var>` with its value, as the command line does before a command sees its line |
| `int os_evaluate_expression(...)` | `*Eval`'s evaluator |
| `int os_read_args(const char *keys, const char *args, os_arg *out, int n, char *strings, size_t room, char *err, size_t en)` | Reads a command's arguments against a template such as `"file/A,to/K,verbose/S"`, as OS_ReadArgs does |
| `int os_return_code(int code, char *err, size_t n)` | Sets `Sys$ReturnCode` |

## No shell

The C library's `system()` and `popen()` run a Linux command through `/bin/sh`, not a `*` command. An installed machine has `/bin/sh`, which is busybox's and has no `*` commands, but a program should not depend on it. A program runs another program with `posix_spawn()` or `fork()` and `execv()` (see [Linux calls](../library/05-linux-calls.md#running-other-programs)), or obeys a `*` command with `os_cli()`. `riscos_spawn.h` starts a program with its output captured.

## Arguments

A program's command-line arguments are in `argv`, as on any system. A desktop program started by a double-click on a file it owns receives the file's Linux path as `argv[1]`, from its `!Run`'s `%*0`. A program that wants RISC OS's keyword arguments reads them with `os_read_args()`.

## See also

- [Files, names and types](03-files-names-and-types.md)
- [Shipping an application](../guide/08-shipping-an-application.md)
