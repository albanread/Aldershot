# M24 Office applications from RISC OS: Fireworkz, Ovation Pro, Impression Style and Maestro

This component is a set of four RISC OS applications that ROSLIN runs beside [RISC OS's own applications](M10-riscos-apps.md). Fireworkz is an integrated spreadsheet and word processor, built from its C source. Ovation Pro is a desktop publisher, run as the ARM program it was released as by [runarm32](M14-runarm32.md). Impression Style is a desktop publisher whose 26-bit ARM program is run by [runarm26](M19-runarm26.md). Maestro is RISC OS's music editor, a BBC BASIC program run by `!BASIC`'s engine. Neither Ovation Pro nor Impression Style is distributed with ROSLIN: no public image or package of ROSLIN has either, and each runs only from a user's own copy.

## 1. Purpose

This document specifies how ROSLIN builds or takes each of the four, what it changes in them, and how each starts. It covers these sources:

| Path | Lines | Content |
|---|---|---|
| `apps/fireworkz/fz_roslin.c` | 182 | Fireworkz's three assembler files, written in C |
| `apps/fireworkz/!Run,feb` | 85 | !Fireworkz's `!Run`: Colton's, less what needs RISC OS's modules, with the paths its Loader sets |
| `apps/fireworkz/!Boot,feb` | 64 | !Fireworkz's `!Boot`: Colton's, less the module checks |
| `tools/fireworkz-stage.py` | 315 | Stages Fireworkz's source into `out/gen/fireworkz`, with asserted edits |
| `tools/fireworkz-build.sh` | 27 | Compiles the staged units for one target |
| `tools/zip-typed.py` | 64 | Unpacks a RISC OS zip archive with its file types as `,xxx` suffixes |
| `apps/maestro/!Run,feb` | 18 | !Maestro's `!Run` on ROSLIN |
| `tools/hd4-stage.py` | 80 | Unpacks named applications from a HardDisc4 archive, with their file types |
| The `Makefile` | | The rules for `!Fireworkz`, `!OvnPro`, `!ImpStyle` and `!Maestro` |
| `tools/install-groups.tab` | | The installer's groups for the four |

The applications' own code is not part of ROSLIN's. Fireworkz's source is a third-party tree in ROSLIN's source (`src/third_party/Fireworkz`, under the Mozilla Public Licence 2.0). Ovation Pro is a pinned binary input of the build, never in git. It may not be passed on without its author's permission, so it is in the builds for our own machines and in no public image. Impression Style and the HardDisc4 archive from which Maestro is taken are private inputs that the user supplies. This document does not describe their contents.

RISC OS's own Toolbox applications `!Help` and `!TboxCalc`, which the Makefile also builds unchanged, belong to [system SWIs](../key/K08-swi-system.md) and [RISC_OSLib](../key/K09-risc-oslib.md).

## 2. Context

```mermaid
flowchart LR
    fzsrc["Fireworkz 2.33 source"] -->|"fireworkz-stage.py"| fzgen["out/gen/fireworkz"]
    fzgen -->|"zig cc, lowmem.c, rlib.a, ToolboxLib veneers"| fz["!Fireworkz: a 32-bit-clean ELF"]
    ovn["Ovation Pro: pinned ARM binary"] --> runarm32["runarm32"]
    imp["Impression Style: private input"] --> runarm26["runarm26"]
    hd4["HardDisc4: private input"] -->|"hd4-stage.py"| mae["!Maestro: BBC BASIC"]
    mae --> basic["!BASIC's engine"]
    basic --> soundd["soundd"]
    fz --> reg["Register layer"]
    runarm32 --> reg
    runarm26 --> reg
    basic --> reg
```

All four are [application directories](../glossary.md#a) in `Apps`. Their SWIs (RISC OS system calls) go to libriscos's [register layer](../glossary.md#r): directly for Fireworkz, through the ARM emulators for Ovation Pro and Impression Style, and through the SYS bridge of [BBC BASIC](../key/K15-bbc-basic.md) for Maestro.

## 3. Behaviour

### 3.1 Fireworkz: staging

Fireworkz is built as PipeDream is ([RISC OS's applications](M10-riscos-apps.md)), because the two share Colton's `cmodules`. The build runs only when the source is present (`FZ_SRC`, by default `$(THIRD_PARTY)/Fireworkz`), and only for the Linux targets.

`tools/fireworkz-stage.py T5 OUT` reads the source's `t5` directory and writes:

- `OUT/src`: every `.c` and `.h` file of `t5` except `external/Microsoft`, with ROSLIN's edits;
- `OUT/units.txt`: the units to compile, one a line.

The units are those that the makefiles of the objects bound into Fireworkz's RISC OS `!RunImage` name, and `firewrkz/firewrkz.c`. Fireworkz Pro's own object is left out.

Fireworkz is written on ToolboxLib's Wimp veneers and four RISC_OSLib headers, without Toolbox objects. It is compiled against ROSLIN's staged copies of those headers, in which every pointer field of a structure is 32 bits (`__ptr32 __uptr`). The staging script makes the same change in Fireworkz's own headers of RISC OS blocks, and adds `_Static_assert`s on their sizes. Its other edits change, among other things:

- how a `va_list` is copied, to C99's `va_copy`;
- the reporting of errors to standard error;
- the colour picker's block, so that its title is one word;
- the start of `main()`, which calls `sh_roslin_args()` from `apps/stronghelp/roslin_args.c` to turn a Linux path on the command line into a RISC OS name;
- the test for a rooted file name, so that a Linux path from `/` is rooted and not a Windows name;
- the allocator, so that Fireworkz's main heap is the C library's allocator, as PipeDream's is.

Each edit names the text it expects. The script stops with an error when the text is not found exactly once, or the stated number of times. Files are written only when their bytes change.

### 3.2 Fireworkz: build and directory

1. `tools/fireworkz-build.sh TARGET` compiles each unit of `units.txt` with `zig cc` for `TARGET-linux-musl`, eight at a time, with the flags `FZ_CFLAGS` from the Makefile. These include `-fms-extensions`, `-fno-PIE`, `-funsigned-char`, `-Dmain=ro_main` and `PORTABLE_MULDIV64`, which replaces Fireworkz's assembler multiply and divide with its portable C. If any unit fails, the script shows its errors and exits with status 1.
2. `apps/fireworkz/fz_roslin.c` gives, in C, what Fireworkz's three assembler files gave: the Wimp poll (Wimp_Poll, or Wimp_PollIdle two centiseconds on when null events are wanted, with the Hourglass turned off over the poll and started again after it), the veneers for OS_WriteN, OS_Plot, OS_ReadMonotonicTime, the Hourglass, Font_SetFont and Font_LoseFont, and the pseudo-random number generator. The escape and event handlers are not installed, because ROSLIN has no Escape condition and no events of that kind.
3. The link is static and non-PIE, with `libriscos/lowmem.c`, so that the program is a [32-bit-clean process](../glossary.md#t). It also links ToolboxLib's Wimp veneers, RISC_OSLib (`rlib.a`), the DrawFile and Draw module code, the C library pieces and libjpeg.
4. The application's resources come from Colton's RISC OS release archive, unpacked by `tools/zip-typed.py` with each file's RISC OS type as a `,xxx` suffix. The release's `!RunImage`, `!Run` and `!Boot` are replaced by ROSLIN's.

### 3.3 Fireworkz: start

`!Boot` sets `Fireworkz$Dir` and Fireworkz's other variables, names its file types and claims them, and loads its icons. It sets a run action for a type that it does not own only when no other application has claimed that type. It does not claim RTF (&C32) or TSV (&F0D) for double-clicks, because nothing in ROSLIN gives those types an icon.

`!Run` does the same, and then:

1. stops with "Fireworkz needs Choices$Write to be set" when `Choices$Write` is not set;
2. copies Fireworkz's initial Choices into `<Choices$Write>.Fireworkz` when they are not already there;
3. sets `Fireworkz$Path` and `Fireworkz$TemplatesPath` as the release's BBC BASIC Loader would, with the user's Choices first, then the UK resources, then the neutral ones; a `Fireworkz$UserPath` goes in front of both;
4. runs `!RunImage` with its arguments.

The Loader itself, and its splash screen, are not run. The module checks (`RMEnsure`) and `WimpSlot` lines are left out, because ROSLIN has no modules and no slot.

| Type | Name | Double-click |
|---|---|---|
| &BDF | Firewrkz | Run, and `-Print` to print |
| &C1C | Wordz | Run, and `-Print` |
| &BE1 | Resultz | Run, and `-Print` |
| &C1D | FwrkzTem | `-Template`, and `-oPrint` |
| &C1E | FwrkzCmd | `-Command` |
| &BE0 | Recordz | Named only |
| &A78 | FzDraw | Named only |
| &BA6, &DB0, &DFE | ExcelXLS, LotusWK1, CSV | `-import`, when no other claim is set |
| &C27, &C32, &F0D | Database, RTF, TSV | Named only, when not named already |

### 3.4 Ovation Pro

Ovation Pro 2.78 is a 32-bit ARM application, taken as the program its author released. The build takes its directory whole from the pinned input (`OVN_APP`, in the repository's `caches/apps/!OvnPro`) and copies it to `out/<target>/!OvnPro` when its `!RunImage,ff8` is there. Otherwise the build leaves it out, as `ROSLIN_PUBLIC=1` always does. Nothing in the directory is changed. A copy that a user has unpacked in Home runs in the same way.

The Filer runs its own `!Run`. libriscos obeys that Obey file until a line names a file of ARM code, and then hands the rest of the file to runarm32, which loads the modules the file names and runs the program in one process ([the Obey hand-over](M14-runarm32.md#37-the-obey-hand-over)). Ovation Pro then becomes a Wimp task like any other.

### 3.5 Impression Style

Impression Style is a 26-bit ARM application. It is a private input that the user supplies, and it goes only into builds for the user's own machines. The build copies it, with the system resources it uses, only when `ROSLIN_IMPRESSION=1` is set and the input is present. A released image never has it.

Its own `!Run` is started as Ovation Pro's is. runarm32 becomes runarm26 at the program's first `AemuExecute` ([runarm26](M19-runarm26.md)).

### 3.6 Maestro

Maestro is RISC OS 5.30's music editor, written in BBC BASIC. It is taken from RISC OS Open's HardDisc4 archive, which is a private input that the user supplies (`ROSLIN_HD4`, by default `caches/private/roms/HardDisc4.5.30.zip`). When the archive is present, `tools/hd4-stage.py` unpacks `Apps/!Maestro` and `Documents/Music/Maestro` into `out/gen/maestro`, naming each file by its RISC OS type. The build copies `!Maestro` into `out/<target>` and replaces its `!Run` with ROSLIN's. Without the archive there is no `!Maestro`. The image puts the tunes in Home's `Documents.Music.Maestro`.

ROSLIN's `!Run`:

1. stops with "Only one copy of Maestro can be run at a time" when `Maestro$Running` is `Yes`;
2. stops with "Maestro needs !BASIC, which runs its BBC BASIC" when `BASIC$Dir` is not set;
3. sets `Maestro$Dir`, loads its icons, and names and claims the type &AF1 (Music);
4. runs `<BASIC$Dir>.!RunImage -run <Maestro$Dir>.!RunImage`, so that `!BASIC`'s engine runs Maestro on its own, without a BASIC window.

It leaves out RISC OS's module checks and `WimpSlot`. `!BASIC`'s engine carries a sound system with RISC OS's sound queue and voices, and hands the sound to soundd ([sound](../key/K16-sound.md), [BBC BASIC](../key/K15-bbc-basic.md)).

### 3.7 The installer

`tools/install-groups.tab` puts Impression Style, Ovation Pro and Maestro in the `classic` group, on by default. Maestro needs `basic`, and its tunes are installed in Home. An item none of whose paths is staged is left out of the catalogue, so a build without a private input offers nothing for it. Fireworkz is in the `apps` group, on by default.

## 4. Requirements

- **M24-R01** The build shall make `!Fireworkz` only for the Linux targets, and only when Fireworkz's source is present.
- **M24-R02** Every edit `tools/fireworkz-stage.py` makes shall name the text it expects, and the script shall stop when that text is not found the stated number of times.
- **M24-R03** `!Fireworkz`'s `!RunImage` shall be a static, non-PIE, 32-bit-clean program linked with `libriscos/lowmem.c`.
- **M24-R04** Fireworkz's RISC OS blocks shall keep RISC OS's layout, as `_Static_assert`s on their sizes check.
- **M24-R05** `!Fireworkz`'s `!Run` shall stop with an error when `Choices$Write` is not set.
- **M24-R06** `!Fireworkz` shall not set a run action for a file type it does not own when another application has already set one.
- **M24-R07** The build shall copy Ovation Pro's directory unchanged, and only when its `!RunImage,ff8` is present.
- **M24-R08** The build shall copy Impression Style only when `ROSLIN_IMPRESSION` is `1` and the private input is present.
- **M24-R09** The build shall make `!Maestro` only when the HardDisc4 archive is present, and shall never keep the archive's contents in git.
- **M24-R10** `!Maestro`'s `!Run` shall refuse a second copy, and shall refuse to start without `!BASIC`.

These refine HLD-R04, HLD-R15 and HLD-R26.

## 5. Interfaces

### 5.1 Provided

| Application | Installed as | Started by |
|---|---|---|
| !Fireworkz | `Apps/!Fireworkz`, with `!RunImage` a Linux ELF | Its `!Run`, or a double-click on a file of its types |
| !OvnPro | `Apps/!OvnPro`, its ARM `!RunImage,ff8` | Its own `!Run`, handed to runarm32 |
| !ImpStyle | `Apps/!ImpStyle`, in builds for the user's machines only | Its own `!Run`, handed to runarm32 and then runarm26 |
| !Maestro | `Apps/!Maestro`, and tunes in `Documents.Music.Maestro` | Its `!Run`, which starts `!BASIC`'s engine, or a double-click on a Music file (&AF1) |

### 5.2 Used

| From | What |
|---|---|
| [The SWI layer](../key/K05-swi-layer.md) | The 32-bit-clean process and SWI dispatch |
| [RISC_OSLib](../key/K09-risc-oslib.md) | `rlib.a` and the staged RISC_OSLib headers, for Fireworkz |
| [System SWIs](../key/K08-swi-system.md) | ToolboxLib's staged headers and Wimp veneers, for Fireworkz |
| [RISC OS's applications](M10-riscos-apps.md) | `apps/stronghelp/roslin_args.c`, and PipeDream's way of staging Colton's code |
| [runarm32](M14-runarm32.md), [runarm26](M19-runarm26.md) | Running Ovation Pro and Impression Style |
| [BBC BASIC](../key/K15-bbc-basic.md), [sound](../key/K16-sound.md) | Running Maestro and playing its music |
| [The OS layer](../key/K04-libriscos-os.md) | Obey files, file types and run actions |

## 6. Configuration and files

| Variable | Default | Meaning |
|---|---|---|
| `FZ_SRC` | `$(THIRD_PARTY)/Fireworkz` | Fireworkz's source. Without it there is no `!Fireworkz` |
| `OVN_APP` | rosgd's `disc/Apps/!OvnPro`, linked to the pinned input | Ovation Pro's directory |
| `ROSLIN_IMPRESSION` | unset | `1` lets the build take Impression Style |
| `IMP_APP`, `IMP_SYS` | rosgd's disc | Where the build looks for Impression Style and its system resources |
| `ROSLIN_HD4`, `HD4` | `caches/private/roms/HardDisc4.5.30.zip` | The HardDisc4 archive, for Maestro |
| `Choices$Write` | | Where Fireworkz keeps its Choices, in `Fireworkz` |
| `Fireworkz$UserPath` | unset | A path put in front of Fireworkz's resource and template paths |

## 7. Errors and limits

| Condition | Result |
|---|---|
| A staging edit's text is not found as expected | `tools/fireworkz-stage.py` stops the build with the file and the text |
| A Fireworkz unit does not compile | `tools/fireworkz-build.sh` shows the first 20 lines of each failed unit's errors and exits with status 1 |
| `Choices$Write` is not set | !Fireworkz stops with an error |
| An input is missing | The build leaves that application out, and the box runner reports the suites that need it as not run |
| Maestro is already running, or `!BASIC` is not installed | !Maestro stops with an error |

Fireworkz runs as the desktop user with no special privileges. Ovation Pro runs as ARM code inside runarm32's 32-bit-clean process, and Impression Style inside runarm26's, whose limits are theirs.

## 8. Verification

| Suite | Limit (box) | Tags | What it checks |
|---|---|---|---|
| `ports-fireworkz` | 600 s | | Fireworkz started from the Filer, a document and a spreadsheet made, typed into, saved and read back, a sample loaded, examples saved as CSV by a command file |
| `classic-menus-fireworkz` | 1200 s | classic-menus | Every menu item, submenu and dialogue box of !Fireworkz, on a new and a loaded document |
| `arm32-ovation` | 120 s | manual | Ovation Pro's own `!Run` in runarm32 reaches Wimp_Initialise and Wimp_Poll |
| `ports-ovation`, `ports-ovation-book`, `ovation-samples` | 400 s to 900 s | manual | Ovation Pro on the desktop, with documents |
| `ports-ovation-round` | 600 s | manual | Documents taken from Ovation Pro to !Publish and back |
| `ports-ole-ovation` | 500 s | | Ovation Pro as an OLE client |
| `arm26-q5` | 120 s | arm26 | Cases found by running Impression Style, as cases of ROSLIN's own |
| `arm26-impression`, `ports-impression`, `ports-ole-impression` | 400 s to 1500 s | manual | Impression Style itself, from the private input |
| `rosapps-maestro` | 400 s | | !Maestro started by its `!Run`, a tune opened and played, the sound queue working, soundd's output not silent while it plays |

The `manual` suites need inputs that only the user's own machines have, and are not run in an ordinary gate.

## 9. Known limitations

- Fireworkz is built only for the Linux targets. There is no Mac build.
- Fireworkz Pro's parts are not built, so Recordz files and embedded OLE files are only partly handled, as Fireworkz itself says.
- Ovation Pro, Impression Style and Maestro are built only when their inputs are present. A fresh tree has Ovation Pro only once its pinned input is in place, and never has the other two.
- Impression Style's bring-up under runarm26 is not complete, and its suites are manual.
- Only one copy of Maestro can run at a time.

## 10. Related documents

- [The high-level design](../01-high-level-design.md)
- [The glossary](../glossary.md)
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md)
- [System SWIs](../key/K08-swi-system.md)
- [RISC_OSLib and RISC OS's own C programs](../key/K09-risc-oslib.md)
- [BBC BASIC](../key/K15-bbc-basic.md)
- [Sound](../key/K16-sound.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [RISC OS's applications](M10-riscos-apps.md)
- [runarm32](M14-runarm32.md)
- [runarm26](M19-runarm26.md)
- `LICENSES.md` and `PRIVATE-INPUTS.md` at the repository's root
