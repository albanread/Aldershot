# M10 RISC OS's applications: Edit, Draw, Paint, StrongED, PipeDream, ChangeFSI

This component is the set of six classic RISC OS desktop applications that ROSLIN carries in its `Apps` directory. Edit is a text editor, Draw a vector drawing editor, Paint a sprite painter, StrongED a programmer's editor, PipeDream a spreadsheet and word processor, and ChangeFSI an image converter. The program code of all but Paint is not held in ROSLIN's own directory. Each is staged at build time from the source trees beside it and compiled into a [32-bit-clean process](../glossary.md#t). Paint is a fork: its sources, changed so that strokes follow the hand, are in `apps/paint/src` (`docs/PAINT.md`). ChangeFSI is the exception: it is a BBC BASIC program, run by the engine of `!BASIC`.

## 1. Purpose

This document specifies how ROSLIN builds, starts and serves these six applications, and what ROSLIN adds to the foreign code so that it runs as an ordinary Linux program. It covers these sources:

- `apps/edit/`, `apps/draw/`, `apps/paint/`, `apps/stronged/`, `apps/pipedream/` and `apps/changefsi/`: the applications' Obey files, StrongED's two mode tool files, Draw's `apps/draw/Keep.c` and PipeDream's glue file `apps/pipedream/pd_roslin.c`.
- `apps/stronghelp/roslin_args.c`, the command-line rewriting that StrongED and PipeDream share with StrongHelp.
- `apps/basic/cfsi_add.c`, which adds ChangeFSI's module to `!BASIC`'s engine, and `apps/basic/cfsi_jmem.c`, the memory manager that libjpeg-turbo needs for that module. The memory manager meets every request with `malloc()` and has no backing store.
- `tools/stronged-stage.py`, `tools/stronged-modes.py`, `tools/pipedream-stage.py`, `tools/pipedream-build.sh` and `tools/changefsi-stage.py`.
- The `Makefile` rules that build the six applications.
- The parts of `tests/rosappstest.cpp` and its `tests/rosappstest_*.inc` files that drive them.

Edit, Draw and Paint are built on RISC_OSLib, RISC OS's C application library. Its staging by `tools/rlib-stage.py`, its flex heap and Edit's BASIC tokeniser are specified in [RISC_OSLib and RISC OS's own C programs](../key/K09-risc-oslib.md). This document refers to that specification and does not repeat it.

The reader is assumed to know Linux and C. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md).

## 2. Context

Each application is an [application directory](../glossary.md#a): a directory whose name starts with `!`, holding a `!Boot` and a `!Run` [Obey file](../glossary.md#o), a `!Sprites,ff9` file of icons and the program. The [Filer](../key/K18-filer.md) obeys `!Boot` when it first shows the directory, and obeys `!Run` when the user double-clicks it or a file it claims.

Edit, Draw, Paint, StrongED and PipeDream are each a static, non-PIE Linux ELF named `!RunImage`. Each runs as one Wimp task in a Linux process of its own. Their SWIs (RISC OS system calls, see [SWI](../glossary.md#s)) go to the [register layer](../glossary.md#r) of libriscos, which turns them into the typed calls to [wimpd](../key/K01-wimpd.md). ChangeFSI has no program of its own. Its `!Run` starts `!BASIC`'s engine on the crunched BASIC file, and the engine carries ChangeFSI's module CFSI in C.

```mermaid
flowchart LR
    filer["Filer"] -->|"obeys !Boot, !Run"| apps["Edit, Draw, Paint, StrongED, PipeDream"]
    filer -->|"obeys !Run"| eng["!BASIC engine with CFSI"]
    eng -->|"runs"| cfsi["ChangeFSI BASIC"]
    apps -->|"SWIs"| reg["Register layer"]
    eng -->|"SYS bridge"| reg
    apps --- low["lowmem.c: below 2 GB"]
    apps -->|"links"| rlib["rlib.a: RISC_OSLib"]
    reg -->|"typed calls"| wimpd["wimpd"]
    se["StrongED"] -->|"mode Run"| gt["GraphTask, TaskWindow"]
    se -->|"F1"| sh["StrongHelp"]
```

Edit, Draw, Paint and PipeDream link `rlib.a`. StrongED does not link `rlib.a`. It has its own Wimp layer from BOX and is built with StrongHelp's compiler flags. [BOX](../glossary.md#b) is the sister project whose C ports of StrongED, PipeDream and ChangeFSI's module ROSLIN compiles.

### 2.1 What ROSLIN owns

ROSLIN's own directory holds only what makes the foreign code run on ROSLIN:

| Kind | Files |
|---|---|
| Obey files | `apps/<app>/!Boot,feb` and `apps/<app>/!Run,feb` for the six applications (ChangeFSI has only `!Run,feb`) |
| StrongED mode tools | `apps/stronged/modes/BASIC/RosBasGT,feb`, `apps/stronged/modes/Mojo/MojoGT,feb` |
| Glue code | `apps/draw/Keep.c` ([section 3.15](#315-the-copies-of-draws-and-paints-work)), `apps/pipedream/pd_roslin.c`, `apps/stronghelp/roslin_args.c`, `apps/basic/cfsi_add.c`, `apps/basic/cfsi_jmem.c` |
| Staging scripts | `tools/stronged-stage.py`, `tools/stronged-modes.py`, `tools/pipedream-stage.py`, `tools/pipedream-build.sh`, `tools/changefsi-stage.py`, and `tools/rlib-stage.py` for Edit and Draw |
| Paint's fork | `apps/paint/src`: RISC OS's sources with ROSLIN's changes, and ROSLIN's `Pixels`, `Canvas`, `Stroke` and `Keep` |

### 2.2 Where the foreign sources come from

The `Makefile` names each source tree by a variable. Each is read and never written. `ROSAPPS`, `RLIB_PRE`, `SH_PORTS`, `SE_APP`, `PD_PORT`, `PD_APP`, `CFSI_PORT` and `CFSI_SRC` are set with `?=`, so a `make` command line can override them. The resource variables `EDIT_RES`, `DRAW_RES`, `PAINT_RES`, `RLIB_RES` and `PAINT_ASM_C` are fixed.

| Variable | Default | Holds |
|---|---|---|
| `ROSAPPS` | `src/A7232ToolChain/rosgd/ports/rosapps`, from the top of the tree that holds ROSLIN's `src/ROSLIN` | The base from which the others are found |
| `RLIB_PRE` | `$(ROSAPPS)/../../build/capps/pre` | RISC OS's C sources of RISC_OSLib, Edit and Draw, as BOX prepared them for clang |
| `EDIT_RES`, `DRAW_RES`, `PAINT_RES` | `$(ROSAPPS)/../../../../riscos-src/BCM2835/RiscOS/Sources/Apps/{EditApp,Draw,Paint}/Resources` | Sprites, `Messages` and `Templates,fec` |
| `RLIB_RES` | `$(ROSAPPS)/../../../../riscos-src/BCM2835/RiscOS/Sources/Lib/RISC_OSLib/rlib/Resources` | RISC_OSLib's own `Messages` |
| `PAINT_ASM_C` | `$(ROSAPPS)/../paint/brushtrans.c` | Paint's one assembler routine, in BOX's C |
| `SH_PORTS` | `$(ROSAPPS)/..` | BOX's ports, including `stronged/` with `stronged.mk` and `mkapp.py` |
| `SE_APP` | `$(SH_PORTS)/../../../third_party/StrongED/app/StrongED/!StrongED` | StrongED 4.70a22's data files |
| `PD_PORT` | `$(SH_PORTS)/pipedream` | PipeDream 4.63's C, as BOX built it |
| `PD_APP` | `$(SH_PORTS)/../disc/Apps/!PipeDream` | BOX's `!PipeDream` resources |
| `CFSI_PORT` | `$(ROSAPPS)/../changefsi` | BOX's patches to ChangeFSI (`patches/`) and its CFSI module (`module/`) |
| `CFSI_SRC` | `$(ROSAPPS)/../../../../third_party/ChangeFSI` | RISC OS's ChangeFSI 1.70 |

## 3. Behaviour

### 3.1 Staging

Staging copies foreign sources into `out/gen/<name>` and applies textual edits to the copies. Every edit names the text it expects. A staging script stops the build when that text is not found exactly once, or the stated number of times. A staged file is written only when its bytes change, so that `make` rebuilds only what an edit touched.

The edits fall into three kinds:

- **Layout edits.** RISC OS's blocks are laid out with 4-byte pointers. The program itself is LP64, with 8-byte pointers. A pointer field of a block is therefore declared `__ptr32 __uptr`. This clang qualifier, enabled by `-fms-extensions`, makes the field 4 bytes wide: a pointer is stored truncated and loaded zero-extended. Every address in a 32-bit-clean process lies below 2 GB, so no address is lost. `_Static_assert`s on sizes and offsets check that each edited block keeps RISC OS's layout.
- **Width edits.** Some foreign code reads an `int`'s storage through a pointer, or assumes that a pointer is 4 bytes. These sites are edited to use the right type or `sizeof`.
- **Environment edits.** Some code depends on parts of RISC OS that ROSLIN does not have, such as dynamic areas, escape handlers or a debug reporter. These sites are edited to use what ROSLIN has.

### 3.2 Building Edit, Draw and Paint

1. `tools/rlib-stage.py` stages RISC_OSLib and Edit's and Draw's sources into `out/gen/rlib`, as [the RISC_OSLib specification](../key/K09-risc-oslib.md#8-behaviour) describes.
2. `out/<t>/rlib.a` is built from the staged library, the veneers and ROSLIN's `rlib/flex.c`, with `RLIB_CFLAGS`.
3. Each staged application `.c` file, and for Paint each in `apps/paint/src`, is compiled with `RLIB_CFLAGS`, `-Dmain=ro_main` and its own directory on the include path, into `out/<t>/!App/obj`.
4. For Paint, `brushtrans.c` is compiled as `brushtrans.o`. For Draw, `apps/draw/Keep.c` is compiled with the staged sources.
5. `libriscos/lowmem.c` is compiled with `-fno-PIE` into `obj/lowmem.o`.
6. `zig c++ -static -no-pie` links the objects with the Draw module objects (`out/<t>/drawmod`), the RISC OS C objects (`out/<t>/rosc`), the JPEG objects, `rlib.a`, `lib.a` and the Skia libraries into `!RunImage`. Draw and Paint also link `out/<t>/decl_keep.o`.
7. `!Run,feb` is copied from `apps/<app>`. `!Sprites,ff9`, `Messages` and `Templates,fec` are copied from RISC OS's resources. Draw and Paint also receive `Sprites,ff9`.
8. A separate rule copies RISC_OSLib's UK `Messages` to `Library/Messages`, where `RISC_OSLibrary$Path` finds it.
9. A further rule, made by the `Makefile`'s `riscos_boot` definition, copies `apps/<app>/!Boot,feb` into the application directory once `!RunImage` is built.

### 3.3 Building StrongED

1. `tools/stronged-stage.py` copies the files that `STRONGED_SRCS` in BOX's `stronged.mk` names, and all headers, into `out/gen/stronged`. It applies its `PATCHES`, each of which must be found exactly once, and its `BLOCKS`, each of which must be found the stated number of times. It deletes each `.c` and `.h` file in `out/gen/stronged` that is not among the files it stages, so that a file BOX's tree has dropped is not built.
2. Each staged `.c` file is compiled with StrongHelp's flags `SH_CFLAGS`, in which `StrongHelp` is replaced by `StrongED` and the StrongHelp staging directory by StrongED's.
3. `apps/stronghelp/roslin_args.c` and `libriscos/lowmem.c` are compiled.
4. The link takes the spelling objects (`out/<t>/spell`), `drawfile.o`, the Draw module, the RISC OS C objects, the JPEG objects, `lib.a`, roslin-lang's `libroslin_lang.a` and Skia into `out/<t>/stronged/RunImage`.
5. BOX's `mkapp.py` assembles the application directory from `SE_APP` and the program.
6. `tools/stronged-modes.py` edits the assembled mode files, as [section 3.10](#310-strongeds-modes) describes.
7. `!RunImage,ff8` is renamed `!RunImage`, ROSLIN's `!Run,feb` and `!Boot,feb` are copied in, `Resources/Global/!SpritesV,a6f` is removed so that StrongED's own icon shows, and an empty `Scrap` directory is made.

The staged edits to StrongED are these:

| File | Edit |
|---|---|
| `wimp.h` | `ind.text`, `ind.valid` and `spritearea` become `__ptr32 __uptr` |
| `dialogs.c` | A cast of an indirected menu item's text |
| `main.c` | `sh_roslin_args()` is called first in `main()`; scrap files are removed on quit |
| `keys.c` | F1 finds StrongHelp through its system variables when the Help_Word broadcast bounces |
| `transfer.h`, `transfer.c` | `transfer_send_printsave()`, and a case for a bounced Message_PrintSave |
| `print.c` | The print job is offered to a printer manager before it is written to `printer:` |
| `bars.c`, `redraw.c`, `main.c`, `dbox.c` | Pointer fields of plot and icon blocks become `__ptr32 __uptr` |

### 3.4 Building PipeDream

1. `tools/pipedream-stage.py` loads `tools/toolbox-stage.py` as a module and uses its `function_types()`, `ptr32_fields()` and `put()`. It runs `function_types()` over BOX's source tree `$(PD_PORT)/pd/src`. It applies `ptr32_fields()`, which makes every pointer field of a header's structures and unions `__ptr32 __uptr`, to `WimpLib/wimp.h` and `tboxlibs/wimp.h`. Each header must yield at least one field.
2. The script applies `PATCHES` (each once), `PATCHES_N` (each the stated number of times) and `CUTS` (spans between two markers, each marker present exactly once).
3. The script writes the staged tree to `out/gen/pipedream/src` and a list of units to `units.txt`. The units are the `.c` files of the source root and `cmodules`, of the `cmodules` subdirectories except `coltsoft`, of `WimpLib` except the `nd-*` files and the files that PipeDream includes into others, and `external/OtherFree/wn_pnpoly.c`. `WimpLib/cs-boxshim.c` is left out, because it holds BOX's maths-library and debug veneers, which musl provides. Each unit whose name starts with `WimpLib/cs-` is listed with the extra flag `-DCOMPILING_WIMPLIB_EXTENSIONS`.
4. `tools/pipedream-build.sh <t>` compiles the units with `PD_CFLAGS`, taken from the environment, followed by each unit's own flags. It runs 8 compiles at a time, and names each object after its source path in `out/<t>/pipedream/o/`.
5. `apps/pipedream/pd_roslin.c`, `apps/stronghelp/roslin_args.c` and `libriscos/lowmem.c` are compiled.
6. The link adds `drawfile.o`, the Draw module, the RISC OS C objects, the JPEG objects, `rlib.a`, `lib.a`, roslin-lang's `libroslin_lang.a` and Skia.
7. BOX's `!PipeDream` resources are copied, the original `!RunImage,ff8` is removed, the new program is installed as `!RunImage`, and ROSLIN's `!Run,feb` and `!Boot,feb` are copied in.

The staged edits to PipeDream are these:

| File | Edit |
|---|---|
| `WimpLib/wimp.h`, `tboxlibs/wimp.h` | Every pointer field of a structure or union becomes `__ptr32 __uptr`. In `WimpLib/wimp.h` the typedef `wimp_menuptr`, present twice, becomes a 32-bit pointer. |
| `WimpLib/cs-wimp.h` | The window block's `sprite_area` becomes `__ptr32 __uptr`. The DDE message `WIMP_MSGPD_DDE` is packed with 4-byte alignment, and is asserted to have its body at offset 4 and a size of 236 bytes. |
| `WimpLib/cs-templat.c` | The template index entry's size and offset fields become 32-bit, and the entry is asserted to be 24 bytes. |
| `cmodules/riscos/colourpick.c` | The title of the ColourPicker block becomes `__ptr32 __uptr`, and `colour_descriptor` is asserted to be at offset 32. |
| `pdmain.c` | `sh_roslin_args()` is called first in `main()`. |
| `WimpLib/cs-flex.c` | `flex_granularity` is 4096 in place of the answer of OS_ReadMemMapInfo, and the Toolbox flexlib part is cut ([section 3.13](#313-pipedreams-memory)). |
| `WimpLib/cs-riscasm.c` | No escape handler and no event handler is installed with OS_ChangeEnvironment. |
| `cmodules/alloc.c` | The allocator is the C library's ([section 3.13](#313-pipedreams-memory)). |
| `WimpLib/menu.c` | The pointer that ends a menu's list of submenu pointers is written as a pointer, not as a 4-byte `int`. A long entry's text address is moved by `sizeof(menu*)`. |
| `riscdraw.c` | A notch of the mouse wheel scrolls 3 rows, where RISC OS scrolls 5. |
| `cmodules/quickblk.c` | The values of a message that has been formatted are stepped over one by one, because the C library leaves the caller's list of values where it was. |
| `spellchk.c` | A word is right when roslin-lang says so, in place of the master dictionary. A word added to a user dictionary is learnt for every ROSLIN program. Browsing, anagrams and the user dictionaries stay PipeDream's own. When there is no word list, the master dictionary is asked. |

`PD_CFLAGS` define `__riscos`, `__APCS_32`, `CROSS_COMPILE=1`, `HOST_CLANG=1`, `TARGET_RISCOS=1` and `RELEASED=1`, rename `main` to `ro_main` and `signal` to `ro_signal`, and force-include `cmodules/coltsoft/target_riscos_host_box.h`.

### 3.5 Building ChangeFSI and the CFSI engine

1. `tools/changefsi-stage.py` copies `source/`, `UK/`, `DataFiles/` and `VersionNum` from `CFSI_SRC` to the work directory `out/gen/changefsi/src`, which it removes and makes again on each run.
2. It applies each `*.patch` file of `$(CFSI_PORT)/patches` in sorted order with `patch -s -p1`, and stops if one does not apply.
3. It stops if `ChangeFSI` or `DesktopFE` still contain ARM assembly (`[ *OPT`), `SYS *&2006E`, a load of an ARM helper from `<ChangeFSI$Dir>` (`CFSI`, `hpcdtoppm`, `djpeg` or `btpc`) or `PROCsubtask(`.
4. It runs BOX's `bascrunch.py -a 29` on `DesktopFE` and `ChangeFSI` to make one crunched program, `ChangeFSI,ffb`.
5. It copies `!Help`, `Templates,fec` and ROSLIN's `!Run,feb`. It rewrites the `Alias$ChangeFSI` line of the original `!Boot,feb` so that the command runs through `<BASIC$Dir>.!RunImage -run`.
6. It sets the `_Version` line of `Messages` to `_Version:<Module_FullVersion> (<Module_ApplicationDate>)` from `VersionNum`, and adds the line if it is missing.
7. It copies the icon sprites into `Themes` (with the `Ursula` and `Morris4` sets), five documents into `Documents`, and six palette files into `Palettes`.
8. It stages the CFSI, ZLib and CompressPNG module sources into `out/gen/changefsi/cfsi`. In each, the SWI entry functions (thunks) are renamed and gathered into a table: `cfsi_thunk_Readers`, `cfsi_thunk_Devious` and `cfsi_thunk_Generate` for CFSI, static `zlibmod_thunk_*` for ZLib, and static `cpng_thunk_*` for CompressPNG's four. A thunk is the small C function that the runtime calls for one SWI number.
9. `out/<t>/cfsi/.built` compiles the staged module files, `cfsi_add.c` and `cfsi_jmem.c`.
10. `out/<t>/basengine` is compiled with `-DROSLIN_CFSI` and linked with `out/<t>/cfsi/*.o`, libjpeg, libpng and zlib.
11. `out/<t>/!ChangeFSI` receives a copy of the staged application directory.

### 3.6 Starting an application

```mermaid
sequenceDiagram
    participant F as Filer
    participant O as Obey (libriscos)
    participant P as !RunImage
    participant L as lowmem.c
    participant W as wimpd
    F->>O: obey !Boot on sight
    O-->>F: variables, IconSprites, file types claimed
    F->>O: obey !Run on double-click
    O->>P: Run App$Dir.!RunImage with the arguments
    P->>L: process start
    L->>L: copy argv low, map stack at 0x10000000
    L->>P: ro_main on the low stack thread
    P->>P: sh_roslin_args (StrongED, PipeDream)
    P->>W: Wimp_Initialise, icon bar icon
```

1. The Filer sees the application and obeys its `!Boot`. The boot sets the [system variable](../glossary.md#s) `<App>$BootDir` or `<App>$Dir`, loads the icons with `IconSprites` into the Wimp's [pool](../glossary.md#p), and claims file types by setting `Alias$@RunType_xxx`.
2. A double-click, or a run by type, obeys `!Run`. `!Run` sets the application's variables, then runs `Run <App$Dir>.!RunImage %*0`.
3. `!RunImage` is a static Linux ELF loaded at a low address. The `main()` of `libriscos/lowmem.c` copies the arguments below 2 GB, maps the stack at `0x10000000` and runs the program's `main()`, renamed `ro_main()`, on a thread with that stack. The heap at `0x20000000` is mapped at the first allocation. The [SWI layer specification](../key/K05-swi-layer.md#84-start-of-a-32-bit-clean-process) describes this start.
4. StrongED and PipeDream call `sh_roslin_args()` first, so that a file run by type arrives as a RISC OS name ([section 3.7](#37-opening-a-file-by-type)).
5. The program registers as a task with wimpd and puts its icon on the [icon bar](../glossary.md#i).

ChangeFSI follows the same steps, except that step 3 starts `!BASIC`'s engine, which loads `ChangeFSI` as its program ([section 3.12](#312-changefsi)).

```mermaid
stateDiagram-v2
    [*] --> Seen : Filer shows the directory
    Seen --> Booted : !Boot obeyed
    Booted --> Starting : !Run obeyed
    Starting --> Serving : task registered, icon on the bar
    Serving --> Serving : documents opened, edited, saved
    Serving --> [*] : Message_Quit or SIGTERM
```

`lowmem.c` leaves SIGTERM and similar signals to Linux. A program therefore ends on SIGTERM even while an error box of its own is open.

### 3.7 Opening a file by type

1. When a file is double-clicked, the Filer runs the command in `Alias$@RunType_xxx`, for example `Run <Edit$BootDir>.!Run %*0`, with the file's Linux path as the argument. If the application is already running, the Filer first broadcasts Message_DataOpen, and the application claims the file.
2. StrongED and PipeDream pass their arguments through `sh_roslin_args()`. Each argument that starts with `/` is replaced by its canonical RISC OS name from `ro_canonical_name()`. A file on the Filer's disc named Home, which holds the user's home directory, becomes `HostFS::Home.$.<path>`, and any other file becomes `HostFS::Host.$.<path>`. [HostFS](../glossary.md#h) is the filing system through which RISC OS names reach Linux files. A `.` in a Linux name becomes `/`, and the `,xxx` type suffix is dropped. The new string is allocated with `malloc()`, so it lies below 2 GB.
3. FileSwitch in libriscos resolves the RISC OS name back to the Linux file, including its type suffix. The [OS layer specification](../key/K04-libriscos-os.md) gives the naming rules.

### 3.8 Edit's BASIC mode

Edit loads and saves tokenised BBC BASIC programs (file type &FFB) as text through RISC_OSLib's `bastxt`. On ROSLIN, `bastxt` is C over the tokeniser and detokeniser of [BBC BASIC](../key/K15-bbc-basic.md) (`rlib/basic/bastxt.c`).

1. Edit's `!Run` sets `Edit$Detokenise` and `Edit$Tokenise` to `1`. Edit's `txtedit.c` keeps BASIC mode off when either is `-1`.
2. On loading a file of type &FFB, `bastxt_detokenise()` turns the tokens into text, using tables in the BASIC ROM image. The image is mapped read-only at the fixed address `0xFC100000` at the first call.
3. On saving, `bastxt_tokenise()` turns the text back into tokens.
4. If the ROM image cannot be mapped, either call raises the error "BASIC mode is not available" (error number &1E7).

The [RISC_OSLib specification](../key/K09-risc-oslib.md#8-behaviour) describes the two conversions step by step.

### 3.9 StrongED's F1 help

1. When F1 is pressed, StrongED broadcasts Help_Word (&43B00) with the word at the caret. If [StrongHelp](M04-help.md) is running, it answers and shows the word.
2. If the broadcast returns unanswered, the staged `keys.c` reads `StrongHelp$Dir` with OS_ReadVarVal, and then `StrongHelp$BootDir`.
3. If neither variable is set, StrongED reports "StrongHelp is not available: it has not been seen by the Filer."
4. Otherwise it runs `Run <var>.!Run -lookup <word>`, where `<var>` is the variable that was found.

The mode files' `HelpPath` lines name the manuals that StrongHelp searches first ([section 3.10](#310-strongeds-modes)).

### 3.10 StrongED's modes

Two compiled languages of the SDK appear in this section. ROSBAS compiles BBC BASIC and is run by `*RosBas` and `*RosBasRun`. Mojo is a compiled language run by `*Mojo`. [The development tools specification](M09-dev-tools.md) describes both.

A StrongED mode is a directory of files that sets how StrongED treats one kind of text. A mode's `ModeFile,fff` defines its menu entries and its `HelpPath`. StrongED's file `Defaults/Global/ModeLock,fff` gives each mode its permissions. A mode's `SaveRun` function saves the text and then runs a command, and it needs the mode's Run permission. StrongED as shipped asks the user before each such run.

`tools/stronged-modes.py` makes these edits to the assembled application:

| Where | Edit |
|---|---|
| `ModeLock,fff` | BASIC's line `BASIC N A A A A` becomes `BASIC N A A A Y`, which gives Run without asking. A line `Mojo N A A A Y` is inserted after Modula2's. |
| BASIC `ModeFile,fff` | Two entries are added: "Run in GraphTask" and "Compile and run in GraphTask". |
| Mojo `ModeFile,fff` | The entry "Compile and run in GraphTask" is added, and `HelpPath Mojo,` is added. |
| 16 modes' `HelpPath` | ROSLIN's manuals are put first, as the table below shows. |
| BASIC and Mojo `Tools` | `RosBasGT,feb` and `MojoGT,feb` are copied from `apps/stronged/modes`. |

The columns of a `ModeLock` line are separated by two tab characters. The script keeps the line endings of each file as it finds them. It stops the build if BASIC's line or Modula2's line is not there exactly once, or if Mojo's line is already there.

| Modes | Put first in `HelpPath` |
|---|---|
| C, C++, AspicScript, JavaScript, Message, Dump, AppLua, ASM, ExtASM, ObjAsm | `SWIs,` |
| BASIC | `BASICKeys,SWIs,StarCmds,RosBas,` |
| AppBasic, BasAsm, Basalt, DrWimp, WimpWorks | `BASICKeys,SWIs,` |

A final check stops the build if any mode's `HelpPath` names RISC OS's `OS`, `Wimp` or `BASIC` manual without ROSLIN's `SWIs` or `BASICKeys` manual before it.

The added entries run these commands:

| Mode | Entry | Command |
|---|---|---|
| BASIC | Run in GraphTask | `SetTmp() SaveRun("Run <GraphTask$Dir>.!Run -cmd BASIC -quit <StrongED$Tmp_FileName>")` |
| BASIC | Compile and run in GraphTask | `SetTmp() SaveRun("TaskWindow \"Obey <StrongED$Dir>.Defaults.Modes.BASIC.Tools.RosBasGT <StrongED$Tmp_FileName>\" -name \"RosBas\" -quit")` |
| Mojo | Compile and run in GraphTask | `SetTmp() SaveRun("TaskWindow \"Obey <StrongED$Dir>.Defaults.Modes.Mojo.Tools.MojoGT <StrongED$Tmp_FileName>\" -name \"Mojo\" -quit")` |

```mermaid
sequenceDiagram
    participant S as StrongED
    participant T as Task window
    participant C as *RosBasRun
    participant G as GraphTask
    S->>S: SetTmp, save the text
    S->>T: Obey RosBasGT with the saved file
    T->>C: RosBasRun file -o ScrapDir.RosBasImage --no-run
    C-->>T: compiler messages shown
    T->>G: WimpTask Run GraphTask -cmd RunScrap image
    G->>G: run the image in a window
    G->>G: remove the image when it ends or its window closes
```

The Mojo tool `MojoGT,feb` follows the same steps with `*Mojo %0 -o <StrongED$ScrapDir>.MojoImage`. The [task window](M05-taskwindow-throwback.md) shows the compiler's messages, and [GraphTask](M06-graphtask.md) runs the result in a window of its own. The compilers come from the SDK, which [the development tools specification](M09-dev-tools.md) describes.

### 3.11 StrongED's printing as text

StrongED prints a text either as graphics, through the PDriver SWIs, or as text. When it prints as text, it follows RISC OS's printer protocol, which [the printing specification](../key/K19-printing.md#83-a-risc-os-program-prints) describes.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Offered : Message_PrintSave sent, pages held
    Offered --> Saving : DataSaveAck from a printer manager
    Saving --> Idle : file saved, DataLoad sent, !Printers prints
    Offered --> Fallback : Message_PrintSave returned unanswered
    Fallback --> Idle : held pages written to printer#58;, state PM_NONE
```

1. `transfer_send_printsave()` sends Message_PrintSave (&80142) as a [recorded message](../glossary.md#r). Its block is like a DataSave block: word 9 holds the estimated size, word 10 the type &FFF, and the name is the text's leaf name or `Text`.
2. StrongED keeps the pages in a held buffer and turns the [Hourglass](../glossary.md#h) off.
3. If a printer manager such as `!Printers` answers with Message_DataSaveAck, the normal save and Message_DataLoad follow, and the printer manager prints the file.
4. If the message returns unanswered with a matching reference, `print_held()` writes the held pages to `printer:`.
5. If Message_PrintSave cannot be sent at all, the pages are written to `printer:` at once. libriscos prints text sent to `printer:` with `pdriver_print_text()`.

### 3.12 ChangeFSI

ChangeFSI converts images between formats and screen modes. RISC OS's ChangeFSI assembles its pixel loops as ARM code while it runs, and loads ARM code files to read JPEG and PNG. On ROSLIN, BOX's module CFSI in C provides the same routines as native entries that the BASIC program reaches with `CALL`, and its JPEG and PNG readers use libjpeg-turbo and libpng.

1. `!Run` obeys `Run <BASIC$Dir>.!RunImage -run <ChangeFSI$Dir>.ChangeFSI -wimp %*0`. The engine runs the program with no BASIC window.
2. At its start, the engine calls `bas_cfsi_add()`, which adds `cfsi_module`, `zlib_module` and `compresspng_module` to the engine's runtime under `ros_lock()`.
3. The program's `SYS "CFSI_..."` calls reach the module through the engine's SYS bridge, which [the BBC BASIC specification](../key/K15-bbc-basic.md) describes. Each returns addresses in BASIC's memory for `CALL`.
4. The engine translates the file names in Message_DataLoad, DataSaveAck, DataLoadAck and DataOpen between Linux paths and HostFS names.
5. A conversion made from the desktop is written in the screen's mode: 32 bits per pixel at 90 dpi, mode word &301680B5.

The command `*ChangeFSI` runs the converter from the command line, for example `*ChangeFSI Photo cli-photo 28`.

### 3.13 PipeDream's memory

PipeDream on RISC OS keeps its heaps in dynamic areas and in a flex heap. A dynamic area is a named block of RISC OS memory that a program can grow and shrink. A flex heap is RISC_OSLib's heap of movable blocks, each reached through an anchor pointer that flex updates when the block moves. On ROSLIN:

1. `alloc_main` is replaced by wrappers over the C library's allocator, which `lowmem.c` provides. A block's size comes from `malloc_usable_size()`. A request of zero bytes returns `NULL`, and a reallocation to zero bytes frees the block. PipeDream's own `malloc()`, `calloc()`, `realloc()` and `free()` wrappers in `cmodules/alloc.c` call `alloc_main` too.
2. No dynamic area is made, because `flex_init` is removed, and no heap is kept in flex. The tidy and froth functions return at once when the heap is `NULL`.
3. In `cs-flex.c`, the part from the comment `/* can get better code for loading structure members on ARM Norcroft */` to the end of the file is cut. That part held the Toolbox flexlib, taken in by `#include "flex.c"`. A new `flex_forbid_shrink()` takes its place. PipeDream's own flex wrappers before that comment are kept. Flex is ROSLIN's `rlib/flex.c`, in which each block is a separate allocation and moves only when it is itself resized. `flex_granularity` is fixed at 4096 bytes.
4. `report_flex_size()`, PipeDream's name for `flex_size()`, calls ROSLIN's `flex_size()`.

### 3.14 StrongED's quit

Before StrongED quits its task, the staged `main.c` runs `Remove <StrongED$ScrapDir>.<name>` through OS_CLI for each of its scrap files: `RunBasic`, `RosBasSrc`, `RosBasRun`, `RosBasImage`, `MojoRun`, `MojoSrc/mojo` and `MojoImage`. The Process mode's `in` and `out` scrap files are not removed.

### 3.15 The copies of Draw's and Paint's work

Draw and Paint keep a copy of each document that is not saved, so that a fault does not lose it. Draw's part is `apps/draw/Keep.c`, which the staged Draw sources call, and Paint's is `apps/paint/src/Keep.c`. Both use the C interface `declaritive/decl_keep.h`. `docs/UNSAVED.md` gives the rules that every application follows.

1. `keep_start()` starts the keeping of copies, and offers what an earlier run left in the window "Work that was not saved".
2. A copy holds what Save would write.
3. A copy goes when its document is saved, or when it is closed with its changes given up. A proper Quit leaves none.
4. A document that comes back is not saved until the user saves it.

## 4. Requirements

- **M10-R01** Each of Edit, Draw, Paint, StrongED and PipeDream shall be built as a static, non-PIE Linux program linked with `libriscos/lowmem.c`, for `aarch64` and `x86_64` only.
- **M10-R02** Each program shall start its `main()` as `ro_main()` on a stack below 2 GB, with its heap below 2 GB, as [HLD-R15](../01-high-level-design.md#33-programs) requires.
- **M10-R03** Every staging script shall stop the build when an expected text is not found exactly once, or the stated number of times.
- **M10-R04** A staging script shall never write to the source trees that it reads.
- **M10-R05** Every pointer field of a RISC OS block in the staged sources shall be 4 bytes wide, and each edited block whose size is asserted shall have RISC OS's size.
- **M10-R06** Edit, Draw, Paint, PipeDream and ChangeFSI shall each claim the file types listed for it in [section 6.2](#62-file-types-claimed) by setting `Alias$@RunType_xxx` when its `!Boot` or `!Run` is obeyed.
- **M10-R07** StrongED and PipeDream shall replace each command-line argument that starts with `/` by its canonical RISC OS name before they read their arguments.
- **M10-R08** Edit shall load a file of type &FFB as text and save it as tokens that equal RISC OS 5.30's tokenising of the same text.
- **M10-R09** Edit shall raise "BASIC mode is not available" when the BASIC ROM image cannot be mapped at `0xFC100000`.
- **M10-R10** StrongED's BASIC and Mojo modes shall have Run permission without asking, and every other mode shall keep StrongED's own permissions.
- **M10-R11** StrongED's "Compile and run in GraphTask" entries shall compile the saved text to a scrap image and run it in a GraphTask window that removes the image when the program ends or the window closes.
- **M10-R12** StrongED's F1 shall start StrongHelp through `StrongHelp$Dir` or `StrongHelp$BootDir` when no running StrongHelp answers Help_Word.
- **M10-R13** StrongED shall report "StrongHelp is not available: it has not been seen by the Filer." when neither StrongHelp variable is set.
- **M10-R14** StrongED's printing as text shall send its pages to `printer:` when Message_PrintSave returns unanswered.
- **M10-R15** StrongED shall remove its own named scrap files from `StrongED$ScrapDir` when it quits.
- **M10-R16** `ChangeFSI,ffb` shall contain no ARM assembly and no load of an ARM helper file.
- **M10-R17** The CFSI, ZLib and CompressPNG modules shall be present only in the `!BASIC` engine.
- **M10-R18** ChangeFSI shall save a conversion made from the desktop in mode &301680B5 (32 bits per pixel, 90 dpi).
- **M10-R19** PipeDream shall allocate its memory from the C library's allocator and shall make no dynamic area.
- **M10-R20** PipeDream shall scroll 3 rows for each notch of the mouse wheel.
- **M10-R21** Each application shall end when it receives SIGTERM, including while one of its error boxes is open.
- **M10-R22** Each application shall be proved by the suites listed in [section 8](#8-verification), and no suite that runs one of the applications shall run on the Mac development host.
- **M10-R23** In a stroke of the pixel tool, the brush or the spray can, Paint shall take every place the pointer went from the press to the release, in order, and paint along the line from each to the next.
- **M10-R24** A dab shall read and write only the pixels it covers, and the windows shall draw only the box that changed, once for each event.
- **M10-R25** A stroke that crosses itself shall be no more opaque where it crosses.
- **M10-R26** Every window that shows a sprite shall show each change to it, whatever window it was made in.
- **M10-R27** Draw and Paint shall offer a document that was not saved again at the next start after a fault.

## 5. Interfaces

### 5.1 Provided

| Name | Kind | Description |
|---|---|---|
| `!Edit` | Application | RISC OS's Edit, task name `Edit`. It opens Text (&FFF) and BASIC (&FFB) files, claims `*TaskWindow` (NewTask) and prints by the printer protocol. |
| `!Draw` | Application | RISC OS's Draw, task name `Draw`. It opens Draw files (&AFF), sprites and JPEG files. A JPEG becomes a Draw object of type 16. |
| `!Paint` | Application | RISC OS's Paint. It opens sprite files (&FF9). |
| `!StrongED` | Application | BOX's C StrongED with StrongED 4.70a22's data files, ROSLIN's `!Run` and `!Boot`, and the mode edits of [section 3.10](#310-strongeds-modes). |
| `!PipeDream` | Application | PipeDream 4.63 with BOX's 4.62.02 resources: templates, messages, dictionaries, printer drivers and command files. |
| `!ChangeFSI` | Application | `ChangeFSI,ffb`, `!Help`, `Templates,fec`, `!Run,feb`, `!Boot,feb`, `Messages`, the `Themes`, `Documents` and `Palettes` directories. |
| `*ChangeFSI` | Command alias | `Run <BASIC$Dir>.!RunImage -run <ChangeFSI$Dir>.ChangeFSI %*0`, set by `!Run` and by the staged `!Boot`. |
| CFSI_Readers, CFSI_Devious, CFSI_Generate | SWIs | &C0140, &C0141 and &C0142, inside the `!BASIC` engine only, with no typed C call. They return the JPEG and PNG readers' entries and StoreSP, the "devious" tables, and a conversion's generated routines. |
| CompressPNG SWIs | SWIs | Base &59E00: Start, Comment, WriteLine and Finish, inside the `!BASIC` engine only. |
| `StrongED_OpenDoc` | Wimp message command | StrongED's own command, for example `StrongED_OpenDoc HostFS::Host.$.tmp.Text -x0 600 -y0 1200 -w 900 -h 300`. It opens the file in a window at the given place. Its arguments are read with OS_ReadArgs. |
| `sh_roslin_args(argc, argv)` | C function | `apps/stronghelp/roslin_args.c`. It rewrites Linux-path arguments as RISC OS names. |
| `report_flex_size()`, `__swi_XReport_Text0()`, `__swi_XRPCEmu_Debug()` | C functions | `apps/pipedream/pd_roslin.c`. The first calls `flex_size()`. The other two return -1, which tells PipeDream that no reporter took the text. |
| `bas_cfsi_add()` | C function | `apps/basic/cfsi_add.c`. It adds the three modules to the engine and returns 0, or -1 when one could not be added. |

### 5.2 Used

| From | What |
|---|---|
| [RISC_OSLib](../key/K09-risc-oslib.md) | `rlib.a`, its staged headers with `swinames.h` and `rl_names.h`, ROSLIN's flex and `bastxt` |
| [The SWI layer](../key/K05-swi-layer.md) | `libriscos/lowmem.c`, the SWI table that every `_swix()` and `_kernel_swi()` reaches, and the handling of non-X SWI errors |
| [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md) | Wimp SWIs on RISC OS blocks, including Wimp_OpenWindow, Wimp_TransferBlock, RAMFetch, Wimp_SpriteOp, Wimp_AutoScroll, Wimp_SetPointerShape and DragASprite |
| [Graphics SWIs](../key/K07-swi-graphics.md) | The Draw module, DrawFile, OS_SpriteOp, ColourTrans, the Font Manager and SpriteExtend's JPEG |
| [System SWIs](../key/K08-swi-system.md) | FileSwitch, MessageTrans, Territory, OS_HeapSort, OS_ConvertStandardDateAndTime, OS_ReadArgs, OS_ReadVarVal and the Hourglass |
| [The OS layer](../key/K04-libriscos-os.md) | Obey, `Set`, `If`, `IfThere`, `IconSprites`, `Run`, `WimpTask`, `TaskWindow`, `Remove`, `Alias$@RunType_xxx`, system variables, type suffixes, and `*RosBas`, `*RosBasRun` and `*Mojo` |
| [The Wimp client](../key/K03-libriscos-wimp.md) | Task registration, the icon bar, the sprite pool, menus, the clipboard protocol and throwback |
| [wimpd](../key/K01-wimpd.md) | The window server, its key codes, pointer moves for OS_Word 21,3, and `Choices$Write` |
| [BBC BASIC](../key/K15-bbc-basic.md) | `!BASIC`'s engine `apps/basic/basengine.c` with its `-run` option and SYS bridge, and the tokeniser for `bastxt` |
| [The Filer](../key/K18-filer.md) | Boot on sight, double-click, Message_DataOpen, DataLoad and DataSave |
| [Printing](../key/K19-printing.md) | The PDriver SWIs, `printer:` and `!Printers` |
| [GraphTask](M06-graphtask.md) | `-cmd COMMAND`, `*RunScrap` and `GraphTask$Dir` |
| [TaskWindow and Throwback](M05-taskwindow-throwback.md) | `*TaskWindow` and throwback |
| [Help](M04-help.md) | StrongHelp and the manuals that the mode `HelpPath`s name |
| [Shared libraries](M16-shared-libraries.md) | The spelling SWIs (`libriscos/swix_spell.c`) linked into StrongED |
| [Development tools](M09-dev-tools.md) | The SDK with the ROSBAS and Mojo compilers |
| [Build and test](../key/K20-build-test.md) | `zig cc` and `zig c++` for musl, Skia, `lib.a`, the image-library caches and `tests/suites.tab` |
| roslin-lang (`docs/LANGUAGE.md`) | The word lists that PipeDream's spelling check asks, and the spelling SWIs of StrongED |
| `declaritive/decl_keep.h` (`docs/UNSAVED.md`) | The copies of Draw's and Paint's work |
| BOX and third-party trees | The read-only source trees of [section 2.2](#22-where-the-foreign-sources-come-from) |

## 6. Configuration and files

### 6.1 System variables

| Application | Variables |
|---|---|
| Edit | `Edit$BootDir`, `Edit$Dir`, `Edit$Path`, `RISC_OSLibrary$Path` (`<Edit$Dir>.Library.`), `Edit$Detokenise` and `Edit$Tokenise` (both `1`) |
| Draw | `Draw$BootDir`, `Draw$Dir`, `Draw$Path`, `RISC_OSLibrary$Path`, `Draw$PrintFile` (`printer:` when unset), `Wimp$ScrapDir` (`/tmp` when unset), `OLEServer$Type_AFF` (`-N Draw -R /<Draw$BootDir>`) |
| Paint | `Paint$BootDir`, `Paint$Dir`, `Paint$Path`, `RISC_OSLibrary$Path`, `Wimp$ScrapDir` (`/tmp` when unset), `OLEServer$Type_FF9` (`-N Paint -R /<Paint$BootDir>`) |
| StrongED | `StrongED$Dir`, `StrongED$OSVsn` (`500`), `StrongED_Write$Path` (`<Choices$Write>.StrongED.`), `StrongED_Read$Path` (`<Choices$Write>.StrongED.,<StrongED$Dir>.Defaults.`; both are `<StrongED$Dir>.Defaults.` when `Choices$Write` is not set), `StrongED$UseDA` (`0`), `StrongED$ScrapDir`, `StrongEDRes$Dir`, `StrongEDRes$Path`, and `StrongED$Tmp_FileName`, which `SetTmp()` sets |
| PipeDream | `PipeDream$Dir`, `$Help`, `$Version` (`4.63.00`), `$Web`, `$Title`, `$Description`, `$Publisher`, `$Path`, `$TemplatesPath`, `$UserPath`; `Choices$Write` and `Choices$Path` |
| ChangeFSI | `ChangeFSI$Dir`, `Alias$ChangeFSI`; it uses `BASIC$Dir` |
| Used by StrongED | `StrongHelp$Dir`, `StrongHelp$BootDir`, `GraphTask$Dir` and `Wimp$ScrapDir` |

`OLEServer$Type_AFF` and `OLEServer$Type_FF9` name the program that edits a drawing or a sprite held in another program's document (`docs/OLE.md`).

The `!Run` files differ from RISC OS's in that they leave out `RMEnsure`, `WimpSlot`, `CDir`, `Copy` and `SetEval`. ROSLIN has no modules to ensure and no slot to set. StrongED's `!Boot` leaves out the start-up files that use those commands or StrongED's ARM tools. StrongED looks for no `!StrED_cfg`. It writes the user's settings in `<Choices$Write>.StrongED`, and reads each file there first, then in the application's own `Defaults`. `Global/ModeLock` is read from both, the user's over the application's. StrongED writes the user's at every start, with `#` before the line of each mode whose permissions are the application's, so that a later release can change them.

StrongED's `!Run` obeys `!Boot` first. `!Boot` obeys `StartUp.AppVars` and `StartUp.ClaimFiles`, and `!Run` obeys `StartUp.OldTmps` and `StrongED_Read:StartUp.UserInit`. The compilers that the mode tools call find the SDK at `/roslin/sdk`, or where `ROSLIN_SDK` or `ROSLIN$SDK` says.

StrongED chooses its scrap directory in this order: `Wimp$ScrapDir` when it is set, otherwise `/tmp`. It is never inside the application, which a machine has on its read-only system.

PipeDream's `!Run` sets `Choices$Write` to `<PipeDream$Dir>.uChoices` only when it is unset, and `Choices$Path` to `<Choices$Write>.` only when that is unset. When `<Choices$Write>.PipeDream.Dicts.UserDict` does not exist, `!Run` obeys `<PipeDream$Dir>.uChoices.DoCopy`, which copies in the user's dictionary, library, templates and command files. `PipeDream$Path` starts with `<Choices$Write>.PipeDream.` and goes on with `Resources.UK.`, `Resources.UK.RISC_OS.WTemplates.`, `Resources.Neutral.` and `Resources.Neutral.RISC_OS.WTemplates.` under the application. `PipeDream$TemplatesPath` is `<Choices$Write>.PipeDream.Templates.` and then `Resources.UK.Templates.` under the application. When `PipeDream$UserPath` is set, it is put before `PipeDream$Path` and, with `.Templates.`, before `PipeDream$TemplatesPath`.

### 6.2 File types claimed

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

StrongED claims its types through its own `StartUp.ClaimFiles` Obey file. PipeDream's `!Boot` sets each of its variables only when it is unset, and does not set `PipeDream$Web`. Its `!Run` sets them unconditionally, but for the names of &DFE and &F0D.

### 6.3 Build variables and flags

The source variables are listed in [section 2.2](#22-where-the-foreign-sources-come-from). `BASIC_T3` names the BASIC translation from which `bastxt`'s units are staged, and `IMAGELIBS_<t>` names the libjpeg, libpng and zlib cache for each target.

`RLIB_CFLAGS` are specified in [the RISC_OSLib specification](../key/K09-risc-oslib.md#112-the-compiler-flags). They include `-fms-extensions` for `__ptr32`, `-fno-PIE`, `-funsigned-char` and `-ftrivial-auto-var-init=zero`. The last flag exists because RISC_OSLib's veneers write a SWI's output as one 32-bit word into a variable that a program may declare pointer-sized. With the variable zeroed first, its upper half is zero and the pointer is whole. The file `out/gen/rlib-cflags` changes only when the flags change, and forces `rlib.a` and every program on it to be rebuilt.

### 6.4 Outputs

| Output | Contents |
|---|---|
| `out/<t>/!Edit` | `!RunImage`, `!Run,feb`, `!Boot,feb`, `!Sprites,ff9`, `Messages`, `Templates,fec`, `Library/Messages` |
| `out/<t>/!Draw`, `out/<t>/!Paint` | As Edit, plus `Sprites,ff9` |
| `out/<t>/!StrongED` | `mkapp.py`'s directory, `!RunImage`, ROSLIN's `!Run,feb` and `!Boot,feb`, `Scrap/` |
| `out/<t>/!PipeDream` | BOX's resources, `!RunImage`, ROSLIN's `!Run,feb` and `!Boot,feb` |
| `out/<t>/!ChangeFSI` | The staged directory from `out/gen/changefsi/!ChangeFSI` |
| `out/<t>/basengine` | `!BASIC`'s engine with CFSI, ZLib and CompressPNG |

`tools/build-image.sh` copies each application that `tools/applist.sh` lists into the image's `sys/Apps`.

## 7. Errors and limits

### 7.1 Errors

| Where | Condition | Result |
|---|---|---|
| Staging | An expected text is not found the stated number of times | The script exits with a message naming the file and the edit, and the build stops |
| `tools/changefsi-stage.py` | A patch does not apply, ARM code remains, or `bascrunch.py` fails | The script exits with a message |
| `tools/stronged-stage.py` | `STRONGED_SRCS` names fewer than 40 files, or lacks `main.c` or `wimp.c` | The script exits with a message |
| `tools/pipedream-build.sh` | A unit fails to compile | The first 20 lines of each failed unit's log are printed, and the script exits with status 1 |
| Run time | A SWI that no table of ROSLIN holds | The error &1E6 "SWI &xxx not known" is returned. Without the [X bit](../glossary.md#x) the error goes to the program's error handler, as [the SWI layer](../key/K05-swi-layer.md#10-errors-and-failure) specifies. |
| Run time | A fault (SIGSEGV, SIGBUS, SIGILL or SIGFPE) | `lowmem.c` writes a line `lowmem: signal N at pc ..., address ... (from ...)` with the callers to standard error. It makes the fault the program's last error, for example "Internal error: abort on data transfer". If the program set a handler with `signal()`, that handler is called and reports the error. A program with no handler is ended after the error is shown in an error box. |
| Run time | The heap or the stack cannot be mapped below 2 GB | "lowmem: the heap below 2 GB could not be mapped" or "lowmem: the stack below 2 GB could not be mapped" is written to standard error, and the program ends |
| Edit | The BASIC ROM image cannot be mapped | "BASIC mode is not available" |
| StrongED | F1 with neither StrongHelp variable set | "StrongHelp is not available: it has not been seen by the Filer." |
| StrongED | No printer manager answers Message_PrintSave | The held pages are written to `printer:` |
| `!BASIC` engine | `bas_cfsi_add()` fails | "basengine: the CFSI module could not be added" on standard error |

### 7.2 Limits

| Limit | Value |
|---|---|
| Low heap | At `0x20000000`, 1 GB, so it ends at 1.5 GB |
| Low stack | At `0x10000000`, 16 MB |
| BASIC ROM image for `bastxt` | Mapped read-only at `0xFC100000` |
| PipeDream flex granularity | 4096 bytes |
| PipeDream wheel scroll | 3 rows a notch (RISC OS: 5) |
| `sh_roslin_args()` name buffer | 2048 bytes |
| StrongED scrap `Remove` command buffer | 300 bytes |
| StrongED StrongHelp variable buffer | 300 bytes, with a 400-byte command |
| `tools/pipedream-build.sh` parallel compiles | 8 |
| `tools/stronged-stage.py` minimum sources | 40 |
| ZLib thunks | Numbered 0 to N-1 without gaps, with N at least 38 |
| `bascrunch.py` option | `-a 29` |

## 8. Verification

The applications are proved by suites of `tests/rosappstest`, their copies of unsaved work by `tests/recovertest`, and the samples by `tests/samplestest`. The suites drive them through wimpd's [control connection](../glossary.md#c) as a user would: they move the pointer, press keys, read the [mirror](../glossary.md#m) and read saved files back. Each suite is a row of `tests/suites.tab`. The limits are in seconds, in a [box](../glossary.md#b), which is a QEMU virtual machine. No suite that runs one of the applications runs on the Mac, the development host, because the applications need a 32-bit-clean process and macOS maps nothing below 4 GB. `paintpixels`, which has Paint's drawing core and no Wimp, runs on both.

| Suite | What it proves | Limit |
|---|---|---|
| `rosapps-edit` | Edit starts from `!Run`, draws its icon, takes typing, loads a file by DataLoad and saves it as Text | 300 |
| `rosapps-editkeys` | About 35 special keys by wimpd's key codes, then 500 fast keys, with Edit still running | 300 |
| `rosapps-editmenus` | Misc > Info, Column tab, Overwrite, Wordwrap, and Display > Font with an outline font | 300 |
| `rosapps-edittools` | Typing, Undo and Redo, Find and Replace, tabs, copy and paste between windows, Indent, Format text, and BASIC load and save against RISC OS 5.30's results; with each step saved and compared byte for byte | 600 |
| `rosapps-draw` | The toolbox, a rectangle drawn and moved, save (a path object of type 2), a Draw file loaded and saved in the same order, cursor keys, JPEG load and save (type 16), styles, Convert to path | 400 |
| `rosapps-drawdrag` | Draw's own pointer, and another task's drag at the window's foot scrolling it (Message_Dragging, Wimp_AutoScroll) | 300 |
| `rosapps-drawtools` | Every tool and edit, with objects read back by type and size | 600 |
| `rosapps-paint`, `rosapps-paintwork`, `rosapps-paintpal`, `rosapps-paintnew`, `rosapps-paintsort` | Loading, painting in 16 million and 256 colours, new sprites in seven depths, error boxes, SIGTERM, and sorting by name and size | 400 each |
| `rosapps-painttools` | Each painting tool on new sprites, saved and read back | 600 |
| `rosapps-paintfast`, `rosapps-paintreplay`, `rosapps-paintscreen` | Paint's strokes: no gap between the places the pointer went, and the time from a move of the pointer to the panel's frame that shows it | 400 each |
| `paintpixels` | Paint's drawing core on 24 kinds of sprite: values and masks at every depth, fast strokes, crossing strokes, zooms | 120 |
| `recover-draw`, `recover-paint` | The program killed with work that is not saved, and started again: the work comes back, and a save or a proper Quit leaves no copy | 600 each |
| `ports-print` | Edit prints by the printer protocol to a PDF file | 400 |
| `ports-stronged` | Start, DataOpen, typing, Replace, save, RAM transfer, `StrongED_OpenDoc`, F1, the clipboard with Edit, throwback, drags, spelling, a mode's Run, printing as graphics and as text | 400 |
| `ports-strongedlang` | BASIC and Mojo modes: run, compile, compile and run, the GraphTask entries, and errors reported with their lines and sent back by [throwback](../glossary.md#t) | 1200 |
| `ports-pipedream` | Start, a sheet opened, cells drawn, a cell edited and recalculated, save and reopen byte for byte, samples with outline fonts, and a chart, in 50 checks | 500 |
| `ports-pipedream-scroll` | Two samples scrolled every way, each result equal to a whole redraw | 500 |
| `ports-changefsi` | `*ChangeFSI` to mode 28, then a JPEG and a PNG dropped, converted, shown and saved, with size, mode and colours read back; Message_Quit ends it | 400 |
| `classic-menus-edit`, `classic-menus-draw`, `classic-menus-paint`, `classic-menus-pipedream`, `classic-menus-stronged`, `classic-menus-changefsi` | Every menu item, submenu and dialogue box on a new and a loaded document, with the application alive and no unexpected error box after each step | 1200 each |
| `taskwindow-edit` | Edit and StrongED claim `*TaskWindow` and show the child's output | 400 |
| `samplestest-pipedream`, `samplestest-others` | Each sample document opens in its application | 1200 each |

A classic-menus walk of one document has a budget of 150 steps. It also has a time budget of 840 s divided by one more than the application's number of documents, and never less than 180 s. When either budget is spent, the rest of the menus is not walked. Several suites may run their own copies of Paint at once, so the test finds its own Paint by the path of its `!RunImage` in `/proc/<pid>/exe`.

Edit's BASIC fixtures in `tests/rosappstest_editbasic.inc` are made by `tests/editbasic/geninc.py` from the [farm](../glossary.md#f)'s results.

## 9. Known limitations

- The six applications do not run on the Mac, because macOS maps nothing below 4 GB.
- StrongED's Dump mode cannot read other programs' memory, and the exception registers it shows (OS_PlatformFeatures, OS_ChangeEnvironment, OS_ReadPoint) have no meaning between processes.
- ChangeFSI cannot write JPEG, because the engine's CompressJPEG SWIs are stubs that report the module as absent. A JPEG it makes is not shown, because the engine's JPEG_PlotScaled is such a stub too.
- ROSLIN has no escape condition, so Escape reaches each of these applications as an ordinary key. PipeDream installs no escape handler.
- The Process mode's `in` and `out` scrap files are left in the scrap directory when StrongED quits.
- A settings file that the user has saved from StrongED is read in place of the whole of the `Defaults` file of that name, so a later release's changes to that file do not reach that user. `ModeLock` is the exception ([section 6.1](#61-system-variables)).
- The build depends on the source trees of [section 2.2](#22-where-the-foreign-sources-come-from) and on the image-library caches being present.

## 10. Related documents

- [High-level design](../01-high-level-design.md), in particular [the kinds of program](../01-high-level-design.md#12-the-kinds-of-program) and [application directories](../01-high-level-design.md#113-application-directories)
- [Glossary](../glossary.md)
- [RISC_OSLib and RISC OS's own C programs](../key/K09-risc-oslib.md)
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md)
- [The Wimp and VDU on RISC OS blocks](../key/K06-swi-wimp-vdu.md)
- [Graphics SWIs](../key/K07-swi-graphics.md)
- [System SWIs](../key/K08-swi-system.md)
- [libriscos: the OS layer](../key/K04-libriscos-os.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [BBC BASIC](../key/K15-bbc-basic.md)
- [The Filer and Filer_Action](../key/K18-filer.md)
- [Printing](../key/K19-printing.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [Help, StrongHelp and the manuals](M04-help.md)
- [TaskWindow and Throwback](M05-taskwindow-throwback.md)
- [GraphTask](M06-graphtask.md)
- [Development tools](M09-dev-tools.md)
- [Shared libraries](M16-shared-libraries.md)
- [runarm32](M14-runarm32.md), which runs classic ARM programs rather than rebuilt C
