# Limits

This appendix lists the fixed sizes and times in ROSLIN's Tcl and its packages, and the limits of Tcl itself. A size given in MB is a multiple of 1048576 bytes.

## The language

| Item | Limit |
|---|---|
| Integers | No fixed size: Tcl uses arbitrary precision when a value exceeds 64 bits |
| Floating-point numbers | IEEE 754 doubles: about 15 to 17 significant digits, up to about 1.8e308 |
| `int()` and `wide()` | Truncate an integer to 64 bits |
| Characters | U+0000 to U+10FFFF |
| String and list lengths | Bounded only by memory, on a 64-bit system |
| Nested calls | 1000 by default; change it with [interp recursionlimit](../library/12-interpreters.md#interp-recursionlimit) |
| `tcl_precision` | 0, the shortest exact form, or 1 to 17 |
| Channel buffers | 4096 bytes by default; `-buffersize` from 1 to 1048576 |
| `-eofchar` | A character from `\x01` to `\x7F` |
| Timers | At most a 63-bit count of microseconds away, before the year 294441 |
| `history keep` | 20 events by default |

## The riscos package

| Item | Limit |
|---|---|
| `riscos::swi` arguments | At most 10, filling R0 to R9 |
| `riscos::block new` | 0 to 64 MB |
| `riscos::read` length | At most 64 MB. A string is read to at most 65536 bytes unless a length is given. |
| `riscos::var get` value | 4095 bytes |
| `riscos::var set -macro` value | 4094 bytes |
| `riscos::gstrans` result | 4095 bytes |
| A `*` command's error message | 599 bytes |
| A Linux program run by a `*` command | At most 128 arguments, in a line of at most 4095 bytes |
| A word for `riscos::iscommand` to try as an alias | Under 200 bytes, without a space, `<`, `>`, `"` or `\|` |
| A script's name given to `tclsh` as a RISC OS name | 4095 bytes as a Linux path |

## The shell

| Item | Limit |
|---|---|
| A line at the prompt | 8191 bytes |
| The line editor's history | 200 lines |
| The prompt's directory name | Shortened above 48 characters, to its last parts within 44 |

## The desktop's packages

| Item | Value |
|---|---|
| `wimp::find` timeout | 5000 ms by default, checking every 100 ms |
| `wimp::settle` | 40 ms by default |
| `wimp::click` | 150 ms after bringing the window to the front, 80 ms after clicking |
| `wimp::choose` | Waits up to 3000 ms for each menu level, and 300 ms after opening a submenu |
| `wimp::drag` | 8 steps by default |
| `wimp::picture` | Waits 300 ms after bringing the window to the front |
| `declaritive::wait` timeout | 5000 ms by default, checking every 50 ms |
| A wait for writable channels inside the Wimp's poll | At most 20 ms |
| `rosapps::open` | Waits up to 5000 ms for the engine's greeting |
| `rosapps::load` | Up to 30000 ms |
| `rosapps::export`, `rosapps::save` | Up to 120000 ms |
| `rosapps::do` | 2000 ms by default; it also stops after about 10 quiet polls of 20 ms |
| A reply from an application's socket | 2000 ms |
| Scripts connected to one application at once | 8 |
| `*Workflow record` | Lists the open documents every 150 ms |
| `gamepane` frame | 16667 microseconds, 60 a second |
| `gamepane` pane | 640 by 360 pixels, 256 colours |
| `gamepane::text` scale | 1 to 8 |
| `gamepane::key` | A key counts as held for 250 ms after it is typed |

## Tk

| Item | Limit |
|---|---|
| A Wimp menu's title | 12 characters; a longer `-title` is truncated |
| `clipboard get` from another program | Waits at most 3 seconds for the text |
| The pointer, while it is over a Tk window or a button is held | Read every 20 ms, for `<Motion>`, `<Enter>` and `<Leave>` |
| The icon bar | One icon while any toplevel is iconified, and one more made with `roslin::iconbar` |
| Clipboard text sent to other programs | Latin-1 |
| Characters typed | Latin-1, the desktop keyboard's |
| Fonts | RISC OS outline fonts, with DejaVu for characters they lack |

The parts of Tk that are not available on ROSLIN (`tk print`, `tk systray` and `tk sysnotify`, embedding with `-use`, `wm manage` and `wm forget`, and `send`) are listed in [Differences](03-differences.md#from-tk-on-x11).

## See also

- [Differences](03-differences.md)
- [Error messages](01-errors.md)
