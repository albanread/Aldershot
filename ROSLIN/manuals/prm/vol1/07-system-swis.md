# System SWIs

## Introduction and Overview

This chapter describes the system SWIs that libriscos answers: every SWI that is not a Wimp, VDU or graphics call. A program written for RISC OS calls them with RISC OS's registers and memory blocks, and receives RISC OS's results and error numbers. The work is done over Linux inside the calling program's own process. Files are Linux files, messages files are read from disc, time comes from the C library, sockets are Linux sockets, and TLS and HTTP are done by helper processes confined in cells. There is no daemon behind these SWIs and no state shared between programs. Each program has its own open-file table, its own messages files, its own sessions and its own Toolbox.

The Wimp SWIs are described in Volume 2, and the VDU, OS_Plot, sprite, font, ColourTrans and Draw SWIs in Volume 3. Chapter *The SWI layer* describes how a SWI reaches its handler.

| Group | RISC OS module it stands for | Source |
|---|---|---|
| Files | FileSwitch: OS_File, OS_Find, OS_BGet, OS_BPut, OS_GBPB, OS_Args, OS_FSControl | `libriscos/swix_fs.c`, `libriscos/swix.c` |
| Kernel | Variables, GSTrans, expressions, OS_ReadArgs, OS_Byte, OS_Word, clocks | `libriscos/swix_os.c`, `libriscos/swix.c`, `libriscos/swix_classic.c` |
| Messages | MessageTrans | `libriscos/swix_msgtrans.c` |
| Time | Territory Manager, OS_ConvertDateAndTime | `libriscos/swix_territory.c` |
| Heap | OS_Heap (RISC OS 5's HeapMan; docs/HEAPS.md) | `libriscos/swix_heap.c` |
| Toolbox | The Toolbox modules, the Filter Manager, callbacks | `libriscos/swix_toolbox.c` |
| Tasks | TaskManager, TaskWindow, Hourglass, Squash | `libriscos/swix_ports.c`, `libriscos/swix.c` |
| Network | The Internet module, the Resolver, AcornSSL, URL_Fetcher | `libriscos/swix_socket.c`, `libriscos/swix_ssl.c`, `libriscos/swix_url.c` |
| Spelling | ImpressionSpell | `libriscos/swix_spell.c` |
| Workers | The Worker SWIs over the program's thread pool | `libriscos/swix_workers.c` |

## Technical details

### What the ROSLIN label says

Each entry's *ROSLIN* label describes how the SWI differs from RISC OS 5.30, or which part of ROSLIN provides it. Three rules apply to all of them:

- A reason, flag or register that ROSLIN does not provide returns error &1E6 with a text that ends `is not on ROSLIN`, or is answered as nearly as possible and recorded in the program's SWI log as `kind=part`.
- No SWI here has *Interrupts*, *Processor mode* or *Re-entrancy* conditions in RISC OS's sense, because each is an ordinary C function called on the program's thread. Their state belongs to the program and is meant for the program thread.
- Names may be given in RISC OS or Linux form (chapter *The program environment*), and every name a SWI returns is in RISC OS form or a Linux path as the entry says.

### Load and execution addresses

A file's load and execution addresses are derived from its type and date in the typed form. The load address is &FFFtttdd, where ttt is the type and dd the top byte of the date, and the execution address is the low 32 bits of the date, in centiseconds since 1900. Writing an execution address does nothing, because it is derived from the date.

### Atomic saves

A whole-file save (OS_File 0 and 10) to an ordinary file with one link, in a directory where a new file can be created, writes a temporary file, syncs it and renames it into place, so that the target is either replaced completely or left unchanged. The target's mode bits and RISC OS attributes are kept. A symbolic link, a device, a pipe or a file with more than one hard link is written in place, so that the link is kept. A name whose Linux form does not fit the buffer is refused, and so is a save to a RISC OS name whose directory does not exist.

### Archives

An archive file (Zip, Tar and the types SparkFS knows) is treated as a directory by OS_File, OS_Find and OS_GBPB, through the archive library the program has registered (`libriscos/riscos_archive.h`). A file inside an archive can be opened for reading only.

## The SWIs

### Files

### `OS_File` (&08)

**On entry**

| Register | Contents |
|---|---|
| R0 | Reason code |
| R1 | The object's name |
| R2 to R5 | As the reason requires |

**On exit**

The result depends on the reason. The catalogue reasons return the object type in R0 (0 none, 1 file, 2 directory), the load address in R2, the execution address in R3, the length in R4, the attributes in R5 and the file type in R6 (&1000 for a directory).

**Use**

Saves and loads whole files, reads and writes their type and attributes, creates directories and deletes objects, according to the reason code.

| Reasons | Action |
|---|---|
| 0, 10 | Save the block from R4 to R5. Reason 10 takes the type from R2, and reason 0 from the load address in R2 |
| 1, 2, 18 | Write the type, by renaming the suffix. 1 and 2 take it from the load address in R2, 18 from R2 AND &FFF. Reason 1 also writes the attributes from R5 |
| 3 | Write the execution address: does nothing |
| 4 | Write the attributes |
| 5, 13, 15, 17, 20, 21, 23 | Read the catalogue entry |
| 6 | Delete the object. A missing object is not an error |
| 7, 11 | Create a file of R5 minus R4 zero bytes |
| 8 | Create a directory. An existing directory is not an error |
| 9 | Stamp the file with the current time. An untyped file becomes &FFD |
| 12, 14, 16, 255 | Load the file at the address in R2 |
| 19 | Generate FileSwitch's error for the object type in R2: &D6 for 0, &A8 for 2, &41C otherwise |

Reasons 12 to 15 look for the file along a path. R4 is a path string for 12 and 13, and the name of a variable holding one for 14 and 15. When no prefix finds the file, the name alone is tried.

**ROSLIN**

Reasons 16 and 255 with a non-zero low byte in R3 ask for the file's own load address, which ROSLIN files do not have, and return &1E6. Any other reason returns &1E6 `OS_File n is not on ROSLIN`. Saves are atomic, as *Atomic saves* above describes.

**Related SWIs**

OS_Find, OS_GBPB, OS_FSControl

### `OS_Args` (&09)

**On entry**

| Register | Contents |
|---|---|
| R0 | Reason code |
| R1 | File handle |
| R2 | As the reason requires |

**On exit**

R2 depends on the reason.

**Use**

Reads and writes the properties of an open file, such as its pointer, its extent and its filing system, according to the reason code.

| Reason | Action |
|---|---|
| 0 | Read the pointer. With handle 0 it returns the filing system number &15 |
| 1 | Write the pointer |
| 2, 4, 6 | Read the extent |
| 3 | Write the extent, with `ftruncate()` |
| 5 | Read the end-of-file state |
| 7 | Write the canonical name into the buffer R2 of length R5; R5 returns the bytes spare, negative if the name did not fit |
| 8 | Read the image filing system: always 0 |
| 254 | Read the handle's information: R0 &C0 and R2 &15 |
| 255 | Flush the file |

**ROSLIN**

Any other reason returns &1E6. With handle 0, reason 255 flushes every file, and reasons other than 0 do nothing. Bytes written are held in the program until they are flushed. Reasons 1 to 6 and 255 flush them, and return &C6 if the disc is full or &C1 if they cannot be written for another reason.

**Related SWIs**

OS_Find

### `OS_BGet` (&0A)

**On entry**

R1 is the file handle.

**On exit**

R0 is the byte read. At the end of the file C is set and R0 is &FFFFFFFF.

**Related SWIs**

OS_BPut, OS_GBPB

### `OS_BPut` (&0B)

**On entry**

R0 is the byte and R1 the file handle.

**ROSLIN**

On a `printer:` handle the byte is added to that job's raw text (Volume 3, *Printing*). A handle opened for reading returns &C1. A full disc may be reported later, by OS_Args or by the close.

**Related SWIs**

OS_BGet

### `OS_GBPB` (&0C)

**On entry**

| Register | Contents |
|---|---|
| R0 | Reason code |
| R1 | File handle, or a directory's name for reasons 9 to 12 |
| R2 | The buffer |
| R3 | Bytes to move, or names to read |
| R4 | The file position, or the name to start at (0 for the first) |
| R5 | The buffer's size (reasons 9 to 12) |
| R6 | A wildcard to match, or 0 (reasons 9 to 12) |

**On exit**

R3 is the number of bytes not moved, or of names returned. R4 is the new position, or the next name to read (-1 when none remain).

**Use**

Reasons 1 and 2 write, and 3 and 4 read, by handle. Reasons 1 and 3 first move to the position in R4. Reasons 9 to 12 read a directory. Names are sorted by leaf without regard to case, names that start with `.` are skipped, and R6 matches with `*` and `#` without regard to case. Each entry has a header of 0 bytes (reason 9), 20 bytes (10: load, exec, length, attributes, object type), 29 bytes (11: adds an internal name, the inode, and the 5-byte date) or 24 bytes (12: adds the file type to 10), then the leaf and a zero, padded to a word except for reason 9.

**ROSLIN**

Reasons 5 to 8 are recorded as missing and return &1E6. A directory that cannot be opened is tried as an archive, and otherwise returns &D6 `Directory '<name>' not found`.

**Related SWIs**

OS_File, OS_Find

### `OS_Find` (&0D)

**On entry**

R0 is the reason and R1 the file name, or R1 the handle for reason &00.

**On exit**

R0 is the handle, or 0 for a missing file without bit 3.

**Use**

Opens a file for reading or for update, and closes it again. The handle is passed to OS_BGet, OS_BPut, OS_GBPB and OS_Args.

| R0 | Action |
|---|---|
| &00 | Close the handle in R1. R1 = 0 closes every open file |
| &4x | Open for reading |
| &8x | Create a file, or empty an existing one, and open it for update. A new file has type &FFD |
| &Cx | Open an existing file for update |

Bit 2 of R0 makes a directory an error, and bit 3 makes a missing file an error.

**ROSLIN**

Closing a handle that is not open returns &DE `Channel n is not open`. A close returns &C6 if the disc was too full for what was written, or &C1 if it could not be written for another reason. The handle is still closed, so a program must not close it again. A name on a disc that is not known returns &D4 `Disc '<name>' not known`. A `printer:` name opens a print job with a handle from &C0 to &FF.

**Related SWIs**

OS_Args, OS_BGet, OS_GBPB

### `OS_FSControl` (&29)

**On entry**

R0 is the reason code. The other registers are as the reason requires.

**Use**

Controls the filing system, running files, naming file types, and copying, renaming and wiping objects, according to the reason code.

| Reason | Action |
|---|---|
| 0, 1 | Set the current directory or library: recorded as partial and does nothing |
| 2 | An application starts: does nothing, because a task is its own process |
| 3 | As 4, for now; a program should not use it |
| 4 | `*Run` the name and arguments in R1 |
| 18 | Read a type's name into R2 and R3, eight characters padded with spaces |
| 21 | A file handle's filing system: R2 is &99 (HostFS) |
| 26 | Copy R1 to R2, with R3's flags: bit 0 recurse, 1 force, 5 only if newer, 6 delete the source |
| 27 | Wipe the objects R1 names |
| 31 | Read a type from its name in R1 into R2 |
| 37 | The canonical name of R1 into the buffer R2 of R5 bytes; R5 returns the bytes spare |

**ROSLIN**

Reason 12 returns &1E6 `ROSLIN cannot add a filing system`. Any other reason returns &1E6 `OS_FSControl n is not on ROSLIN`. Reason 21 never returns ResourceFS's number, because the Toolbox would read such a handle as the file's address. Reason 27 skips any object whose path does not fit in 1024 bytes, then fails with &C3 `Not all of '<name>' could be wiped`. Reason 31 returns &1E6 `Bad file type '<name>'`. Reason 26 is performed by `*Copy`, without prompts.

**Related SWIs**

OS_File, OS_CLI

### Command line and variables

### `OS_CLI` (&05)

**On entry**

R0 points to the command line.

**Use**

Obeys the line through `os_cli()` (chapter *Commands*).

**ROSLIN**

An error has the number RISC OS 5.30 gives for it (&D6 for something not found, &DC for a syntax error), or &FE where ROSLIN has no other number for it. Its text is the command's, or `Bad command` when that is empty. The line may be at most 1023 bytes.

**Related SWIs**

Wimp_StartTask (Volume 2)

### `OS_ReadVarVal` (&23)

**On entry**

| Register | Contents |
|---|---|
| R0 | The name, which may have wildcards |
| R1 | The buffer |
| R2 | Its size, or negative to ask whether the variable exists |
| R3 | 0, or the name to continue after |
| R4 | 3 to expand a macro, otherwise 0 |

**On exit**

R2 is the length read, or NOT the length when R2 was negative. R3 is the name found. R4 is the variable's type.

**ROSLIN**

The variables are held by wimpd and are the same for every task. A variable that does not exist returns R2 = 0 and the error &124. A macro is reported as type 2 unless R4 = 3 on entry expands it.

**Related SWIs**

OS_SetVarVal

### `OS_SetVarVal` (&24)

**On entry**

| Register | Contents |
|---|---|
| R0 | The name |
| R1 | The value |
| R2 | Its length, or negative to delete the variable |
| R3 | 0, or the name to continue after |
| R4 | The type |

**ROSLIN**

The variable is set in wimpd and every task sees it immediately. Type 1 stores the number in R1 as decimal text, and a macro is stored as the byte 1 followed by its text. Every other type is stored as a string.

**Related SWIs**

OS_ReadVarVal

### `OS_GSTrans` (&27)

**On entry**

R0 is the string, R1 the buffer and R2 its size, with OS_GSInit's flags in bits 29 to 31.

**On exit**

R0 points after the string and R2 is the length. C is set if the result was cut short.

**ROSLIN**

Done by `os_gstrans_flags()` (chapter *The program environment*). An error has number &FD.

**Related SWIs**

OS_EvaluateExpression

### `OS_BinaryToDecimal` (&28)

**On entry**

R0 is a signed number, R1 the buffer and R2 its size.

**On exit**

R2 is the number of characters written, with no terminator.

**ROSLIN**

A buffer that is too small returns &1E4 `Buffer overflow`.

### `OS_GenerateError` (&2B)

**On entry**

R0 points to an error block.

**Use**

Returns the block as the SWI's error.

### `OS_EvaluateExpression` (&2D)

**On entry**

R0 is the expression, R1 the buffer and R2 its size.

**On exit**

For an integer, R1 = 0 and R2 is the value. For a string, R2 is its length in the buffer.

**ROSLIN**

Done by `*Eval`'s evaluator. Its errors have the numbers &162 to &169, and an error with no number of its own has &161.

### `OS_SubstituteArgs` (&43)

**On entry**

| Register | Contents |
|---|---|
| R0 | The arguments |
| R1 | The buffer |
| R2 | Its size |
| R3 | The template |
| R4 | The template's length |

**On exit**

R2 is the length of the result.

**Use**

Substitutes `%0` to `%9` and `%*n` into the template, and appends the arguments after the highest one used.

**Related SWIs**

OS_SubstituteArgs32 &7E, which takes flags in R5: bit 31 set stops the unused arguments being appended

### `OS_ReadArgs` (&49)

**On entry**

R0 is the keyword template, R1 the string to read, R2 the buffer and R3 its size.

**On exit**

R3 is the bytes left in the buffer.

**Use**

The buffer is filled in RISC OS's layout: one word for each keyword, then the values. A number read with `/E` is the byte 0 followed by four bytes, and a string read with `/E` is the byte 1, a 16-bit length and the text.

**ROSLIN**

At most 64 keywords are allowed. An error has number &FD.

### `OS_SWINumberToString` (&38)

**On entry**

R0 is the SWI number, R1 the buffer and R2 its size.

**On exit**

R2 is the length of the name.

**ROSLIN**

The name is taken from the dispatcher's tables, with `X` first for the X form, `OS_WriteI+n` for the OS_WriteI range, or `&` and the number for an unknown SWI.

**Related SWIs**

OS_SWINumberFromString &39, which returns &1E6 `SWI name not known` for an unknown name

### Kernel

### `OS_Byte` (&06)

**On entry**

R0 is the reason, R1 and R2 its parameters.

**On exit**

R1 and R2 depend on the reason.

**Use**

Reads and writes the system's byte-sized settings and answers small queries about it, according to the reason code.

| Reason | Answer |
|---|---|
| 0 | With R1 = 0, the error &F7 `RISC OS 5.30`. Otherwise R1 = 6 |
| 19 | Waits for the next fiftieth of a second |
| 70 | The country: with R1 = 127 it reads 1 (UK) |
| 71 | With R1 = 127, the alphabet: 101 (Latin 1). With R1 = 255, the country number of the keyboard's layout |
| 106 | Selects the pointer shape |
| 112, 113 | The screen banks of a VDU stream |
| 121, 122, 129 | Keyboard scans against the held keys in wimpd's mirror. INKEY(-256) returns 6 |
| 124, 125, 126 | The Escape state |
| 127 | The end of a file. R1 is the file's handle. Gives R1 0 while there is more to read, and 255 at the end |
| 128 | ADVAL. Channels 0 to 4 are the game controllers (volume 3, *Game controllers*). Channels 7 and 8 are the pointer. Other channels return 0 |
| 130 | &FFFF |
| 131, 132 | OSHWM from byte variable &B4; HIMEM &8000 |
| 135 | Screen mode 28 |
| 152 | The buffer is empty: C is set |
| 161 | A CMOS byte, from `os_read_cmos()` |
| 163 | R1 = 242 only: the dotted line length and the graphics status |
| 202 | The keyboard status byte, with Shift (&08) and Ctrl (&40) as held now |

The byte variables &A8 to &FF start at RISC OS 5.30's values. The new value is `(old AND R2) EOR R1`, and the old value is returned.

**ROSLIN**

The reasons answered are 0, 13, 14, 15, 16, 17, 19, 21, 70, 71, 106, 112, 113, 117, 118, 121, 122, 124 to 132, 134, 135, 152, 161, 163, 165, 166, 167 and 202, and the byte variables. Any other reason is recorded in the log and leaves the registers unchanged. There is no CMOS, and `*Configure` settings are kept by the applications that own them.

**Related SWIs**

OS_Word

### `OS_Word` (&07)

**On entry**

R0 is the reason and R1 the block.

**Use**

Reads and writes the clocks and the system's other settings that need a block of parameters, according to the reason code.

| Reason | Answer |
|---|---|
| 1, 2 | Read and write the system clock, a monotonic clock plus an offset |
| 3, 4 | Read and write the interval timer |
| 14 | The real-time clock: sub-reason 0 a string `%a,%d %b %Y.%H:%M:%S` ended by CR, 1 BCD, 2 BCD to a string, 3 centiseconds since 1900 |
| 15 | Setting the clock is ignored |
| 21 | Sub-reasons 3 and 5 move the pointer through wimpd; 4 and 6 read it |

**ROSLIN**

OS_Word with no block, and any other reason or sub-reason, is recorded in the log and does nothing. Sub-reasons 1 and 2 of reason 21 (the mouse's bounding box and step) are recorded, because they belong to the desktop.

### `OS_ReadMonotonicTime` (&42)

**On exit**

R0 is the monotonic clock in centiseconds.

**ROSLIN**

The clock is Linux's `CLOCK_MONOTONIC`. It is the clock that Wimp_PollIdle compares R2 with.

### `OS_ReadLine` (&0E)

**On entry**

| Register | Contents |
|---|---|
| R0 | The buffer, with flags in bits 30 and 31 |
| R1 | Its size |
| R2, R3 | The lowest and highest characters accepted |
| R4 | The character to show in place of each, with bit 30 |

**On exit**

R1 is the length, without the terminating 13. C is set for Escape, and R1 is then 0.

**ROSLIN**

In a task window the line editor reads the line, with history. Otherwise standard input is read up to a line feed or carriage return. A buffer of address or size 0 returns &1E4 `OS_ReadLine: no buffer`. OS_ReadLine32 (&7D) takes the buffer whole from R0 and the flags from R4.

### `OS_ReadSysInfo` (&58)

**On entry**

R0 is the reason.

**Use**

Reads information about the system that a program may need, according to the reason code.

| Reason | Answer |
|---|---|
| 0 | The configured screen memory: the screen's size |
| 1 | R0 28 (the Wimp's mode), R1 1, R2 0 |
| 2 | R0 &FFFFFF00, R1 to R4 0 |
| 3, 4, 5 | R0 and R1 0 |
| 6 | Kernel items, from R2 or the list at R1 |
| 7, 8 | 0 |
| 9 | With R1 0 or 6, the string `ROSLIN`; otherwise 0 |
| 11 | 0: there is no debug port |
| 12, 14 | 0 |
| 13 | R0 1 |
| 15 | R0 15, R1 0 |

**ROSLIN**

Reason 10 and reasons above 15 return &1EC `Unknown OS_ReadSysInfo call`, as the kernel does.

### `OS_PlatformFeatures` (&6D)

**On entry**

R0 is the reason.

**Use**

Reason 0 returns the code features: a 32-bit OS with no 26-bit mode, no SWP and no physical pages, and on AArch64 that SynchroniseCodeAreas is needed. Reason 32 returns no processor vectors and 35 no clear-exclusive routine.

**ROSLIN**

Reasons 33 and 34 (cache and CPU features) concern the ARM core a RISC OS program's code runs on, and are recorded in the log. Other reasons return &1F0.

### `OS_ChangeEnvironment` (&40)

**On entry**

R0 is the handler number, R1 to R3 its address, R12 value and buffer.

**On exit**

R1 to R3 are the previous values.

**ROSLIN**

The 17 handlers are recorded and never called, because they are ARM code. MemoryLimit (0) and ApplicationSpace (14) start as &60000000. A bad number returns &1F7.

### `OS_DynamicArea` (&66)

**On entry**

R0 is the reason. For reason 0, R2 is the size, R5 the maximum (-1 any) and R8 the name.

**Use**

Creates, reads, resizes and removes dynamic areas, which are blocks of memory belonging to the program, according to the reason code.

| Reason | Action |
|---|---|
| 0 | Create an area |
| 1 | Remove the area R1 |
| 2 | Read the area's size, base and maximum |
| 3 | The next area after R1 (-1 for the first); -1 when there are no more |

**ROSLIN**

An area is memory belonging to the program, numbered 256 to 263. There are at most 8 of them, each of at most 32 MB. An area is not shared with any other program. Other reasons return &1E6. OS_ChangeDynamicArea and OS_ReadDynamicArea work on the same areas; errors are &1C0.

### `OS_ReadMemMapInfo` (&51)

**On exit**

R0 is 4096, the size of a page, and R1 is 65536, the number of pages.

**ROSLIN**

The answer is fixed at 256 MB, whatever memory the machine has.

**Related SWIs**

OS_Memory

### `OS_Memory` (&68)

**On entry**

R0 bits 0 to 7 are the reason. For reason 8, bits 8 upwards are the kind of memory, 1 to 5.

**On exit**

R1 is the number of pages of that kind and R2 the size of a page.

**ROSLIN**

Reason 8 gives the RAM (kind 1) as OS_ReadMemMapInfo does, and 0 pages of the other kinds. A kind outside 1 to 5 returns &1ED `Bad parameters`. Any other reason returns &1E6 `OS_Memory n is not on ROSLIN`, because the machine's memory is Linux's.

**Related SWIs**

OS_ReadMemMapInfo, OS_DynamicArea

### `OS_CheckModeValid` (&3F)

**On entry**

R0 is a mode number, a sprite's mode word, or the address of a mode selector.

**On exit**

C is clear if the mode exists. Otherwise C is set, R0 is -1 and R1 is the mode to use in its place.

**ROSLIN**

A number or a mode word is valid if a sprite may have that mode. A mode selector is valid if the desktop is at least as large as it asks for.

**Related SWIs**

OS_ScreenMode

### `OS_ScreenMode` (&65)

**On entry**

R0 is the reason. For reason 2, R2 is the place in the list, R6 the block (0 to count only) and R7 its size.

**Use**

Reason 1 returns the current mode in R1. Reason 2 lists the modes.

**ROSLIN**

The list has one mode, of the desktop's size at 32 bits a pixel. Any other reason returns &1E6 `OS_ScreenMode n is not on ROSLIN`, because the user chooses the desktop's mode in !Display.

**Related SWIs**

OS_CheckModeValid

### `OS_Module` (&1E)

**On entry**

R0 is the reason.

**Use**

Reasons 6 and 7 claim and free a block, and 13 extends one, from the C heap. Reason 18 finds a module that the Toolbox host has linked into the program.

**ROSLIN**

There are no modules and no RMA. Reasons 6 and 13 return &101 when memory runs out. Reasons 18 to 21 return &102 `Module not found` for a module that is not linked in. Any other reason returns &1E6 `OS_Module n is not on ROSLIN`.

### `OS_ServiceCall` (&30)

**On entry**

R1 is the service number, and the other registers as the service requires.

**ROSLIN**

The call is passed to the handlers that libraries linked into the program have added (chapter *The SWI layer*), until one claims it by setting R1 to 0. A service call reaches no other program.

### `OS_Heap` (&1D)

**On entry**

R0 is the reason, R1 the heap, R2 a block and R3 a size. For reasons 7 and 8, R2 is the alignment, R4 a boundary or 0, and for reason 8 R5 is the address the alignment is measured from.

**Use**

Manages a heap in a block of memory that the program supplies, initialising it, claiming and releasing blocks and changing their sizes.

| Reason | Action |
|---|---|
| 0 | Initialise a heap of R3 bytes, at least 24 and a multiple of 4, or &181 |
| 1 | Describe: R2 the largest block that can be claimed, R3 the total free |
| 2 | Claim R3 bytes: R2 the block, or 0 with &184 |
| 3 | Release the block at R2 |
| 4 | Change the block at R2 by R3 bytes; R2 its new address, or -1 when freed |
| 5 | Change the heap's size by R3, never below its used part (&187); R3 the change made |
| 6 | Read the size of the block at R2, its size word included, into R3 |
| 7 | Claim R3 bytes aligned to R2, a power of 2, not crossing a multiple of R4 |
| 8 | As 7, with the alignment measured from R5 |

**ROSLIN**

OS_Heap works as RISC OS 5's kernel does, and keeps its heap layout inside the block the program supplies. Any other reason returns &180 `Bad reason code`.

### `OS_HeapSort` (&4F)

**On entry**

| Register | Contents |
|---|---|
| R0 | The number of items |
| R1 | An array of words, one for each item. Bits 29 and 30 are flags |
| R2 | How to compare: 0 the words as unsigned numbers, 1 as signed numbers, 2 and 3 the same for the numbers they point to, 4 the strings they point to with A to Z as a to z, 5 the strings with case counting, or the address of a routine |
| R3 | The routine's workspace |
| R4 | The items' blocks, when they are to be moved |
| R5 | The size of a block |
| R6 | Room for one block, used with bit 29 or when a block is over 1,024 bytes |

**Use**

Sorts the array. With bit 30, the array is first filled with the addresses of the R0 blocks at R4, and the blocks are put in order after the sort. Every register is preserved.

**Errors**

&1EA `Parameters not recognised`.

**ROSLIN**

A routine at R2 is ARM code. `runarm32` calls it in a classic program. In any other program, a value above 5 gives the error.

**Related SWIs**

OS_HeapSort32

### `OS_HeapSort32` (&7F)

**On entry**

As OS_HeapSort, with a whole address in R1 and the flags in R7.

| Bit of R7 | Meaning |
|---|---|
| 29 | Use the room at R6 |
| 30 | Fill the array with the blocks' addresses first |
| 31 | Put the blocks in order after the sort |

**Use**

Sorts as OS_HeapSort does. Bits 30 and 31 are separate here.

**Related SWIs**

OS_HeapSort

### `OS_ConvertDateAndTime` (&C1)

**On entry**

R0 is a five-byte time, R1 the buffer, R2 its size and R3 the format.

**On exit**

R0 is the buffer, R1 the end of the result and R2 the bytes left.

**ROSLIN**

In local time, the zone that Linux gives from `Choices/Time`. The format codes are CS, SE, MI, 12, 24, AM, PM, WE, W3, WN, DY, ST, MO, M3, MN, CE, YR, WK, DN and TZ; `%Z` before a code strips leading zeros. OS_ConvertStandardDateAndTime (&C0) uses `%24:%MI:%SE %DY-%M3-%CE%YR`. A result that does not fit returns &1E4.

**Related SWIs**

Territory_ConvertDateAndTime

### `OS_ConvertHex8` (&D4)

**On entry**

R0 is the number, R1 the buffer and R2 its size.

**On exit**

R0 is the buffer, R1 the end of the result and R2 the bytes left.

**ROSLIN**

The whole family of conversions is answered: OS_ConvertHex1 to Hex8 (&D0 to &D4), Cardinal1 to 4 (&D5 to &D8), Integer1 to 4 (&D9 to &DC), Binary1 to 4 (&DD to &E0), SpacedCardinal and SpacedInteger 1 to 4 (&E1 to &E8), FixedFileSize (&EB) and FileSize (&EC). A buffer that is too small returns &1E4.

### Messages and territory

### `MessageTrans_OpenFile` (&41501)

**On entry**

R0 is a 16-byte control block, R1 the file's name and R2 a buffer (which may be 0).

**ROSLIN**

The file is loaded into the program's memory. The control block is set to {&534D5452, slot, 0, 0}, with a slot from 1 to 63. MessageTrans_FileInfo (&41500) returns the buffer size a file needs, and MessageTrans_CloseFile (&41504) clears the block's first word.

**Related SWIs**

MessageTrans_Lookup

### `MessageTrans_Lookup` (&41502)

**On entry**

| Register | Contents |
|---|---|
| R0 | The control block, or 0 for the global tokens |
| R1 | The token |
| R2 | The buffer, or 0 |
| R3 | Its size |
| R4 to R7 | The parameters `%0` to `%3`, or 0 |

**On exit**

R2 is the text and R3 its length.

**ROSLIN**

A file is lines of `token:message`. The text after `:` in the token is the default when the token is not found. The global tokens are `NoMem`, `BadParm`, `BadName`, `Escape` and `FileNotFound`. MessageTrans_GSLookup (&41507) is the same call, and does no GSTrans. MessageTrans_ErrorLookup (&41506) looks up the token of the error block in R0 and returns the error.

### `MessageTrans_MakeMenus` (&41503)

**On entry**

R0 is the control block, R1 the menu definition, R2 the buffer and R3 its size.

**On exit**

R2 is the end of what was written and R3 the bytes left.

**ROSLIN**

The menus are built in the Wimp's menu block layout, which Volume 2 describes.

### `Territory_ConvertDateAndTime` (&4304B)

**On entry**

R0 is the territory (-1 for the current), R1 the five-byte time, R2 the buffer, R3 its size and R4 the format.

**ROSLIN**

Only the UK territory, number 1, exists. Any other territory returns &190 `Territory <n> not loaded`. The other Territory SWIs answered are Number (&43040, returns 1), NumberToName (&43043, `UK`), ReadCurrentTimeZone (&43048), ConvertTimeToUTCOrdinals (&43049), ReadTimeZones (&4304A, GMT and BST), ConvertStandardDateAndTime (&4304C), ConvertStandardDate (&4304D, `%W3,%DY %M3 %CE%YR`), ConvertStandardTime (&4304E, `%24:%MI:%SE`), ConvertTimeToOrdinals (&4304F), ConvertOrdinalsToTime (&43051), ReadSymbols (&4305E, reasons 0 to 18), the character tables (&43056 to &43058), WriteDirection (&43055), Collate (&4305D) and NameToNumber (&43060). Collate compares the strings at R1 and R2 in the UK's order and returns R0 below 0, 0 or above 0. Its flags in R3 are bit 0 to ignore case, bit 1 to ignore accents and bit 2 to compare runs of digits as numbers.

### Tasks

### `TaskManager_TaskNameFromHandle` (&42680)

**On entry**

R0 is a task handle.

**On exit**

R0 points to the task's name.

**ROSLIN**

The name is taken from wimpd's mirror, in one of eight 64-byte buffers used in turn. An unknown task returns &1E6 `Task not known`.

### `TaskManager_EnumerateTasks` (&42681)

**On entry**

R0 is 0, or the value the previous call returned. R1 is a buffer of R2 bytes.

**On exit**

R0 is the value for the next call, negative when there are no more tasks. R1 is the end of what was written.

**ROSLIN**

Each entry is four words: handle, name pointer, memory in KB, flags. At most 32 are returned by one call. The names stay valid for three further calls.

### `TaskWindow_TaskInfo` (&43380)

**On entry**

R0 is 0.

**On exit**

R0 is non-zero if the program runs in a task window.

**ROSLIN**

Any other reason returns &1E6.

### `Hourglass_On` (&406C0)

**ROSLIN**

The Hourglass belongs to wimpd and is shown over the screen. Hourglass_Off (&406C1), Hourglass_Smash (&406C2), Hourglass_Start (&406C3, R0 the delay), Hourglass_Percentage (&406C4, R0 the percentage) and Hourglass_LEDs (&406C5) are answered. In a task, a failure returns `The hourglass could not be shown`.

### `Squash_Decompress` (&42701)

**On entry**

| Register | Contents |
|---|---|
| R0 | Flags |
| R1 | Workspace |
| R2, R3 | The input and its size |
| R4, R5 | The output and its size |

**On exit**

R0 is the status: 0 done, 1 more input wanted, 2 the output buffer full. R2 to R5 are advanced past what was used.

**ROSLIN**

Decompresses 12-bit LZW data, as `compress -b 12` writes it. R0 = 8 asks the sizes: 17408 bytes of workspace. Errors are &921, &922 and &924.

### The Toolbox host

### `Filter_RegisterPreFilter` (&42640)

**On entry**

R0 is the filter's name, R1 its code, R2 its R12 value and R3 the task.

**ROSLIN**

The filters and the Toolbox are hosted in the program. In a Toolbox program, Wimp_Poll and Wimp_PollIdle run the callbacks, then the pre-filters, then the poll, then the post-filters. Filter_RegisterPostFilter (&42641, R4 an event mask), Filter_DeRegisterPreFilter (&42642) and Filter_DeRegisterPostFilter (&42643) are answered, with at most 16 filters of each kind. A filter registered when the table is full is discarded without an error. A ROSLIN program filters its own polls with `wimp_register_pre_filter()` (Volume 2).

### `OS_AddCallBack` (&54)

**On entry**

R0 is the code and R1 its R12 value.

**ROSLIN**

At most 32 callbacks are held, and they run at the program's next poll. OS_RemoveCallBack (&5F) removes one.

The Toolbox modules are RISC OS Open's, linked into a 32-bit-clean program as a library: Toolbox, Window, Menu, IconBar, ColourDbox, ColourMenu, DCS, FileInfo, FontDbox, FontMenu, PrintDbox, ProgInfo, SaveAs, Scale and Gadgets. Each receives every SWI in its 64-SWI chunk. The Toolbox starts only in a 32-bit-clean program, and a SWI in the chunk of a module whose start failed returns &1E6.

### Network

### `Socket_Creat` (&41200)

**On entry**

R0 is the domain, R1 the type and R2 the protocol.

**On exit**

R0 is the socket.

**ROSLIN**

The Internet module's SWIs, &41200 to &41218 and &4121A to &41220, are answered over Linux sockets, with BSD error numbers and 4.4BSD structure layouts. The `_1` forms take the older layouts. A socket's number is its Linux descriptor, moved below 256 so that a program's 256-bit `fd_set` works. Socket_Sysctl answers only CTL_KERN (`RISC OS`, `5.30`). FIOASYNC is remembered, but no Internet event is raised. Volume 4 describes networking.

### `Resolver_GetHostByName` (&46000)

**On entry**

R1 is the host's name.

**On exit**

R0 is 0, or 1 when the host is not found. R1 points to a `hostent`, or 0.

**ROSLIN**

This is an IPv4 look-up through `getaddrinfo()`, into one static `hostent` with 32-bit pointers and up to 8 addresses. A program that is not 32-bit clean receives &1E6. Resolver_GetHost (&46001) uses the same handler.

### `AcornSSL_Creat` (&50F80)

**ROSLIN**

AcornSSL's SWIs, &50F80 to &50F8F, are answered. The TLS is performed by a `roslin-tls` helper in a cell with no network. AcornSSL_Version returns 109. A certificate that fails verification is accepted only after a box asks whether to accept it. In a program that is not a task it is refused.

### `URL_GetURL` (&83E01)

**ROSLIN**

URL_Fetcher's SWIs URL_Register to URL_Deregister (&83E00 to &83E06) and the AcornHTTP aliases (&83F80 to &83F83) are answered. Each fetch runs in a `roslin-fetch` helper in a cell, and the URL is not passed on its command line. A session stops reading from its helper while 1 MB or more of its data is unread. URL_SetProxy does nothing.

### Spelling and workers

### `Spell_CheckWord` (&80083)

**ROSLIN**

ImpressionSpell's SWIs Spell_Typo, Fuzzy, CheckWord, AddWord, CreateUser, LoadUser, GetDictionaryName, AddToIgnore, ImpressionInfo and SaveDictionaryWithPath are answered by roslin-lang, the checker that every ROSLIN program uses. User dictionary files are read and written in ImpressionSpell's own format. A ROSLIN program uses `libriscos/riscos_spell.h` for the same code.

### `Worker_Submit` (&C0180)

**On entry**

| Register | Contents |
|---|---|
| R1 | The kernel |
| R2 | The arguments |
| R3 | How many words |
| R4 | A poll word, or 0 |
| R5 | A tag |

**On exit**

R0 is the job.

**ROSLIN**

Each job runs on a thread of the program's own pool, in its own address space (chapter *Shared libraries*). Worker_Status (&C0181), Worker_Result (&C0182, eight result words), Worker_Cancel (&C0183), Worker_Info (&C0184, version 300), Worker_Completed (&C0185) and Worker_ShareMemory (&C0186) are answered. Worker_LoadKernel always fails with &C018F and Worker_UnloadKernel with &C0181, because application kernels are not provided.

### SWIs that are accepted and do nothing

The sound SWIs (&40140 to &40143, &40180 to &40187, &40189, &4018A, &401C0 to &401C2 and &401C5) are accepted but nothing is played, because sound is handled by soundd (Volume 4). OS_RemoveCursors and OS_RestoreCursors do nothing.

## Application notes

### Reading a file's type

```
int obj, type;
_kernel_oserror *e = _swix(0x08 /* OS_File */, _INR(0, 1) | _OUT(0) | _OUT(6),
                           23, "<Obey$Dir>.Data", &obj, &type);
```

A program written for ROSLIN can call `ro_file_type()` instead.

### What ROSLIN does not keep

FileSwitch has no current directory or library of its own (OS_FSControl 0 and 1), no file's own load address, and no OS_GBPB reasons 5 to 8. A program that relies on them sees the reason recorded in its SWI log.
