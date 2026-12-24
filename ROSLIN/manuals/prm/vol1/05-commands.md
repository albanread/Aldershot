# Commands

## Introduction and Overview

ROSLIN's command line obeys the `*` commands that applications' `!Boot` and `!Run` files use, the filing and variable commands that are typed at a task window's prompt, the commands that build programs, and `*Help`, which describes them all. It is part of libriscos's OS layer. `os_cli()` in `libriscos/os.cpp` obeys a line, and the table of commands is `os_commands[]` at the end of `libriscos/commands.cpp`.

Every command runs in the process that obeys it, with that process's rights. There is no command-line service behind them. The same commands, with the same results, are obeyed from:

- a task window's prompt;
- an Obey file, in whichever task obeys it (the filer for an application's `!Boot` and `!Run`);
- the SWI OS_CLI, and so `_kernel_oscli()` and `system()` of the RISC OS C library;
- a 32-bit ARM program under runarm32, after runarm32's own commands (`*RMEnsure`, `*RMLoad`, `*RMRun`, the commands of the modules it has loaded);
- Wimp_StartTask, for a command that starts with `Run`, `Filer_Run` or `TaskWindow`.

BBC BASIC's interpreter has its own command line, provided by its runtime, and passes to libriscos only the commands it lacks. Volume 5 describes it.

## Technical details

### One table

Each command has one line in the table: its name, its group, its syntax, its help in plain words, where it comes from (RISC OS, BOX or ROSLIN), flags, and the function that obeys it. The table is used in four ways:

- the command line looks the first word up in it, without regard to case;
- `*Help` prints from it;
- a program reads it with `os_command_get()` (chapter *The program environment*);
- a tool reads it from `*Commands -table`.

The entries in this chapter are made from the table. The syntax and the help are the table's own words. The chapter does not have an entry for every command: among those left out are most of the commands for sound, the network, the territory and the pinboard. `*Help Commands` lists them all, and `*Help` with a command's name describes it.

### How a line is obeyed

1. Leading stars and spaces are removed. A line that starts with `|` or `#` is a comment. A `%` before the name means the command itself, so no alias is looked for (`*%Cat`).
2. `{ > file }`, `{ >> file }` or `{ < file }`, outside double quotes, sends the command's output to a file (a new file has type Text), or takes the command's input from one. Several may appear in one pair of braces (`{ < in > out }`). Only the first pair of braces is read, and it may appear anywhere in the line. `null:` means no input and no output.
3. If the program has a CLI hook (`os_set_cli_hook()`), the hook sees the line first.
4. The first word is looked up in the table. It may be abbreviated with a dot. For example, `*H.` is the first command in the table whose name starts with H, and `*.` is `*Cat`. `*FX15`, `*Key1` and `*Opt4`, with no space before the number, are read as RISC OS reads them.
5. A question mark alone after a command's name prints its syntax and its template, and the command is not obeyed (`*Copy ?`). `*Echo ?` and `*Error ?` are the two exceptions, where the question mark is treated as text.
6. The commands that `!Boot` and `!Run` files are made of are obeyed without looking for an alias. For every other command, an alias of the same name (`Alias$Name`) is obeyed in its place, as on RISC OS. The entries say which commands these are ("An alias of the same name is obeyed in its place").
7. A word that is not a command is treated as an alias, or otherwise as a file to run, which is looked for along `Run$Path`.
8. Finally, a word that is `clang`, `clang++`, `ld`, `ar` or `ranlib` runs the SDK's program of that name, if the SDK has it.
9. Otherwise the error is `File '<name>' not found`.

`<Var>` in a line is replaced by the variable's value before the command sees it, except for the commands that read their own text, such as `*Set`, `*If` and `*Echo`. An alias's `%0` to `%9` and `%*n` are the command's parameters, and the parameters after the highest one it names are appended to its text. A value that contains `|M` is several commands.

### A directory with a space in its name

A user may keep an application in a folder called `My own`. A space ends a name in a command, so ROSLIN has one rule for this that RISC OS does not have. When a variable is written outside double quotes, and its whole value is the path of a directory that exists and has a space in its name, the word that contains it stays one word. `Run <Obey$Dir>.!RunImage %*0` therefore works unchanged in such a folder.

The rule applies in a command line, in an alias when it is used, and in the value that `*Set` gives to a variable whose name starts with `Alias$`. `Set Alias$@RunType_123 Run <Obey$Dir>.!Run %%*0` in a `!Boot` therefore works too, because the value is kept with double quotes around the name. Any other value is inserted unchanged and is split at its spaces. The value that `*Set` gives to any other variable, the text of `*Echo`, and OS_GSTrans are not changed by the rule.

A file's run action often places the file inside another command's quotes, as the languages' run actions do: `TaskWindow "<Python3$Dir>.bin.python3 %%0"`. A file whose name has a space is inserted there as `""name""`, since inside quotes `""` is one double quote, as in GSTrans and OS_ReadArgs. The task window's command is then `python3 "/home/My Things/hello.py"`, and the program receives one name.

Two cases are left to the writer of the file. A variable that holds a file's name, and not a directory's, needs quotes: `Run "<MyApp$File>"`. A directory written inside another command's quotes, such as the `<MyApp$Dir>` of `TaskWindow "<MyApp$Dir>.prog %%0"`, is not quoted, and does not work in a folder with a space in its name.

A BBC BASIC program sees RISC OS's names, which have no spaces. `!BASIC` passes it a space in a folder's or a file's name as a hard space (character &A0), as RISC OS's HostFS does, and turns a hard space back into a space for the desktop. A program in `Apps.My Things.!Hello` therefore runs, and `OPENIN "<Hello$Dir>.Data"` opens the file beside it. A program that writes a name for the user to read sees the hard space, which looks like a space. Its command line, which `OS_GetEnv` reads, is at most 256 characters, as in RISC OS.

### Names

A name may be in RISC OS's form (`HostFS::Home.$.Documents.Notes`, `<Obey$Dir>.File`, `Docs.Notes`) or in Linux's (`/home/Documents/Notes`). The filing commands also take RISC OS's special directories at the start of a name: `@` the current directory, `^` its parent, `&` Home, and `\` the directory that `*Dir` last left. A file's type is in its Linux name (`Notes,fff`) and is not typed as part of the name.

Wildcards are RISC OS's: `*` stands for any run of characters and `#` for any one, in the last part of a name only. Names that start with a dot are Linux's hidden files. `*Cat` does not show them, and a wildcard never matches them.

The current directory belongs to the process. Each task window has its own, and `*Dir` in an Obey file changes it for the task that obeys the file.

### What a command may change

The filing commands run with the rights of the task that issued them. A refusal from Linux is reported in RISC OS's words (`Access not allowed`, `The file is locked`). In addition:

- `*Delete` and `*Wipe` do not delete a locked object, although `*Wipe` does with its F option.
- `*Wipe` with R removes a link and never follows it, so it cannot leave the directory it was given.
- `*Delete`, `*Wipe` and `*Rename` refuse a disc's root.
- `*Copy` refuses to copy onto or into itself, and honours locks unless the F option is given.

### Commands of RISC OS that are not here

| Command | Why |
|---|---|
| `*Modules`, `*ROMModules` | ROSLIN's own programs have no modules. Under runarm32, `*Modules` lists the modules a 32-bit program loaded |
| `*Mount`, `*Dismount` | Discs and shares are mounted by the machine's mount service when they are plugged in or chosen in the filer |
| `*Exec` | Refused: there is no stream of typed characters to feed. `*Obey` obeys a file, and `{ < file }` gives a command its input |
| `*Configure`, `*Status` | Refused: there is no CMOS. Settings are kept in `Choices` by the applications that own them |
| `*Desktop` | Refused: the desktop is always running |

### The table for a tool

`*Commands -table` prints one line per command, with eight fields separated by tabs:

1. the name;
2. the group;
3. the origin: `RISC OS`, `BOX` or `ROSLIN`;
4. the kind: `command`, `ignored`, `refused` or `prompt`;
5. the syntax;
6. the help, with each newline written as the two characters `\n`;
7. the template: `-` for a command that reads its text whole, empty for one that takes no arguments;
8. the template with the kind of each argument added (`directory/A:dir,entries:num`), empty for a command that takes no arguments.

The build reads this output to make the manuals' pages for the commands, so that the manuals and `*Help` cannot disagree.

### Writing a command

`libriscos/os_commands.h` is the interface between `os.cpp` and `commands.cpp`. It is internal to libriscos. A program obeys commands with `os_cli()` and lists them with `os_command_get()`. A command added to libriscos is a function and a line in the table, and nothing else lists commands.

### `os_cmd`

**Definition**

```
struct os_cmd {
    std::string line;
    std::vector<std::string> w0;
    std::string ex;
    std::vector<std::string> w;
    std::string rest;
    bool expanded;
    int depth;
    char *err;
    size_t n;
    const os_command *entry;
};
```

**Fields**

| Field | Meaning |
|---|---|
| `line` | The line, without its leading stars and spaces |
| `w0` | Its words, as written |
| `ex` | The line with each `<Var>` replaced (not made for an `OS_CMD_RAW` command) |
| `w` | The words of `ex`: `w[0]` is the command's name |
| `rest` | `ex` after the command's name |
| `expanded` | The line's variables were expanded before it arrived (an alias's text) |
| `depth` | How many commands deep this one is |
| `err`, `n` | Where an error's text goes |
| `entry` | The command's line in the table |

**Use**

A command is a function `int fn(os_cmd &c)`, which returns 0, or non-zero with the error's text in `c.err`. It fails through `os_cmd_fail()` with a message, or through `os_cmd_syntax()`, which reports `Syntax: *` and the table's syntax. `os_cmd_args()` reads `c.rest` against the command's template with OS_ReadArgs's rules, and a fault in the arguments is reported as the command's syntax error.

### `os_command`

**Definition**

```
struct os_command {
    const char *name, *section, *syntax, *help;
    char origin;
    unsigned flags;
    int (*fn)(os_cmd &);
    const char *args;
    const char *kinds;
};
```

**Fields**

| Field | Meaning |
|---|---|
| `name` | The command's name |
| `section` | Its group |
| `syntax` | What follows `Syntax: *` |
| `help` | One or more lines in plain words, the first a summary that stands alone |
| `origin` | `R` RISC OS's, `B` BOX's, `L` ROSLIN's own |
| `flags` | The `OS_CMD_` bits of `libriscos/riscos_os.h` |
| `fn` | The function that obeys it |
| `args` | Its template in OS_ReadArgs's form, or `nullptr` if its text is read whole |
| `kinds` | The template with the kind of each argument added, or `""` for a command that takes no arguments |

**Use**

`os_command_find()` returns the table line that a word names, without regard to case. A word that ends with `.` names the first command in the table that starts with it, and `.` alone is `*Cat`.

### The readers of command text

`libriscos/cliparse.h` declares the readers of command text as pure C++ functions. Each one asks for variables through a `cl_lookup` callback, so that it can be tested without a desktop. They follow RISC OS 5.30, its documentation and its kernel's behaviour.

| Function | What it reads |
|---|---|
| `cl_gstrans()` | A string by GSTrans |
| `cl_expand_vars()` | `<Var>` and `<65>` only, leaving bar escapes unchanged |
| `cl_read_unsigned()` | A number, as OS_ReadUnsigned reads it |
| `cl_substitute()` | Parameters `%0` to `%9`, `%*n` and `%%` into a template |
| `cl_evaluate()`, `cl_value_shown()` | An expression, and its result as `*Eval` shows it |
| `cl_split_if()` | The condition, THEN part and ELSE part of `*If` |
| `cl_read_args()`, `cl_template_ok()` | Arguments against a template, and whether a template is well formed |
| `cl_take_redirection()` | The redirection braces in a line |
| `cl_obey_options()` | The options `-v`, `-c` and `-m` of `*Obey` |

## The commands

The commands are given in their groups, in the order of the table within each group.

### Help

### `*Help`

**Syntax**

`*Help [<command> | <letters>. | <group> | Commands]...`

**Use**

Describes the `*` commands.

With no word it says how to ask. With a command's name it gives the command's purpose and syntax; with letters and a dot, every command that starts with them; with a group's name, a line for each command of the group; with Commands, every command's name.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*Commands`

**Syntax**

`*Commands [-table]`

**Use**

Lists the `*` commands in their groups, as `*Help Commands` does.

With -table it prints the table itself for a tool: a line for each command, holding its name, group, origin, kind, syntax, help, template and the kinds of its arguments, parted by tabs.

This command is ROSLIN's own. An alias of the same name is obeyed in its place. Its arguments are read against the template `table/S`.

### Filing

### `*Cat`

**Syntax**

`*Cat [<directory>]`

**Use**

Lists the objects in a directory, with each one's access.

With no name it lists the current directory. "`*.`" is short for `*Cat`. A D before the access marks a directory.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `directory`.

### `*Ex`

**Syntax**

`*Ex [<directory>]`

**Use**

Lists a directory in full.

There is a line for each object, with its access, type, date and size.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `directory`.

### `*Info`

**Syntax**

`*Info <object>`

**Use**

Gives an object's access, type, date and size.

The name may have wildcards, for a line each.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `object/A`.

### `*FileInfo`

**Syntax**

`*FileInfo <object>`

**Use**

Gives an object's access, type, date and size, as `*Info` does.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `object/A`.

### `*Dir`

**Syntax**

`*Dir [<directory>]`

**Use**

Makes a directory the current one.

With no name it goes to Home. The current directory is where a name with no directory is looked for. It belongs to the task that gave the command: each task window has its own.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `directory`.

### `*Up`

**Syntax**

`*Up [<levels>]`

**Use**

Goes up to the parent of the current directory.

With a number it goes up that many levels.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `levels`.

### `*Back`

**Syntax**

`*Back`

**Use**

Returns to the directory that was current before.

It undoes the last `*Dir`, `*Up` or `*Back`.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*CDir`

**Syntax**

`*CDir <directory>`

**Use**

Makes a new directory.

It is no error if the directory is there already.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `directory/A,entries`.

### `*Copy`

**Syntax**

`*Copy <source> <destination> [<options>]`

**Use**

Copies a file, a directory, or all that match wildcards.

The destination is the copy's own name; with wildcards in the source its last name is `*`, for each copy to keep its name, as in `*Copy Work.* Backup.*`. The options are letters, each turned off by ~ before it:

```
C  ask before each copy (at a task window's prompt)
D  delete the source afterwards: a move
F  write over a locked file
N  copy only what is newer than the file it replaces
R  copy directories, and all in them
V  say what was copied
```
Only V is on at the start; the variable Copy$Options holds your own choice.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*Rename`

**Syntax**

`*Rename <object> <new name>`

**Use**

Gives an object a new name.

The new name may be in another directory of the same disc, which moves it.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `object/A,newname/A`.

### `*Delete`

**Syntax**

`*Delete <object>`

**Use**

Deletes one file, or one empty directory.

A locked object is not deleted: `*Access` unlocks it. `*Wipe` deletes many.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `object/A`.

### `*Remove`

**Syntax**

`*Remove <object>`

**Use**

Deletes one object, with no error if it is not there.

Otherwise it is `*Delete`.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `object/A`.

### `*Wipe`

**Syntax**

`*Wipe <objects> [<options>]`

**Use**

Deletes every object that matches a name with wildcards.

The options are letters, each turned off by ~ before it:

```
C  ask before each one (at a task window's prompt)
F  delete locked objects too
R  delete directories, and all in them
V  say what was deleted
```
Only V is on at the start; the variable Wipe$Options holds your own choice. A link is removed and never followed, and a disc's root is never deleted.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*Access`

**Syntax**

`*Access <objects> [<access>]`

**Use**

Sets who may read and change an object.

The access is from L (locked against deletion), W (you may write) and R (you may read), then / and the W and R of everyone else: `*Access Notes LR/r`. With no access, nobody may read or write it.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `object/A,access`.

### `*SetType`

**Syntax**

`*SetType <filename> <file type>`

**Use**

Sets a file's type, given as a name (Text) or a number (FFF).

This command is RISC OS's. Its arguments are read against the template `file/A,type/A`.

### `*Stamp`

**Syntax**

`*Stamp <objects>`

**Use**

Sets an object's date to now.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `object/A`.

### `*Count`

**Syntax**

`*Count <objects> [<options>]`

**Use**

Counts files and adds up their sizes.

The options are R, to count what is in directories too, and V, to name each file.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*Free`

**Syntax**

`*Free [<disc>]`

**Use**

Shows how much room a disc has: free, used and in all.

With no name it is the disc of the current directory.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `disc`.

### `*HomeMerge`

**Syntax**

`*HomeMerge [status | look | merge | undo | bring <name>...]`

**Use**

Says what the last update did to ROSLIN's own files in Home, and puts them back.

`*HomeMerge look` says what a merge would do, and merge does it. `*HomeMerge undo` puts back what the last one changed. `*HomeMerge bring Documents.Samples.Examples` brings back files of ROSLIN's that were deleted. Your own files are never touched.

This command is ROSLIN's own. An alias of the same name is obeyed in its place.

### `*Type`

**Syntax**

`*Type [-file] <filename> [-tabexpand]`

**Use**

Shows a text file.

A control character is shown as a bar and a letter. With -tabexpand a tab is spaces to the next column of eight.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file/A,tabexpand/S`.

### `*List`

**Syntax**

`*List [-file] <filename> [-tabexpand]`

**Use**

Shows a text file with its lines numbered.

-tabexpand is as for `*Type`.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file/A,tabexpand/S`.

### `*Dump`

**Syntax**

`*Dump <filename> [<offset>]`

**Use**

Shows a file's bytes in hexadecimal and as characters.

With an offset it starts there.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file/A,offset,start`.

### `*Print`

**Syntax**

`*Print <filename>`

**Use**

Sends a file's bytes to the screen as they are.

Control characters are sent too; `*Type` shows them as bars and letters.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file/A`.

### `*Create`

**Syntax**

`*Create <filename> [<length> [<exec address> [<load address>]]]`

**Use**

Makes a file of a given length, filled with zeros.

The numbers are hexadecimal. With no addresses the file is Data; a load address of the form FFFtttxx gives it the type ttt.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file/A,length,exec,load`.

### `*Build`

**Syntax**

`*Build <filename>`

**Use**

Makes a text file from the lines typed after it.

The lines end with the input: Ctrl-D at a task window, or the end of a file given by { < file }. Each line is GSTransed, so |M and <65> may be typed.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file/A`.

### `*Append`

**Syntax**

`*Append <filename>`

**Use**

Adds the lines typed after it to the end of a file, as `*Build` makes one.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file/A`.

### `*Close`

**Syntax**

`*Close`

**Use**

Closes the files this program has open.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*Shut`

**Syntax**

`*Shut`

**Use**

Closes the files this program has open.

On RISC OS it closes every file on every filing system; here a program's files are its own.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*ShutDown`

**Syntax**

`*ShutDown`

**Use**

Closes the files this program has open.

On RISC OS it also logs off file servers and parks discs. Here discs are the mount service's, and the machine is shut down from the Task Manager: this command switches nothing off.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### Variables

### `*Set`

**Syntax**

`*Set <varname> <value>`

**Use**

Gives a system variable a value.

The value is GSTransed now: each \<Name> in it is replaced by that variable's value, <65> by the character of that code, |M by a control character, and |< by a < (so a \<Name> after a bar is kept for later). A value that starts with a double quote runs to the closing quote, which keeps spaces at its start.

This command is RISC OS's.

### `*SetMacro`

**Syntax**

`*SetMacro <varname> <value>`

**Use**

Gives a system variable a value worked out at each reading.

Each \<Name> in it is replaced when the variable is read, not now.

This command is RISC OS's.

### `*SetEval`

**Syntax**

`*SetEval <varname> <expression>`

**Use**

Gives a system variable the result of an expression.

`*Help Eval` says what an expression may hold.

This command is RISC OS's.

### `*Unset`

**Syntax**

`*Unset <varname>`

**Use**

Removes a system variable, or all that match wildcards.

This command is RISC OS's. Its arguments are read against the template `varname/A`.

### `*Show`

**Syntax**

`*Show [<varname>]`

**Use**

Shows system variables and their values.

With no name it shows them all; the name may have wildcards: `*Show` `Alias$*` .

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `varname`.

### `*Echo`

**Syntax**

`*Echo <text>`

**Use**

Prints its text.

The text is GSTransed: each \<Name> is replaced by that variable's value, <65> by the character of that code, and |M by a control character (|? delete, |! the top bit, || a bar, |< a <). `*Echo` ? prints a question mark.

This command is RISC OS's.

### `*Eval`

**Syntax**

`*Eval <expression>`

**Use**

Works out an expression and prints the result.

An expression holds numbers (decimal, or hexadecimal after &) and strings in double quotes, with + - `*` / MOD, the comparisons = <> < > <= >=, the shifts << >> >>>, AND OR EOR NOT, STR VAL LEN, LEFT and RIGHT, and brackets. The words are in capitals. A \<Name> in a string is replaced by the variable's value; outside one, by its text before the expression is read. Numbers are of 32 bits. Two strings compare as strings; a string beside a number is read as a number.

This command is RISC OS's.

### `*Key`

**Syntax**

`*Key <keynumber> [<value>]`

**Use**

Sets the text a function key types.

It is kept in Key$\<number>, for the programs that read those variables. The text is GSTransed, so |M is Return.

This command is RISC OS's.

### `*FX`

**Syntax**

`*FX <a> [[,] <x> [[,] <y>]]`

**Use**

Calls OS_Byte with the numbers given.

Only the OS_Bytes that libriscos answers do anything: the others change nothing and are no error.

This command is RISC OS's.

### Command files

### `*Obey`

**Syntax**

`*Obey [-v] [-c] [<filename> [<parameters>]]`

**Use**

Obeys a file of `*` commands, one a line.

%0 to %9 in the file are the parameters, and `%*0` all of them from the first on. Obey$Dir is the file's directory while it runs. The first error stops the file. With -v each line is shown before it is obeyed, after "Obey: ". -c is accepted (on RISC OS it reads the file into memory first, which is always done here). With no file, the Obey files being obeyed end at this line.

This command is RISC OS's.

### `*If`

**Syntax**

`*If <expression> Then <command> [Else <command>]`

**Use**

Obeys one command or the other, by an expression.

As in `*If "<Var>" = "" Then Set Var 1`. The expression is `*Eval`'s (`*Help Eval`), and must come to a number: 0 is false, anything else true. A comparison gives -1 or 0, so comparisons are joined with AND and OR.

This command is RISC OS's.

### `*IfThere`

**Syntax**

`*IfThere <object> Then <command> [Else <command>]`

**Use**

Obeys one command if an object exists, the other if not.

This command is BOX's.

### `*Do`

**Syntax**

`*Do <command>`

**Use**

Replaces each \<Name> in a command, then obeys it.

This command is BOX's.

### `*X`

**Syntax**

`*X <command>`

**Use**

Obeys a command and carries on if it fails.

The error's text is left in the variable X$Error, unless that is set already: the first error is the one kept.

This command is BOX's.

### `*Error`

**Syntax**

`*Error [<number>] <text>`

**Use**

Raises an error with the text given: it stops an Obey file.

The text is GSTransed, as `*Set's` value is.

This command is RISC OS's.

### `*Time`

**Syntax**

`*Time`

**Use**

Prints the day, the date and the time.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### `*Spool`

**Syntax**

`*Spool [<filename>]`

**Use**

Copies what is printed from now on into a file, as well as showing it.

`*Spool` with no name ends the copying. It is this task's output that is copied, and that of the programs it runs and waits for. For one command, { > file } after it sends its output to a file and does not show it.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file`.

### `*SpoolOn`

**Syntax**

`*SpoolOn [<filename>]`

**Use**

As `*Spool`, but what is printed is added to the end of the file.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `file`.

### `*Repeat`

**Syntax**

`*Repeat <command> <directory> [-directories] [-applications] [-files] [-type <file type>] [<tail>] [-tasks] [-verbose] [-continue]`

**Use**

Obeys a command for each object in a directory.

The object's name follows the command, and the tail follows the name. With none of -directories, -applications, -files and -type, every file and directory is taken. -tasks starts each as a task of its own; -verbose shows each command; -continue carries on after an error, which is kept in X$Error. The objects are taken in the order of their names.

This command is RISC OS's. An alias of the same name is obeyed in its place. Its arguments are read against the template `command/A,directory/A,directories/S,applications/S,files/S,type/K,tail,tasks/S,verbose/S,sort/S,continue=stb/S,progress/K`.

### Running programs

### `*Run`

**Syntax**

`*Run <filename> [<parameters>]`

**Use**

Runs a file by its type.

An application is started, an Obey file obeyed, a program run, a document opened in the application that reads it. A name with no directory is looked for in each directory of Run$Path. A name alone, with no command, is run too.

This command is RISC OS's.

### `*Load`

**Syntax**

`*Load <filename> [<load address>]`

**Use**

Loads a file by its type's load action (Alias$@LoadType_xxx).

This command is RISC OS's. Its arguments are read against the template `file/A,address`.

### `*WimpTask`

**Syntax**

`*WimpTask <command>`

**Use**

Starts a command as a new task on the desktop.

This command is RISC OS's.

### `*TaskWindow`

**Syntax**

`*TaskWindow [<command>] [-name <task name>] [-quit] [-wimpslot <n>K] [-ctrl] [-display]`

**Use**

Opens a task window: a command line in a window.

It obeys the command, or else gives a `*` prompt. An editor that is running shows it; otherwise it has a window of its own.

This command is RISC OS's. Its arguments are read against the template `,wimpslot,name,display/S,quit/S,ctrl/S,task/K/E,txt/K/E,nice`.

### `*Quit`

**Syntax**

`*Quit`

**Use**

Ends the command line of a task window.

The window stays, to be read, until it is closed.

This command is RISC OS's.

### `*AemuExecute`

**Syntax**

`*AemuExecute <command>`

**Use**

Runs a command as 26-bit ARM code, under runarm26 (as Aemulor does on RISC OS 5).

This command is RISC OS's.

### The desktop

### `*Filer_OpenDir`

**Syntax**

`*Filer_OpenDir <directory>`

**Use**

Opens a directory's viewer on the desktop.

This command is RISC OS's. Its arguments are read against the template `directory/A`.

### `*Filer_CloseDir`

**Syntax**

`*Filer_CloseDir <directory>`

**Use**

Closes a directory's viewer, and those of directories in it.

This command is RISC OS's. Its arguments are read against the template `directory/A`.

### `*Filer_Run`

**Syntax**

`*Filer_Run <object>`

**Use**

Opens an object as a double-click on it in the filer does.

This command is RISC OS's. Its arguments are read against the template `object/A`.

### `*Filer_Boot`

**Syntax**

`*Filer_Boot <application>`

**Use**

Boots an application, as the filer does on first showing it.

Its !Boot is obeyed or, if it has none, its !Sprites are loaded.

This command is RISC OS's. Its arguments are read against the template `application/A`.

### `*IconSprites`

**Syntax**

`*IconSprites <filename>`

**Use**

Adds a file's sprites to the desktop's own.

The vector icons beside the file (its name and V) are added too.

This command is RISC OS's. Its arguments are read against the template `file/A`.

### `*WimpTheme`

**Syntax**

`*WimpTheme [<theme>[+<controls>]]`

**Use**

Sets the desktop's theme, or prints the one in use.

This command is BOX's. Its arguments are read against the template `theme`.

### `*MachineInfo`

**Syntax**

`*MachineInfo`

**Use**

Says what the machine is: model, processor, memory, kernel.

This command is BOX's. An alias of the same name is obeyed in its place.

### `*Pin`

**Syntax**

`*Pin <pathname> <x> <y>`

**Use**

`*Pin` adds a file, application or directory to the desktop pinboard.

On ROSLIN the pin goes in the pinboard's list, which it reads at its start, as RISC OS's boot pins before the desktop.

This command is RISC OS's. An alias of the same name is obeyed in its place.

### Printing

### `*Printers`

**Syntax**

`*Printers [search]`

**Use**

Lists the printers, numbered.

With search it looks on the network first.

This command is BOX's.

### `*PrintTo`

**Syntax**

`*PrintTo [<number> | file [<name>] | <address>]`

**Use**

Chooses where print jobs go.

A printer is given by its number in `*Printers` or by its address; or the jobs go to a file.

This command is BOX's.

### Music

### `*PlayABC`

**Syntax**

`*PlayABC <file> [-chip|-gm] [-loop]`

**Use**

Plays a tune written in ABC.

This command is BOX's. Its arguments are read against the template `file/A,chip/S,gm/S,loop/S`.

### `*PlayMIDI`

**Syntax**

`*PlayMIDI <file> [-chip|-gm] [-loop]`

**Use**

Plays a Standard MIDI File.

This command is BOX's. Its arguments are read against the template `file/A,chip/S,gm/S,loop/S`.

### `*MusicStop`

**Syntax**

`*MusicStop`

**Use**

Stops every tune; the notes die away.

This command is BOX's.

### `*MusicStatus`

**Syntax**

`*MusicStatus`

**Use**

Lists the tunes loaded and what each is doing.

This command is BOX's.

### `*MusicEngine`

**Syntax**

`*MusicEngine [chip|gm]`

**Use**

Chooses the engine that ABC tunes play on, or prints it.

This command is BOX's.

### `*SoundFont`

**Syntax**

`*SoundFont [<file>]`

**Use**

Reads a SoundFont for General MIDI, or prints the one in use.

This command is BOX's. Its arguments are read against the template `file`.

### `*MusicRender`

**Syntax**

`*MusicRender <tune> <WAV file> [-chip|-gm]`

**Use**

Plays a tune into a WAV file.

This command is BOX's. Its arguments are read against the template `tune/A,wav/A,chip/S,gm/S`.

### Building programs

### `*RosBas`

**Syntax**

`*RosBas <source> [-o <program>] [-L <directory>]... [--quirk <name>]... [--quirks all]`

**Use**

Compiles a BBC BASIC program into a program, with ROSBAS.

It needs ROSLIN's SDK.

This command is BOX's. An alias of the same name is obeyed in its place.

### `*RosBasRun`

**Syntax**

`*RosBasRun <source> [-o <image>] [-L <directory>]... [--quirk <name>]... [--no-run]`

**Use**

Compiles a BBC BASIC program with ROSBAS and runs it at once.

This command is BOX's. An alias of the same name is obeyed in its place.

### `*Mojo`

**Syntax**

`*Mojo <source> [-o <program>]`

**Use**

Compiles a Mojo program, as !Code builds one.

This command is BOX's. An alias of the same name is obeyed in its place.

### `*CC`

**Syntax**

`*CC [<options>] <source>... [-o <program>]`

**Use**

Compiles and links a C program with the SDK's clang, as !Code builds one.

c.hello or hello/c makes hello beside the c directory; a source named another way needs -o. Names are RISC OS's or Linux's. A source that includes ROSLIN's headers is linked with ROSLIN's libraries, a desktop program; --desktop says so outright. -c makes objects only. Other options are clang's.

This command is BOX's. An alias of the same name is obeyed in its place.

### `*C++`

**Syntax**

`*C++ [<options>] <source>... [-o <program>]`

**Use**

Compiles and links a C++ program with the SDK's clang++, as !Code builds one.

c++.hello or hello/cpp makes hello (cc, cpp and cxx name C++ too); otherwise it is `*CC`. `*CXX` is the same command.

This command is ROSLIN's own. An alias of the same name is obeyed in its place.

### `*CXX`

**Syntax**

`*CXX [<options>] <source>... [-o <program>]`

**Use**

Compiles and links a C++ program: `*C++` by another name.

This command is ROSLIN's own. An alias of the same name is obeyed in its place.

### `*Make`

**Syntax**

`*Make [<options>] [<variable>=<value>]... [<target>]...`

**Use**

Builds a project by its Makefile, with the SDK's make.

It works in the current directory, or -C's; -f names another makefile. A recipe's cc, clang++, make, git, mojo and rosbas are the SDK's.

This command is BOX's. An alias of the same name is obeyed in its place.

### `*Git`

**Syntax**

`*Git [-C <directory>] <command> [<options>]`

**Use**

Runs git, the one !Code uses, in the current directory or -C's.

Paths in its commands are the repository's, as git names them.

This command is BOX's.

### `*Project`

**Syntax**

`*Project [list | new <type> <name> | where <type> <name>]`

**Use**

Makes a new project from a template, in Home.projects.\<language>.\<name>.

`*Project` list gives the types, one line each; `*Project` new c-cli hello makes Home.projects.c.hello. !Code's New project... does the same.

This command is ROSLIN's own. An alias of the same name is obeyed in its place.

### `*RunScrap`

**Syntax**

`*RunScrap <program> [<arguments>]`

**Use**

Runs a program and removes its file when it has ended.

It is for an image compiled only to be run once.

This command is ROSLIN's own. An alias of the same name is obeyed in its place.

### Scripting

### `*Tcl`

**Syntax**

`*Tcl [<script> [<arguments>]]`

**Use**

Runs a Tcl script, or with no script gives Tcl's prompt, ROSLIN's shell.

At the prompt a `*` command works as it is typed, its output can be taken as a value (star), and Tcl's own commands are Tcl's.

Tcl is !Tcl's program.

This command is BOX's. An alias of the same name is obeyed in its place.

### `*Workflow`

**Syntax**

`*Workflow run|test|record|describe <file> [<name>=<file>...] [-from <stage>] [-work <directory>]`

**Use**

Runs a workflow: its stages in turn, its inputs and outputs given as name=file.

test runs its own tests; describe prints what it takes, makes and does. -from takes a run up again at a stage, with the files the earlier stages made in -work.

record \<file> \<stop> hears what is done in the ROSAPPS applications until the file \<stop> is made, and prints it as stages.

This command is BOX's. An alias of the same name is obeyed in its place.

### Services and the firewall

### `*Services`

**Syntax**

`*Services`

**Use**

Lists the services, their states and their ports.

This command is ROSLIN's own.

### `*ServiceStart`

**Syntax**

`*ServiceStart <name>`

**Use**

Starts a service.

This command is ROSLIN's own. Its arguments are read against the template `name/A`.

### `*ServiceStop`

**Syntax**

`*ServiceStop <name>`

**Use**

Stops a service. It is not started again until it is asked to be.

This command is ROSLIN's own. Its arguments are read against the template `name/A`.

### `*ServiceRestart`

**Syntax**

`*ServiceRestart <name>`

**Use**

Stops a service and starts it again.

This command is ROSLIN's own. Its arguments are read against the template `name/A`.

### `*ServiceLog`

**Syntax**

`*ServiceLog <name> [<lines>]`

**Use**

Prints the last lines of a service's log (20).

This command is ROSLIN's own. Its arguments are read against the template `name/A,lines`.

### `*Firewall`

**Syntax**

`*Firewall`

**Use**

Lists the ports the firewall has open, and why, and the connections it refused lately.

This command is ROSLIN's own.

### `*FirewallOpen`

**Syntax**

`*FirewallOpen tcp|udp <port> network|anywhere`

**Use**

Opens a port in the firewall by hand, for a program that is not a service.

This command is ROSLIN's own. Its arguments are read against the template `protocol/A,port/A,scope/A`.

### `*FirewallClose`

**Syntax**

`*FirewallClose tcp|udp <port>`

**Use**

Closes a port that was opened by hand.

This command is ROSLIN's own. Its arguments are read against the template `protocol/A,port/A`.

### Commands that are refused

### `*Exec`

**Syntax**

`*Exec [<filename>]`

**Use**

On RISC OS, takes what would be typed from a file.

There is no one stream of typed characters here to feed: `*Obey` obeys a file of commands, and { < file } after a command gives that command its input from a file.

This command is RISC OS's. Its arguments are read against the template `file`.

### `*Configure`

**Syntax**

`*Configure [<option> [<value>]]`

**Use**

On RISC OS, sets an option kept in the machine's CMOS memory.

There is no CMOS memory: the settings are the applications' (!Appearance, !Display, !Network, !Printers) and are kept in Choices.

This command is RISC OS's.

### `*Status`

**Syntax**

`*Status [<option>]`

**Use**

On RISC OS, shows the options kept in the machine's CMOS memory.

There is no CMOS memory: the settings are the applications' (!Appearance, !Display, !Network, !Printers) and are kept in Choices.

This command is RISC OS's.

### `*Desktop`

**Syntax**

`*Desktop [<command> | -File <filename>]`

**Use**

On RISC OS, starts the desktop from the command line.

The desktop is always running, and there is no command line outside it.

This command is RISC OS's.

### `*Backdrop`

**Syntax**

`*Backdrop [-Centre | -Tile | -Scale] [<filename>]`

**Use**

On RISC OS, puts a picture on the desktop's backdrop.

!Appearance sets the backdrop's colour, tile and picture, and keeps the choice.

This command is RISC OS's. Its arguments are read against the template `file,centre=c/S,tile=t/S,scale=s/S`.

### Commands that are accepted and ignored

### `*WimpSlot`

**Syntax**

`*WimpSlot [-min] <n>K [-max <n>K]`

**Use**

On RISC OS, sets the memory an application starts with.

A program here has the memory it asks Linux for.

This command is RISC OS's. Its arguments are read against the template `min,max/K,next/K`.

### `*WimpMode`

**Syntax**

`*WimpMode <mode>`

**Use**

On RISC OS, sets the desktop's screen mode.

Here !Display sets it.

This command is RISC OS's. Its arguments are read against the template `mode/A`.

### `*RMEnsure`

**Syntax**

`*RMEnsure <module> <version> [<command>]`

**Use**

On RISC OS, checks that a module is loaded.

ROSLIN's own programs have no modules, but a module ROSLIN answers itself has RISC OS 5.30's version: asked for a newer one, the command is obeyed.

A RISC OS program under runarm32 has modules, and there the command is obeyed.

This command is RISC OS's.

### `*RMLoad`

**Syntax**

`*RMLoad <filename>`

**Use**

On RISC OS, loads a module.

Under runarm32, which runs 32-bit RISC OS programs, the command is obeyed.

This command is RISC OS's.

### `*RMRun`

**Syntax**

`*RMRun <filename>`

**Use**

On RISC OS, loads a module and runs it.

Under runarm32, which runs 32-bit RISC OS programs, the command is obeyed.

This command is RISC OS's.

### `*AddApp`

**Syntax**

`*AddApp <application>`

**Use**

On RISC OS, puts an application in the Apps directory of the icon bar.

Here the applications of Apps are those in the system's Apps directory.

This command is RISC OS's. Its arguments are read against the template `application/A`.

### `*Opt`

**Syntax**

`*Opt [<x> [[,] <y>]]`

**Use**

On RISC OS, sets a filing system's options: `*Opt 4,2` makes a disc run its !Boot when the machine starts.

The machine starts the desktop, and there is no boot option.

This command is RISC OS's.

### `*ChangeDynamicArea`

**Syntax**

`*ChangeDynamicArea [-FontSize <n>K] [-SpriteSize <n>K] [-RamFsSize <n>K]`

**Use**

On RISC OS, sets the memory kept for fonts, the system's sprites and the RAM disc.

Here memory is Linux's to give.

This command is RISC OS's. Its arguments are read against the template `FontSize/K,SpriteSize/K,RamFSSize/K,RMASize/K,ScreenSize/K`.

### `*RMKill`

**Syntax**

`*RMKill <module>`

**Use**

On RISC OS, removes a module.

Under runarm32, which runs 32-bit RISC OS programs, the command is obeyed.

This command is RISC OS's. Its arguments are read against the template `module/A`.

### `*RMReInit`

**Syntax**

`*RMReInit <module>`

**Use**

On RISC OS, starts a module afresh.

This command is RISC OS's.

### `*RMInsert`

**Syntax**

`*RMInsert <module> [<ROM section>]`

**Use**

On RISC OS, puts back a module that was unplugged.

This command is RISC OS's.

### `*RMFaster`

**Syntax**

`*RMFaster <module>`

**Use**

On RISC OS, copies a module from ROM to memory.

This command is RISC OS's. Its arguments are read against the template `module/A`.

### `*RMTidy`

**Syntax**

`*RMTidy`

**Use**

On RISC OS, packs the modules' memory.

Under runarm32 the command is obeyed.

This command is RISC OS's.

### `*RMClear`

**Syntax**

`*RMClear`

**Use**

On RISC OS, removes every module that is not in ROM.

Under runarm32 the command is obeyed.

This command is RISC OS's.

### `*Unplug`

**Syntax**

`*Unplug [<module>]`

**Use**

On RISC OS, stops a ROM module from starting.

This command is RISC OS's.

## Application notes

### Running a command from C

A ROSLIN program obeys a command with `os_cli()`. A program written for RISC OS uses OS_CLI or `_kernel_oscli()`, which reach the same call. The command's output is sent to the program's standard output, which is a task window if the program runs in one.

```
char err[256];
if (os_cli("CDir <MyApp$Dir>.Cache", err, sizeof err) != 0)
    report(err);
```

### Capturing a command's output

Redirection works in every caller:

```
*Ex Documents { > <Wimp$ScrapDir>.list }
```

### Setting a run action in a !Boot file

An application's `!Boot` gives its file type a name and a run action, as on RISC OS:

```
Set File$Type_123 Example
Set Alias$@RunType_123 Run <Example$Dir>.!Run %%*0
```

The Obey file's own parameters are filled in first, and `%%` becomes `%`, so the variable's value contains `%*0`, which is filled in when a file of the type is run.
