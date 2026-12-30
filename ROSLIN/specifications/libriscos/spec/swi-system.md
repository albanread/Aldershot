# libriscos system SWIs: specification

The system SWIs are the part of libriscos's register layer that answers
every RISC OS SWI that is not a Wimp, VDU or graphics call: FileSwitch,
the kernel's variables, strings, clocks and OS_Byte, MessageTrans, the
Territory Manager's times, OS_Heap, the Toolbox host, the Internet
module's sockets and the Resolver, AcornSSL, URL_Fetcher, ImpressionSpell,
the Worker SWIs and PDriver. Each runs in the calling program's own
process, over Linux files, sockets, libc's clocks and helper processes in
cells. This document states what these handlers shall do, in EARS
(section 3.1), one behaviour to a requirement.

It sits under [K08, the system SWIs](../../../ROSLINSPEC/key/K08-swi-system.md),
which is the design and states the requirements at a higher level
(K08-Rnn). Every requirement here refines one of K08's, and says which, or
covers a behaviour K08 describes without a requirement. The dispatcher,
the table, the X bit, the SWI log and the 32-bit-clean process are
[K05, the SWI layer](../../../ROSLINSPEC/key/K05-swi-layer.md)'s, and are not
repeated here.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| FileSwitch: OS_File, OS_Find, OS_BGet, OS_BPut, OS_GBPB 1 to 4, OS_Args, and archives as directories | `libriscos/swix_fs.c` |
| the kernel: system variables, GSTrans, expressions, OS_SubstituteArgs, OS_ReadArgs, VDU and mode variables, OS_Byte, OS_Word, TaskManager_TaskNameFromHandle, the silent sound SWIs | `libriscos/swix_os.c` |
| MessageTrans | `libriscos/swix_msgtrans.c` |
| the Territory Manager's times, order of strings and symbols, OS_ConvertDateAndTime | `libriscos/swix_territory.c` |
| OS_Heap | `libriscos/swix_heap.c` |
| the Toolbox host: module starts, chunks, service calls, OS_Module 13 and 18, callbacks, the Filter Manager round Wimp_Poll | `libriscos/swix_toolbox.c` |
| TaskManager_EnumerateTasks, Squash_Decompress | `libriscos/swix_ports.c` |
| DragAnObject_Stop | `libriscos/swix_dao.c` |
| the Internet module's socket SWIs, the Resolver | `libriscos/swix_socket.c` |
| AcornSSL | `libriscos/swix_ssl.c` |
| URL_Fetcher and the AcornHTTP aliases | `libriscos/swix_url.c` |
| ImpressionSpell and `riscos_spell.h` | `libriscos/swix_spell.c` |
| the Worker SWIs | `libriscos/swix_workers.c` |
| PDriver and `printer:` handles | `libriscos/swix_pdriver.cpp` |

Out of scope: the dispatcher and the table in `libriscos/swix.c`, with
OS_GBPB 9 to 12 and OS_FSControl
([K05](../../../ROSLINSPEC/key/K05-swi-layer.md)); the SWIs in
`libriscos/swix_classic.c`; the View3D SWIs of `libriscos/swix_view3d.c`
(docs/VIEW3D.md); the OS layer's names, types, variables and
GSTrans ([K04](../../../ROSLINSPEC/key/K04-libriscos-os.md)); the archive
library, cells and the worker pool
([M16](../../../ROSLINSPEC/minor/M16-shared-libraries.md)); roslin-lang, the
spelling checker ([K04](../../../ROSLINSPEC/key/K04-libriscos-os.md) 8.15);
the helpers `roslin-tls` and `roslin-fetch` ([K17](../../../ROSLINSPEC/key/K17-netd.md));
the print system behind PDriver ([K19](../../../ROSLINSPEC/key/K19-printing.md));
and the Toolbox modules' own behaviour, which is RISC OS Open's.

## 2. Terms

K08 1 defines FileSwitch, MessageTrans, the Territory Manager, a SWI
chunk, the Filter Manager, a callback, a service call, PDriver, wimpd and
its mirror, a system variable and a file type. This document adds:

| term | meaning |
|---|---|
| a handler | one `_kernel_oserror *fn(reg *r)` of these sources |
| the typed date | a five-byte count of centiseconds since 1900, (Unix seconds + 2208988800) x 100 |
| a RISC OS-form name | a name with no `/` that holds `$.`, `>.`, or both `:` and `.` |
| the temporary route | a save through `path.XXXXXX`, `fsync()` and `rename()` |
| the in-place route | a save by `fopen()` of the target itself |
| a slot | an entry of a handler's fixed table: open files, messages files, sessions |
| a not-provided error | an error numbered &1E6 whose text holds "not on ROSLIN" |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the handler or group the requirement names: FileSwitch,
OS_Byte, MessageTrans, OS_Heap, the Toolbox host, AcornSSL and so on.

### 3.2 Numbers and traces

A requirement is numbered `LY-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K08 requirement it refines, or "K08 n.n" for the section
that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R01 | each application is a Linux process of its own |
| HLD-R02 | no memory is writable by two processes outside the shared state |
| HLD-R03 | shared state has a guard of its own |
| HLD-R13 | system variables are wimpd's, the same for every task |
| HLD-R14 | the register layer translates RISC OS blocks |
| HLD-R15 | a RISC OS program runs in a 32-bit-clean process |
| HLD-R23 | a helper that reads untrusted data runs in a cell |
| HLD-R26 | a file's type is carried in its Linux name |

## 5. Requirements

### 5.1 Every handler

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R01 | U | Every handler shall run in the calling program's own process and keep its state there, with nothing shared with another program. | K08-R01 |
| LY-R02 | U | Every handler shall take RISC OS's registers and blocks as RISC OS defines them and return RISC OS's error numbers. | K08-R02 |
| LY-R03 | X | If a SWI or a reason of one is not provided, then its handler shall return a not-provided error. | K08-R31 |
| LY-R04 | U | A handler that answers a reason only in part shall record it with `swix_part()` in the program's SWI log. | K08 10 |
| LY-R05 | U | `swix_classic.c`, `swix_heap.c`, `swix_pdriver.cpp`, `swix_territory.c`, `swix_view3d.c` and `swix_workers.c`, the files of `lib.a` with a table, shall each register their table through the list of `swix_tables.c`, which `swix.c` calls before its first search, and not from a constructor, which a static link leaves out. `swix_ports.c`, `swix_spell.c` and `swix_toolbox.c`, linked as objects of their own, shall each register their table from a constructor that runs before `main()`. | K08 6.1, K05-R24 |

### 5.2 Finding a file

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R10 | U | FileSwitch shall turn a name, RISC OS's or a Linux path, into a Linux path with `ro_host_path()`. | K08 8.1 |
| LY-R11 | E | When a name's Linux path does not exist, FileSwitch shall look in its directory for the leaf with a `,xxx` suffix and use that file. | K08-R03 |
| LY-R12 | X | If the typed Linux path does not fit its buffer, then FileSwitch shall treat the name as not found and never use a cut path. | K08-R08 |
| LY-R13 | E | When OS_File 12 or 13 looks for a file, it shall put each comma-separated prefix of the path string in R4, without leading spaces, before the name in turn. | K08 5.1 |
| LY-R14 | E | When OS_File 14 or 15 looks for a file, it shall do the same with the prefixes in the variable whose name is in R4. | K08 5.1 |
| LY-R15 | E | When no prefix finds the file, OS_File 12 to 15 shall try the name alone. | K08 5.1 |
| LY-R16 | U | A name that holds any of `: $ < & @ % \ /` shall not be looked for along a path. | K08 5.1 |
| LY-R17 | X | If a prefix and the name together do not fit 1300 bytes, then that prefix shall be passed over. | K08-R08 |
| LY-R18 | X | If the name of OS_File, other than reason 19, or OS_Find is on a disc that is not known, then the call shall give &D4 `Disc '<name>' not known`. | K08 10 |
| LY-R19 | E | When a name begins `null:`, OS_File shall accept a save, a stamp and new catalogue information and do nothing, say that the object of a catalogue read does not exist, and give &D6 for any other reason; OS_Find shall open `/dev/null`. | K08-R02 |

### 5.3 OS_File

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R20 | U | OS_File shall give a file's load address as &FFF, then the file type, then the typed date's top byte, and its execution address as the typed date's low four bytes, from the modification time. | K08-R04 |
| LY-R21 | E | When OS_File reads a catalogue entry (5, 13, 15, 17, 20, 21, 23), it shall give R0 the object type (1 file, 2 directory), R2 the load address, R3 the execution address, R4 the length, R5 the attributes and R6 the file type, &1000 for a directory. | K08 5.1 |
| LY-R22 | E | When the object of a catalogue read does not exist, OS_File shall give R0 = 0 and no error. | K08 10 |
| LY-R23 | E | When OS_File 1, 2 or 18 writes a type, it shall rename the file's suffix, taking the type from the load address in R2 for 1 and 2 and from R2 AND &FFF for 18. | K08 5.1 |
| LY-R24 | E | When OS_File 1 or 4 is called, it shall write the attributes in R5's low byte. | K08 5.1 |
| LY-R25 | E | When OS_File 3 is called on an object that exists, it shall change nothing, because the execution address is made from the date. | K08 5.1 |
| LY-R26 | X | If the object of OS_File 1, 2, 3, 4, 9 or 18 does not exist, then OS_File shall give &D6. | K08 10 |
| LY-R27 | E | When OS_File 9 is called, it shall set the file's time to now and give an untyped file type &FFD. | K08 5.1 |
| LY-R28 | E | When OS_File 19 is called, it shall return FileSwitch's error for the object type in R2: &D6 for 0, &A8 for 2 and &41C otherwise. | K08 5.1 |
| LY-R29 | E | When OS_File 6 deletes an object, it shall remove the file or empty directory and return the object's catalogue entry. | K08 5.1 |
| LY-R30 | E | When the object of OS_File 6 does not exist, OS_File shall give R0 = 0 and no error. | K08 10 |
| LY-R31 | X | If an object cannot be deleted, then OS_File 6 shall give &C3 with Linux's reason. | K08 10 |
| LY-R32 | E | When OS_File 8 is called, it shall make the directory with mode 0755, and an existing one shall not be an error. | K08 5.1 |
| LY-R33 | X | If the name for OS_File 8 gives no Linux path, then OS_File shall give &CC. | K08 10 |
| LY-R34 | E | When OS_File 12, 14, 16 or 255 is called, it shall read the whole file to the address in R2 and return its catalogue entry. | K08 5.1 |
| LY-R35 | X | If the file to load is missing or a directory, then OS_File shall give &D6. | K08 10 |
| LY-R36 | X | If OS_File 16 or 255 has a non-zero low byte in R3, then it shall give &1E6 "Loading ... at its own address is not on ROSLIN". | K08 10 |
| LY-R37 | X | If OS_File is given any other reason, then it shall give &1E6 "OS_File n is not on ROSLIN". | K08 5.1 |

### 5.4 Saving a whole file

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R40 | E | When OS_File 0 or 10 saves, it shall write the low 32 bits of R5 minus R4 bytes from R4, with the type from the load address in R2 (&FFD if it is not typed) for 0, or R2 AND &FFF for 10. | K08 8.2 |
| LY-R41 | E | When OS_File 7 or 11 creates a file, it shall make R5 minus R4 zero bytes, with the type taken as for 0 and 10. | K08 5.1 |
| LY-R42 | X | If R5 is below R4, comparing whole registers for 0 and 10 and the low 32 bits for 7 and 11, then OS_File shall give &CB and write nothing. | K08 8.2 |
| LY-R43 | X | If the directory of a RISC OS-form name, or of any name that gives one, does not exist, then a save shall give &D6 and make no file. | K08-R09 |
| LY-R44 | E | When a new file is named by a RISC OS-form name whose directory exists, the save shall translate the directory and add the leaf to it. | K08 8.2 |
| LY-R45 | U | A save shall give the leaf the suffix `ro_save_path()` makes, none where the leaf's extension already means the type. | K08-R03 |
| LY-R46 | E | When a file of the same leaf and another type exists, the save shall replace it, removing its name once the new file is in place. | K08 8.2 |
| LY-R47 | U | A whole-file save to an ordinary file with one link, in a directory where a file can be made, shall either replace the target completely or leave it unchanged. | K08-R05 |
| LY-R48 | U | The temporary route shall write a file `path.XXXXXX` beside the target, sync it, close it and rename it over the target. | K08 8.2 |
| LY-R49 | X | If any step of the temporary route fails, then the save shall remove the temporary file, leave the target as it was, and give &C6 for a full disc and &C1 otherwise. | K08-R05 |
| LY-R50 | X | If the temporary file's name does not fit 1100 bytes, then the save shall give &CC. | K08-R08 |
| LY-R51 | U | A save shall give the new file the replaced file's mode bits, or 0666 less the umask when there was none. | K08-R06 |
| LY-R52 | U | A save shall copy the replaced file's RISC OS attribute byte (`user.riscos.attr`, or `riscos.attr` on macOS). | K08-R06 |
| LY-R53 | X | If an existing ordinary target cannot be written, then the save shall give &C1 and leave it. | K08 12 |
| LY-R54 | U | A save shall write a symbolic link, a device, a pipe or a file with more than one hard link in place, so that the link is kept. | K08-R07 |
| LY-R55 | E | When no temporary file can be made beside the target, the save shall take the in-place route. | K08 8.2 |
| LY-R56 | X | If the in-place route cannot open or write every byte, then the save shall give &C1, or &C6 when the disc is full. | K08 8.2 |
| LY-R57 | U | LY-R51 to LY-R54 shall hold for a file of another type that a save replaces (LY-R46) as for one of the same type. | K08-R06, K08-R07 |

### 5.5 Open files

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R60 | U | FileSwitch shall keep at most 63 open files, as handles 1 to 63, and read a handle from its register as 32 bits. | K08 13 |
| LY-R61 | X | If no handle is free, then OS_Find shall give &C0 "Too many open files". | K08 8.3 |
| LY-R62 | E | When OS_Find is given a name, it shall offer it to the printer driver first (LY-R530). | K08 8.3 |
| LY-R63 | E | When OS_Find's reason is &4x, it shall open the file for reading. | K08 5.1 |
| LY-R64 | E | When OS_Find's reason is &8x, it shall create the file, or empty an existing one, and open it for update, a new file having type &FFD. | K08 5.1 |
| LY-R65 | E | When OS_Find's reason is &Cx, it shall open an existing file for update. | K08 5.1 |
| LY-R66 | E | When R0's bits 0 and 1 are 1 or 2, OS_Find shall look for the name along the path string, or the path variable, in R2 as OS_File 12 and 14 do. | K08 5.1 |
| LY-R67 | E | When the name is a directory, OS_Find shall give handle 0, or &A8 when R0 bit 2 is set. | K08 5.1 |
| LY-R68 | X | If the file is missing for &4x or &Cx, or cannot be opened, then OS_Find shall give handle 0, or &D6 when R0 bit 3 is set. | K08 8.3 |
| LY-R69 | U | OS_Find shall keep each open file's canonical RISC OS name for OS_Args 7. | K08 8.3 |
| LY-R70 | E | When OS_Find 0 has R1 = 0, it shall close every printer handle and every open file, and give the first error of them. | K08 5.1 |
| LY-R71 | X | If a handle given to OS_Find 0, OS_BGet, OS_BPut, OS_GBPB or OS_Args is not open, then the call shall give &DE "Channel n is not open". | K08 5.1 |
| LY-R72 | E | When OS_BGet reaches the end of the file, it shall set the C flag and return &FFFFFFFF. | K08 5.1 |
| LY-R73 | X | If bytes given to OS_BPut or OS_GBPB 1 or 2 cannot be written, then that call, or the next OS_Args 1 to 6 or 255, or the close, shall give &C6 for a full disc and &C1 otherwise; the close shall free the handle all the same. | K08 10 |
| LY-R74 | E | When OS_GBPB 1 or 3 is called, it shall first move to the position in R4, or give &B7 "Outside the file". | K08 8.3 |
| LY-R75 | E | When OS_GBPB 1 to 4 return, they shall give R2 past the bytes moved, R3 the bytes not moved, R4 the new pointer, and the C flag set when fewer bytes than asked were moved. | K08 8.3 |
| LY-R76 | E | When OS_Args reads or writes the pointer (0, 1) or reads the extent (2, 4, 6), it shall act on the open file, and a pointer that cannot be set shall give &B7. | K08 5.1 |
| LY-R77 | E | When OS_Args 3 writes the extent, it shall truncate or extend the file with `ftruncate()`, or give &C1. | K08 5.1 |
| LY-R78 | E | When OS_Args 5 is called, it shall give R2 non-zero at the end of the file. | K08 5.1 |
| LY-R79 | E | When OS_Args 7 is called, it shall write the canonical name into R2's buffer only if it fits R5, and give R5 the bytes spare, negative when it did not fit. | K08 5.1 |
| LY-R80 | E | When OS_Args 8, 254 or 255 is called, it shall give 0, give R0 &C0 and R2 &15, or flush the file (every file for handle 0). | K08 5.1 |
| LY-R81 | E | When OS_Args is given handle 0, it shall give &15 for reason 0, flush every file for 255, and do nothing for any other reason. | K08 5.1 |
| LY-R82 | X | If OS_Args is given any other reason, then it shall give &1E6. | K08 5.1 |
| LY-R83 | X | If OS_BPut or OS_GBPB 1 or 2 is given a handle opened for reading only, then it shall give &C1 and write nothing. | K08 8.3 |

### 5.6 Archives

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R90 | E | When a name is not found and one part of its path is a regular file of an archive type, FileSwitch shall serve the name inside it through the archive library. | K08 8.4 |
| LY-R91 | U | A name that is the archive itself shall be treated as the file it is, not as a directory. | K08 8.1 |
| LY-R92 | X | If a path built while walking into an archive does not fit its 1024-byte buffer, then FileSwitch shall treat the name as not found. | K08-R08 |
| LY-R93 | E | When OS_File names a member, it shall serve reasons 0, 5, 6, 8, 10, 12, 13, 14, 16, 17, 20, 21, 23 and 255 through the archive library, and give &1E6 for any other. | K08 8.4 |
| LY-R94 | X | If a save into an archive fails, then OS_File shall give &C1; a delete that fails, &C3; a load of a member that is not a file, &D6. | K08 8.4 |
| LY-R95 | X | If R5 is below R4 in a save into an archive, then OS_File shall give &CB and write nothing. | K08 8.2 |
| LY-R96 | U | OS_Find shall open a member for reading only, read whole into memory, or as `/dev/null` when it is empty. | K08-R10 |
| LY-R97 | X | If a member is opened for writing, then OS_Find shall give &1E6. | K08 8.4 |
| LY-R98 | E | When a member's handle is closed, FileSwitch shall free its bytes. | K08 7 |
| LY-R99 | E | When OS_GBPB 9 to 12 name an archive or a directory in one, `fs_gbpb_archive()` shall give entries in reason 10's layout, R3 the count given and R4 the next entry or -1. | K08 8.4 |
| LY-R100 | X | If the entry to start at in R4 is below 0, then `fs_gbpb_archive()` shall give no entries. | K08 8.4 |
| LY-R101 | O | Where the archive library is not available, as on the Mac host, FileSwitch shall treat no name as inside an archive. | K08 15.1 |

### 5.7 Variables, strings and arguments

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R110 | U | OS_ReadVarVal and OS_SetVarVal shall read and write the system variables wimpd holds, through the OS layer. | K08-R11 |
| LY-R111 | E | When OS_ReadVarVal has R2 below 0, it shall give R2 NOT the value's length, or R2 = 0 and &124 when the variable does not exist. | K08 5.2 |
| LY-R112 | X | If the variable does not exist, other than one that LO-R146 or LO-R147 of `libriscos/spec/os.md` gives while unset, then OS_ReadVarVal shall give R2 = 0 and &124. | K08 5.2 |
| LY-R113 | E | When the variable is a macro, OS_ReadVarVal shall give its expansion when R4 = 3, and otherwise its text with type 2. | K08 5.2 |
| LY-R114 | X | If the value is longer than R2, then OS_ReadVarVal shall give R2 = 0 and &1E4. | K08 10 |
| LY-R115 | E | When OS_SetVarVal has R2 below 0, it shall delete the variable. | K08 5.2 |
| LY-R116 | E | When OS_SetVarVal has R4 = 1, it shall make a number variable of the word at R1, and any other type a string of R2 bytes. | K08 5.2 |
| LY-R117 | X | If a value is 1024 bytes or longer, then OS_SetVarVal shall give &1E4; if the OS layer refuses it, &1E6 with its reason. | K08 10 |
| LY-R118 | E | When OS_GSTrans is called, it shall translate the string up to its first control character with the GSInit flags in R2 bits 29 to 31, give R0 the character that ended it and R2 the length, and set C if the result was cut to the buffer. | K08 5.2 |
| LY-R119 | X | If GSTrans cannot read the string, then OS_GSTrans shall give &FD. | K08 10 |
| LY-R120 | E | When OS_EvaluateExpression's result is an integer, it shall give R1 = 0 and R2 the value; when a string, R2 its length and the string in R1's buffer. | K08 5.2 |
| LY-R121 | X | If an expression fails, then OS_EvaluateExpression shall give RISC OS's number for the message (&162 to &169, &1E4, &FD), or &161. | K08 10 |
| LY-R122 | E | When OS_SubstituteArgs or OS_SubstituteArgs32 is called, it shall substitute `%0` to `%9` and `%*n`, appending the unused arguments unless OS_SubstituteArgs32's R5 bit 31 is set. | K08 5.2 |
| LY-R123 | X | If the result is not shorter than the buffer, then the substitution shall give &1E4, with as much written as fits less one byte. | K08 5.2 |
| LY-R124 | E | When OS_ReadArgs parses, it shall fill the buffer with one word a keyword, then the values: a string with a zero, an `/E` number as 0 and four bytes, an `/E` string as 1, a 16-bit length and the text. | K08 5.2 |
| LY-R125 | X | If the keywords number more than 64, then OS_ReadArgs shall give &1E6. | K08 13 |
| LY-R126 | X | If the buffer is missing, negative or too small, then OS_ReadArgs shall give &1E4; if the arguments do not match, &FD. | K08 10 |
| LY-R127 | E | When OS_GenerateError is called, it shall return the block in R0 as its error. | K08 5.2 |
| LY-R128 | E | When TaskManager_TaskNameFromHandle knows the task, it shall give its name in the next of eight 64-byte buffers used in turn, and otherwise &1E6 "Task not known". | K08 5.2 |
| LY-R129 | E | When the variable is a number and R4 is not 3, OS_ReadVarVal shall give its value as a word, R2 = 4 and type 1, or &1E4 when R2 is below 4. | K08 5.2 |
| LY-R130 | E | When OS_GSInit is called, it shall pass over leading spaces, translate the string as OS_GSTrans does, keep the result in one of eight contexts of the thread, used in turn, and give R0 the address of the first character, R1 that character and R2 the context. | K08-R02 |
| LY-R131 | E | When OS_GSRead is given such a context, it shall give R1 the next character of the result, or set C at its end and give R0 the address of the character that ended the string; any other context shall give &FD. | K08-R02 |

### 5.8 Screen and mode variables

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R135 | S | While no redraw is in progress, OS_ReadVduVariables shall describe the desktop's screen from `wimp_screen_size()`: 32 bits a pixel, eigen factors 1, 2560 by 1600 OS units when wimpd cannot be asked. | K08-R12 |
| LY-R136 | S | While a redraw is in progress, OS_ReadVduVariables shall answer first from the redraw's picture. | K08-R12 |
| LY-R137 | U | OS_ReadVduVariables shall read at most 256 variables a call, stop at -1, and give 0 for a variable it does not know. | K08 5.2 |
| LY-R138 | E | When OS_ReadModeVariable is called, it shall describe the desktop's screen whatever mode R0 names. | K08 15.2 |

### 5.9 OS_Byte

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R145 | U | OS_Byte's variables &A8 to &FF shall start at RISC OS 5.30's values, one copy for each program. | K08-R13 |
| LY-R146 | E | When OS_Byte reads or writes a variable, it shall set it to (old AND R2) EOR R1 and give R1 the old value and R2 the next variable's. | K08 5.2 |
| LY-R147 | E | When OS_Byte 0 is called, it shall give &F7 "RISC OS 5.30" with R1 = 0, and R1 = 6 otherwise. | K08 5.2 |
| LY-R148 | E | When OS_Byte 121, 122 or 129 scans the keyboard, it shall answer from the held-keys bitmap in wimpd's mirror, INKEY(-256) giving 6 and a timed read timing out. | K08 5.2 |
| LY-R149 | U | A read of wimpd's mirror for held keys shall take no lock, and shall retry, up to 1000 times, while the sequence count is odd or changes. | K08-R14 |
| LY-R150 | E | When OS_Byte 106 is called, it shall record the shape, call `swix_pointer_select` if it is set, and give R1 the previous shape. | K08 5.2 |
| LY-R151 | E | When OS_Byte 19, 112 or 113 is called, it shall go through `swix_vdu_bank()`. | K08 5.2 |
| LY-R152 | E | When OS_Byte 128 is called, it shall give the pointer from the mirror for channels 7 and 8, the game controllers' fire buttons for channel 0 and their sticks for channels 1 to 4, 0 for the input buffers 0, 1, 2 and 9, 255 for other buffers, and 0 for other channels; channels 0 to 4 shall give an error between the two calls that calibrate the joysticks. | K08 5.2 |
| LY-R153 | E | When OS_Byte 70, 71, 130, 131, 132, 134, 135, 152, 165, 166 or 167 is called, it shall give the UK, Latin 1 and the country of the keyboard layout in use, &FFFF, OSHWM from &B4, &8000, a cursor of 0, mode 28, an empty buffer with C set, and 0. | K08 5.2 |
| LY-R154 | E | When OS_Byte 124, 125 or 126 is called, it shall clear, set or acknowledge the Escape state, 126 giving R1 255 if one was pending. | K08 5.2 |
| LY-R155 | E | When OS_Byte 163 has R1 = 242, it shall set the dotted line length for R2 0 to 64 (0 meaning 8), read the graphics status for 65, and give 0 for 66. | K08 5.2 |
| LY-R156 | E | When OS_Byte 202 is called, it shall give the keyboard status byte with Shift (&08) and Ctrl (&40) as they are held now. | K08 5.2 |
| LY-R157 | E | When OS_Byte 161 or 117 is called, it shall give the CMOS byte from `os_read_cmos()` or the VDU status. | K08 5.2 |
| LY-R158 | E | When OS_Byte 13, 14, 15, 17, 21 or 118 is called, it shall do nothing, 13 and 14 giving R1 = 0. | K08 5.2 |
| LY-R159 | E | When OS_Byte is given 138, 163 with another R1, or any reason it does not answer, it shall log it with `swix_part()` and leave the registers as they came. | K08 5.2 |
| LY-R160 | E | When OS_Byte 127 is called with an open file's handle in R1, it shall give R1 = 0 while there is more to read and 255 at the end, without moving the pointer. | K08-R33 |
| LY-R161 | E | When OS_Byte 16 is called, it shall keep R1, at most 4, as the number of joystick channels to sample, which call 189 reads, and channels 1 to 4 of OS_Byte 128 shall set what call 188 reads. | K08 5.2 |

### 5.10 OS_Word and clocks

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R165 | X | If OS_Word has no block in R1, then it shall log the call and do nothing. | K08 5.2 |
| LY-R166 | E | When OS_Word 1 or 2 is called, it shall read or set the system clock as the monotonic clock plus an offset. | K08 5.2 |
| LY-R167 | E | When OS_Word 3 or 4 is called, it shall read or write the interval timer. | K08 5.2 |
| LY-R168 | E | When OS_Word 14 has sub-reason 0, 1 or 2, it shall give local time as `%a,%d %b %Y.%H:%M:%S` ended by CR, as BCD, or the BCD in the block as that string. | K08 5.2 |
| LY-R169 | E | When OS_Word 14 has sub-reason 3, it shall give the typed date of now, in UTC. | K08 5.2 |
| LY-R170 | U | OS_Word 14's local time shall follow `Choices/Time` as the Territory conversions do (LY-R243). | K08-R17 |
| LY-R171 | E | When OS_Word 15 is called, it shall ignore it. | K08 5.2 |
| LY-R172 | E | When OS_Word 21 has sub-reason 3 or 5 it shall move the pointer through wimpd, and with 4 or 6 read it. | K08 5.2 |
| LY-R173 | E | When OS_Word is given 0, 21 with sub-reason 1 or 2, or any other reason, it shall log it with `swix_part()`. | K08 5.2 |

### 5.11 Sound

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R180 | U | The sound SWIs shall be accepted and play nothing, and a voice generator's code shall never run. | K08 15.2 |
| LY-R181 | U | The sound SWIs shall keep 32 voice slots, 8 channels' voices, the enable state and a volume of 1 to 127 that starts at 127, as RISC OS 5.30 gives them with sound off. | K08 13 |

### 5.12 MessageTrans

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R190 | E | When MessageTrans_FileInfo is called, it shall give R0 = 0 and R2 the file's length plus 4. | K08 5.3 |
| LY-R191 | X | If a messages file cannot be read, then MessageTrans_FileInfo and MessageTrans_OpenFile shall give &D6. | K08 10 |
| LY-R192 | E | When MessageTrans_OpenFile is called, it shall load the whole file found by `ro_file_path()`, so that `Messages` finds `Messages,fff`, the name ending at any control character. | K08 8.5 |
| LY-R193 | E | When R2 names a buffer, MessageTrans_OpenFile shall put the length in its first word and the text at R2 + 4, and otherwise allocate the memory. | K08 8.5 |
| LY-R194 | E | When MessageTrans_OpenFile succeeds, it shall set the control block to {&534D5452, slot, 0, 0}, the slot from 1 to 63. | K08 5.3 |
| LY-R195 | X | If R0 is 0, or no slot is free, then MessageTrans_OpenFile shall give an error and open nothing. | K08 5.3 |
| LY-R196 | E | When MessageTrans_CloseFile is given an open block, it shall free the memory it allocated and clear the block's first word. | K08 5.3 |
| LY-R197 | U | A lookup shall read the token up to a control character or `:`, at most 63 characters. | K08 13 |
| LY-R198 | U | A lookup shall pass over lines that start with `#`, try each of a line's tokens separated by `/`, and let `?` in a file's token match any character. | K08-R15 |
| LY-R199 | E | When the control block is not an open file, R0 = 0 among them, a lookup shall use the global tokens `NoMem`, `BadParm`, `BadName`, `Escape` and `FileNotFound`. | K08 5.3 |
| LY-R200 | E | When the token is not found, MessageTrans_Lookup shall use the text after `:` in R1. | K08-R15 |
| LY-R201 | X | If the token is not found and R1 has no default, then MessageTrans_Lookup shall give &AC2. | K08 8.5 |
| LY-R202 | E | When R2 = 0, MessageTrans_Lookup shall give R2 the message where it lies, ended by a control character, and R3 its length. | K08 8.5 |
| LY-R203 | E | When R2 names a buffer, MessageTrans_Lookup shall replace `%0` to `%3` with the strings at R4 to R7 and `%%` with `%`, cut the result to R3 less one byte, end it with a zero and give R3 its length. | K08-R15 |
| LY-R204 | E | When MessageTrans_GSLookup is called, it shall do as MessageTrans_Lookup does, without GSTrans. | K08 5.3 |
| LY-R205 | E | When MessageTrans_ErrorLookup is called, it shall substitute the message for the error block's token into R2's block, or a static one when R2 = 0, keep the error number, and return the block as the SWI's error. | K08 8.5 |
| LY-R206 | E | When MessageTrans_ErrorLookup does not find the token, it shall use the text after the token's `:`, or the token itself, and never give &AC2. | K08 8.5 |

### 5.13 MessageTrans_MakeMenus

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R210 | E | When MessageTrans_MakeMenus is called, it shall build menus in the Wimp's menu block layout from the definition in R1 into R2's buffer. | K08-R16 |
| LY-R211 | U | Each menu shall take its title from the title's token, an unknown token standing for itself, then four colour bytes and the item height and gap bytes. | K08 8.6 |
| LY-R212 | U | Each item shall be its token followed, at the next word boundary, by its flags, its submenu as an offset from this menu (made an address), and its icon flags. | K08 8.6 |
| LY-R213 | E | When an item is writable and indirected, MakeMenus shall copy the text into the buffer the item already names, cut to its size. | K08 8.6 |
| LY-R214 | E | When an item is indirected and not writable, MakeMenus shall point it at the message in the file; otherwise it shall put the first 12 characters in the item. | K08 8.6 |
| LY-R215 | U | A menu's width shall be (the title's length less 3, or the longest item) x 16 + 12. | K08 8.6 |
| LY-R216 | U | An item with flag bit 7 shall end its menu, and a zero byte where a menu would start shall end the definition. | K08 8.6 |
| LY-R217 | X | If fewer than 28 bytes are left for a menu, or 24 for an item, then MakeMenus shall give &1E4, without reducing the room for each item written, as RISC OS's module does. | K08 8.6 |
| LY-R218 | E | When MakeMenus finishes, it shall give R2 past the menus and R3 the room left. | K08 5.3 |

### 5.14 Territory and dates

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R230 | E | When Territory_Number or Territory_NumberToName is called, it shall give 1, or write "UK" to a buffer of more than 2 bytes. | K08 5.4 |
| LY-R231 | E | When Territory_ReadCurrentTimeZone is called, it shall give the zone's name, UTC reported as GMT, and its offset in centiseconds. | K08 5.4 |
| LY-R232 | E | When Territory_ReadTimeZones is called, it shall give GMT and BST with offsets 0 and 360000. | K08 5.4 |
| LY-R233 | E | When Territory_ConvertTimeToOrdinals or ConvertTimeToUTCOrdinals is called, it shall write the nine words (centiseconds to day of the year, Sunday 1) in local time or UTC. | K08 5.4 |
| LY-R234 | E | When Territory_ConvertOrdinalsToTime is called, it shall take the ordinals as local time and write the five-byte time. | K08 5.4 |
| LY-R235 | E | When a date conversion is called, it shall format the five-byte time in local time by its format: R4 for Territory_ConvertDateAndTime, R3 for OS_ConvertDateAndTime, or the standard formats of K08 5.4. | K08 5.4 |
| LY-R236 | U | A format shall understand CS, SE, MI, 12, 24, AM, PM, WE, W3, WN, DY, ST, MO, M3, MN, CE, YR, WK, DN and TZ, `%Z` stripping leading zeros, `%0` a zero byte and `%%`, write nothing for any other code, and end at a zero, LF or CR. | K08 5.4 |
| LY-R237 | E | When a conversion succeeds, it shall give R0 the buffer, R1 the terminating zero and R2 the bytes left. | K08 5.4 |
| LY-R238 | X | If the result does not fit, or the time, buffer or format is missing, then the conversion shall give &1E4. | K08 5.4 |
| LY-R239 | E | When Territory_ReadSymbols is given 0 to 18, it shall give the UK's symbols of K08 5.4. | K08 5.4 |
| LY-R240 | X | If Territory_ReadSymbols is given another symbol, then it shall give a not-provided error. | K08 5.4 |
| LY-R243 | U | Conversions to local time shall use the time zone Linux gives, set from `Choices/Time` by `rl_zone_follow()` when that file changes, looked at no more than once a second. | K08-R17 |
| LY-R244 | E | When Territory_Collate is called, it shall compare the strings at R1 and R2 in the order of RISC OS's UK territory and give R0 below 0, 0 or above 0; case and accents shall count only between strings that are otherwise the same, and not at all with R3 bits 0 and 1, and bit 2 shall take a run of digits as a number. | K08 5.4 |

### 5.15 OS_Heap

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R250 | U | OS_Heap shall keep RISC OS's layout inside the program's block: four header words, the last three offsets; a size word before each block, counting itself, in steps of 4 bytes and at least 8; free blocks of {offset to the next free block, size} in address order. | K08-R18 |
| LY-R251 | E | When OS_Heap 0 is given a size of at least 24 and a multiple of 4, for memory that is mapped and word-aligned, it shall initialise the heap, and otherwise give &181. | K08 5.4 |
| LY-R252 | X | If R1 is 0, or, for any reason but 0, R1 is not word-aligned, the magic word is not "Heap", the heap's end is below 24 or at 2 GB or more, or its memory is not mapped, then OS_Heap shall give &182. | docs/HEAPS.md |
| LY-R253 | E | When OS_Heap 1 is called, it shall give R2 the largest block that can be claimed, without its size word, and R3 the total free space. | K08 5.4 |
| LY-R254 | E | When OS_Heap 2 is called, it shall claim from the end of the first free block that fits, giving a leftover of 8 bytes or fewer with the claim, and else take from the unused part. | docs/HEAPS.md |
| LY-R255 | X | If no block fits, then OS_Heap 2 shall give R2 = 0 and &184. | K08 5.4 |
| LY-R256 | X | If the size asked for is 0 or less as a signed number, then OS_Heap 2 shall give R2 = 0 and &184 and claim nothing. | K08-R18 |
| LY-R257 | E | When OS_Heap 3 releases a block, it shall join it to free neighbours, and give a free block at the end of the used part back to the unused part. | K08 7.2 |
| LY-R258 | X | If R2 is not a block in use (outside the used part, not a block's start, or already free), then OS_Heap 3, 4 and 6 shall give &185 "Not a heap block" and change nothing. | K08-R18 |
| LY-R259 | E | When OS_Heap 4 grows a block, it shall grow it into the free space after it, then into the free block before it, and else claim a new block, copy the old contents and release the old one, giving R2 the block's address. | docs/HEAPS.md |
| LY-R260 | E | When OS_Heap 4 shrinks a block, it shall shrink it where it is and free the rest, except that a shrink by 4 bytes with a used block after it changes nothing; when no more than the size word would be left, it shall free the block and give R2 = -1. | docs/HEAPS.md |
| LY-R261 | X | If a grown block does not fit, then OS_Heap 4 shall give &184 and keep the block where it was. | K08 5.4 |
| LY-R262 | E | When OS_Heap 5 is called, it shall change the heap's end by R3, taken towards 0 to a multiple of 4, and give R3 the change made; if that would cut into the used part, it shall shrink the heap to the used part and give &187, and if the new end is at 2 GB or more or not mapped, change nothing and give &186. | docs/HEAPS.md |
| LY-R263 | E | When OS_Heap 6 is called, it shall give R3 the block's size, its size word included. | docs/HEAPS.md |
| LY-R264 | X | If OS_Heap is given a reason above 8, then it shall give &180 "Bad reason code"; 7 and 8 shall claim a block aligned to R2 that, when R4 is not 0, does not cross a multiple of R4, 8 aligning it as if the heap began at R5. | docs/HEAPS.md |

### 5.16 The Toolbox host

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R270 | O | Where a program links the Toolbox, the host shall link Toolbox, Window, Menu, IconBar, ColourDbox, ColourMenu, DCS, FileInfo, FontDbox, FontMenu, PrintDbox, ProgInfo, SaveAs, Scale and Gadgets. | K08 5.5 |
| LY-R271 | E | When the first Toolbox SWI or the first OS_Module 18 is made, the host shall start the modules. | K08 8.7 |
| LY-R272 | X | If the program is not 32-bit clean, then the host shall start nothing and give &1E6 "The Toolbox is for a 32-bit-clean program". | K08-R19 |
| LY-R273 | U | The host shall call each module's start entry in order, Toolbox first, with an empty tail, podule 0 and its private word. | K08 8.7 |
| LY-R274 | X | If a module's start fails, then the host shall mark it dead; if the Toolbox module's fails, it shall abandon the start, return the error and try again at the next Toolbox SWI. | K08 8.7 |
| LY-R275 | E | When the start ends, the host shall run the pending callbacks. | K08 8.7 |
| LY-R276 | U | The host shall pass every SWI in a live module's 64-SWI chunk to its SWI entry with the offset, copying the ten registers in as 32-bit `int`s and back as 32-bit values. | K08-R20 |
| LY-R277 | X | If a SWI is in a dead module's chunk, then the host shall give &1E6 "SWI &n is not known". | K08 5.5 |
| LY-R278 | E | When a module's SWI returns, the host shall run the pending callbacks. | K08 8.7 |
| LY-R279 | E | When OS_ServiceCall is made, the host shall pass the registers to each live module's service entry until one sets R1 to 0. | K08 8.7 |
| LY-R280 | U | The host shall never call a module's end entry. | K08 8.7 |
| LY-R281 | E | When OS_Module 13 is called, the host shall extend the block at R2 by R3 bytes with `realloc()`, or give &101. | K08 5.5 |
| LY-R282 | E | When OS_Module 18 names a live module's title, the host shall give R1 its index, R3 its record and R4 its private word, and otherwise &102. | K08 5.5 |
| LY-R283 | E | When OS_Module has another reason, the host shall pass it to the table's own handler. | K08 5.5 |
| LY-R284 | E | When OS_AddCallBack is made, the host shall add {code, R12} to at most 32 callbacks, a callback beyond that being dropped without an error. | K08 5.5 |
| LY-R285 | E | When OS_RemoveCallBack is made, the host shall remove every pending callback with the same code and R12. | K08 5.5 |
| LY-R286 | S | While the callbacks are running, the host shall not run them again from inside one. | K08 9 |
| LY-R287 | E | When a filter is registered, the host shall keep it among at most 16 pre-filters or 16 post-filters, a filter beyond that being dropped without an error. | K08 5.5 |
| LY-R288 | E | When a filter is deregistered, the host shall remove the first with the same code, R12 and task. | K08 5.5 |
| LY-R289 | O | Where a program links the Toolbox, Wimp_Poll and Wimp_PollIdle shall run the callbacks, then each pre-filter whose task is 0 or the current task with R0 the mask, R1 the block and R2 the task, taking the R0 it returns as the mask. | K08-R21 |
| LY-R290 | E | When the pre-filters have run, the host shall call the table's own poll through `swix_builtin()` and return any error it gives at once. | K08 8.8 |
| LY-R291 | E | When the poll returns an event, the host shall call each post-filter whose task is 0 or the current task and whose mask does not hold the event's bit (for codes below 32), with R0 the event, R1 the block and R2 the task. | K08-R21 |
| LY-R292 | E | When a post-filter returns R0 = -1, the host shall poll again from the callbacks, and otherwise take its R0 as the event code. | K08 8.8 |
| LY-R293 | U | The host shall call a filter or callback through a veneer of 17 registers with R12 the value it was registered with. | K08 5.5 |
| LY-R294 | U | The host shall provide `_kernel_setenv()` and `_sprintf()` to the modules. | K08 5.5 |
| LY-R295 | O | Where `$ROSLIN_SWI_TRACE` is set, the host shall trace module starts and SWIs, and report SIGSEGV and SIGBUS when the program has no handler of its own. | K08 11 |

### 5.17 TaskManager, Squash and DragAnObject

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R300 | E | When TaskManager_EnumerateTasks is called, it shall write at most 32 four-word entries (handle, name, memory in KB, flags), give R0 the value for the next call, negative when there are no more, and R1 the end of what it wrote. | K08 5.6 |
| LY-R301 | U | TaskManager_EnumerateTasks shall keep the names in static storage valid for three further calls. | K08 5.6 |
| LY-R302 | E | When Squash_Decompress has R0 = 8, it shall give R0 17408 and R1 -1. | K08 5.6 |
| LY-R303 | X | If Squash_Decompress has flags of 16 or more, then it shall give &924. | K08 5.6 |
| LY-R304 | E | When R0 bit 2 is set, Squash_Decompress shall decode all the input at once, give status 0, or 2 when the output buffer was too small, and move R2 to R5 on. | K08 5.6 |
| LY-R305 | X | If an address is 0, or the input is not 12-bit LZW, then Squash_Decompress shall give &921 or &922. | K08 5.6 |
| LY-R306 | E | When R0 bit 2 is clear, Squash_Decompress shall gather the input by the workspace's address, give status 1 while bit 1 says more follows, then decode and give the output out over as many calls as the buffers need, status 2 until the last. | K08 5.6 |
| LY-R307 | E | When R0 bit 0 is clear for a workspace that has an operation, Squash_Decompress shall drop that operation and begin a new one. | K08 5.6 |
| LY-R308 | U | Squash_Decompress shall keep at most four restartable operations, a fifth taking the first's place. | K08 13 |
| LY-R309 | X | If memory runs out, then Squash_Decompress shall drop the operation and give &920. | K08 10 |
| LY-R310 | E | When DragAnObject_Stop is called, it shall end the drag with `dragasprite_stop()`. | K08 5.6 |

### 5.18 Sockets and the Resolver

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R320 | U | A socket SWI that fails shall give the Internet module's BSD error number, with Linux's text. | K08-R22 |
| LY-R321 | U | A socket's number shall be its Linux descriptor, moved below 256 with `F_DUPFD_CLOEXEC` starting at 3, and close-on-exec. | K08 5.7 |
| LY-R322 | X | If no descriptor below 256 is free, then the socket shall be closed and the call give EMFILE. | K08 9 |
| LY-R323 | U | A socket SWI shall act only on a descriptor that a socket SWI made or accepted, and give EBADF (9) for any other number. | K08 5.7 |
| LY-R324 | U | Socket_Creat shall take family 2 as AF_INET and pass the type and protocol to Linux. | K08 5.7 |
| LY-R325 | U | A socket SWI shall read an address in 4.4BSD's form or the older one with a 16-bit family, and write it in 4.4BSD's form, the `_1` SWIs in the older, at most the length given, setting the length to 16. | K08 5.7 |
| LY-R326 | X | If an address is shorter than 8 bytes or is not AF_INET, then the call shall give EINVAL or EAFNOSUPPORT. | K08 15.5 |
| LY-R327 | U | The socket SWIs shall translate the message flags EOR, WAITALL and DONTWAIT in, TRUNC and CTRUNC out, and pass OOB, PEEK and DONTROUTE as they are. | K08 5.7 |
| LY-R328 | U | Socket_Send, Sendto, Sendmsg, Write and Writev shall never raise SIGPIPE. | K08 5.7 |
| LY-R329 | U | Socket_Setsockopt and Getsockopt shall translate level &FFFF and the options of K08 5.7, give a time-out as two 32-bit words, and give ENOPROTOOPT for an option not listed. | K08 5.7 |
| LY-R330 | E | When Socket_Getsockopt reads SO_ERROR, it shall translate the value to a BSD number. | K08 5.7 |
| LY-R331 | E | When Socket_Select is called, it shall copy the program's 256-bit sets to Linux's and back, with the width capped at 256 and the time-out as two 32-bit words. | K08 5.7 |
| LY-R332 | E | When Socket_Ioctl is given FIONBIO or FIONREAD, it shall set the socket non-blocking or count the bytes waiting; FIOASYNC shall be remembered and no Internet event raised; any other request shall give EINVAL. | K08 5.7 |
| LY-R333 | E | When Socket_Stat, Gettsize or Sysctl is called, it shall give the fixed answers of K08 5.7, and Sysctl too small a buffer as much as fits with ENOMEM. | K08 5.7 |
| LY-R334 | U | The vector SWIs shall take at most 64 iovecs of two words each, more giving EINVAL. | K08 13 |
| LY-R335 | X | If Socket_Sendmsg carries control data, then it shall give EOPNOTSUPP; Socket_Recvmsg shall give a control length of 0. | K08 15.5 |
| LY-R336 | E | When Resolver_GetHostByName finds a host, it shall give R0 = 0 and R1 a static `hostent` with 32-bit pointers and up to 8 IPv4 addresses without duplicates. | K08 5.7 |
| LY-R337 | X | If the host is not found, or the name cannot be read, then the Resolver shall give R0 = 1, R1 = 0 and no error. | K08 5.7 |
| LY-R338 | X | If the `hostent` would lie above 4 GB, then the Resolver shall give &1E6. | K08 5.7 |
| LY-R339 | E | When Resolver_GetHost is called, it shall look up the name in R0 at once and give the final answer on the first call. | K08 5.7 |
| LY-R340 | O | Where the host is not Linux, every socket and Resolver SWI shall give &1E6 "Sockets are on ROSLIN's Linux only". | K08 15.5 |

### 5.19 AcornSSL

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R350 | U | AcornSSL shall keep at most 32 sessions, as handles 1 to 32, and give &813F24 when none is free and &813F23 for a handle that is not one. | K08 10 |
| LY-R351 | E | When AcornSSL_Creat is called, it shall make a socket with Socket_Creat, and close it again if no session is free. | K08 8.9 |
| LY-R352 | E | When AcornSSL_CreateSession is called, it shall adopt the program's socket in R0, giving error 22 when R1's low byte is more than 1. | K08 8.9 |
| LY-R353 | E | When AcornSSL_Connect, Getpeername, Getsockname, Stat or Getsockopt is called, it shall run on the session's network socket. | K08 8.9 |
| LY-R354 | E | When AcornSSL_Setsockopt sets SO_ACORNSSL_HOSTNAME (&11E0), it shall keep at most 255 bytes of the name, and give error 22 for a missing name or one with a space or control character. | K08 8.9 |
| LY-R355 | E | When AcornSSL_Setsockopt sets SO_ACORNSSL_PROMPTTIME (&11E1), it shall keep whether the user may be asked; any other option shall go to the socket. | K08 5.8 |
| LY-R356 | E | When AcornSSL_Ioctl is given FIONBIO, it shall mark the session non-blocking, and also set the socket before the TLS has begun. | K08 8.9 |
| LY-R357 | E | When AcornSSL_Ioctl is given FIONREAD on a ready session, it shall count the plaintext waiting; any other ioctl shall go to the socket. | K08 8.9 |
| LY-R358 | E | When AcornSSL_Shutdown is called, it shall shut the socket before the TLS has begun and the plaintext pair after. | K08 8.9 |
| LY-R359 | E | When a session's first Send, Recv, Write or Read is made, AcornSSL shall make a stream pair for the plaintext and a packet pair for control, and start `roslin-tls` in a cell with no network on descriptors 3 (control), 2 and 4. | K08-R23 |
| LY-R360 | U | Descriptor 4 shall be the certificate exceptions file opened read-only, or `/dev/null`. | K08 12 |
| LY-R361 | U | AcornSSL shall find `roslin-tls` as `$ROSLIN_TLS`, else beside the program in the directory of `/proc/self/exe`, else `/roslin/bin/roslin-tls`, never by `PATH`. | K08-R25 |
| LY-R362 | E | When the helper has started, AcornSSL shall send it `GO`, the host name or `-`, and the prompt flag, separated by tabs, with the network socket and the helper's plaintext end by `SCM_RIGHTS`. | K08 8.9 |
| LY-R363 | X | If the socket pairs cannot be made, the helper cannot be started, or `GO` cannot be sent, then the session shall enter the failed state. | K08 8.9 |
| LY-R364 | E | When the helper sends `OK`, the session shall be ready; `ERR` shall fail it, number 2 meaning the certificate. | K08 8.9 |
| LY-R365 | X | If the helper ends during the handshake, then the session shall fail with "Handshake error (the TLS helper ended)". | K08 8.9 |
| LY-R366 | E | When the helper sends `CERT`, AcornSSL shall replace control characters in its reason and answer `ACCEPT once`, `ACCEPT always` or `DENY`. | K08 8.9 |
| LY-R367 | E | When a Wimp task is asked about a certificate, AcornSSL shall show the host, the reason and the SHA-256 fingerprint in groups of four with Wimp_ReportError flags 7, OK answering `ACCEPT once`. | K08-R27 |
| LY-R368 | X | If the program is not a Wimp task, then AcornSSL shall answer `DENY`. | K08-R27 |
| LY-R369 | O | Where `ROSLIN_SSL_TESTING=1`, `ROSLIN_SSL_CONFIRM` (`once`, `always`, `deny`) shall answer in the user's place, with a line on standard error. | K08 11 |
| LY-R370 | E | When the answer is `ACCEPT always`, AcornSSL shall append `HOST SHA256` to the exceptions file, mode 0600 in folders of mode 0700, only for a host with no space or control character and a fingerprint of 64 lower-case hexadecimal characters. | K08 12 |
| LY-R371 | S | While a blocking session's handshake goes on, AcornSSL shall wait in `poll()` 30 s at a time until it ends. | K08 8.9 |
| LY-R372 | S | While a non-blocking session's handshake goes on, its data calls shall give error 57, "Handshake error (state -1)". | K08 8.9 |
| LY-R373 | S | While a session is failed, its data calls shall give &813F22 after a certificate failure and &813F21 otherwise. | K08 8.9 |
| LY-R374 | S | While a session is ready, its data calls shall pass over the plaintext pair with PEEK, DONTWAIT and WAITALL, and give BSD error numbers. | K08 8.9 |
| LY-R375 | E | When AcornSSL_Close is called, it shall close the data and control ends, wait up to 200 ms for the helper, send SIGTERM, wait up to 500 ms, then SIGKILL and collect it. | K08 8.9 |
| LY-R376 | E | When AcornSSL_Close is called, it shall close the network socket unless the session adopted it. | K08 8.9 |
| LY-R377 | E | When AcornSSL_Version is called, it shall give 109. | K08 5.8 |
| LY-R378 | O | Where the host is not Linux, every AcornSSL SWI shall give &1E6 "AcornSSL is on ROSLIN's Linux only". | K08 15.5 |

### 5.20 URL_Fetcher

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R390 | U | URL_Fetcher shall keep at most 32 sessions, as handles 1 to 32, giving &80DE01 when none is free and &80DE02 for a handle that is not one. | K08 10 |
| LY-R391 | E | When URL_GetURL is called, it shall first end any fetch of the session and reset it. | K08 8.10 |
| LY-R392 | X | If the method is not 1, 2, 3, 4, 8 or 16, then URL_GetURL shall give &80DE03. | K08 8.10 |
| LY-R393 | X | If the URL is not `http` or `https`, or holds CR or LF, then URL_GetURL shall give &80DE04. | K08 8.10 |
| LY-R394 | U | The request shall be the URL and a newline, followed for POST and PUT by R5 bytes of data, or the string's length when R5 is 0. | K08 8.10 |
| LY-R395 | U | A URL shall reach its helper only on its standard input, the arguments being the program, the method, `-` and the user agent. | K08-R26 |
| LY-R396 | E | When R0 bit 1 is set, URL_GetURL shall take the user agent from R6. | K08 8.10 |
| LY-R397 | E | When a fetch starts, URL_Fetcher shall start `roslin-fetch` in a cell with network access on close-on-exec pipes for output and errors and a socket pair for input. | K08-R24 |
| LY-R398 | U | URL_Fetcher shall find `roslin-fetch` as `$ROSLIN_FETCH`, else beside the program, else `/roslin/bin/roslin-fetch`, never by `PATH`. | K08-R25 |
| LY-R399 | X | If the request, a pipe or the helper cannot be had, then URL_GetURL shall give &80DE05 or &80DE06 and leave nothing open. | K08 10 |
| LY-R400 | U | URL_Fetcher shall send the request without blocking or SIGPIPE, and close the helper's input once all of it has gone. | K08 8.10 |
| LY-R401 | E | When URL_Status or URL_ReadData is called, URL_Fetcher shall read what has come in 16 KB pieces into a buffer that starts at 64 KB and doubles. | K08 8.10 |
| LY-R402 | S | While 1 MB or more of a session's data is unread, URL_Fetcher shall not read from its helper. | K08-R28 |
| LY-R403 | E | When data arrives, the status shall gain 1, 2, 4 and 16, and 8 with the HTTP code once the `HTTP/x nnn` line has come. | K08 8.10 |
| LY-R404 | E | When the output ends, URL_Fetcher shall read the first line of the helper's errors, collect its exit code, clear 16, and set 32 for exit 0 or 64 otherwise. | K08 8.10 |
| LY-R405 | E | When not all the request reached a helper that exited 0, URL_Fetcher shall report curl's error 55. | K08 8.10 |
| LY-R406 | X | If the buffer cannot grow, then URL_Fetcher shall stop the helper and abort the transfer with 64. | K08 8.10 |
| LY-R407 | X | If a fetch fails before any data, then URL_Status and URL_ReadData shall give &80DE10 + (exit code AND 15), "The fetch failed: ...". | K08 8.10 |
| LY-R408 | E | When URL_Status is called, it shall give R0 the status, R2 the HTTP code and R3 the bytes received. | K08 8.10 |
| LY-R409 | E | When URL_ReadData is called, it shall copy at most R3 bytes, give R4 the bytes copied, and R5 the bytes left once the end has come, or -1 before. | K08 8.10 |
| LY-R410 | E | When URL_Stop is called, it shall end the helper with SIGTERM, collect it, close its descriptors, and set 64 if the end had not come. | K08 8.10 |
| LY-R411 | E | When URL_Deregister is called, it shall stop the fetch and free the session. | K08 8.10 |
| LY-R412 | E | When URL_SetProxy is called, it shall do nothing; HTTP_GetData, Status, ReadData and Stop shall be the same handlers as URL_GetURL, Status, ReadData and Stop. | K08 5.8 |

### 5.21 Spelling

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R420 | O | Where a program links the spelling object, it shall have the ImpressionSpell SWIs of K08 5.9 and `riscos_spell.h`. | K08 6.1 |
| LY-R421 | E | When the first check or suggestion is made, the answers shall come from roslin-lang, the checker every program uses, in the English chosen in !Language. | K08 5.9 |
| LY-R422 | X | If roslin-lang has no word list, then checks shall give unknown and suggestions none. | K08 5.9 |
| LY-R423 | E | When a word is checked, it shall be known if it is in the ignore list or a user dictionary, each without regard to case, or known to roslin-lang. | K08 5.9 |
| LY-R424 | E | When Spell_Typo is called, it shall give roslin-lang's suggestions, best first. | K08 5.9 |
| LY-R425 | E | When Spell_Fuzzy is called, it shall give the same suggestions without the first. | K08 5.9 |
| LY-R426 | U | At most 16 suggestions shall be given, each ended by CR in the SWIs, and they shall stop at the buffer's end. | K08 5.9 |
| LY-R427 | E | When Spell_CreateUser names an existing dictionary it shall give its number, and otherwise take the first of 8 free, or give an error. | K08 5.9 |
| LY-R428 | E | When Spell_AddWord, Spell_AddToIgnore or Spell_GetDictionaryName is called, it shall add the word and teach it to roslin-lang, ignore it here and in roslin-lang, or give the name (-1 for none). | K08 5.9 |
| LY-R429 | E | When Spell_LoadUser reads a file with `ForeignUDict` at 16, it shall take its words and the order of its lists from their offsets, highest first, named by the file's name or else its leaf. | K08-R29 |
| LY-R430 | X | If the file cannot be read or is not a user dictionary, then Spell_LoadUser shall give an error. | K08 5.9 |
| LY-R431 | E | When Spell_SaveDictionaryWithPath is called, it shall write the layout of K08 7.6 byte for byte as ImpressionSpell does, adding `,d84` to a leaf with no suffix. | K08-R29 |
| LY-R432 | E | When Spell_ImpressionInfo is called, it shall do nothing and give no error. | K08 5.9 |

### 5.22 Workers

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R440 | U | The Worker SWIs shall run each job on a thread of the program's own pool, in its address space. | K08-R32 |
| LY-R441 | E | When Worker_Submit is called, it shall queue the kernel in R1 with up to 16 argument words, the poll word in R4 and the tag in R5, and give R0 the job. | K08 5.10 |
| LY-R442 | E | When Worker_Status, Worker_Result or Worker_Cancel is called, it shall give the job's state and tag, its tag and eight result words (R1 bit 0 keeping the job), or cancel it. | K08 5.10 |
| LY-R443 | E | When Worker_Info has R0 = 0 it shall give the threads, limit, queued, running, 300 and 183 on aarch64 or 62 on x86-64; with R0 = 1 it shall set the limit; otherwise the bad-reason error. | K08 5.10 |
| LY-R444 | E | When Worker_Completed is called, it shall give the next completed job, or 0. | K08 5.10 |
| LY-R445 | E | When Worker_ShareMemory has R0 = 0 it shall give back the start, an empty start or length being an error, and do nothing for 1 and 2. | K08 5.10 |
| LY-R446 | E | When Worker_LoadKernel or Worker_UnloadKernel is called, it shall fail with &C018F or &C0181. | K08 5.10 |
| LY-R447 | U | A Worker error shall carry the worker library's number and text. | K08 5.10 |

### 5.23 PDriver

| id | pat. | requirement | trace |
|---|---|---|---|
| LY-R530 | E | When OS_Find opens `printer:` or `printer:Name` after GSTrans, PDriver shall open a job with the print system and give a handle &C0 + n, at most 64. | K08 8.11 |
| LY-R531 | X | If a `printer:` name is opened for reading, then OS_Find shall give &C5; if no printer handle is free, &C0. | K08 8.11 |
| LY-R532 | E | When OS_BPut or OS_GBPB 1 or 2 writes to a printer handle, PDriver shall add the bytes to its raw text, up to 64 MB, and report them all moved. | K08 5.11 |
| LY-R533 | E | When a printer handle on which no pages were queued is closed, PDriver shall print its raw text with `pdriver_print_text()`, titled with the name after `printer:`. | K08 8.11 |
| LY-R534 | E | When PDriver_SelectJob is called, it shall make the handle's job current with the title in R1, give R0 the previous job, and give the not-open error for a handle that is not a job's. | K08 8.11 |
| LY-R535 | E | When PDriver_GiveRectangle is called, it shall pass the rectangle to the print system and keep its background against its id. | K08 8.11 |
| LY-R536 | E | When PDriver_DrawPage or GetRectangle is called, it shall end and keep the previous rectangle, ask for the next, write it to R1's block, and begin drawing it. | K08 8.11 |
| LY-R537 | U | Beginning a rectangle shall start a recording over its box and a raster picture filled with CLEAR, and paint the background unless it is white. | K08 8.11 |
| LY-R538 | S | While a window redraw is already in progress, a rectangle shall be begun without a raster picture. | K08 8.11 |
| LY-R539 | E | When Font_Paint asks for the text canvas or the Draw module plots a path, PDriver shall first put the pixels drawn so far onto the recording, transparent where still CLEAR, then record the text or path. | K08-R30 |
| LY-R540 | U | A recorded path shall be clipped to the graphics window, scaled by 1/256, keep the Draw module's elements, fill by even-odd for `how` 1 and non-zero otherwise, and stroke at width 0 for `how` 2. | K08 8.11 |
| LY-R541 | X | If the graphics action is not plain plotting, then PDriver shall leave the path to be plotted as pixels. | K08-R30 |
| LY-R542 | E | When a rectangle ends, PDriver shall put the remaining pixels on, finish the recording and give it to `riscos::print::draw_on_page()` at the box's origin. | K08 8.11 |
| LY-R543 | E | When PDriver_SelectJob deselects a job in mid-rectangle, PDriver shall keep what was drawn, and resume the rectangle on a clear picture without background when the job is selected again. | K08 8.11 |
| LY-R544 | E | When PDriver_EndJob is called, it shall keep the rectangle being drawn and end the job. | K08 8.11 |
| LY-R545 | E | When PDriver_AbortJob, CancelJob, CancelJobWithError or Reset is called, it shall throw the rectangle away and abort or cancel the job, Reset doing so for every job of the program. | K08 8.11 |
| LY-R546 | E | When PDriver_SelectIllustration or DeclareFont is called, it shall act as SelectJob or accept and ignore it; FontSWI, ScreenDump, SetPrinter and InsertIllustration shall give the print system's "not here" error. | K08 5.11 |

## 6. Interfaces

K08 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| the handler form, the signatures, the table | K08 5; K05 5 |
| FileSwitch's SWIs and reasons | K08 5.1 |
| the kernel SWIs, OS_Byte and OS_Word | K08 5.2 |
| MessageTrans | K08 5.3 |
| the Territory Manager, dates and OS_Heap | K08 5.4, 7.2 |
| the Toolbox host and `struct tbmodule` | K08 5.5, 7.3 |
| TaskManager, Squash, DragAnObject | K08 5.6 |
| sockets and the Resolver | K08 5.7 |
| AcornSSL and URL_Fetcher | K08 5.8, 7.4, 7.5 |
| spelling and the user dictionary file | K08 5.9, 7.6 |
| Workers | K08 5.10 |
| PDriver and its C entry points | K08 5.11 |
| the C entry points of `swix_os.c` and `swix_socket.c` | K08 5.2, 5.7 |
| what the handlers use | K08 6 |
| errors | K08 10 |
| configuration | K08 11 |

## 7. Verification

The suites are in `tests/suites.tab` (K08 14).

| test | requirements |
|---|---|
| `tests/stage4test.cpp` part `toolbox`, with `tests/tbtest.c` (stage4-toolbox) | LY-R270 to LY-R279, LY-R289 to LY-R292 |
| `tests/stage4test.cpp` parts `toolbox-help`, `toolbox-calc` (stage4-toolbox) | LY-R276, LY-R289, LY-R291 |
| `tests/stage4test.cpp` part `toolbox-calc-faults` (stage4-tbfaults) | LY-R02, LY-R205 |
| `tests/stage4test.cpp` part `archives`, with `tests/arcswi.c` (stage4-archives) | LY-R11, LY-R90, LY-R93, LY-R96, LY-R99 |
| `tests/socktest.c` (socktest) | LY-R320 to LY-R337 |
| `tests/ssltest.c` (ssltest) | LY-R350 to LY-R377 |
| `tests/urltest.c` (urltest) | LY-R390 to LY-R412 |
| `tests/spelltest.cpp` (spelltest) | LY-R421 to LY-R431 |
| `tests/libtest.c` part `terr`, by `tests/rosappstest.cpp` (rosapps-terr) | LY-R192 to LY-R203, LY-R210 to LY-R218, LY-R230 to LY-R243, LY-R250 to LY-R264 |
| `tests/heaps/heaptest.c`, by `tests/heaps/check.sh`, against RISC OS 5.30's answers | LY-R250 to LY-R264 |
| `tests/swistest.cpp` (swistest) | LY-R03, LY-R04, LY-R111 (R2 NOT the length), LY-R112, LY-R244 |
| `tests/daotest.c` (rosapps-dao) | LY-R310 |
| `tests/rosappstest.cpp` part `mojoworkers` (rosapps-mojodraw) | LY-R440 to LY-R444 |
| `tests/rosappstest.cpp` part `print` (ports-print) | LY-R530 to LY-R546 |
| `tests/taskmgrtest.cpp` (taskmgrtest) | LY-R300, LY-R301 |
| the suites for RISC OS's applications, with `tests/swilog_check.h` | LY-R20 to LY-R82, LY-R110 to LY-R173, LY-R190 to LY-R206 |

Tests we want:

- saves over a read-only file, a symbolic link, a file with two hard
  links and an attribute byte, each with the same type and with another
  (LY-R47 to LY-R57);
- OS_File 12 to 15 along a path string and a path variable, and OS_Find
  with R0 bits 0 and 1 (LY-R13 to LY-R17, LY-R66);
- Squash_Decompress's restartable form in pieces, and its fifth
  workspace (LY-R306 to LY-R308);
- a socket SWI given a file's or wimpd's descriptor (LY-R323);
- URL_Fetcher holding back past 1 MB unread (LY-R402);
- OS_Byte's variables against RISC OS 5.30's table, and OS_Word 14 after
  `Choices/Time` changes (LY-R145, LY-R170);
- OS_GBPB on an archive with a negative R4, and a save into an archive
  with R5 below R4 (LY-R95, LY-R100).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| LY-R57 | `save_path()` (`swix_fs.c`) notes a file of the same leaf and another type as `old`, and `write_file()` checks writability, mode and attribute only on the new name, then unlinks `old`. Saving `Note` as type &FFD over a read-only `Note,fff` replaces it with a new writable file without its attribute byte; if `Note,fff` is a symbolic link or has a second hard link, the link is removed and a separate file made in its place. |
| LY-R31 | `fs_file()` case 6 (`swix_fs.c`) gives a failed `unlink()` or `rmdir()` the error number 0, not &C3, so a program that tests for &C3 (a locked file) does not see it. |
| LY-R92 | `in_archive()` copies a path of up to 1300 bytes into `cur` and `arc` (`swix_fs.c`), both 1024 bytes, with unchecked `snprintf()`. A host path near 1023 bytes whose parts gain `,xxx` suffixes on the walk is cut, and the cut path is handed to the archive library. |
| LY-R95 | `archive_file()` reasons 0 and 10 (`swix_fs.c`) do not compare R5 with R4; with R5 below R4 the length wraps to nearly 4 GB and `ro_archive_write()` reads that far past R4, faulting the program. |
| LY-R100 | `fs_gbpb_archive()` (`swix_fs.c`) takes R4 as the first entry with no lower bound; R4 = -5 reads `list[-5]` before the start of the list. |
| LY-R03, LY-R240 | `t_read_symbols()` (`swix_territory.c`) gives &1E6 "... is not a symbol", and `archive_file()` (`swix_fs.c`) "... is not done in an archive on ROSLIN"; neither holds "not on ROSLIN", so `swix_log_result()` (`swix_log.c`) does not record them in the SWI log. |
| LY-R111 | `so_read_var_val()` (`swix_os.c`) with R2 below 0 measures the variable as the OS layer keeps it. For a macro that is its text with the byte 1 before it, so the length is one too many; for a number it is that of its digits, not 4. The type is always given as 0. |
| LY-R170 | `so_word()` reason 14 (`swix_os.c`) calls `localtime_r()` without `rl_zone_follow()`. A program that only reads the clock by OS_Word 14 keeps the zone it started with after the user changes `Choices/Time`. |
| LY-R323 | `FD()` (`swix_socket.c`) makes R0 the descriptor as it is for every socket SWI, and `s_close()` closes any descriptor. A program that closes a socket twice closes whatever has the number since, such as an OS_Find file or libriscos's connection to wimpd. |
| LY-R363 | `ready()` (`swix_ssl.c`) ignores `begin()`'s -1 when `socketpair()` fails. The session stays not begun, the data call is made on descriptor -1 and gives EBADF (9) rather than &813F21, and the next call tries the handshake again. |

## 9. Known limitations

K08 15 lists them. Those that bear on these requirements:

- OS_File never loads at a file's own address (LY-R36); OS_GBPB 5 to 8
  and a current directory are not provided.
- OS_ReadVarVal takes no wildcards and cannot enumerate (LY-R111).
- OS_ReadModeVariable ignores the mode (LY-R138).
- There is no input stream, no buffer holds anything, and no event is
  raised (LY-R148, LY-R153, LY-R332).
- The sound SWIs are silent (LY-R180).
- MessageTrans_GSLookup does no GSTrans (LY-R204).
- The territory is the UK only (LY-R230 to LY-R232).
- The Toolbox needs a 32-bit-clean program, and no module is finalised
  (LY-R272, LY-R280).
- Sockets are IPv4 only, with no control data (LY-R326, LY-R335).
- AcornSSL and URL_Fetcher allow 32 sessions each, and there is no proxy
  (LY-R350, LY-R390, LY-R412).
- One print rectangle is drawn at a time, and VDU state is not kept
  across a job's suspension (LY-R543).
- Spelling is English only, with 8 user dictionaries (LY-R427).

## 10. Related documents

- [K08](../../../ROSLINSPEC/key/K08-swi-system.md): the system SWIs' design.
- [K05](../../../ROSLINSPEC/key/K05-swi-layer.md): the dispatcher, the table, the SWI log and the 32-bit-clean process.
- [K04](../../../ROSLINSPEC/key/K04-libriscos-os.md): names, file types, system variables and GSTrans.
- [K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md) and [K02](../../../ROSLINSPEC/key/K02-wimp-protocol.md): the Wimp calls and the mirror.
- [K06](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md): the redraw hooks and Wimp_Poll.
- [K07](../../../ROSLINSPEC/key/K07-swi-graphics.md): Font_Paint and the Draw module, which feed PDriver.
- [K17](../../../ROSLINSPEC/key/K17-netd.md): `roslin-tls` and `roslin-fetch`.
- [K19](../../../ROSLINSPEC/key/K19-printing.md): the print system.
- [M16](../../../ROSLINSPEC/minor/M16-shared-libraries.md): cells, the worker pool and archives.
- [The high-level design](../../../ROSLINSPEC/01-high-level-design.md) and [the glossary](../../../ROSLINSPEC/glossary.md).
