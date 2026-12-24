# SWIs and memory

A SWI is a RISC OS system call. RISC OS programs call SWIs to do almost everything: read the time, open windows, plot graphics, convert numbers. On ROSLIN a SWI is handled by libriscos inside the calling program, and a Tcl script calls one with [riscos::swi](02-the-riscos-package.md#riscosswi). This chapter explains how to pass values to SWIs and read their results, and lists the SWIs that ROSLIN's `tclsh` adds.

Most scripts never need a SWI, because the [riscos package](02-the-riscos-package.md) and the other packages cover the common needs. SWIs are for what those packages do not cover.

## Registers

A SWI takes its arguments in registers R0 to R9 and returns its results in them. `riscos::swi` passes its arguments in R0, R1 and so on, and returns all ten registers as a list.

```tcl
set regs [riscos::swi OS_ReadMonotonicTime]
set cs [lindex $regs 0]         ;# R0: centiseconds since start-up
```

Each argument becomes a register value:

- An integer, in decimal, `0x` or `&` hexadecimal, or negative decimal, is passed unchanged.
- A block's name, from [riscos::block new](02-the-riscos-package.md#riscosblock-new), is passed as the block's address.
- Any other text is passed as the address of a copy of the text with a zero byte after it. A SWI that expects a name or a command line receives it this way.

On ROSLIN the registers are 64 bits wide, so an address fits in one. In the result, a register that the SWI returns as an address is returned whole, and any other register is returned as an unsigned 32-bit number. A negative result is therefore returned as a large positive number:

```tcl
proc signed32 {v} { expr {$v >= 0x80000000 ? $v - 0x100000000 : $v} }
```

## Strings and blocks

A SWI that returns a string usually writes it into a buffer you supply, or returns the address of a string it holds.

A buffer is a block:

```tcl
set b [riscos::block new 32]
riscos::swi OS_ConvertHex8 0xC0FFEE $b 32
puts [riscos::block get $b 0 string]      ;# 00C0FFEE
riscos::block free $b
```

An address that the SWI returns is read with [riscos::read](02-the-riscos-package.md#riscosread):

```tcl
set p [lindex [riscos::swi ROSApps_Last $session props] 0]
if {$p != 0} { set text [riscos::read $p string] }
```

RISC OS strings end with any control character, not only a zero byte, and `riscos::block get ... string` and `riscos::read ... string` stop at the first one.

A block that contains a structure, such as a window state or a poll block, is filled and read with the `word`, `byte`, `string` and `bytes` types of [riscos::block get](02-the-riscos-package.md#riscosblock-get) and [riscos::block set](02-the-riscos-package.md#riscosblock-set), or as binary data with [binary scan](../library/08-binary-and-encodings.md#binary-scan):

```tcl
set data [riscos::block get $b 0 bytes 16]
binary scan $data iiii x0 y0 x1 y1
```

Free each block when you have finished with it. Blocks are not freed by Tcl automatically.

## Which SWIs are there

The SWIs available are those that libriscos handles, which are listed in ROSLIN's SWI documentation: the `OS_` calls that make sense for a desktop program, the Wimp, fonts, colours, the territory, sound, Declaritive and others. A SWI that libriscos does not handle fails with RISC OS error `&1E6`.

| Command | Purpose |
|---|---|
| [riscos::swinumber](02-the-riscos-package.md#riscosswinumber) | A SWI's number from its name |
| [riscos::swiname](02-the-riscos-package.md#riscosswiname) | A SWI's name from its number |

A script that makes itself a Wimp task by calling `Wimp_Initialise` with `riscos::swi` must also call `Wimp_Poll` itself, as a RISC OS program would, because Tcl's event loop does not poll for it. To open windows from Tcl, the [declaritive package](05-windows.md) is much simpler, and keeps Tcl's event loop working.

## ROSApps SWIs

`tclsh` handles the ROSApps SWIs, &C0200 to &C020B, as BOX's ROSApps module does, so that the [rosapps](07-rosapps.md) and [workflow](08-workflows.md) packages work unchanged. They give access to ROSAPPS applications: document engines with no window, and documents that a person has open. Use the packages rather than these SWIs.

There are two kinds of session. A session opened with `ROSApps_Open` is an engine run by the Tcl process itself, with no window. A session listed by `ROSApps_Enumerate` is a document open in a ROSAPPS application's window, reached through the application's own socket. Its number is &1000 or above, so the two kinds cannot be confused.

| SWI | Number | In | Out |
|---|---|---|---|
| ROSApps_Open | &C0200 | R0 flags, R1 the engine's path | R0 the session, R1 0 |
| ROSApps_Send | &C0202 | R0 session, R1 a line | |
| ROSApps_Poll | &C0203 | R0 session | R0 the next line, or 0 |
| ROSApps_Close | &C0204 | R0 session | |
| ROSApps_Info | &C0205 | R0 session | R0 state, R1 width, R2 height, R3 the engine's process id |
| ROSApps_LinuxPath | &C0206 | R0 a RISC OS name, R1 a buffer, R2 its size | |
| ROSApps_Enumerate | &C0207 | R0 context, 0 to start | R0 the next context, or -1; R1 session; R2 window; R3 state; R4 the application's name |
| ROSApps_Command | &C0208 | R0 session, R1 a line | |
| ROSApps_Tap | &C0209 | R0 session, R1 1 start, 2 stop, 0 read | R0 the next line, or 0 |
| ROSApps_Record | &C020A | R0 session, R1 1 start, 2 stop, 0 read | R0 the next line, or 0 |
| ROSApps_Last | &C020B | R0 session, R1 a kind of line | R0 the engine's last line of that kind, or 0 |

#### ROSApps_Open

Starts an engine with no window and returns its session number. A RISC OS name for the engine, such as `<Draft$Dir>.Engine`, is converted to a Linux path first. A failure reports `ROSApps_Open: reason (path)`.

#### ROSApps_Send

Sends one line to an engine opened by `ROSApps_Open`.

#### ROSApps_Poll

Returns the address of the next line from the engine, or 0. The line stays valid until the next call of `ROSApps_Poll`.

#### ROSApps_Close

Ends an engine opened by `ROSApps_Open`.

#### ROSApps_Info

Returns an engine session's state, its pane's width and height, and the engine's process id.

#### ROSApps_LinuxPath

Writes the Linux path of a RISC OS name into the buffer. A failure reports `ROSApps_LinuxPath: no buffer`.

#### ROSApps_Enumerate

Lists the documents open in ROSAPPS applications, one for each call. A context of 0 refreshes the list. The state is 1 while the document's engine is running, and 2 when it has ended.

#### ROSApps_Command

Sends a line to an open document's engine, as its application would. A failure reports `ROSApps_Command: reason`, or `ROSApps: the document is not open any more`.

#### ROSApps_Tap

With R1 set to 1, it starts copying every line from the document's engine to this script. With 2 it stops, and with 0 it returns the next copied line or 0.

#### ROSApps_Record

As `ROSApps_Tap`, but for the lines the application sends to its engine, which record what the person does in the document. A script's own `ROSApps_Command` lines are not recorded.

#### ROSApps_Last

Returns the last line of a kind, such as `props` or `title`, that the engine produced, for either kind of session.

Each ROSApps SWI that fails returns RISC OS error `&1E6`.

The sockets through which documents are reached are in a directory that belongs to the user and is closed to everyone else. Each application accepts connections only from processes of the same user, and from at most eight scripts at a time. A program in a cell, such as an engine or the browser, cannot reach them.

## See also

- [The riscos package](02-the-riscos-package.md)
- [ROSAPPS applications](07-rosapps.md)
- [Binary data and encodings](../library/08-binary-and-encodings.md)
