# Star commands

RISC OS has a command line interpreter, which carries out `*` commands such as `*Cat` and `*Set`. A BASIC program issues these commands with a `*` line or with `OSCLI`, and you can type them at the `>` prompt. Inside the BASIC engine, the commands come from two places: the engine's own copy of the RISC OS modules below the desktop, and modules that connect the engine to ROSLIN. This chapter lists both, and describes in full the commands that ROSLIN adds.

## Giving a command

| From | How |
|---|---|
| The `>` prompt | Type `*` and the command: `*Cat` |
| A program, with a fixed command | A statement that starts with `*`: `*Cat` |
| A program, with a command built at run time | `OSCLI "Cat " + dir$` |
| An Obey file | A line containing the command, with or without `*` |

A command name is not case sensitive and may be abbreviated with a full stop, as `*Cat` may be written `*.`. `*Help` with a command's name describes it, and `*Help Commands` lists every command. `*Help` with a module's name, such as `*Help Synth`, lists the commands that module provides.

[OSCLI](../library/12-system.md#oscli) describes the statement, and [system variables and the environment](08-system-variables-and-environment.md) describes the variables that commands use.

## The commands of the engine's own modules

These commands belong to the RISC OS modules that the engine includes. They behave as on RISC OS 5, on the engine's own filing system and screen.

### System commands

| Command | What it does |
|---|---|
| `*Echo text` | Prints the text, with system variables in `<` `>` replaced by their values |
| `*Error [number] text` | Raises an error |
| `*Eval expression` | Prints the value of an expression |
| `*FX a [,x [,y]]` | Calls `OS_Byte` |
| `*Help [keyword]` | Prints help |
| `*IF expression THEN command [ELSE command]` | Carries out a command on a condition |
| `*Key n text` | Sets the text of a function key |
| `*Obey [-v] [-c] [file [parameters]]` | Carries out the commands in an Obey file |
| `*Set var value`, `*SetEval var expression`, `*SetMacro var value` | Set a system variable |
| `*Show [pattern]` | Prints system variables |
| `*Unset var` | Removes a system variable |
| `*Status [keyword]`, `*Configure [keyword [value]]` | Show and set configuration |
| `*Time` | Prints the date and time |
| `*WimpSlot [-min size] [-max size] [-next size]` | Sets the memory for the task. Sizes take `K`, `M` or `G`. |
| `*BasicAsmCPU [X64\|A64\|ARM]` | Chooses what the inline assembler assembles, as [the inline assembler](../language/11-inline-assembler.md#basicasmcpu) describes |
| `*Modules`, `*ROMModules`, `*NModules` | List the modules in the engine. `*NModules` also marks each module as native code or as ARM code. |
| `*RMLoad`, `*RMRun`, `*RMKill`, `*RMReInit`, `*RMClear`, `*RMTidy` | Load, start, remove and restart modules |
| `*Opt [x [, y]]` | Sets filing system options |
| `*TV [position [, interlace]]` | Sets the display's vertical position and interlace, as on RISC OS |
| `*ARMPrefer [title [on\|off]]`, `*ARMStats` | Send calls of a module to its ARM copy, and count them, for testing |
| `*RMEnsure title version [command]` | Carries out the command if the module is missing or older |
| `*SWITrace [n]`, `*SWIStats [-all\|-reset]` | Trace and count SWI calls, for testing |

### Files and directories

The filing system commands work on the engine's HostFS discs, as [files and RISC OS names](03-files-and-names.md) describes.

| Command | What it does |
|---|---|
| `*Cat [dir]`, `*Ex [dir]`, `*Info objects`, `*FileInfo objects` | List directories and files |
| `*LCat [dir]`, `*LEx [dir]` | List a directory of the library |
| `*Dir [dir]`, `*Up`, `*Back`, `*URD`, `*Lib`, `*NoDir`, `*NoLib`, `*NoURD` | Set and clear the current and library directories |
| `*CDir dir` | Creates a directory |
| `*Copy from to [options]` | Copies files |
| `*Rename from to` | Renames a file |
| `*Delete name`, `*Remove name`, `*Wipe pattern [options]` | Delete files |
| `*Access name attributes` | Sets a file's access, such as `WR/R` |
| `*SetType name type`, `*Stamp name` | Set a file's type, or set its date to the current time |
| `*Count [dir]` | Counts files and their size |
| `*Type file`, `*List file`, `*Dump file` | Show a file as text, with line numbers, or in hexadecimal |
| `*Print file` | Sends a file's bytes to the screen unchanged |
| `*Load file [address]`, `*Save file start end` | Load and save memory |
| `*Create file [length]`, `*Build file`, `*Append file` | Create files |
| `*Spool [file]`, `*SpoolOn [file]`, `*Exec [file]` | Copy screen output to a file, or read keys from one |
| `*Close`, `*Shut`, `*ShutDown` | Close files |
| `*Run file`, `*file` | Run a file by its type |
| `*HostFS`, `*ResourceFS` | Select a filing system |
| `*Free`, `*Disc [name]`, `*Drive [n]` | Show free space and select discs |

### Sprites

| Command | What it does |
|---|---|
| `*SLoad file`, `*SMerge file`, `*SSave file` | Load, merge and save the sprite area |
| `*SList`, `*SInfo` | List the sprites and the area's use |
| `*SChoose name`, `*SGet name` | Choose a sprite, or copy the screen into one |
| `*SNew`, `*SDelete names`, `*SRename old new`, `*SCopy old new` | Manage sprites |
| `*SFlipX name`, `*SFlipY name` | Flip a sprite |
| `*ScreenSave file`, `*ScreenLoad file` | Save and load the screen as a sprite |

### Sound

| Command | What it does |
|---|---|
| `*Voices`, `*ChannelVoice c v` | List voices and attach them to channels |
| `*Volume n`, `*Speaker On\|Off`, `*Stereo c p`, `*SoundGain n` | Set the sound output |
| `*Sound c a p d`, `*Tempo n`, `*QSound ...` | Play and schedule notes |
| `*Tuning n`, `*Audio On\|Off` | Tune and enable the sound system |
| `*Quiet` | Silences every channel at once |
| `*Configure SoundDefault speaker volume voice` | Sets the configured defaults of sound channel 1: the speaker 0 or 1, the volume 0 to 7 and the voice 1 to 16 |

[Sound](../library/11-sound.md) describes these with BASIC's own sound statements.

### The interpreter

| Command | What it does |
|---|---|
| `*BASICVFP [options]` | Starts BASIC, as [running programs](../guide/03-running-programs.md#the-interpreters-command) describes |
| `*EDIT`, `*ARMBE` | Accepted for BASIC's `EDIT` command. In `!BASIC` they open nothing. |

## The commands ROSLIN adds

The engine adds three modules of commands that reach the rest of ROSLIN. Each passes its command to ROSLIN's own command layer, with any file name converted from the engine's form to a Linux path. Output from the command is written on BASIC's screen.

### Filer commands

#### *Filer_Run

```basic
*Filer_Run <object>
```

Opens an object as double-clicking it in the filer does. It runs a program, opens a document in its application, or opens a directory.

```basic
OSCLI "Filer_Run " + file$
```

See also: [*Filer_OpenDir](#filer_opendir), [*Filer_Boot](#filer_boot).

#### *Filer_OpenDir

```basic
*Filer_OpenDir <directory>
```

Opens a directory's viewer on the desktop.

See also: [*Filer_CloseDir](#filer_closedir).

#### *Filer_CloseDir

```basic
*Filer_CloseDir <directory>
```

Closes a directory's viewer, and those of the directories inside it.

See also: [*Filer_OpenDir](#filer_opendir).

#### *Filer_Boot

```basic
*Filer_Boot <application>
```

Boots an application as the filer does when it first shows it, by obeying its `!Boot` file, or by loading its `!Sprites` if it has no `!Boot`.

The four filer commands use the first word after the command as the object's name. A failure reports error &D6, `Not found`, or the command's own message.

See also: [*Filer_Run](#filer_run).

### Desktop and task commands

#### *TaskWindow

```basic
*TaskWindow [<command>] [-name <task name>] [-quit] [-wimpslot <n>K] [-ctrl] [-display]
```

Opens a task window, which is a command line in a desktop window. It carries out the command, or displays a `*` prompt. With `-quit`, the task window ends when the command ends.

```basic
*TaskWindow "BASIC -quit <MyApp$Dir>.Tool" -name Tool -quit
```

See also: [*WimpTask](#wimptask), [Running programs](../guide/03-running-programs.md).

#### *WimpTask

```basic
*WimpTask <command>
```

Starts a command as a new desktop task, which continues after the program that started it has ended.

See also: [*TaskWindow](#taskwindow).

#### *IconSprites

```basic
*IconSprites <filename>
```

Adds the sprites in a file to the desktop's own, for use as icons. Vector icons kept beside the file are added too.

See also: [*WimpTheme](#wimptheme).

#### *WimpTheme

```basic
*WimpTheme [<theme>[+<controls>]]
```

Sets the desktop's theme, or prints the one in use.

See also: [*IconSprites](#iconsprites).

#### *MachineInfo

```basic
*MachineInfo
```

Prints the machine's model, processor, memory and kernel.

See also: [OSCLI](../library/12-system.md#oscli).

### Printing commands

#### *Printers

```basic
*Printers [search]
```

Lists the printers, numbered. With `search`, it looks for printers on the network first.

See also: [*PrintTo](#printto).

#### *PrintTo

```basic
*PrintTo [<number> | file [<name>] | <address>]
```

Chooses where print jobs are sent: a printer by its number in `*Printers` or by its address, or a file.

See also: [*Printers](#printers).

### Building commands

#### *RosBas

```basic
*RosBas <source> [-o <program>] [-L <directory>]... [--quirk <name>]... [--quirks all]
```

Compiles a BBC BASIC program into a native program, as [compiling with ROSBAS](../guide/05-compiling-with-rosbas.md#rosbas) describes.

See also: [*RosBasRun](#rosbasrun), [Compiling with ROSBAS](../guide/05-compiling-with-rosbas.md).

#### *RosBasRun

```basic
*RosBasRun <source> [-o <image>] [-L <directory>]... [--quirk <name>]... [--no-run]
```

Compiles a BBC BASIC program and runs it immediately, as [compiling with ROSBAS](../guide/05-compiling-with-rosbas.md#rosbasrun) describes.

See also: [*RosBas](#rosbas), [Compiling with ROSBAS](../guide/05-compiling-with-rosbas.md).

#### *Mojo

```basic
*Mojo <source> [-o <program>]
```

Compiles a program written in Mojo, another of ROSLIN's languages. The `!Code` application must have been seen first.

See also: [*RosBas](#rosbas).

### Music commands

The music commands play tunes through ROSLIN's music service. [Music and the synthesiser](06-music-and-synth.md#music-commands) describes them:

| Command | What it does |
|---|---|
| `*PlayABC <file> [-chip\|-gm] [-loop]` | Plays a tune written in ABC notation |
| `*PlayMIDI <file> [-chip\|-gm] [-loop]` | Plays a Standard MIDI File |
| `*Say [<text>]` | Speaks the text aloud. Alone, it stops whatever is being spoken |
| `*MusicStop` | Stops every tune |
| `*MusicStatus` | Lists the tunes and what each is doing |
| `*MusicEngine [chip\|gm]` | Chooses the engine that ABC tunes play on, or prints it |
| `*SoundFont [<file>]` | Loads a SoundFont for General MIDI, or prints the one in use |
| `*MusicRender <tune> <WAV file> [-chip\|-gm]` | Plays a tune into a WAV file |

## Commands outside the engine

The engine has its own command line interpreter, so `*` commands in a BASIC program reach the engine's modules and the commands above. ROSLIN's other commands, those of its own command layer, are not all available. To issue one of them from BASIC, start it as a task with `*WimpTask`, or run it in a task window with `*TaskWindow`.

## See also

- [OSCLI](../library/12-system.md#oscli), for issuing commands from a program.
- [Files and RISC OS names](03-files-and-names.md), for the file names that commands take.
- [System variables and the environment](08-system-variables-and-environment.md), for `*Set` and `*Show`.
