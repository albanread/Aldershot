# K08 System SWIs: FileSwitch, MessageTrans, Territory, Toolbox and the rest

This component is the part of the [register layer](../glossary.md#r) that answers RISC OS's system [SWIs](../glossary.md#s): every SWI that is not a Wimp, VDU or graphics call. A program written for RISC OS calls these SWIs with RISC OS's registers and memory blocks, and gets RISC OS's results and error numbers back. The work is done over Linux, inside the calling program's own process. Files are Linux files, messages files are read from disc, time comes from libc, sockets are Linux sockets, and TLS and HTTP are done by helper processes confined in [cells](../glossary.md#c). The Toolbox, RISC OS's library of ready-made windows and dialogue boxes, is RISC OS Open's Toolbox [modules](../glossary.md#m) linked into the program as a library.

## 1. Purpose

This document specifies the system SWIs of libriscos. It states what each group of SWIs does, which RISC OS behaviour it keeps, where it differs from RISC OS, and how it maps onto Linux. It is written for a reader who must change one of these handlers, add a SWI, or work out why a program written for RISC OS behaves as it does on ROSLIN.

A SWI (software interrupt) is RISC OS's system call, identified by a number. On ROSLIN no SWI reaches the kernel. The [SWI layer](K05-swi-layer.md) finds a C handler for the number and calls it in the program's own process. This document covers the handlers listed in [section 2](#2-scope-and-context). The dispatcher itself, the [X bit](../glossary.md#x) rules and the [32-bit-clean process](../glossary.md#t) are specified in [the SWI layer](K05-swi-layer.md).

These RISC OS terms are used throughout:

- **FileSwitch** is RISC OS's file system layer. Programs reach it through OS_File, OS_Find, OS_Args, OS_BGet, OS_BPut and OS_GBPB.
- **MessageTrans** is RISC OS's message translator. It looks up text by token in a messages file, so that a program can be translated without changing its code.
- **The Territory Manager** is RISC OS's locale service. It converts times and dates and gives the number and currency symbols of a country.
- **A SWI chunk** is a block of 64 consecutive SWI numbers that belongs to one module.
- **The Filter Manager** lets code inspect or change the events that a task receives from Wimp_Poll. A pre-filter runs before the poll and a post-filter after it.
- **A callback** is a routine that RISC OS runs later, when the program next leaves a SWI.
- **A service call** is a broadcast that RISC OS passes to every module in turn until one claims it.
- **PDriver** is RISC OS's printer driver interface. A program prints a page by drawing each rectangle that PDriver asks for.
- **wimpd** is ROSLIN's window server, and its **mirror** is shared memory that every task reads (see [wimpd](../glossary.md#w) and [mirror](../glossary.md#m)).
- A **system variable** is a named string shared by every program (see the [glossary](../glossary.md#s)). [GSTrans](../glossary.md#g) is RISC OS's string translation.
- A **file type** is RISC OS's 12-bit number for the kind of a file (see the [glossary](../glossary.md#f)).

RISC OS writes hexadecimal numbers with a leading `&`, so &1E6 is 0x1E6. This document follows that convention.

## 2. Scope and context

The component covers these groups of SWIs, each in one source file:

| Group | RISC OS module it stands for | Source |
|---|---|---|
| Files | FileSwitch: OS_File, OS_Find, OS_BGet, OS_BPut, OS_GBPB 1-4, OS_Args | `libriscos/swix_fs.c` |
| Kernel | System variables, GSTrans, expressions, OS_ReadArgs, VDU and mode variables, OS_Word, OS_Byte, the silent sound SWIs | `libriscos/swix_os.c` |
| Messages | MessageTrans | `libriscos/swix_msgtrans.c` |
| Time and heap | Territory Manager time calls, OS_ConvertDateAndTime, OS_Heap | `libriscos/swix_territory.c`, `libriscos/swix_heap.c` |
| Toolbox | The Toolbox modules, the Filter Manager, callbacks | `libriscos/swix_toolbox.c`, `rlib/toolbox/` |
| Tasks and Squash | TaskManager_EnumerateTasks, Squash_Decompress | `libriscos/swix_ports.c` |
| Drags | DragAnObject_Stop | `libriscos/swix_dao.c` |
| Sockets | The Internet module and the Resolver | `libriscos/swix_socket.c` |
| TLS | AcornSSL | `libriscos/swix_ssl.c` |
| HTTP | URL_Fetcher and the AcornHTTP aliases | `libriscos/swix_url.c` |
| Spelling | ImpressionSpell, and the `riscos_spell.h` C interface | `libriscos/swix_spell.c` |
| Workers | The Worker SWIs over the program's thread pool | `libriscos/swix_workers.c` |
| Printing | The printer driver (PDriver) and `printer:` file handles | `libriscos/swix_pdriver.cpp` |

OS_GBPB reasons 9 to 12 and OS_FSControl are handlers in `libriscos/swix.c`, which belongs to [the SWI layer](K05-swi-layer.md). They call into `libriscos/swix_fs.c` for directories inside archives. Some further Territory SWIs (the character tables, WriteDirection and NameToNumber), OS_CheckModeValid, OS_ScreenMode, OS_Memory, OS_DynamicArea, DragAnObject_Start and PDriver_SelectDriver are in `libriscos/swix_classic.c`, which is also outside this document. `libriscos/swix_dao.c` holds only the handler `wb_draganobject_stop()`. Its table entry is in `libriscos/swix_misc.c`.

```mermaid
flowchart LR
    Prog["Program written for RISC OS"]
    Disp["SWI dispatcher, swix.c"]
    K08["System SWI handlers"]
    OS["OS layer, riscos_os.h"]
    Wimp["Wimp client and mirror"]
    Files["Linux files"]
    Socks["Linux sockets"]
    Tls["roslin-tls in a cell"]
    Fetch["roslin-fetch in a cell"]
    Print["Print system, riscos_pdriver.h"]
    Tbox["Linked Toolbox modules"]
    Pool["Worker thread pool"]
    Prog -- "SWI number and registers" --> Disp
    Disp --> K08
    K08 --> OS
    K08 --> Wimp
    K08 --> Files
    K08 --> Socks
    K08 -- "socketpair and fd passing" --> Tls
    K08 -- "pipes and a socketpair" --> Fetch
    K08 --> Print
    K08 --> Tbox
    K08 --> Pool
```

Every handler runs in the caller's process. There is no daemon behind these SWIs and no state shared between programs. Each program has its own open-file table, its own messages files, its own sessions and its own Toolbox.

## 3. Responsibilities

The component is responsible for the following.

- It provides FileSwitch over Linux files, with RISC OS file types carried in `,xxx` suffixes (see [RISC OS names on Linux files](../01-high-level-design.md#112-risc-os-names-on-linux-files)).
- It treats an archive file as a directory, through the archive library, for the OS_File, OS_Find and OS_GBPB calls that read it.
- It saves whole files atomically, through a temporary file and a rename.
- It answers the kernel SWIs that desktop programs make: system variables, GSTrans, expression evaluation, argument parsing, the screen's VDU and mode variables, clocks, the pointer and the OS_Byte calls.
- It accepts the sound SWIs and plays nothing.
- It provides MessageTrans over `token:message` files.
- It provides the Territory Manager's time calls and the kernel's date conversions for the UK territory, in the user's time zone.
- It provides OS_Heap with RISC OS's heap layout, inside a block the program gives it.
- It hosts the Toolbox modules in the program: it starts them, routes their SWIs and service calls, keeps the Filter Manager's filters round Wimp_Poll, and runs callbacks.
- It provides the Internet module's socket SWIs and the Resolver over Linux sockets, with BSD error numbers and 4.4BSD structure layouts.
- It provides AcornSSL and URL_Fetcher, with the TLS and HTTP work done by helper programs in cells.
- It provides ImpressionSpell over roslin-lang, and reads and writes ImpressionSpell's user dictionary files.
- It provides the Worker SWIs over the program's own thread pool.
- It provides the PDriver SWIs and records each rectangle's drawing for the print system.

## 4. Requirements

Each requirement is one testable statement. The last column names the high-level requirement it refines, where one applies.

| Id | Requirement | Refines |
|---|---|---|
| K08-R01 | Every system SWI handler shall run in the calling program's own process and shall keep its state in that process. | HLD-R01, HLD-R02 |
| K08-R02 | A handler shall take RISC OS's registers and blocks as RISC OS defines them, and shall return RISC OS's error numbers. | HLD-R14 |
| K08-R03 | FileSwitch shall carry each file's RISC OS type in a `,xxx` suffix on its Linux leaf name, and shall find a file named without its suffix. | HLD-R26 |
| K08-R04 | OS_File shall report a file's load and execution addresses in the typed and dated form `&FFFtttdd`. | HLD-R26 |
| K08-R05 | A whole-file save to an ordinary file with one link, in a directory where a new file can be made, shall either replace the target completely or leave it unchanged. | |
| K08-R06 | A whole-file save shall keep the target's mode bits and its RISC OS attributes. | |
| K08-R07 | A save shall write a symbolic link, a device, a pipe or a file with more than one hard link in place, so that the link is kept. | |
| K08-R08 | FileSwitch shall refuse a name whose Linux form does not fit its buffer, and shall never use a truncated name. | |
| K08-R09 | FileSwitch shall refuse to save to a RISC OS-form name whose directory does not exist. | |
| K08-R10 | FileSwitch shall open a file inside an archive for reading only. | |
| K08-R11 | OS_ReadVarVal and OS_SetVarVal shall read and write the system variables that wimpd holds. | HLD-R13 |
| K08-R12 | OS_ReadVduVariables shall describe the desktop's screen outside a redraw, and the redraw's screen inside one. | HLD-R14 |
| K08-R13 | OS_Byte's variables &A8 to &FF shall start with RISC OS 5.30's initial values. | |
| K08-R14 | A read of wimpd's mirror for held keys or the pointer shall not take a lock. | HLD-R03 |
| K08-R15 | MessageTrans shall find a token in a messages file, substitute `%0` to `%3`, and fall back to the default text after `:` in the token. | |
| K08-R16 | MessageTrans_MakeMenus shall build menus in the Wimp's menu block layout from a menu definition. | HLD-R14 |
| K08-R17 | Territory time conversions shall use the time zone that Linux gives, following `Choices/Time`. | |
| K08-R18 | OS_Heap shall keep RISC OS's heap layout inside the block the program provides. | |
| K08-R19 | The Toolbox shall start only in a 32-bit-clean program. | HLD-R15 |
| K08-R20 | Each linked Toolbox module shall receive every SWI in its 64-SWI chunk. | |
| K08-R21 | In a Toolbox program, Wimp_Poll and Wimp_PollIdle shall run the registered pre-filters before the poll and the post-filters after it. | |
| K08-R22 | Socket SWIs shall return the Internet module's BSD error numbers. | HLD-R14 |
| K08-R23 | The TLS of an AcornSSL session shall run in a `roslin-tls` helper in a cell without network access. | HLD-R23 |
| K08-R24 | Each URL fetch shall run in a `roslin-fetch` helper in a cell. | HLD-R23 |
| K08-R25 | When `$ROSLIN_TLS` or `$ROSLIN_FETCH` does not name it, a helper program shall be found by an absolute path and never searched for on `PATH`. | |
| K08-R26 | A URL shall not be passed to its helper on the command line. | |
| K08-R27 | AcornSSL shall ask the user before accepting a certificate that fails verification, and shall refuse it when the program is not a Wimp task. | |
| K08-R28 | A URL_Fetcher session shall stop reading from its helper while 1 MB (1048576 bytes) or more of its data is unread. | |
| K08-R29 | ImpressionSpell's user dictionary files shall be read and written in ImpressionSpell's own format, byte for byte. | |
| K08-R30 | Drawing inside a print rectangle shall reach the print system as text and paths where Font_Paint and the Draw module drew it, and as pixels otherwise. | |
| K08-R31 | A SWI or reason that is not provided shall return an error numbered &1E6 and shall be recorded in the SWI log. | |
| K08-R32 | The Worker SWIs shall run each submitted job on a thread of the calling program's own pool, in the program's address space. | HLD-R01 |
| K08-R33 | OS_Byte 127, with an open file's handle in R1, shall return R1 as 0 while there is more to read and 255 at the end of the file, and shall not move the file's pointer. | |

## 5. Interfaces provided

Every handler has the form `_kernel_oserror *fn(reg *r)`, where `reg` is `uintptr_t` and `r` points at ten registers, R0 to R9. A handler returns `NULL` for success, or an error block. Each table entry also has two ten-character signature strings, one letter per register: `-` unused, `i` an integer, `p` a pointer. For example, OS_File's are `ippipp----` in and `i-iiiii---` out. [The SWI layer](K05-swi-layer.md#5-interfaces-provided) describes the table and its use of the signatures.

### 5.1 FileSwitch

| SWI | Number | What it does |
|---|---|---|
| OS_File | &08 | See the reason table below. |
| OS_Args | &09 | Reads and writes a file's pointer and extent, and reads its name. |
| OS_BGet | &0A | Reads one byte. At the end of the file it sets the C flag and returns &FFFFFFFF. |
| OS_BPut | &0B | Writes one byte. On a `printer:` handle the byte is added to that job's raw text. |
| OS_GBPB | &0C | Reasons 1 and 2 write, and 3 and 4 read, by handle. Reasons 1 and 3 first move to the position in R4. |
| OS_Find | &0D | Opens and closes files. |

OS_File's reasons:

| Reasons | Action |
|---|---|
| 0, 10 | Save the block R4 to R5. Reason 10 takes the type from R2. Reason 0 takes it from the load address in R2. |
| 1, 2, 18 | Write the type, by renaming the suffix. Reasons 1 and 2 take the type from the load address in R2, and reason 18 takes it from R2 AND &FFF. Reason 1 also writes the attributes from R5. |
| 3 | Write the execution address. It does nothing, because the address is made from the date. |
| 4 | Write the attributes. |
| 5, 13, 15, 17, 20, 21, 23 | Read the catalogue entry: R0 the object type (0 none, 1 file, 2 directory), R2 the load address, R3 the execution address, R4 the length, R5 the attributes, R6 the file type (&1000 for a directory). |
| 6 | Delete the object. A missing object is not an error. |
| 7, 11 | Create a file of R5 minus R4 zero bytes. |
| 8 | Create a directory. An existing directory is not an error. |
| 9 | Stamp the file with the current time. An untyped file becomes type &FFD. |
| 12, 14, 16, 255 | Load the file at the address in R2. Reasons 16 and 255 with a non-zero low byte in R3 ask for the file's own load address, and give &1E6. |
| 19 | Make FileSwitch's error for the object type in R2: &D6 for 0, &A8 for 2, and &41C otherwise. |

Reasons 12 to 15 look for the file along a path: R4 is a path string for 12 and 13, and the name of a variable that holds one for 14 and 15. Each comma-separated prefix is put before the name in turn. A name that holds a filing system, a root or a variable is not looked for along the path. When no prefix finds the file, the name alone is tried.

Any other reason gives &1E6 "OS_File n is not on ROSLIN".

OS_File and OS_Find take `null:`, the filing system that is always empty and keeps nothing.

OS_Find takes its reason in R0:

- &00 closes the handle in R1. R1 = 0 closes every open file. A handle that is not open gives &DE "Channel n is not open".
- &4x opens for reading.
- &8x creates a file, or empties an existing one, and opens it for update (`w+b`). A new file has type &FFD (Data).
- &Cx opens an existing file for update (`r+b`).
- Bits 0 and 1 of R0 look for the file along a path in R2, as OS_File 12 to 15 do: 1 for a path string and 2 for the name of a variable that holds one.
- Bit 2 of R0 makes a directory an error. Bit 3 makes a missing file an error. Without bit 3 a missing file gives handle 0.

OS_Args takes its reason in R0:

| Reason | Action |
|---|---|
| 0 | Read the pointer. With handle 0 it gives the filing system number &15. |
| 1 | Write the pointer. |
| 2, 4, 6 | Read the extent. |
| 3 | Write the extent, with `ftruncate()`. |
| 5 | Read the end-of-file state. |
| 7 | Write the canonical name into the buffer R2 of length R5. R5 returns the bytes spare, which is negative when the name did not fit. |
| 8 | Read the image filing system: always 0. |
| 254 | Read the handle's information: R0 &C0 and R2 &15. |
| 255 | Flush the file, or every open file with handle 0. |

Any other reason gives &1E6. With handle 0, every reason other than 0 and 255 returns without doing anything.

### 5.2 Kernel SWIs

| SWI | Number | What it does |
|---|---|---|
| OS_Byte | &06 | Answers the reasons listed below and the byte variables &A8 to &FF. |
| OS_Word | &07 | Clocks, the real-time clock and the pointer. |
| OS_ReadVarVal | &23 | Reads a system variable. R2 < 0 asks whether it exists, and returns NOT its length in R2. A variable that does not exist gives R2 = 0 and the error &124. |
| OS_SetVarVal | &24 | Writes or deletes a system variable. When it cannot be set, the error is &1E6 with the OS layer's reason. |
| OS_GSInit, OS_GSRead | &25, &26 | Translate a string one character at a time. |
| OS_GSTrans | &27 | Translates a string. The GSInit flags are R2's bits 29 to 31. The C flag is set if the result was cut short. |
| OS_GenerateError | &2B | Returns the block in R0 as the SWI's error. |
| OS_EvaluateExpression | &2D | Evaluates an expression. An integer result gives R1 = 0 and the value in R2. A string result gives its length in R2. |
| OS_ReadVduVariables | &31 | Reads up to 256 VDU variables. |
| OS_ReadModeVariable | &35 | Reads one mode variable of the desktop's screen. The mode in R0 is ignored. |
| OS_CheckModeValid | &3F | Whether a mode can be had. RISC OS's numbered modes and sprite mode words can. A mode selector can if the desktop is as large. Otherwise C is set, R0 is -1 and R1 is 28. |
| OS_ScreenMode | &65 | Reasons 1 (the mode: 28) and 2 (the list of modes: one, the desktop's size at 32 bits a pixel). The others are refused, as the desktop's mode is the user's to choose. |
| OS_Memory | &68 | Reason 8 only, the amount of a kind of memory. The RAM is what OS_ReadMemMapInfo gives. There is none of the other kinds. |
| OS_SubstituteArgs | &43 | Substitutes `%0` to `%9` and `%*n` into a command template. |
| OS_ReadArgs | &49 | Parses a command tail against a keyword string of up to 64 keywords. |
| OS_SubstituteArgs32 | &7E | As &43. R5 bit 31 stops the unused arguments being appended. |
| TaskManager_TaskNameFromHandle | &42680 | Gives a task's name, in one of eight 64-byte buffers used in turn. An unknown task gives &1E6 "Task not known". |
| Sound SWIs | &40140-&40143, &40180-&40187, &40189, &4018A, &401C0-&401C2, &401C5 | Accepted. Nothing is played. |

The string SWIs are veneers over the [OS layer](K04-libriscos-os.md): `os_read_var()`, `os_set_var()`, `os_gstrans_flags()`, `os_evaluate_expression()`, `os_substitute_args()` and `os_read_args()`.

System variable types follow RISC OS. A macro is held in the OS layer as the byte 1 followed by its text. OS_ReadVarVal with R4 = 3 expands a macro, and otherwise reports it as type 2. OS_SetVarVal with R4 = 1 makes a number variable, which OS_ReadVarVal gives as a word with type 1. Every other type is stored as a string.

OS_ReadArgs fills the buffer in RISC OS's layout: one word per keyword, then the values. A number evaluated with `/E` is the byte 0 followed by four bytes. A string evaluated with `/E` is the byte 1, a 16-bit length and the text.

OS_Byte answers the reasons 0, 13, 14, 15, 16, 17, 19, 21, 70, 71, 106, 112, 113, 117, 118, 121, 122, 124, 125, 126, 127, 128, 129, 130, 131, 132, 134, 135, 138, 152, 161, 163, 165, 166, 167 and 202, and reads and writes the variables &A8 to &FF. The notable answers are these.

| Reason | Answer |
|---|---|
| 0 | With R1 = 0, the error &F7 "RISC OS 5.30". Otherwise R1 = 6. |
| 16 | Sets how many of the joysticks' channels are sampled, at most 4. The number is only kept, and call 189 reads it. |
| 17 | Does nothing: a conversion needs no starting. |
| 19 | Waits for the next fiftieth of a second through `swix_vdu_bank(3, 0)`. |
| 71 | Alphabet 101 (Latin 1) and the country of the keyboard layout in use. |
| 106 | Selects the pointer shape, through `swix_pointer_select()`. |
| 112, 113 | The screen banks, through `swix_vdu_bank()`. |
| 121, 129 | Keyboard scans against the held-keys bitmap in wimpd's mirror. INKEY(-256) gives 6. |
| 124, 125, 126 | The Escape state. |
| 127 | EOF: R1 is a file's handle. Gives R1 0 while there is more to read, 255 at the end. A handle that is not open is error &DE. BASIC's `EOF#` |
| 128 | ADVAL. Channels 0 to 4 are the game controllers ([M34](../minor/M34-game-controllers.md)), and give an error between `Joystick_CalibrateTopRight` and `Joystick_CalibrateBottomLeft`. The last channel read of 1 to 4 is what call 188 reads. Channels 7 and 8 are the pointer from the mirror. Other channels give 0. A buffer count (R1 = 255 - n) gives 0 for the input buffers 0, 1, 2 and 9, and 255 free bytes for every other buffer. |
| 130 | &FFFF. |
| 131 | OSHWM, from the byte variable &B4. |
| 132 | HIMEM, &8000. |
| 135 | Screen mode 28. |
| 152 | The buffer is empty: the C flag is set. |
| 161 | A CMOS byte, through `os_read_cmos()`. |
| 163 | Only R1 = 242 is answered. R2 from 0 to 64 sets the dotted line length, and 0 sets the default, 8. R2 = 65 reads the graphics status, and R2 = 66 reads the sprite status as 0. Other values of R1 are logged. |
| 202 | The keyboard status byte, with Shift (&08) and Ctrl (&40) set as they are held now. |

For a byte variable, the new value is `(old AND R2) EOR R1`, and the old value is returned. Any other reason is logged and the registers are left as they came.

OS_Word answers these reasons:

| Reason | Answer |
|---|---|
| 1, 2 | Read and write the system clock, a monotonic clock plus an offset. |
| 3, 4 | Reason 3 reads the interval timer and reason 4 writes it. |
| 14 | The real-time clock. Sub-reason 0 gives a string in the form `%a,%d %b %Y.%H:%M:%S` ended by CR. 1 gives BCD. 2 converts BCD to a string. 3 gives centiseconds since 1900. |
| 15 | Setting the clock is ignored. |
| 21 | Sub-reasons 3 and 5 move the pointer through wimpd. 4 and 6 read it. 1 and 2 are logged. |

OS_Word with no block in R1 is logged and does nothing. Any other reason, or sub-reason, is logged.

These C entry points serve other parts of libriscos:

- `os_keys_held(uint32_t out[4])` copies the 128-bit held-keys bitmap from wimpd's mirror.
- `swix_pointer_select` is a function pointer. When it is set, OS_Byte 106 calls it with the new pointer shape.
- `swix_pointer_shown` is an `int` that holds the shape OS_Byte 106 last selected. It starts at 1.

### 5.3 MessageTrans

| SWI | Number | What it does |
|---|---|---|
| MessageTrans_FileInfo | &41500 | Gives the size of buffer a messages file needs. |
| MessageTrans_OpenFile | &41501 | Loads a messages file and fills the control block in R0. |
| MessageTrans_Lookup | &41502 | Looks up a token. A result longer than the buffer is cut to it. |
| MessageTrans_MakeMenus | &41503 | Builds menus from a menu definition. |
| MessageTrans_CloseFile | &41504 | Closes the file and clears the control block's first word. |
| MessageTrans_ErrorLookup | &41506 | Looks up an error's token and returns the error. |
| MessageTrans_GSLookup | &41507 | The same as MessageTrans_Lookup. It does no GSTrans. |

A control block is the program's 16-byte block. MessageTrans_OpenFile sets it to {&534D5452 ("RTMS"), slot, 0, 0}, where the slot is an index from 1 to 63. With R0 = 0, or a control block that is not of an open file, a lookup uses the global tokens `NoMem`, `BadParm`, `BadName`, `Escape` and `FileNotFound`.

### 5.4 Territory, dates and OS_Heap

| SWI | Number | What it does |
|---|---|---|
| Territory_Number | &43040 | 1, the UK. |
| Territory_NumberToName | &43043 | "UK". It writes nothing to a buffer of 2 bytes or less. |
| Territory_ReadCurrentTimeZone | &43048 | The zone's name and its offset in centiseconds. A zone called UTC is reported as GMT. |
| Territory_ConvertTimeToUTCOrdinals | &43049 | A five-byte time to UTC ordinals. |
| Territory_ReadTimeZones | &4304A | GMT and BST, with offsets 0 and 360000. |
| Territory_ConvertDateAndTime | &4304B | A five-byte time to a string by a format. |
| Territory_ConvertStandardDateAndTime | &4304C | The standard date and time format. |
| Territory_ConvertStandardDate | &4304D | The standard date format. |
| Territory_ConvertStandardTime | &4304E | The standard time format. |
| Territory_ConvertTimeToOrdinals | &4304F | A five-byte time to local ordinals. |
| Territory_ConvertOrdinalsToTime | &43051 | Local ordinals to a five-byte time. |
| Territory_Collate | &4305D | Compares two strings in the UK territory's order. Case and accents count only between strings that are otherwise the same. R3 bit 0 ignores case, bit 1 accents, and bit 2 takes digits as numbers. |
| Territory_ReadSymbols | &4305E | The UK's number and currency symbols. |
| OS_ConvertStandardDateAndTime | &C0 | The standard format, in local time. |
| OS_ConvertDateAndTime | &C1 | A format, in local time. |
| OS_Heap | &1D | Reasons 0 to 8 on a heap in the program's memory. See the table below. |

The standard formats are these:

| Format | Text |
|---|---|
| Date and time | `%24:%MI:%SE %DY-%M3-%CE%YR` |
| Date | `%W3,%DY %M3 %CE%YR` |
| Time | `%24:%MI:%SE` |

A format understands the codes CS, SE, MI, 12, 24, AM, PM, WE, W3, WN, DY, ST, MO, M3, MN, CE, YR, WK, DN and TZ. `%Z` before a code strips its leading zeros. `%0` writes a zero byte, and `%%` writes `%`.

Territory_ReadSymbols answers reasons 0 to 18. Reasons 0 to 9 give the strings ".", ",", the byte 3, "GBP ", the pound sign &A3, ".", ",", the byte 3, the empty string and "-". Reasons 10 to 17 give the numbers 2, 2, 1, 0, 1, 0, 1 and 1. Reason 18 gives ",". Any other reason gives &1E6.

OS_Heap works as RISC OS 5's kernel does. It takes its reason in R0, the heap's address in R1, a block in R2 and a size in R3:

| Reason | Action |
|---|---|
| 0 | Initialise a heap of R3 bytes. The size must be at least 24 and a multiple of 4, or the call gives &181. |
| 1 | Describe the heap: R2 the largest block that can be claimed, R3 the total free space. |
| 2 | Claim a block of R3 bytes, first fit from the free list and then from the unused part. R2 returns the block, or 0 with &184. |
| 3 | Release the block at R2. |
| 4 | Change the block at R2 by R3 bytes. A larger block may move, and R2 returns its new address. A smaller one stays where it is, and the rest is freed. When no more than the size word would be left, the block is freed and R2 is -1. |
| 5 | Change the heap's size by R3 bytes. R3 returns the change made. A heap asked to shrink below its used part shrinks as far as that, and the call gives &187. |
| 6 | Read the size of the block at R2, its size word included, into R3. |
| 7 | Claim a block of R3 bytes aligned to R2, a power of 2. When R4 is not 0, the block does not cross a multiple of R4. |
| 8 | As 7, with the alignment measured from the address in R5. |

Any other reason gives &180 "Bad reason code".

A conversion whose result does not fit its buffer gives &1E4 "Buffer overflow". The OS_Heap errors are listed in [section 10](#10-errors-and-failure).

### 5.5 The Toolbox host

| SWI | Number | What it does |
|---|---|---|
| Each module's chunk | 64 SWIs from the module's base | Passed to the module's SWI entry. |
| OS_Module | &1E | Reason 13 extends a block. Reason 18 finds a module by title. Others pass on to the table's own handler. |
| OS_AddCallBack | &54 | Adds a callback of code and R12, up to 32. |
| OS_RemoveCallBack | &5F | Removes one. |
| Filter_RegisterPreFilter | &42640 | Adds a pre-filter, up to 16. |
| Filter_RegisterPostFilter | &42641 | Adds a post-filter with an event mask, up to 16. |
| Filter_DeRegisterPreFilter | &42642 | Removes the pre-filter with the same code, R12 and task. |
| Filter_DeRegisterPostFilter | &42643 | Removes the post-filter with the same code, R12 and task. |
| Wimp_Poll, Wimp_PollIdle | &400C7, &400E1 | Wrapped: callbacks, pre-filters, the poll, post-filters. |

The linked modules are Toolbox, Window, Menu, IconBar, ColourDbox, ColourMenu, DCS, FileInfo, FontDbox, FontMenu, PrintDbox, ProgInfo, SaveAs, Scale and Gadgets. That is 15 modules. The sixteenth of RISC OS Open's set, ToolAction, is staged but not built.

OS_Module 13 extends the block at R2 by R3 bytes with `realloc()`, or gives &101. OS_Module 18 finds a module by its title, and gives R1 the module's index, R3 the address of its `tbmodule` record and R4 its private word, or gives &102.

A filter or a callback is called through a C veneer that takes `uint32_t regs[17]`. R12 holds the value given when it was registered. A callback or filter registered when its table is full is dropped without an error.

A SWI in the chunk of a module whose start failed gives &1E6 "SWI &n is not known".

The component also provides two RISC OS C library functions that the modules call: `_kernel_setenv()` and `_sprintf()`.

### 5.6 TaskManager, Squash and DragAnObject

| SWI | Number | What it does |
|---|---|---|
| TaskManager_EnumerateTasks | &42681 | Four-word entries: handle, name pointer, memory in KB, flags. At most 32 a call. The names are in static storage and stay valid for three further calls. |
| Squash_Decompress | &42701 | Decompresses 12-bit LZW data, as `compress -b 12` writes it. R0 = 8 asks the sizes: workspace 17408 bytes, and R1 = -1. Otherwise the all-at-once form (R0 bit 2) and the restartable form are done. |
| DragAnObject_Stop | &49C41 | Ends the drag through `dragasprite_stop()`. |

TaskManager_EnumerateTasks takes in R0 0, or the value the previous call returned, and a buffer in R1 of R2 bytes. It returns in R0 the value for the next call, which is negative when there are no more tasks, and in R1 the end of what it wrote.

Squash_Decompress takes the flags in R0, the workspace in R1, the input and its size in R2 and R3, and the output and its size in R4 and R5. It returns the status in R0 (0 done) and R2 to R5 moved on past what was used. In the restartable form, bit 0 of R0 continues the operation that uses this workspace and bit 1 says that more input follows. The input is gathered in the process, keyed by the workspace's address, until its last piece, then decoded at once, and the output is given out over as many calls as the caller's buffers need. The status is then 0 done, 1 all the input taken and more wanted, or 2 the output buffer full. Any flags of 16 or more give &924. Squash_Decompress gives status 2 when the output buffer was too small. Its errors are &920 (no memory), &921 (bad address), &922 (bad input) and &924 (bad parameters). The pieces of up to four workspaces are kept at once.

### 5.7 Sockets and the Resolver

The socket SWIs are numbered &41200 to &41218 and &4121A to &41220. They are Creat, Bind, Listen, Accept, Connect, Recv, Recvfrom, Recvmsg, Send, Sendto, Sendmsg, Shutdown, Setsockopt, Getsockopt, Getpeername, Getsockname, Close, Select, Ioctl, Read, Write, Stat, Readv, Writev, Gettsize and Sysctl, and the `_1` forms that take the older `sockaddr` and `msghdr` layouts.

The constants translated between RISC OS and Linux are these:

| Kind | RISC OS values |
|---|---|
| Socket level | SOL_SOCKET &FFFF |
| Socket options | &4 REUSEADDR, &8 KEEPALIVE, &20 BROADCAST, &80 LINGER, &200 REUSEPORT, &1001 SNDBUF, &1002 RCVBUF, &1005 and &1006 the time-outs (two 32-bit words), &1007 ERROR (translated to a BSD number), &1008 TYPE |
| IP options | 1 to 4 and 9 to 13 |
| Message flags | &8 EOR, &10 TRUNC, &20 CTRUNC, &40 WAITALL, &80 DONTWAIT |
| Ioctls | FIONBIO &8004667E, FIONREAD &4004667F, FIOASYNC &8004667D |

Some calls have fixed answers:

- Socket_Stat gives 64 zero bytes with word 2 set to 0140666.
- Socket_Gettsize gives 256.
- Socket_Sysctl answers only CTL_KERN: 1 "RISC OS", 2 "5.30", 3 530, 4 "RISC OS 5.30 (ROSLIN)", 6 262144, and 10 the host name. Setting a value gives EPERM, and anything else gives ENOENT. Too small a buffer gets what fits, with ENOMEM.
- FIOASYNC is remembered, but no Internet event is ever raised.

| SWI | Number | What it does |
|---|---|---|
| Resolver_GetHostByName | &46000 | An IPv4 look-up through `getaddrinfo()` into one static `hostent` with 32-bit pointers, up to 8 addresses with duplicates removed. A host that is not found gives R0 = 1 and R1 = 0. |
| Resolver_GetHost | &46001 | The same look-up, with the name in R0 and not R1. A name that cannot be read is not found. |

A program whose `hostent` would lie above 4 GB, which is one that is not 32-bit clean, gets &1E6 from the Resolver.

A socket's number is its Linux descriptor, moved below 256 so that a program's 256-bit `fd_set` can be used as it is.

`swix_sock_error(int linux_errno)` makes the Internet module's error for a Linux `errno`. The TLS handlers use it.

### 5.8 AcornSSL and URL_Fetcher

AcornSSL's SWIs are &50F80 to &50F8F: Creat, Ioctl, Connect, Shutdown, Close, Getsockopt, Write, Recv, CreateSession, Getpeername, Getsockname, Setsockopt, Stat, Version, Read and Send. AcornSSL_Version gives 109 (version 1.09). AcornSSL_CreateSession gives error 22 when R1's low byte is above 1. AcornSSL_Setsockopt understands two options at level &FFFF: SO_ACORNSSL_HOSTNAME (&11E0), the server's name for verification, and SO_ACORNSSL_PROMPTTIME (&11E1), whether the user may be asked about a certificate.

| SWI | Number | What it does |
|---|---|---|
| URL_Register | &83E00 | Takes a session. |
| URL_GetURL | &83E01 | Starts a fetch. |
| URL_Status | &83E02 | Gives the session's status bits and the bytes so far. |
| URL_ReadData | &83E03 | Copies received bytes into the program's buffer. |
| URL_SetProxy | &83E04 | Accepted. It does nothing. |
| URL_Stop | &83E05 | Ends the fetch. |
| URL_Deregister | &83E06 | Frees the session. |
| HTTP_GetData, HTTP_Status, HTTP_ReadData, HTTP_Stop | &83F80-&83F83 | The same handlers as GetURL, Status, ReadData and Stop. |

### 5.9 Spelling

| SWI | Number |
|---|---|
| Spell_Typo | &80080 |
| Spell_Fuzzy | &80082 |
| Spell_CheckWord | &80083 |
| Spell_AddWord | &80084 |
| Spell_CreateUser | &80088 |
| Spell_LoadUser | &80089 |
| Spell_GetDictionaryName | &8008D |
| Spell_AddToIgnore | &80091 |
| Spell_ImpressionInfo | &80095 |
| Spell_SaveDictionaryWithPath | &80098 |

`libriscos/riscos_spell.h` is the C interface to the same code, for ROSLIN's own programs: `ro_spell_ready()`, `ro_spell_check()`, `ro_spell_suggest()`, `ro_spell_create_user()`, `ro_spell_user_name()`, `ro_spell_add_word()`, `ro_spell_ignore()`, `ro_spell_load_user()` and `ro_spell_save_user()`.

The words are roslin-lang's ([K04](K04-libriscos-os.md) 8.15, docs/LANGUAGE.md): the English chosen in `Choices.Language`, the user's words, and the words ignored are every program's. Spell_CheckWord looks at the words ignored, then the user dictionaries loaded, then roslin-lang. Spell_Typo gives roslin-lang's suggestions, best first, at most 16; Spell_Fuzzy the same without the first. A word added with Spell_AddWord, and every word of a dictionary loaded, is also learnt into `Choices.Language.Words`; Spell_AddToIgnore also ignores it in roslin-lang. ImpressionSpell's user dictionaries (&D84) are read and written. `Spell$Dictionary` names no word list: the lists are `$ROSLIN_RES/Language/en`.

### 5.10 Workers

| SWI | Number | What it does |
|---|---|---|
| Worker_Submit | &C0180 | Submits a job to the program's pool: R1 the kernel, R2 the arguments, R3 how many words, R4 a poll word or 0, R5 a tag. R0 returns the job. There are at most 16 argument words. Without a function of the program's own the kernel is 1, a row of the Mandelbrot set. |
| Worker_Status | &C0181 | Gives the state of the job in R0: R0 its state, R1 its tag. |
| Worker_Result | &C0182 | Gives the result of the finished job in R0: R0 its tag, R1 to R8 its eight result words. R1 bit 0 set on entry keeps the job. |
| Worker_Cancel | &C0183 | Cancels the job in R0. |
| Worker_Info | &C0184 | R0 = 0 gives the threads, the limit, the jobs queued and running, version 300 and the machine number: 183 on aarch64, 62 on x86-64. R0 = 1 sets the pool's limit to R1. |
| Worker_Completed | &C0185 | Gives the next completed job, or 0. R0 may name a poll word. |
| Worker_ShareMemory | &C0186 | R0 = 0 gives back the start address in R1, because the threads share one address space. A start or length of 0 is an error. R0 = 1 and 2 do nothing. |
| Worker_LoadKernel | &C0187 | Always fails with &C018F, because application kernels are not provided. |
| Worker_UnloadKernel | &C0188 | Always fails with &C0181 "Unknown worker kernel". |

A [poll word](../glossary.md#p) is a word in the program's memory that makes Wimp_Poll return when it becomes non-zero. Errors are the worker library's codes, from `worker_error_message()`. Worker_Info with a reason other than 0 or 1 gives the bad-reason error.

The pool is the one in `libriscos/riscos_workers.h`, described in [the shared libraries](../minor/M16-shared-libraries.md).

### 5.11 PDriver

The PDriver SWIs are &80140 to &80155: Info, SetInfo, CheckFeatures, PageSize, SetPageSize, SelectJob, CurrentJob, EndJob, AbortJob, Reset, GiveRectangle, DrawPage, GetRectangle, CancelJob, EnumerateJobs, CancelJobWithError, SelectIllustration and DeclareFont. FontSWI, ScreenDump, SetPrinter and InsertIllustration give the print system's "not here" error.

These C entry points serve the rest of libriscos:

| Function | Used by | What it does |
|---|---|---|
| `swix_pdriver_find()` | OS_Find | Opens a `printer:` name, after GSTrans, as a handle from &C0 to &FF. |
| `swix_pdriver_write()` | OS_BPut, OS_GBPB | Adds bytes to a `printer:` handle's raw text, up to 64 MB. |
| `swix_pdriver_text_canvas()` | Font_Paint | Gives the canvas on which text is recorded as text. |
| `swix_pdriver_image()` | BBC BASIC's printing | Adds a picture to the rectangle's recording, over what is there. |
| `swix_pdriver_vectors()`, `swix_pdriver_path()` | The Draw module | Record a path as a vector path. |
| `swix_font_work_origin` | Wimp_PlotIcon | A hook that sets and restores the work-area origin round a rectangle. |

## 6. Interfaces required

| From | What is used |
|---|---|
| [The SWI layer](K05-swi-layer.md) | The table, `struct swix_entry`, `swix_register()`, `swix_add_service()`, `swix_builtin()`, `swix_swi_now`, `swix_fail()`, `swix_name()`, `swix_carry_now`, `swix_out_now`, `swix_bp()`, the SWI log, and the 32-bit-clean process. |
| [The OS layer](K04-libriscos-os.md) | `ro_host_path()`, `ro_file_path()`, `ro_typed_in()`, `ro_save_path()`, `ro_set_type()`, `ro_set_access()`, `ro_access()`, `ro_file_type()`, `ro_canonical_name()`, the variable, GSTrans, expression and argument calls, `os_read_cmos()` and `os_cli()`. |
| [The Wimp protocol](K02-wimp-protocol.md) | wimpd's mirror: its sequence count, the held keys, the modifiers and the pointer. |
| [The Wimp client](K03-libriscos-wimp.md) | `wimp_screen_size()`, `wimp_move_pointer()`, `wimp_current_task()`, `wimp_is_task()`, `wimp_report_error()`, `dragasprite_stop()`, and the Task Manager's task list. |
| [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) | The redraw's VDU variables, banks, screen memory and picture, and Wimp_Poll's own handler. |
| [The graphics SWIs](K07-swi-graphics.md) | Font_Paint and the Draw module, which call the print hooks. |
| [Printing](K19-printing.md) | The print system's job, page and rectangle calls in `riscos_pdriver.h`, and `riscos::print::draw_on_page()`. |
| [netd and networking](K17-netd.md) | The helper programs `roslin-tls` (`netd/tls.c`) and `roslin-fetch` (`netd/fetch.c`). |
| [The shared libraries](../minor/M16-shared-libraries.md) | `riscos_cell_helper()` to start a helper in a cell, the worker pool and the archive library. |
| [Build, packaging and test](K20-build-test.md) | The Makefile rules, `tools/toolbox-stage.py`, `tools/toolbox-build.sh` and `tools/elf-localize.py`. |
| Linux | POSIX files, `mkstemp()`, `fsync()`, `rename()`, extended attributes, BSD sockets, `getaddrinfo()`, `socketpair()` with `SCM_RIGHTS`, `waitpid()`, `kill()`, `localtime_r()`, `clock_gettime()`, `mmap()` and `/proc/self/exe`. |
| Skia | `SkPictureRecorder`, `SkCanvas`, raster images and paths for print rectangles. |
| BOX | RISC OS Open's Toolbox sources, and Squash's decompressor (`modules/squash/fast.c`). |

The callers of these SWIs are the programs written for RISC OS: [RISC_OSLib and RISC OS's own C programs](K09-risc-oslib.md), the Toolbox programs and [RISC OS's applications](../minor/M10-riscos-apps.md).

### 6.1 How the handlers reach a program

The objects reach a program by three routes, set in the `Makefile`.

1. `swix_fs.c`, `swix_os.c`, `swix_msgtrans.c`, `swix_socket.c`, `swix_ssl.c` and `swix_url.c` are in every program's `lib.a`. Their handlers are named in `swix.c`'s built-in table. `swix_pdriver.cpp`, `swix_territory.c`, `swix_heap.c` and `swix_workers.c` are in `lib.a` too, each with a table of its own. Each gives a function `swix_NAME_register()`, and the list of `libriscos/swix_tables.c`, which `swix.c` calls before its first search, registers them in every program. None of them uses a constructor, a function marked `__attribute__((constructor))` that runs before `main()`: a static link takes an archive's member only when something names one of its symbols, so a constructor alone left the table out (!Forth's f66 did not know OS_ConvertDateAndTime for that reason). `tools/swix-tables.py` fails the build when a file of `lib.a` falls back into that (K05-R25).
2. `swix_ports.c` and `swix_dao.c` are built into `out/<target>/rosc/` and linked only into programs written for RISC OS, as objects, which a link takes whole. !BASIC's engine links `swix_ports.c` too, built beside it. `swix_ports.c` registers its table from a constructor. The handler in `swix_dao.c` is named in the table of `swix_misc.c`, which is built in the same set.
3. `swix_spell.c` is built as an object of its own, for StrongED, and registers its table from a constructor. The same object is in `lib.a`, where a program takes it, and its table, only when it calls `riscos_spell.h`, because it needs roslin-lang, which only such programs link. The Toolbox objects are built from staged sources and linked only into Toolbox programs, with `swix_toolbox.c`, which registers the chunks, the filters and the callbacks from a constructor.

A table registered by `swix_register()` is searched before the built-in table, so a library's handler wins over the built-in one. Two libraries that register the same number are reported once on standard error.

## 7. Data structures

All of these are static arrays in the program's own memory.

| Structure | Where | Contents |
|---|---|---|
| `files[64]`, `filemem[64]`, `filename[64]` | `libriscos/swix_fs.c` | The `FILE *` for each handle, the bytes of an archive member held in memory, and the canonical RISC OS name for OS_Args 7. Slot 0 is unused. |
| `files[64]` of `msgfile` | `libriscos/swix_msgtrans.c` | Each open messages file: its text, its length, whether libriscos allocated it, and the program's buffer. Slot 0 is unused. |
| `byte_vars[0x58]` | `libriscos/swix_os.c` | The OS_Byte variables &A8 to &FF, copied from RISC OS 5.30's initial table. |
| `hp`, `hv` | `libriscos/swix_heap.c` | The heap being worked on: its address, and that address's low 31 bits. One pair to a thread. |
| `mods[]`, `private_word[]`, `alive[]` | `libriscos/swix_toolbox.c` | The linked `tbmodule` records in start order, each module's private word, and whether its start succeeded. |
| `pending[32]` | `libriscos/swix_toolbox.c` | Callbacks, each {code, R12}. |
| `pre[16]`, `post[16]` | `libriscos/swix_toolbox.c` | Filters, each {code, R12, task, mask}. |
| `T[32]` of `ssess` | `libriscos/swix_ssl.c` | AcornSSL sessions. |
| `S[32]` of `sess` | `libriscos/swix_url.c` | URL sessions. |
| `hent` | `libriscos/swix_socket.c` | The Resolver's static `hostent`. |
| `users[9]`, `ignored` | `libriscos/swix_spell.c` | User dictionaries 1 to 8, and the words to ignore. |
| `d`, the backgrounds, the suspended rectangle | `libriscos/swix_pdriver.cpp` | The print rectangle being drawn. |
| `typed_of[64]`, `raw_of[64]`, `name_of[64]` | `libriscos/swix_pdriver.cpp` | For each `printer:` handle: the print system's job, the raw bytes written, and the name it was opened with. |
| `struct tbmodule` | `rlib/toolbox/tbmodule.h` | A linked Toolbox module's record. |

### 7.1 The typed load address

A file's load and execution addresses are made from its type and its modification time. The time is a five-byte count of centiseconds since 1900, computed as (Unix seconds + 2208988800) x 100.

| Word | Bits | Contents |
|---|---|---|
| Load | 20-31 | &FFF |
| Load | 8-19 | The file type |
| Load | 0-7 | The top byte of the date |
| Exec | 0-31 | The low four bytes of the date |

### 7.2 The OS_Heap header

A heap starts with four words. The last three are offsets:

| Offset | Field | Meaning |
|---|---|---|
| 0 | magic | &70616548, "Heap" |
| 4 | free | The first free block, as an offset from this word, or 0 |
| 8 | base | The end of the used part, from the heap's start |
| 12 | end | The end of the heap, from its start |

Each block is preceded by a four-byte size word. Sizes include that word, go in steps of 4 bytes and are at least 8. A free block holds {link, size}, and its link is the offset from it to the next free block, or 0. The free list is kept in address order and neighbouring free blocks are joined.

### 7.3 The Toolbox module record

Each linked module exports one record, `tbmodule_<Name>`. The header declares it under `#pragma pack(push, 8)`, so that it keeps its natural layout whatever packing the staged sources are built with:

| Field | Meaning |
|---|---|
| `title` | The module's title, as OS_Module 18 finds it. |
| `swi_base` | The first SWI of its chunk, or 0 if it has none. |
| `init(tail, podule, pw)` | The start entry. |
| `final` | The end entry. It is never called. |
| `swi(n, regs, pw)` | The SWI entry, given the offset in the chunk. |
| `service(service, regs, pw)` | The service call entry. |
| `swi_names` | The chunk's SWI names. |

### 7.4 The AcornSSL session

| Field | Meaning |
|---|---|
| `used` | The slot is taken. |
| net fd | The program's network socket. |
| `adopted` | The socket came from CreateSession and belongs to the program. |
| data fd | The plaintext end of the stream pair to the helper. |
| ctl fd | The control end of the packet pair to the helper. |
| state | 0 not begun, 1 handshake, 2 ready, 3 failed. |
| pid | The helper's process id. |
| nbio | The socket is non-blocking. |
| prompt | The user may be asked about a certificate. |
| errn, why | The stored error number and text, at most 300 bytes. |
| host | The server's name for verification, at most 256 bytes. |

### 7.5 The URL session

A URL session holds these fields:

- the helper's process id
- the helper's output, error and input descriptors
- the request text, and how much of it has been sent
- the received bytes, with their length, their capacity and the total read
- whether the end has been reached, and the helper's exit code
- the HTTP status code
- the failure text, at most 256 bytes
- the RISC OS status bits

### 7.6 The user dictionary file

ImpressionSpell's user dictionary has file type &D84.

| Offset | Contents |
|---|---|
| 0 | The dictionary's name in upper case, at most 12 bytes |
| 12 | The lowest letter-list offset |
| 16 | "ForeignUDict" |
| 28 | 26 words: the offset of each letter's list |

Each letter's list holds its words without their first letter, in upper case. A word is followed by the byte 2 when another word follows and by 1 after the last. The file's length is a multiple of 8192 bytes and its last byte is 0. The lists are written from the end of the block, in the order in which their letters were first used.

## 8. Behaviour

### 8.1 Finding a file by a RISC OS name

1. `swix_name()` copies the name from the program's memory, up to the first control character.
2. `resolve()` turns it into a Linux path with `ro_host_path()`, which applies GSTrans, path variables and the swap of `.` and `/`, and then calls `stat()`.
3. If the path does not exist, the directory is searched for `leaf,xxx` with `ro_typed_in()`, which uses the OS layer's cache of the directory's names.
4. If the typed Linux path does not fit its buffer, the path is set empty and the name is treated as not found. A name is never cut short.
5. If nothing is found, `in_archive()` checks whether part of the path is a file of an archive type. If so, and the name is inside the archive rather than the archive itself, the archive library serves the call (see [section 8.4](#84-archives)).
6. Otherwise the reason goes on with a name that does not exist. A read of the catalogue gives R0 = 0, and most other reasons give &D6.

```mermaid
flowchart TD
    Name["RISC OS name from the program"]
    Host["ro_host_path: GSTrans, path variables, swap"]
    Stat{"Exists?"}
    Typed{"leaf,xxx in the directory, and it fits?"}
    Arc{"Inside an archive?"}
    Done["Linux path"]
    ArcLib["Archive library"]
    Missing["Not found: R0 = 0 or &D6"]
    Name --> Host --> Stat
    Stat -- "yes" --> Done
    Stat -- "no" --> Typed
    Typed -- "yes" --> Done
    Typed -- "no" --> Arc
    Arc -- "yes" --> ArcLib
    Arc -- "no" --> Missing
```

### 8.2 Saving a whole file

OS_File 0, 7, 10 and 11 save or create a whole file.

1. The type is taken from R2. Reasons 10 and 11 use R2 AND &FFF. Reasons 0 and 7 use the type in the load address, or &FFD if the load address is not typed.
2. R5 must not be below R4, or the call gives &CB. Reasons 0 and 10 compare the whole registers, because a 64-bit program's two addresses may lie either side of a 4 GB boundary. Reasons 7 and 11 compare the low 32 bits. The length written is always the low 32 bits of R5 minus R4.
3. `save_path()` makes the Linux path. For a new RISC OS-form name it translates the directory and appends the leaf. It refuses with &D6 a RISC OS-form name whose directory does not exist, rather than make a file named after the whole string.
4. `ro_save_path()` gives `dir/leaf,xxx`. An existing file with the same leaf and a different type is noted as the old file.
5. `write_file()` refuses with &C1 an existing ordinary target that cannot be written. It makes a temporary file `path.XXXXXX` beside the target with `mkstemp()`, or gives &CC when that name does not fit 1100 bytes. It writes every byte, or sets the length with `ftruncate()` for a create. It sets the mode to the target's old mode, or to 0666 less the umask, and copies the target's RISC OS attribute byte when the target existed (the `user.riscos.attr` extended attribute on Linux, `riscos.attr` on macOS).
6. The temporary file is synced with `fsync()`, closed, and renamed over the target. The old differently-typed file is then removed.

A symbolic link, a device, a pipe, a file with more than one hard link, or a file in a directory that refuses `mkstemp()` is written in place with `fopen()` instead. A write that fails gives &C1, or &C6 when the disc is full. If any step of the temporary-file route fails, the temporary file is removed and the target is left as it was. The in-place route has no such guarantee.

```mermaid
sequenceDiagram
    participant P as Program
    participant FS as fs_file
    participant L as Linux
    P->>FS: OS_File 10, name, type, start, end
    FS->>FS: save_path and ro_save_path
    FS->>L: mkstemp beside the target
    FS->>L: write, fchmod, copy the attribute
    FS->>L: fsync and close
    FS->>L: rename over the target
    FS->>L: unlink the old typed name
    FS-->>P: no error, registers unchanged
```

### 8.3 Opening, reading and closing a file

1. `fs_find()` first offers the name to `swix_pdriver_find()`. A `printer:` name becomes a print handle (see [section 8.11](#811-the-print-rectangle-loop)).
2. A close always frees the handle. If bytes written could not be kept, at the close or at an earlier call, the close gives the error. A close with R1 = 0 closes all 63 slots and gives the first error.
3. A directory gives handle 0, or the error &A8 when R0 bit 2 is set.
4. Reason &8x on a missing file creates it as type &FFD through `save_path()`.
5. The first free slot from 1 to 63 is taken, or the call gives &C0 "Too many open files". The canonical name is kept for OS_Args 7. If `fopen()` fails, the call gives &D6 when R0 bit 3 is set, and handle 0 otherwise.
6. OS_BGet, OS_BPut, OS_GBPB and OS_Args then work on the slot's `FILE *`. A handle is read from its register as 32 bits. OS_BPut and a writing OS_GBPB on a handle opened for reading give &C1.
7. Bytes written wait in the `FILE *`'s buffer, so a full disc is often seen only when they are flushed. OS_Args 1 to 6 and 255 flush first and report it, and so does the close. OS_Args 255 with handle 0 flushes every file. The error is &C6 `'<name>' could not be written: the disc is full`, or &C1 for any other reason.

OS_GBPB 1 to 4 return R2 advanced past the bytes moved, R3 the bytes not moved, and R4 the new pointer. The C flag is set when fewer bytes than asked were moved. A position in R4 that cannot be reached gives &B7 "Outside the file". On a `printer:` handle, reasons 1 and 2 add the bytes to the job's raw text and report them all moved.

### 8.4 Archives

An archive, such as a Zip file, appears as a directory through the archive library (`libriscos/riscos_archive.h`). Inside an archive:

- OS_File serves reasons 0, 5, 6, 8, 10, 12, 13, 14, 16, 17, 20, 21, 23 and 255 through the archive library. Other reasons give &1E6. A save fails with &C1, a delete with &C3, and a load of a member that is not a file with &D6.
- OS_Find opens a member for reading only. The member is read whole into memory and opened with `fmemopen()`, or as `/dev/null` when it is empty. Opening for writing gives &1E6.
- OS_GBPB 9 to 12 on a name that is not a Linux directory are passed to `fs_gbpb_archive()`. It answers for an archive, or a directory inside one, with entries in reason 10's layout whatever the reason: five words (load, exec, length, attributes, object type) and the name, padded to a word.

### 8.5 Looking up a message

1. MessageTrans_OpenFile loads the whole file, found through `ro_file_path()`, so that `Messages` finds `Messages,fff`. The name ends at any control character. If R2 is a buffer, its first word holds the length and the text follows at R2 + 4. Otherwise libriscos allocates the memory.
2. The control block is set to {&534D5452, slot, 0, 0}.
3. MessageTrans_Lookup reads the token from R1, up to a control character or `:`.
4. Each line that does not start with `#` is scanned. A line may hold several tokens separated by `/`, and a `?` in a file's token matches any character.
5. If the token is not found, the text after `:` in R1 is used. If there is none, the call gives &AC2 "Message token ... not found".
6. With R2 = 0, the call returns a pointer to the message in the file's text, ended by a control character. Otherwise `%0` to `%3` are replaced by the strings at R4 to R7, `%%` becomes `%`, and the result is copied into R2's buffer.
7. MessageTrans_ErrorLookup reads the token from the error block at R0 and the control block from R1. It does the substitution into the error block at R2, or into a static block when R2 = 0. A token that is not found is replaced by the text after its `:`, or by the token itself, and never gives &AC2. It keeps the error number and returns the block as the SWI's error.

```mermaid
stateDiagram-v2
    [*] --> Free
    Free --> Open : OpenFile
    Open --> Open : Lookup, ErrorLookup, MakeMenus
    Open --> Free : CloseFile clears word 0
```

### 8.6 Building menus from messages

MessageTrans_MakeMenus reads a menu definition and writes Wimp menu blocks.

1. For each menu, the title token is looked up. An unknown token stands for itself. Four colour bytes and the item height and gap bytes follow.
2. The menu has a 28-byte header. Each item is a token followed, at the next word boundary, by three words: the item flags, the submenu's offset from this menu, and the icon flags.
3. A writable [indirected](../glossary.md#i) item has the text copied into its existing buffer. An indirected item points at the message in the file. Otherwise the first 12 characters are put in the item.
4. The menu's width is (longest - 3, or longest) x 16 + 12 [OS units](../glossary.md#o). The last item has bit 7 of its flags set. A zero byte ends the definition.
5. The room in the buffer is checked at 28 bytes per menu and 24 per item, and is not reduced as items are written. This is how RISC OS's module behaves.

### 8.7 Starting the Toolbox and calling a Toolbox SWI

The Toolbox starts at its first SWI, or at the first OS_Module 18.

1. `start()` refuses with &1E6 "The Toolbox is for a 32-bit-clean program" unless the program is 32-bit clean.
2. Each module's start entry is called in order, Toolbox first, with an empty command tail, podule 0 and its private word. A module whose start fails is marked dead. If the Toolbox module itself fails, the start is abandoned, its error is returned, and the next Toolbox SWI tries the start again.
3. Pending callbacks are run.
4. `module_swi()` finds the module whose chunk holds the SWI number, copies the ten registers into a `_kernel_swi_regs` of `int`s, calls the module's SWI entry with the offset in the chunk, copies the registers back as 32-bit values, and runs the callbacks. A dead module's chunk gives &1E6.

A service call to OS_ServiceCall goes to `service_call()`, added with `swix_add_service()`. It passes the registers to each live module's service entry until one sets R1 to 0.

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> Starting : first Toolbox SWI or OS_Module 18
    Starting --> NotStarted : not 32-bit clean, or Toolbox init fails
    Starting --> Running : each module alive or dead
    Running --> Running : SWI to a live module's chunk
```

There is no finalisation. No module's end entry is called.

### 8.8 Polling in a Toolbox program

In a program that links the Toolbox, Wimp_Poll and Wimp_PollIdle are registered in front of the table's own handlers.

1. The callbacks are run.
2. Each pre-filter whose task is 0 or the current task is called with R0 the poll mask, R1 the block and R2 the task. The R0 it returns becomes the mask.
3. The table's own Wimp_Poll or Wimp_PollIdle is called through `swix_builtin()`.
4. Each post-filter whose task is 0 or the current task, and whose mask does not have the event's bit set, is called with R0 the event code, R1 the block and R2 the task. The mask is tested only for event codes below 32. If the table's poll returns an error, that error is returned at once. If it returns R0 = -1, the event is claimed and the poll starts again from step 1. Otherwise its R0 replaces the event code.
5. The final event code is returned in R0.

```mermaid
sequenceDiagram
    participant P as Toolbox program
    participant H as Toolbox host
    participant F as Filters
    participant W as Wimp_Poll handler
    P->>H: Wimp_Poll
    H->>H: run callbacks
    H->>F: pre-filters with the mask
    H->>W: swix_builtin
    W-->>H: event
    H->>F: post-filters with the event
    alt claimed
        H->>H: poll again
    else not claimed
        H-->>P: event code in R0
    end
```

### 8.9 An AcornSSL session

1. AcornSSL_Creat makes a socket and takes a session handle from 1 to 32. AcornSSL_CreateSession adopts a socket the program already has.
2. Connect, the name calls, Stat and Getsockopt run on the network socket itself. Setsockopt stores the host name and the prompt flag, and passes any other option to the socket. The host name must be one word with no space or control character, or the call gives error 22 (EINVAL). Ioctl's FIONBIO marks the session non-blocking, and before the TLS has begun it also sets the socket. FIONREAD on a ready session counts the plaintext waiting. Other ioctls go to the socket. Shutdown goes to the socket before the TLS has begun, and to the plaintext pair after.
3. The first Send, Recv, Write or Read calls `begin()`. It makes a stream socket pair for the plaintext and a packet socket pair for control. It starts `roslin-tls` with `riscos_cell_helper()`, with no network, on descriptors 3 (control), 2 (standard error) and 4 (the certificate exceptions file, or `/dev/null`).
4. It sends the control message `GO`, the host name (or `-`) and the prompt flag, separated by tabs, and passes the network socket and the helper's plaintext end with `SCM_RIGHTS`.
5. `hear()` reads the helper's control messages. `OK` means the session is ready. `ERR` with a number and text means it failed, and number 2 means the certificate. `CERT` with flags, subject, SHA-256 fingerprint and reason asks `confirm()`.
6. `confirm()` answers `ACCEPT once`, `ACCEPT always` or `DENY`, separated from its word by a tab. The user's OK gives `ACCEPT once`. Only the test variable `ROSLIN_SSL_CONFIRM` can give `ACCEPT always`. On `ACCEPT always` the host and fingerprint are added to the exceptions file.
7. A blocking session waits in `poll()` for 30 s at a time until the handshake ends. A non-blocking session in its handshake gives error 57 (ENOTCONN), "Handshake error (state -1)", until it is ready.
8. After the handshake, data passes over the plaintext pair.
9. AcornSSL_Close closes the data and control ends, waits up to 200 ms for the helper, sends SIGTERM, waits up to 500 ms more, then sends SIGKILL. It closes the network socket unless the session adopted it.

`confirm()` asks the user with Wimp_ReportError, flags 7 (OK and Cancel, with Cancel the default), and shows the fingerprint in groups of four characters. A program that is not a Wimp task always answers `DENY`.

```mermaid
stateDiagram-v2
    [*] --> NotBegun : Creat or CreateSession
    NotBegun --> Handshake : first Send, Recv, Write or Read
    Handshake --> Ready : OK
    NotBegun --> Failed : helper not started or not told
    Handshake --> Failed : ERR or helper ended
    NotBegun --> [*] : Close
    Handshake --> [*] : Close
    Ready --> [*] : Close
    Failed --> [*] : Close
```

In the failed state every Send, Recv, Write and Read returns the stored error: &813F22 when the helper reported a certificate failure, and &813F21 otherwise. A ready session has no further state change. If the helper ends after the handshake, the program sees the plaintext socket's own errors, as BSD numbers.

```mermaid
sequenceDiagram
    participant P as Program
    participant S as swix_ssl.c
    participant T as roslin-tls in a cell
    participant N as Server
    P->>S: AcornSSL_Send
    S->>T: start with fds 2, 3, 4
    S->>T: GO host prompt, with the socket and plaintext end
    T->>N: TLS handshake
    T-->>S: CERT flags subject sha256 reason
    S->>P: Wimp_ReportError: accept?
    S-->>T: ACCEPT once or DENY
    T-->>S: OK
    S->>T: plaintext
    T->>N: encrypted data
```

### 8.10 A URL fetch

1. URL_Register takes a session from 1 to 32.
2. URL_GetURL resets the session. It checks the method (1 GET, 2 HEAD, 3 OPTIONS, 4 POST, 8 PUT, 16 DELETE) and the scheme, which must be `http` or `https`. A URL holding CR or LF is refused.
3. The request is the URL and a newline, followed for POST and PUT by the data. The data's length is R5, or the length of the string when R5 is 0.
4. Pipes for the helper's output and errors, made with `pipe2()` and `O_CLOEXEC`, and a socket pair for its input are made. `roslin-fetch` is started in a cell with network access, with the arguments {program, method, `-`, user agent} and descriptors 0, 1 and 2.
5. The request is sent without blocking. The input is closed once all of it has gone.
6. URL_Status and URL_ReadData call `pump()`. It reads in chunks of 16 KB into a buffer that starts at 64 KB and doubles, and stops reading when 1 MB is unread. It reads the HTTP status code from the `HTTP/x nnn` line.
7. At the end of the output, the first line of the helper's error text is read and its exit code is collected with `waitpid()`. The status loses 16 (in progress) and gains 32 (all the data has come) when the exit code is 0, or 64 (aborted) otherwise. A failed send whose helper exited 0 is reported as curl's error 55.
8. A fetch that fails with no data gives the error &80DE10 + (exit code AND 15), "The fetch failed: ..." with the helper's text.

URL_ReadData returns in R4 the bytes copied, and in R5 the bytes left once the end has been reached, or -1 before then. URL_Status returns the status in R0, the HTTP status code in R2 and the bytes received so far in R3. The status bits are 1 connected, 2 request sent, 4 data sent, 8 the status line has come, 16 transfer in progress, 32 all the data has come and 64 aborted. If the buffer cannot grow, the transfer is aborted.

URL_GetURL takes a user agent from R6 only when bit 1 of R0 is set. URL_Stop ends the helper with SIGTERM and sets 64 if the end had not been reached. URL_Deregister and a new URL_GetURL do the same before they reset the session.

```mermaid
stateDiagram-v2
    [*] --> Free
    Free --> Used : Register
    Used --> Fetching : GetURL, status 1
    Fetching --> Fetching : data arrives, status 1, 2, 4, 16, then 8
    Fetching --> Done : end and exit code 0, status 32
    Fetching --> Aborted : end and exit code not 0, or Stop, status 64
    Done --> Fetching : GetURL
    Aborted --> Fetching : GetURL
    Used --> Free : Deregister
    Fetching --> Free : Deregister
    Done --> Free : Deregister
    Aborted --> Free : Deregister
```

### 8.11 The print rectangle loop

A program prints by drawing each page through PDriver's rectangle loop. The print system in [Printing](K19-printing.md) holds the jobs and pages.

1. OS_Find on `printer:` or `printer:Name`, after GSTrans, opens a job with the print system and gives a handle &C0 + n. Opening for reading gives &C5.
2. PDriver_SelectJob makes the handle's job current, with a title. PDriver_GiveRectangle stores each rectangle's background colour against its id.
3. PDriver_DrawPage and PDriver_GetRectangle end the previous rectangle and keep it, ask the print system for the next one, and begin drawing it. Beginning starts an `SkPictureRecorder` over the rectangle's box, starts a raster picture through the VDU's redraw hook filled with CLEAR (&01FE0300), and paints the background unless it is white (&FFFFFF00).
4. While the program draws, Font_Paint calls `swix_pdriver_text_canvas()` and the Draw module calls `swix_pdriver_path()`. Each first moves the pixels drawn so far onto the picture as a cropped image, in which pixels still CLEAR are transparent. It then records the text, or the path, clipped to the graphics window and scaled by 1/256.
5. Ending a rectangle puts the remaining pixels on, finishes the picture, and gives it to `riscos::print::draw_on_page()` translated to the box's origin.
6. PDriver_SelectJob with 0 in the middle of a rectangle suspends it. What has been drawn is kept, and drawing resumes later on a clear picture without the background.
7. When the handle is closed and the job queued no pages, the raw bytes written with OS_BPut or OS_GBPB are printed as text with `pdriver_print_text()`, titled with the name after `printer:`.

Paths keep the Draw module's elements: move (2, 3), gap (7), line (8), curve (6) and close (4, 5). A fill with `how` = 1 uses the even-odd rule, and other fills the non-zero rule. A path with `how` = 2 is recorded as a stroke of width 0.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Drawing : DrawPage or GetRectangle gives a rectangle
    Drawing --> Drawing : next rectangle#58; keep and begin
    Drawing --> Suspended : SelectJob 0
    Suspended --> Drawing : SelectJob again, clear picture
    Drawing --> Idle : no more rectangles, EndJob or close#58; keep
    Drawing --> Idle : AbortJob, CancelJob or Reset#58; discard
```

### 8.12 Spelling

1. The word list is roslin-lang's, for the English chosen in `Choices.Language` ([K04](K04-libriscos-os.md) 8.15).
2. A check looks in the ignore list, then in user dictionaries 1 to 8 without regard to case, then asks roslin-lang.
3. Spell_Typo gives roslin-lang's suggestions, best first. Spell_Fuzzy gives the same list without its first word.
4. At most 16 suggestions are given, and only those that fit the caller's buffer. In the SWIs each is ended by CR.
5. Spell_LoadUser reads a &D84 file and rebuilds the order of its letters from their offsets, highest first. Spell_SaveDictionaryWithPath writes the file in that order from the end of a block whose size is a multiple of 8192 bytes, and adds `,d84` if the leaf has no suffix.

## 9. Concurrency and resources

The component assumes that the program's main thread makes the calls. Its state is plain static data with no locks: the open files, the messages files, the OS_Byte variables, the sound state, the callbacks and filters, the session tables, the dictionaries and the print state. The error block that `swix_fail()` returns is thread-local, one per thread, in `libriscos/swix.c`.

Reading wimpd's mirror takes no lock. The mirror is guarded by a [seqlock](../glossary.md#s): the reader copies the held keys or the pointer and retries while the sequence count is odd or has changed, up to 1000 times (HLD-R03).

The Worker SWIs hand jobs to the program's own thread pool. The jobs run on other threads of the same process, so they share its memory.

AcornSSL and URL_Fetcher talk to their helpers through sockets and pipes:

- A blocking AcornSSL session waits in `poll()` for 30 s at a time until its handshake ends.
- A URL fetch does not wait for data. It moves forward only when the program calls URL_Status or URL_ReadData. If the program stops reading, reading from the helper stops once 1 MB is held unread, the helper's pipe fills, and the helper waits.

Each helper is one child process per session. An AcornSSL session's child is ended when the session closes. A URL session's child is collected with `waitpid()` when its output ends, and is sent SIGTERM and collected by URL_Stop, URL_Deregister or a new URL_GetURL.

Toolbox callbacks are guarded by a flag, so that a callback that makes a Toolbox SWI does not run the callbacks again inside itself.

Socket descriptors are moved below 256 with `F_DUPFD_CLOEXEC`, starting at 3. A program with no free descriptor below 256 gets EMFILE.

## 10. Errors and failure

A handler returns a RISC OS error block made by `swix_fail()`. The SWI layer returns it with the V flag for an X SWI, and treats it as fatal for a non-X SWI. [The SWI layer](K05-swi-layer.md#10-errors-and-failure) describes both cases.

| Group | Error numbers |
|---|---|
| FileSwitch | &D4 disc not known, &C6 the disc is full, &D6 not found, &A8 is a directory, &41C is a file, &C1 could not be written, &C3 could not be deleted, &CB end below start, &CC bad file name, &DE channel not open, &B7 outside the file, &C0 too many open files, &C5 a printer opened for reading |
| Variables and strings | &124 variable not found, &1E4 buffer overflow, &FD string not recognised, &161 to &169 expression errors |
| MessageTrans | &D6 messages file not found, &AC2 token not found, &1E4 buffer overflow |
| OS_Heap | &180 bad reason, &181 cannot initialise, &182 bad heap, &183 heap corrupted, &184 heap full, &185 not a heap block, &186 cannot extend the heap, &187 cannot shrink |
| OS_Module | &101 no memory, &102 module not found |
| Squash | &920, &921, &922, &924 |
| Sockets | The BSD error number, with its text |
| AcornSSL | &813F21 handshake, &813F22 certificate refused, &813F23 not a handle, &813F24 too many sessions, and the socket numbers 57 and 22 |
| URL_Fetcher | &80DE01 too many sessions, &80DE02 not a session, &80DE03 bad method, &80DE04 no protocol module, &80DE05 no memory or pipe, &80DE06 fetcher not started, &80DE10 to &80DE1F fetch failed |
| Workers | &C0180 plus the worker error code |
| PDriver | The print system's codes, with `pdriver_error_text()` |
| Not provided | &1E6, "... is not on ROSLIN" |

The BSD numbers that programs most often test are EWOULDBLOCK 35, EINPROGRESS 36, ENOTCONN 57 and ECONNREFUSED 61.

Some failures are not errors, as on RISC OS:

- OS_File 5 on a missing object gives R0 = 0.
- OS_File 6 on a missing object does nothing.
- OS_Find without bit 3 on a missing file gives handle 0.
- OS_File 8 on an existing directory does nothing.

Some failures are refused rather than half done:

- A failed save leaves the target as it was (K08-R05).
- A name too long for its buffer is refused (K08-R08).
- A RISC OS-form name in a missing directory is refused (K08-R09).
- OS_File 16 or 255 with a non-zero low byte in R3, which asks for the file's own load address, gives &1E6 "Loading ... at its own address is not on ROSLIN".

A SWI answered only in part is recorded by `swix_part()` in the program's SWI log, `SWILogs/<program>,fff`. This is how OS_Byte, OS_Word and other reasons that are not answered are made visible.

## 11. Configuration

| Setting | Effect |
|---|---|
| `$ROSLIN_HOME` | The user's home. AcornSSL's exceptions file is `$ROSLIN_HOME/Choices/WWW/AcornSSL/CertExcept`. The time zone follows `$ROSLIN_HOME/Choices/Time`. |
| `$ROSLIN_RES` | The resources directory: the Toolbox's `Resources/<Module>` files and roslin-lang's word lists. The default is set at build time by `ROSLIN_DEFAULT_RES`. |
| `$ROSLIN_TLS`, `$ROSLIN_FETCH` | The helper programs' paths. |
| `$ROSLIN_CA_BUNDLE` | The certificate bundle given to the helpers. Without it, `/roslin/Apps/!NetSurf/Resources/ca-bundle.txt` is used when it can be read. |
| `$ROSLIN_SSL_TESTING`, `$ROSLIN_SSL_CONFIRM` | For tests only. With `ROSLIN_SSL_TESTING=1`, `ROSLIN_SSL_CONFIRM` (`once`, `always` or `deny`) answers the certificate question in place of the user, and a line on standard error says so. |
| `$ROSLIN_SWI_TRACE` | Traces file creation and the Toolbox's module starts and SWIs, and installs a report of SIGSEGV and SIGBUS in a Toolbox program that has no handler of its own. |
| `$ROSLIN_SWILOG` | Controls the SWI log, as [the SWI layer](K05-swi-layer.md#11-configuration) describes. |

The time zone is applied by `rl_zone_follow()` (`proto/time_choices.h`), which sets `TZ` from `Choices/Time` when that file changes.

At build time the `Makefile` sets the Toolbox's module list (`TB_MODULES`) and its compiler flags (`TB_CFLAGS`). The Toolbox sources are staged from BOX by `tools/toolbox-stage.py`, which declares the pointer fields of their structures `__ptr32 __uptr` so that the blocks keep RISC OS's 32-bit layout. Each staged source is compiled with `rlib/toolbox/prefix.h` included first, which defines `long` as `int`, packs structures to 4 bytes, defines `__riscos` and undefines `__linux__`. Each module is linked into one object, and `tools/elf-localize.py` makes every symbol local except `tbmodule_<Name>` and the veneers.

## 12. Security

The TLS and HTTP stacks never run inside the calling program (K08-R23, K08-R24). This keeps a fault in parsing a certificate or a response out of the program's memory.

- `roslin-tls` runs in a [cell](../glossary.md#c) with no network. It receives only the session's socket and the plaintext end, through `SCM_RIGHTS`, with standard error, the control socket on descriptor 3 and the exceptions file read-only on descriptor 4.
- `roslin-fetch` runs in a cell with network access, because it opens its own connection.
- Each helper is found in this order: `$ROSLIN_TLS` or `$ROSLIN_FETCH` as given, else beside the program in the directory of `/proc/self/exe`, else `/roslin/bin`. The last two are absolute paths, so without the variable a helper is never searched for on `PATH`, because the helper sees the plaintext (K08-R25). `riscos_cell_helper()` searches `PATH` only for a value with no directory in it.
- A helper starts with a reduced environment: `ROSLIN_CA_BUNDLE` when a certificate bundle is found, `PATH=/bin`, and `ROSLIN_TLS_TRACE` when the caller has it set.
- On a system that has no cells, such as the Mac host, `riscos_cell_helper()` starts the helper without one.
- The URL, which may hold a password, is sent on the helper's standard input and never on its command line (K08-R26).
- Every descriptor is made with `O_CLOEXEC`, so that a later helper does not inherit another session's descriptors.

The certificate exceptions file is written only by `libriscos/swix_ssl.c`. It is created with mode 0600 and its folders with mode 0700. A line is `HOST SHA256`. A host with spaces or control characters, a session with no host, or a fingerprint that is not 64 lower-case hexadecimal characters is never stored. Without `$ROSLIN_HOME`, the file is looked for under `/home`.

A session with no host name fails verification, so the user is asked. The test answer is honoured only when `ROSLIN_SSL_TESTING=1`. Cancel is the default button, and a program that is not a Wimp task always refuses (K08-R27). Control characters in the helper's reason text are replaced before the text is shown.

Saves keep the file's mode and attributes and do not replace a target that cannot be written. Links are written in place, so a save does not turn a link into a separate file (K08-R06, K08-R07).

These rules refine [the security model](../01-high-level-design.md#10-security-and-privilege) and [cells](../01-high-level-design.md#103-cells).

## 13. Limits and performance

| Limit | Value |
|---|---|
| Open files | 63 (handles 1 to 63) |
| Path buffer | 1024 bytes, leaf 256 bytes, typed leaf 300 bytes |
| Messages files open | 63 |
| Message token | 64 bytes |
| OS_ReadVduVariables | 256 variables a call |
| OS_ReadArgs | 64 keywords, keys 512 bytes, arguments 1024 bytes, strings 1024 bytes |
| Sound | 32 voice slots, 8 channels, volume 1 to 127 (127 at start) |
| Toolbox modules | 15, each with a chunk of 64 SWIs |
| Toolbox callbacks | 32 |
| Pre-filters, post-filters | 16 each |
| Library SWI tables | 32 (in `libriscos/swix.c`) |
| Service handlers | 8 (in `libriscos/swix.c`) |
| TaskManager_EnumerateTasks | 32 tasks a call |
| Squash workspace | 17408 bytes |
| Socket descriptors | below 256 |
| Socket iovecs | 64 |
| Resolver addresses | 8 |
| AcornSSL sessions | 32 |
| AcornSSL handshake wait | 30000 ms per `poll()` |
| AcornSSL close | 20 x 10 ms, SIGTERM, 50 x 10 ms, SIGKILL |
| URL sessions | 32 |
| URL unread data | Reading stops at 1 MB, read chunk 16 KB, first buffer 64 KB doubled as needed |
| Printer handles | 64 (&C0 to &FF) |
| Raw printer text | 64 MB per handle |
| Spelling suggestions | 16 |
| User dictionaries | 8 |
| User dictionary file | read up to 1 MB |

## 14. Verification

| Test | What it covers | Requirements |
|---|---|---|
| `tests/stage4test.cpp` part `toolbox`, with `tests/tbtest.c` (suite `stage4-toolbox`) | A Toolbox program written for RISC OS, clicked | K08-R19, K08-R20, K08-R21 |
| `tests/stage4test.cpp` parts `toolbox-help` and `toolbox-calc` (suite `stage4-toolbox`) | RISC OS's own !Help and !TboxCalc, unchanged | K08-R20, K08-R21 |
| `tests/stage4test.cpp` part `toolbox-calc-faults` (suite `stage4-tbfaults`) | !TboxCalc's faults, with the error boxes compared against RISC OS 5.30's | K08-R02 |
| `tests/filestest.cpp`, with the cases of `tests/files/cases.inc` (suite `filestest`) | OS_File, OS_Find, OS_Args, OS_BPut, OS_BGet, OS_GBPB, OS_FSControl and the * commands on real files: a full disc, an unknown disc, shares and sticks, the forms of a name | K08-R03 |
| `tests/stage4test.cpp` part `archives`, with `tests/arcswi.c` (suite `stage4-archives`) | OS_File 17, 16, 10 and 23, OS_GBPB 10 and 4, OS_Find, OS_Args 2 and OS_BGet inside a Zip file | K08-R03, K08-R10 |
| `tests/socktest.c` (suite `socktest`) | TCP, a non-blocking connect and Select, SO_ERROR, FIONREAD, UDP with the old `sockaddr`, Sendmsg and Recvmsg, MSG_TRUNC, Readv and Writev, Gettsize, Sysctl, ECONNREFUSED and the Resolver | K08-R22 |
| `tests/ssltest.c` (suite `ssltest`) | Version, a blocking session with SNI, MSG_PEEK, a non-blocking handshake, CreateSession, an unsigned certificate refused, denied, accepted always and then accepted from the exceptions file | K08-R23, K08-R27 |
| `tests/urltest.c` (suite `urltest`) | GET, HEAD and POST against the test's own server, HTTPS with good and bad certificates, a refused port, HTTP_GetData | K08-R24, K08-R26 |
| `tests/spelltest.cpp` (suite `spelltest`) | Word checks, Typo and Fuzzy, two ImpressionSpell dictionaries read and rewritten byte for byte, and a new dictionary round trip | K08-R29 |
| `tests/libtest.c`, run by `tests/rosappstest.cpp` part `terr` (suite `rosapps-terr`) | MessageTrans_OpenFile and MakeMenus, Territory conversions, UTC ordinals, ReadCurrentTimeZone, Territory_Number and OS_Heap | K08-R15, K08-R16, K08-R17, K08-R18 |
| `tests/swistest.cpp` (suite `swistest`) | The SWI log, the error for an unknown SWI, and a number registered twice | K08-R31 |
| `tests/daotest.c` (suite `rosapps-dao`) | DragAnObject_Start and Stop from a C program | K08-R02 |
| `tests/rosappstest.cpp` part `mojoworkers` (suite `rosapps-mojodraw`) | BOX's Mojo Workers example, unchanged, computing rows on the program's own pool | K08-R32 |
| `tests/rosappstest.cpp` part `print` (suite `ports-print`) | StrongHelp printing to PDF through the PDriver SWIs | K08-R30 |
| The suites for RISC OS's applications | FileSwitch, MessageTrans, OS_Byte and PDriver through Edit, StrongED, Draw, Paint, PipeDream and Ovation. `tests/swilog_check.h` fails a suite on an unexpected SWI log line. | K08-R02, K08-R30, K08-R31 |

The Toolbox and archive parts run on Linux only. On the Mac host they report SKIP. `tests/run-box.sh` puts `roslin-fetch`, `roslin-tls` and the test programs into the [box](../glossary.md#b) before the suites run. [Build, packaging and test](K20-build-test.md#14-verification) describes the runners.

No test is dedicated to K08-R05, K08-R06, K08-R07, K08-R08 or K08-R09. They are exercised by the applications' save tests.

## 15. Known limitations

### 15.1 Files

- OS_File never loads a file at its own load address.
- OS_GBPB 5 to 8 are not provided, and OS_FSControl does not keep a current directory or library.
- OS_Args 0 and 254 give filing system number &15, while OS_FSControl 21 gives &99.
- One set of rules for names, types and errors, for every caller, is designed, and built only in part: `docs/FILES.md`.
- Files inside archives are read-only, and OS_File inside an archive supports only some reasons. Archives are not available on the Mac host.

### 15.2 Kernel

- OS_ReadVarVal does not take wildcards and cannot enumerate variables through R3.
- OS_ReadModeVariable ignores the mode in R0 and always describes the desktop.
- There is no input stream. OS_Byte 129's timed reads time out, OS_Word 0 and OS_Byte 138 are logged, buffers are always empty, and no event is raised.
- The sound SWIs are silent. Voice generators, which are ARM code, never run.

### 15.3 Messages, time and heap

- MessageTrans_GSLookup does not apply GSTrans.
- MessageTrans_MakeMenus does not reduce its room count as it writes items.
- The territory is the UK only. Territory_ReadTimeZones always gives GMT and BST.

### 15.4 Toolbox and others

- The Toolbox needs a 32-bit-clean program on Linux. The modules' end entries are never called. ToolAction is not built.
- Squash only decompresses: there is no Squash_Compress. The restartable form decodes nothing until it has all the input.
- Worker_LoadKernel always fails, because worker kernel files are BOX's ARM code.

### 15.5 Network

- Sockets are IPv4 only. There are no Internet events and no control data in Sendmsg or Recvmsg.
- The Resolver gives at most 8 addresses, in one static `hostent`.
- Sockets and AcornSSL are on Linux only. On another host every socket SWI gives &1E6 "Sockets are on ROSLIN's Linux only", and every AcornSSL SWI gives &1E6 "AcornSSL is on ROSLIN's Linux only".
- AcornSSL and URL_Fetcher each allow 32 sessions. Only four AcornHTTP SWIs are provided, and there is no proxy.

### 15.6 Printing and spelling

- Only one print rectangle is drawn at a time.
- VDU state such as colours and the cursor is not kept across a job's suspension.
- GCOL actions such as EOR are drawn as pixels, not as vectors.
- Spelling is English only, with 8 user dictionaries and at most 16 suggestions.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), in particular [programs](../01-high-level-design.md#33-programs), [files](../01-high-level-design.md#36-files) and [RISC OS names on Linux files](../01-high-level-design.md#112-risc-os-names-on-linux-files).
- [The glossary](../glossary.md).
- [The SWI layer and the 32-bit-clean process](K05-swi-layer.md): the dispatcher, the table, the SWI log and the X-bit rules.
- [libriscos: the OS layer](K04-libriscos-os.md): names, file types, system variables and GSTrans.
- [libriscos: the Wimp client library](K03-libriscos-wimp.md) and [the Wimp protocol](K02-wimp-protocol.md): the mirror and the Wimp calls used here.
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md): the redraw hooks and Wimp_Poll.
- [The graphics SWIs](K07-swi-graphics.md): Font_Paint and the Draw module, which feed the print hooks.
- [RISC_OSLib and RISC OS's own C programs](K09-risc-oslib.md): the programs that call these SWIs.
- [Printing](K19-printing.md): the print system behind PDriver.
- [netd and networking](K17-netd.md): `roslin-tls` and `roslin-fetch`.
- [Sound](K16-sound.md): the sound system that programs written for ROSLIN use.
- [Build, packaging and test](K20-build-test.md): the build of the Toolbox and the test runners.
- [The shared libraries](../minor/M16-shared-libraries.md): cells, workers, archives and spelling.
- [RISC OS's applications](../minor/M10-riscos-apps.md): Edit, Draw, Paint, StrongED and PipeDream.
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md): the task list behind TaskManager_EnumerateTasks.
