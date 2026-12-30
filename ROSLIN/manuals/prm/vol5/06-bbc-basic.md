# BBC BASIC

## Introduction and Overview

BBC BASIC on ROSLIN is RISC OS 5's own BBC BASIC V interpreter, translated into C, running as an ordinary Linux program. The translation is BOX's *tier 3*, a hand translation of RISC OS 5's BASICVFP ROM, whose output is compared byte for byte with RISC OS 5.30's. The interpreter and the parts of RISC OS it needs below the Wimp (the kernel's SWIs, the VDU drivers, FileSwitch, SpriteExtend, ColourTrans, Draw, FontManager and the sound modules) are BOX's hosted *runtime*, linked with it into one process, `basengine`.

`basengine` is a ROSAPPS engine. The application `!BASIC` is the ROSAPPS shell over it, and the BASIC screen is the engine's page, drawn in the shell's window. A bridge inside the engine carries BASIC's `SYS` calls to the Wimp and to a few other ROSLIN services, so that BASIC desktop programs run as real ROSLIN tasks.

BBC BASIC is used on ROSLIN in four ways:

- interactively at the `>` prompt, in a `!BASIC` window;
- a program opened in `!BASIC`, by a double-click, a drop or a menu, whose screen is drawn in the window;
- a program run with no window (*alone mode*), by `*BASIC -quit FILE`, from a task window, or as the body of a desktop application such as ChangeFSI;
- a desktop program that calls the Wimp through `SYS`, such as RISC OS's own `!Chars`, a hand-written Wimp program or a Declaritive program.

A BASIC program can also be compiled to a native ROSLIN program by ROSBAS, with `*RosBas`, and the same tokeniser serves Edit's BASIC mode (see the chapter *RISC_OSLib and RISC OS C programs*).

```mermaid
flowchart TD
    Prog[BASIC program]
    Interp[Interpreter and runtime]
    Bridge[SWI bridge]
    Lib[libriscos]
    Wimpd[wimpd]
    Engine[basengine screen]
    Shell[BASIC shell]
    Prog -->|SYS| Interp
    Interp --> Bridge
    Bridge --> Lib
    Lib --> Wimpd
    Interp --> Engine
    Engine -->|page| Shell
```

*A BASIC program's SYS calls and screen*

## Technical details

### What differs from RISC OS

The language is RISC OS 5.30's BBC BASIC V. Only what lies beneath it differs.

| Area | On ROSLIN |
|---|---|
| The screen | The runtime's VDU screen, scaled by nearest neighbour into the engine's page; every change reports the whole page as damaged |
| Display size | 640 by 480 unless `ROSGD_HOSTED_DISPLAY` sets another; at most 1920 by 1200 |
| Memory | The runtime's arena, addressed by 32-bit addresses; its RMA is private to the engine |
| Application space | 640K alone by default; 16M for a program file run in the window; all of application space for an application's program; at least 4000K for `!BASIC` |
| Files | Linux files, through HostFS discs that the engine mounts (see *File names*) |
| The Wimp | wimpd, reached through the SWI bridge |
| Sound | The runtime's sound modules, played through soundd from a ring in the page buffer |
| Printing | A program's pages, through `printer:` and the PDriver SWIs, and the shell's Print, which prints the screen; both as pictures, never vectors |
| Assembler | The BASIC assemblers for x86-64 and AArch64 are in the library. `CALL` and `USR` run code assembled for the machine's own processor; ARM code does not run |
| Saving the screen as PNG | The library's PNG writer is a stub; the shell saves the screen instead |

### File names

BOX's HostFS refuses every name on a disc rooted at `/`. The engine therefore mounts each disc that the Filer shows under the Filer's name, so that `HostFS::Home.$` is the same directory in `!BASIC` as everywhere else, and any other top-level Linux directory as a disc of its own when a name needs it. A Linux path `/X/a/b.c` is passed to BASIC as `HostFS::X.$.a.b/c`. Each `/` becomes `.`, each `.` becomes `/`, and a trailing `,xxx` type suffix is dropped. A space becomes a hard space (&A0), and a character of Latin-1 becomes its one byte. A top-level directory called `host` (in any case) becomes the disc `hostTop`, because the runtime already has a disc called `Host`.

A name that arrives in a Wimp message from another task is converted to this form. A name that BASIC passes to a bridged SWI that takes a file is converted back to a Linux path: Wimp_OpenTemplate's R1, Declaritive_Load's R1, GamePane_LoadSprites' R1, DDEUtils_ThrowbackSend's R2, Synth_Load's R1 when bit 0 of R0 is set, Synth_Render's R1 and Synth_SoundFont's R0.

`Choices$Write`, which wimpd sets to a Linux path, is passed to BASIC in the runtime's form.

A program whose leaf ends in `,fd1` or `,fff` and is not directly inside an application directory is run from a copy in `/tmp`, because the runtime would read the suffix as a file type. A program that saves beside its own file writes beside the copy.

### SYS through the bridge

SWIs in thirteen chunks are carried to libriscos, and every other SWI is the runtime's own.

| Module | SWI chunk | SWIs | Commands |
|---|---|---|---|
| WindowManager | &400C0, prefix `Wimp` | 64 | none |
| Hourglass | &406C0, prefix `Hourglass` | 8 | none |
| Declaritive | &C0380, prefix `Declaritive` | 24 | none |
| GamePane | &C0280, prefix `GamePane` | 24 | none |
| Gamepad | &C04C0, prefix `Gamepad` | 8 | none |
| Joystick | &43F40, prefix `Joystick` | 8 | none |
| Synth | &C03C0, prefix `Synth` | 16 | `*PlayABC`, `*PlayMIDI`, `*MusicStop`, `*MusicStatus`, `*MusicEngine`, `*SoundFont`, `*MusicRender` |
| DragASprite | &42400, prefix `DragASprite` | 8 | none |
| TaskManager | &42680, prefix `TaskManager` | 4 | none |
| Squash | &42700, prefix `Squash` | 2 | none |
| DDEUtils | &42580, prefix `DDEUtils` | 16 | none |
| TaskWindow | &43380, prefix `TaskWindow` | 8 | none |
| PDriver | &80140, prefix `PDriver` | 32 | none |
| ROSLINFiler | none | none | `*Filer_Run`, `*Filer_OpenDir`, `*Filer_CloseDir`, `*Filer_Boot` |
| ROSLINCommands | none | none | `*TaskWindow`, `*WimpTask`, `*IconSprites`, `*WimpTheme`, `*MachineInfo`, `*Printers`, `*PrintTo`, `*RosBas`, `*RosBasRun`, `*Mojo` |

The WindowManager module carries all 64 of RISC OS's Wimp SWI names, from `Wimp_Initialise` to `Wimp_AutoScroll`, so that `SYS` with any Wimp name is found. The Hourglass SWIs are `On`, `Off`, `Smash`, `Start`, `Percentage`, `LEDs` and `Colours`. The Declaritive SWIs are `Initialise`, `CloseDown`, `Create`, `Delete`, `Open`, `Close`, `Dispatch`, `Set`, `Get`, `Update`, `Patch`, `Validate`, `Handles`, `Press`, `Find`, `Enumerate`, `ModelSet`, `ModelGet` and `Load`. The GamePane SWIs are `Open`, `Present`, `Close`, `Drawn`, `Begin`, `Attach`, `Clear`, `Plot`, `Rect`, `Line`, `Colour`, `Scene`, `DefineSprite`, `LoadSprites`, `SpriteColour`, `Sprite`, `Text`, `Input`, `Tune`, `Music`, `Effect`, `Tiles` and `Wait`. The Gamepad SWIs are `Count`, `Read`, `Info`, `Rumble`, `Release` and `Event`, and the Joystick SWIs are `Read`, `CalibrateTopRight` and `CalibrateBottomLeft`. The Synth SWIs are `Load`, `Play`, `Stop`, `Pause`, `Seek`, `Status`, `Free`, `Note`, `MIDI`, `Chip`, `SoundFont`, `Render`, `Volume` and `Engine`. The DragASprite SWIs are `Start` and `Stop`, the TaskManager SWIs `TaskNameFromHandle`, `EnumerateTasks`, `Shutdown` and `StartTask`, and the TaskWindow SWI is `TaskInfo`. Of Squash only `Decompress` is answered, and of DDEUtils only `ThrowbackRegister`, `ThrowbackUnRegister`, `ThrowbackStart`, `ThrowbackSend` and `ThrowbackEnd`. The PDriver SWIs are described under *Printing*.

The engines built for the boxes (Linux) also carry CFSI (&C0140: `CFSI_Readers`, `CFSI_Devious`, `CFSI_Generate`), ZLib and CompressPNG, for ChangeFSI.

A bridged SWI is passed through libriscos's typed table. The bridge:

1. converts each input pointer register to a host pointer, leaving 0 and &FFFFFFFF (RISC OS's "none") unchanged, and sign-extends the other registers;
2. for Wimp_SendMessage with reason 17 or 18 and a DataSaveAck, DataLoad, DataLoadAck or DataOpen message, sends a copy with the file's Linux path at offset 44 (at most 211 bytes), and copies the sender, `my_ref` and `your_ref` back into the program's block;
3. for Wimp_PollIdle, converts R2 from the runtime's monotonic clock, which starts at 0 with the engine, to libriscos's;
4. after Wimp_Poll or Wimp_PollIdle with such a message, rewrites the file name in the runtime's form;
5. returns an output pointer register as the arena address if it points into the arena, or otherwise as a copy in the runtime's RMA, of which only the last 8 stay valid.

Some Wimp SWIs are handled in the engine:

| SWI | On ROSLIN |
|---|---|
| Wimp_SlotSize (&400EC) | On Linux, resizes the runtime's application space. R0 is the slot wanted and R1 the next slot; a value that is not positive only reads. If the resize fails the slot is unchanged and the SWI does not fail. On the Mac the SWI is libriscos's and does not resize |
| Wimp_ReadSysInfo (&400F2) | Fails with error &1E6, so that the runtime's `*WimpSlot` sizes the slot itself |
| Wimp_ReadPixTrans (&400ED) | Computed in the engine: scale factors from the eigen factors of the sprite's mode and the screen, and an identity translation table for modes of up to 256 colours |
| Wimp_SetColour, Wimp_SetFontColours | Reach the runtime as ColourTrans_SetGCOL and ColourTrans_SetFontColours |

A bridged SWI that !BASIC has no handler for fails with error &1E6 `SWI &X not known`, and is written to the log of missing SWIs. Wimp_PlotIcon is one, because libriscos has it only for programs that were written for RISC OS. Any other failure returns libriscos's error number and text.

Declaritive_Dispatch builds its block in a 64 KB area of the runtime's RMA, so the addresses in it are BASIC addresses.

### A Wimp program's redraw loop

A BASIC Wimp program draws its windows with the VDU, as on RISC OS. Between Wimp_RedrawWindow and Wimp_GetRectangle the engine switches VDU output to a sprite, `roslindraw`, of half the visible box in pixels (at most 4096 by 4096), cleared to the work area's colour, with the graphics origin moved so that screen coordinates fall on it and VDU 5 in effect. At Wimp_GetRectangle it switches output back and passes the picture to libriscos, which draws it into the window. If the program polls without calling Wimp_GetRectangle, the redraw is ended at that poll in the same way.

### Printing

A BASIC program prints as on RISC OS. It opens a file on `printer:`, selects the job, gives its rectangles, and draws each one that PDriver_DrawPage and PDriver_GetRectangle return. The jobs and the pages are libriscos's, and up to 8 jobs may be open. Bytes written to the file are printed as text when no page was drawn.

Each rectangle is drawn in a sprite of 180 pixels to the inch, and what was drawn is then placed on the page over the rectangle's background. A rectangle of more than 12 million pixels, or one for which there is no memory, is drawn at 90 or 45 pixels to the inch. The page is therefore a picture, and its text cannot be searched or copied in the PDF.

### Keys and the mouse

The shell sends keys as Wimp key codes. The engine passes codes 1 to 255 to BASIC, and subtracts &100 from the function keys, Copy and the cursor keys (&180 to &1AF). Escape (27) is BASIC's Escape. The engine asks for `held` lines, so `INKEY(-n)` reads the keys held while the caret is in the page's window.

### Sound

The runtime's sound modules (SharedSound, the scheduler and the sound channels) are filled every 10 ms, 441 frames at 44100 Hz, 16-bit stereo, into a ring at offset 64 MB of the page buffer. The engine sends `audio 67108864`, and the shell has soundd play the ring. More than 200 ms of queued sound is cut back to 50 ms, so the ring is never lapped. `*Speaker Off` mutes it.

### The engine's lines

`basengine` uses the common lines of the chapter *ROSAPPS applications*, with these meanings.

| Direction | Line | Meaning |
|---|---|---|
| To the engine | `new`, `sample` | Ignored, because BASIC's prompt is present from the start |
| To the engine | `args ARGS` | The arguments of the program that the next `open` names |
| To the engine | `open PATH` | Run the program at the Linux path |
| To the engine | `key CODE`, `held A B C D` | Keys typed and held |
| To the engine | `press X Y M`, `dclick X Y M`, `drag X Y M`, `release X Y M`, `pointer X Y` | The mouse over the screen; `M` bit 3 is ADJUST |
| To the engine | `page W H K O`, `shown`, `quit` | As for every engine |
| To the engine | `printstart`, `printpage PG DPI PATH` | Print the screen as a sprite |
| From the engine | `hello BASIC 1 (RISC OS 5's BBC BASIC V, BOX's tier 3)`, then `keys` | At start-up |
| From the engine | `doc 1 MW MH MW MH` | The screen's size in hundredths of a millimetre, when the mode changes |
| From the engine | `inspect W x H, B bpp\|STATUS\| \| ` | The mode, and `Ready`, `Running` or `Finished` |
| From the engine | `title LEAF`, `damage 0 0 W H`, `audio 67108864`, `printpage PG 1`, `error TEXT` | As for every engine |

The engine answers `printstart` with `error the screen is printed as a picture`, so the shell asks for each page as a sprite.

## The commands and variables

### `*BASIC`

**Syntax**

```
*BASIC -quit FILE [ARGS]
*BASIC64 -quit FILE [ARGS]
```

**Parameters**

`FILE`: a BASIC program, tokenised (&FFB) or as text (&FD1). `ARGS`: the program's arguments.

**Use**

Runs `FILE` alone, with no window. `!BASIC`'s `!Boot` sets `Alias$BASIC` and `Alias$BASIC64` to `Run <BASIC$Dir>.!RunImage -run %*1`, which leaves out the first word (`-quit`), and the shell's `-run` form replaces itself with the engine, run as `basengine -run PROGRAM`.

In alone mode the engine looks for `PROGRAM`, then `PROGRAM,ffb`, then `PROGRAM,fd1`, and fails with status 1 if none exists. Standard output is a duplicate of standard error. The application space is `WimpSlot -next 640K`, or `$BASENGINE_SLOT`. The program runs as `BASICVFP -quit NAME ARGS`. The keyboard is read only when `ROSLIN_TASKWINDOW` is set, as task windows set it; otherwise `INPUT` waits for ever.

The program finds its arguments after its name in OS_GetEnv, and each one that starts with `/` is converted to the runtime's name for it.

Before the program starts, the engine gives the runtime each of the desktop's system variables that the runtime does not have. When the program has ended, the engine gives the desktop each variable that the program set, changed or removed. File names in the values are converted each way. The variables whose names begin `Alias$`, `File$`, `Sys$`, `Key$`, `CLI$`, `Run$`, `Font$`, `Choices$`, `FileSwitch$` or `Obey$Failed` are not exchanged.

**Example**

```
*BASIC -quit HostFS::Home.$.Work.Primes
```

**Related commands**

`*RosBasRun`

### `*RosBas`

**Syntax**

```
*RosBas <source> [-o prog] [-L dir]... [--quirk n]... [--quirks all]
```

**Parameters**

`<source>`: a BASIC program. `-o prog`: the program to make. `-L dir`: a directory of libraries. `--quirk n`, `--quirks all`: compatibility quirks of the compiler.

**Use**

Compiles a BASIC program into a native ROSLIN program. The command runs `rosbas compile` to make `OUT.rosbas.c`, then the SDK's `clang` with `-w -std=gnu11 -O2 -fno-PIE -funsigned-char -ffp-contract=off -fno-strict-aliasing -Dmain=ro_main`, then links with `@roslin/lib/rosbas.rsp`, which links the program statically with `lowmem.o`, `librb.a`, Mojo's modules and libriscos. The intermediate files are removed. Without `-o` the program is named after a source called `bas.<name>` or `<name>/bas`, and any other source name is an error.

The command fails with a message when the SDK lacks the compiler, when the source did not compile, or when the output would be written over the source.

**Related commands**

`*RosBasRun`

### `*RosBasRun`

**Syntax**

```
*RosBasRun <source> [-o prog] [-L dir]... [--quirk n]... [--quirks all] [--no-run]
```

**Use**

As `*RosBas`, then runs the program. Without `-o` it writes a scrap image to `<Wimp$ScrapDir>/RosBasRun`, or beside the source as its name without the type suffix followed by `_jit`, runs it and removes it. An image named by `-o` is run and kept. `--no-run` only compiles. Exit status 130 from a step is reported as `Escape`.

**Related commands**

`*RosBas`, `*BASIC`

### `BASIC$Dir`

**Value**

The `!BASIC` application directory.

**Use**

Set by `!Boot` and `!Run`. `!GraphTask -cmd BASIC ... FILE` passes the program to `!BASIC` when it is set.

### `Alias$@RunType_FFB`

**Value**

`Run <BASIC$Dir>.!Run %*0`, and the same for `Alias$@RunType_FD1`.

**Use**

A double-clicked BASIC program, tokenised or as text, opens in `!BASIC`. With `run_quits 1` in its `AppConfig`, `!BASIC` started for one program ends when that window closes.

### `ROSGD_HOSTED_DISPLAY`

**Value**

The runtime's display size, such as `800x600`.

**Use**

The engine sets it to `640x480` when it is unset.

### `BASENGINE_SLOT`

**Value**

A size for `WimpSlot -next`.

**Use**

In alone mode, sets the application space in place of 640K.

### `ROSLIN_SWI_TRACE`

**Value**

Any value.

**Use**

The bridge traces every bridged SWI, Wimp_SlotSize, each redraw picture and each rewritten file name on standard error. libriscos's own SWI trace also reads it.

## Compiled programs

A program compiled by ROSBAS runs on ROSBAS's runtime, `librb.a`, with ROSLIN's operating-system layer `apps/rosbas/rb_os_roslin.c`. It differs from the same program run by the interpreter in these ways:

- it reads its keys from standard input: OS_ReadC, OS_ReadLine, OS_ReadEscapeState, OS_Byte &81 with Y below &80, OS_Byte 15, OS_Byte 21 with X = 0, and OS_Byte 124, 125 and 126 are answered there;
- every other SWI is passed to libriscos's `_kernel_swi_c()`;
- at the end of standard input, a wait for a key with no time limit returns Escape, so `GET` and `INPUT` raise error 17;
- `CALL` and `USR` raise `CALL and USR are not available on this target`;
- its stack is 128 MB (at least 4 MB) and its heap 64 MB (at least 64 KB), and a routine entered within 256 KB of the stack's end raises error 37 `No room for function/procedure call`;
- `END` and `QUIT` end the program with the low 8 bits of the return code, whereas an unhandled error prints its message, with ` at line N` when `ERL` is set, and ends with status 1.

## Application notes

### A desktop program in BASIC

A BASIC Wimp program is written as on RISC OS. It calls Wimp_Initialise, creates its windows, polls, and draws in its redraw loop with the VDU. Keep these points in mind on ROSLIN:

- Wimp_ReadSysInfo fails with error &1E6, so a program that asks it whether the desktop is running receives an error.
- A file name the program receives in a DataSaveAck, DataLoad, DataLoadAck or DataOpen message has been rewritten in the runtime's form.
- A program that keeps a string returned by a bridged SWI must copy it before calling eight more such SWIs.
- Redraw output is captured up to 4096 by 4096 pixels.
- A program can use Declaritive's SWIs (&C0380 onwards) to build its windows from a specification (see the chapter on Declaritive).

`!BASIC`'s `Examples` directory holds Declaritive's BASIC examples.

### Statements that reach the OS

| Statement | What it reaches on ROSLIN |
|---|---|
| `SYS` | The runtime's own SWIs, or through the bridge the modules in the table under *SYS through the bridge* |
| `OSCLI`, `*` | The runtime's command line; the Filer, Synth and ROSLIN commands above are passed to libriscos's `os_cli()` |
| `OPENIN`, `OPENOUT`, `LOAD`, `SAVE` | The runtime's FileSwitch, over the HostFS discs the engine mounts |
| `SOUND` | The runtime's sound modules, played through soundd |
| `MODE`, `VDU`, `PLOT`, `GCOL`, `COLOUR` | The runtime's VDU drivers, shown in the window, or a sprite in a redraw |
| `INKEY(-n)` | The keys held, from the shell's `held` lines, when no keyboard handler is installed |
| `ADVAL` 0 to 4 | The game controllers |
| `CALL`, `USR` | Code in BASIC's memory; refused in a compiled program |

The output of a ROSLIN command run from BASIC (`*Printers`, `*MachineInfo`) is written to BASIC's screen with OS_WriteC, each LF followed by CR.

See also: K15 of ROSLINSPEC; the chapter *ROSAPPS applications*; the chapter *Languages*.
