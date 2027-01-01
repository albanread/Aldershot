# RISC OS applications

## Introduction and Overview

ROSLIN carries six classic RISC OS desktop applications in its `Apps` directory: Edit, a text editor; Draw, a vector drawing editor; Paint, a sprite painter; StrongED, a programmer's editor; PipeDream, a spreadsheet and word processor; and ChangeFSI, an image converter. Except for Paint, their program code is not among ROSLIN's own sources, but is staged at build time from source trees outside them, with asserted edits. Paint is ROSLIN's own fork of RISC OS's, kept in `apps/paint/src`. Each is compiled into a 32-bit-clean process, except ChangeFSI, which is a BBC BASIC program, run by `!BASIC`'s engine.

This chapter describes the environment these programs get on ROSLIN, the variables and file types they use, and what each does differently from RISC OS. It is also a guide to the environment that any RISC OS program ported in the same way gets. The library they are built on is described in the chapter *RISC_OSLib and RISC OS C programs*, and programs that exist only as ARM code are described in the chapter *Running ARM32 code*.

## Technical details

### The applications

| Application | Program | Built from |
|---|---|---|
| `!Edit` | A static Linux ELF, `!RunImage` | RISC OS's C sources, with `rlib.a` |
| `!Draw` | A static Linux ELF | RISC OS's C sources, with `rlib.a` |
| `!Paint` | A static Linux ELF | ROSLIN's fork of RISC OS's C sources, with `rlib.a`; its one assembler routine in BOX's C |
| `!StrongED` | A static Linux ELF | BOX's C port of StrongED 4.70a22, with its own Wimp layer |
| `!PipeDream` | A static Linux ELF | BOX's C port of PipeDream 4.63, with `rlib.a` |
| `!ChangeFSI` | `!BASIC`'s engine | RISC OS's ChangeFSI 1.70 with BOX's patches, and BOX's CFSI module in C |

Each runs as one Wimp task in its own Linux process. Their SWIs are passed to libriscos's register layer, which converts them into typed calls to wimpd.

### The environment a RISC OS program gets

| Aspect | On ROSLIN |
|---|---|
| Addresses | Every address below 2 GB: a 1 GB heap at `0x20000000` and a 16 MB stack at `0x10000000` |
| Start | `lowmem.c`'s `main()` copies the arguments low, maps the stack and runs the program's `main()`, renamed `ro_main()`, on a thread with that stack |
| SWIs | The SWIs libriscos answers; any other gives error &1E6 "SWI &xxx not known", and without the X bit goes to the program's error handler |
| Modules | None to ensure, so the `!Run` files omit `RMEnsure` and `WimpSlot` |
| File names | Linux files reached through HostFS; a file on the Home disc is `HostFS::Home.$.<path>`, any other `HostFS::Host.$.<path>` |
| Faults | `lowmem.c` writes `lowmem: signal N at pc ..., address ... (from ...)` to standard error and makes the fault the program's last error, such as "Internal error: abort on data transfer"; the program's own handler then reports it |
| Escape | ROSLIN has no escape condition, so Escape reaches each application as an ordinary key |
| Signals | SIGTERM and similar signals keep Linux's action, so a program ends on SIGTERM even while its own error box is open |
| Printing | Through the PDriver SWIs, or as text to `printer:`, which libriscos prints |
| The Mac | These programs do not run there, because macOS maps nothing below 4 GB |

### Starting an application

1. The Filer obeys the application's `!Boot` when it first shows it. The boot sets `<App>$BootDir` or `<App>$Dir`, loads the icons with `IconSprites`, and claims file types by setting `Alias$@RunType_xxx`.
2. A double-click, or a run by type, obeys `!Run`, which sets the application's variables and runs `Run <App$Dir>.!RunImage %*0`.
3. The program starts as a 32-bit-clean process.
4. StrongED and PipeDream pass their arguments through `sh_roslin_args()`, so that a file run by type arrives as a RISC OS name: each argument that starts with `/` is replaced by its canonical RISC OS name, a `.` in a Linux name becomes `/`, and the `,xxx` suffix is dropped.
5. The program registers as a task and puts its icon on the icon bar.

When a file is double-clicked and the application is already running, the Filer first broadcasts Message_DataOpen, and the application claims the file.

### File types claimed

| Type | Name | Application | Run command |
|---|---|---|---|
| &FFF | Text | Edit | `Run <Edit$BootDir>.!Run %*0` |
| &AFF | DrawFile | Draw | `Run <Draw$BootDir>.!Run %*0` |
| &FF9 | Sprite | Paint | `Run <Paint$BootDir>.!Run %*0` |
| &DDE | PDream | PipeDream | `Run <PipeDream$Dir>.!Run %*0`, and `-Print` for `Alias$@PrintType_DDE` |
| &A77 | PDChart | PipeDream | `Run <PipeDream$Dir>.!Run %*0` |
| &D21 | PDCmdFil | PipeDream | `Run <PipeDream$Dir>.!Run -Command %*0` |
| &DFE, &F0D | CSV, TSV | PipeDream | Names only, set when unset |
| &FF0 | TIFF | ChangeFSI | `Run <Obey$Dir>.!Run %*0` |
| &C85 | JPEG | ChangeFSI | `Run <Obey$Dir>.!Run %*0` |

StrongED claims its types through its own `StartUp.ClaimFiles` Obey file.

### Edit

Edit's BASIC mode loads and saves files of type &FFB with BBC BASIC's own tokeniser (see the chapter *RISC_OSLib and RISC OS C programs*). The output is identical to that of RISC OS 5.30's Edit. If the BASIC ROM image cannot be mapped, Edit reports "BASIC mode is not available".

### Draw and Paint

Draw and Paint answer Acorn OLE for other programs themselves, through `rlib/olesrv.h`, so a ROSAPPS document can have a drawing or a sprite edited in them. Paint's sort by name and by size works through OS_HeapSort and `flex_reanchor()`.

Both keep a copy of work that has not been saved, and offer it when they are next started after an end that was not asked for (`docs/UNSAVED.md`).

### StrongED

When F1 is pressed StrongED broadcasts Help_Word (&43B00) with the word at the caret. If StrongHelp does not answer, StrongED runs `Run <var>.!Run -lookup <word>`, where `<var>` is `StrongHelp$Dir` or else `StrongHelp$BootDir`. With neither set, it reports "StrongHelp is not available: it has not been seen by the Filer." The modes' `HelpPath` lines place ROSLIN's manuals (`SWIs`, `BASICKeys`, `StarCmds`, `RosBas`) before RISC OS's.

The build adds these entries to StrongED's modes:

| Mode | Entry | Command |
|---|---|---|
| BASIC | Run in GraphTask | `SetTmp() SaveRun("Run <GraphTask$Dir>.!Run -cmd BASIC -quit <StrongED$Tmp_FileName>")` |
| BASIC | Compile and run in GraphTask | Runs the tool `RosBasGT` in a task window: `*RosBasRun` compiles, and GraphTask runs the image |
| Mojo | Compile and run in GraphTask | Runs the tool `MojoGT` in a task window: `*Mojo` compiles, and GraphTask runs the image |

The BASIC and Mojo modes have Run permission in `ModeLock` without asking.

When StrongED prints as text it follows RISC OS's printer protocol: it sends Message_PrintSave (&80142) as a recorded message, and if a printer manager such as `!Printers` answers with Message_DataSaveAck the normal save follows. If the message returns unanswered, the held pages are written to `printer:`.

StrongED's scrap directory is `Wimp$ScrapDir` when set, otherwise `/tmp`. Its Dump mode cannot read other programs' memory, since each task is its own process.

### PipeDream

PipeDream on RISC OS keeps its heaps in dynamic areas and in a flex heap. On ROSLIN its allocator is the C library's, no dynamic area is made, and flex is ROSLIN's, in which each block is a separate allocation that moves only when it is itself resized. `PipeDream$UserPath`, when set, is placed before `PipeDream$Path`. `Choices$Write` is set to `<PipeDream$Dir>.uChoices` only when it is unset. The mouse wheel scrolls 3 rows per notch.

### ChangeFSI

RISC OS's ChangeFSI assembles its pixel loops as ARM code while it runs, and loads ARM code files to read JPEG and PNG. On ROSLIN, BOX's module CFSI in C provides the same routines as native entries that the BASIC program reaches with `CALL`, and its JPEG and PNG readers use libjpeg-turbo and libpng.

`!Run` obeys `Run <BASIC$Dir>.!RunImage -run <ChangeFSI$Dir>.ChangeFSI -wimp %*0`, and the engine runs the program with no BASIC window. The engine adds the CFSI, ZLib and CompressPNG modules. A conversion made from the desktop is written in the screen's mode, 32 bits per pixel at 90 dpi (mode word &301680B5). ChangeFSI cannot write JPEG, because the engine's CompressJPEG SWIs report the module as absent.

## The commands and variables

### `*ChangeFSI`

**Syntax**

```
*ChangeFSI <arguments>
```

**Use**

Runs the converter from the command line, with the arguments RISC OS's ChangeFSI takes. `!ChangeFSI`'s `!Run` sets `Alias$ChangeFSI`.

**Example**

```
*ChangeFSI Photo cli-photo 28
```

### `Wimp$ScrapDir`

**Value**

A directory for data transfer files.

**Use**

Draw's and Paint's `!Run` set it to `/tmp` when it is unset. Edit's `!Run` does not set it.

### `Draw$PrintFile`

**Value**

Where Draw prints.

**Use**

Draw's `!Run` sets it to `printer:` when it is unset.

### `Edit$Detokenise`

**Value**

`1`, and `Edit$Tokenise` likewise.

**Use**

Set by Edit's `!Run`. BASIC mode is off if either is -1.

The other variables the applications set:

| Application | Variables |
|---|---|
| Edit | `Edit$BootDir`, `Edit$Dir`, `Edit$Path`, `RISC_OSLibrary$Path` (`<Edit$Dir>.Library.`) |
| Draw | `Draw$BootDir`, `Draw$Dir`, `Draw$Path`, `RISC_OSLibrary$Path` |
| Paint | `Paint$BootDir`, `Paint$Dir`, `Paint$Path`, `RISC_OSLibrary$Path` |
| StrongED | `StrongED$Dir`, `StrongED$OSVsn` (`500`), `StrongED_Write$Path` (`<Choices$Write>.StrongED.`), `StrongED_Read$Path` (`<Choices$Write>.StrongED.,<StrongED$Dir>.Defaults.`; both are `<StrongED$Dir>.Defaults.` when `Choices$Write` is not set), `StrongED$UseDA` (`0`), `StrongED$ScrapDir`, `StrongEDRes$Dir`, `StrongEDRes$Path`, `StrongED$Tmp_FileName` |
| PipeDream | `PipeDream$Dir`, `$Help`, `$Version` (`4.63.00`), `$Web`, `$Title`, `$Description`, `$Publisher`, `$Path`, `$TemplatesPath`, `$UserPath` |
| ChangeFSI | `ChangeFSI$Dir`, `Alias$ChangeFSI`; it uses `BASIC$Dir` |

## Application notes

### Porting another RISC OS C program

A RISC OS C desktop program is ported as these were:

1. Stage its sources with asserted edits, so that a changed upstream file stops the build.
2. Build with RISC_OSLib's compiler flags, so that `char` is unsigned, the pointer fields RISC OS reads as words are 4 bytes, and the program's `main()` becomes `ro_main()`.
3. Link `lowmem.o`, and `rlib.a` if the program uses RISC_OSLib.
4. Write its `!Boot` and `!Run` without `RMEnsure` or `WimpSlot`.
5. Replace a heap kept in a dynamic area with the C library's allocator, and code that writes flex's headers.
6. Pass file names given on the command line through `ro_canonical_name()` if the program expects RISC OS names.

`!Code` builds a RISC_OSLib program with these flags when its source includes a RISC_OSLib header (see the chapter *Development tools*).

See also: M10 and K09 of ROSLINSPEC.
