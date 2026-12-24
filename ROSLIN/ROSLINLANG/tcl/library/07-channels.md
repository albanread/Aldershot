# Channels

A channel is Tcl's name for an open stream of data: a file, a network socket, a pipe to a program, or the standard input, output and error. Commands that open a channel return its name, such as `file5` or `sock7`, and commands that read and write take that name. The three standard channels are always open, as `stdin`, `stdout` and `stderr`.

On ROSLIN, when Tcl runs in a task window, `stdout` and `stderr` are written to the window and `stdin` reads what is typed there.

```tcl
set f [open /tmp/notes.txt w]
puts $f "first line"
close $f

set f [open /tmp/notes.txt r]
while {[gets $f line] >= 0} { puts "read: $line" }
close $f
```

## Opening and closing

### open

```tcl
open fileName ?access? ?permissions?
```

Opens a file, or with a name that starts with `|`, a pipe to a program, and returns the channel. `fileName` is a Linux path. See [riscos::path](../riscos/02-the-riscos-package.md#riscospath) for RISC OS names.

| Access | Meaning |
|---|---|
| `r` | Read an existing file. This is the default. |
| `r+` | Read and write an existing file |
| `w` | Write, creating the file or emptying it |
| `w+` | Read and write, creating the file or emptying it |
| `a` | Append, creating the file if needed |
| `a+` | Read and append, creating the file if needed |

A `b` after the letter, as in `rb` or `wb+`, opens the channel in binary mode, with no encoding and no translation of line endings. `access` may instead be a list of POSIX flags: `RDONLY`, `WRONLY` or `RDWR`, and any of `APPEND`, `BINARY`, `CREAT`, `EXCL`, `NOCTTY`, `NONBLOCK` and `TRUNC`.

`permissions` is the mode of a new file, by default `0666` less the process's umask.

A pipe runs a command line as Tcl's own `exec` does, with Linux programs and `|` between them, and connects to its input or output or both:

```tcl
set p [open "|sort" r+]
puts $p "pear\napple"
close $p write
puts [read $p]
close $p
```

On ROSLIN a pipe runs Linux programs, not `*` commands. To run a `*` command and read its output, use [star](../riscos/01-the-shell.md#star) or [exec](../riscos/01-the-shell.md#exec).

Errors: `couldn't open "x": no such file or directory`. `couldn't open "x": permission denied`.

See also: [close](#close), [file tempfile](06-files.md#file-tempfile), [readFile](06-files.md#readfile).

### close

```tcl
close channelId ?r|read|w|write?
```

Flushes and closes the channel. With `read` or `write`, it closes only that direction of a bidirectional channel, such as a pipe or socket. Closing the write side of a pipe sends the program end-of-file. Closing a pipe waits for its programs, and if one fails, `close` raises its error.

On ROSLIN, `Close` with a capital letter is RISC OS's `*Close` command. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [open](#open), [socket](#socket).

### socket

```tcl
socket ?-myaddr addr? ?-myport port? ?-async? host port
socket -server command ?-myaddr addr? ?-reuseaddr bool? ?-reuseport bool? port
```

The first form opens a TCP connection to `host` and `port` and returns the channel. With `-async`, it returns immediately and connects in the background, and the channel becomes writable when it is connected.

The second form listens on `port` and returns a server channel. For each connection it calls `command` with three arguments appended: the new channel, the client's address and the client's port. Connections are accepted only while the program is in the [event loop](../language/12-events.md). A port of 0 selects a free port.

| Option | Meaning |
|---|---|
| `-myaddr addr` | The local address to use or listen on |
| `-myport port` | The local port of a client connection |
| `-async` | Connect in the background |
| `-reuseaddr bool` | Allow a server to reuse a recently used address |
| `-reuseport bool` | Allow several servers on one port |

A socket's configuration also has `-error` (the pending error), `-sockname` and `-peername` (the local and remote address, name and port), `-connecting` (1 while an asynchronous connection is in progress), `-keepalive` and `-nodelay`.

```tcl
proc serve {ch addr port} {
    puts $ch "hello, $addr"
    close $ch
}
socket -server serve 8080
vwait forever
```

Errors: `couldn't open socket: connection refused`.

See also: [http](14-bundled-packages.md#http), [fileevent](#fileevent).

## Reading and writing

### puts

```tcl
puts ?-nonewline? ?channelId? string
```

Writes `string` to the channel, `stdout` by default, followed by a newline unless `-nonewline` is given.

```tcl
puts "Hello"
puts stderr "warning"
puts -nonewline $f "no newline"
```

Output is buffered. It reaches the file when the buffer fills, when the channel is flushed or closed, or, for `stdout` on a terminal, at each line.

See also: [gets](#gets), [read](#read).

### gets

```tcl
gets channelId ?varName?
```

Reads the next line, without its newline. Without `varName` it returns the line. With `varName` it stores the line there and returns the number of characters, or -1 at the end of the file.

```tcl
while {[gets stdin line] >= 0} { puts [string toupper $line] }
```

With a non-blocking channel, `gets` returns -1 when no whole line is ready, so test [eof](#eof) and [fblocked](#fblocked) to tell the cases apart.

See also: [puts](#puts), [read](#read).

### read

```tcl
read ?-nonewline? channelId
read channelId numChars
```

The first form reads everything to the end of the file, and `-nonewline` discards a final newline. The second reads at most `numChars` characters, or bytes in binary mode.

See also: [gets](#gets), [flush](#flush).

### flush

```tcl
flush channelId
```

Writes any buffered output immediately.

See also: [read](#read), [seek](#seek).

### seek

```tcl
seek channelId offset ?origin?
```

Moves the access position to `offset` bytes from `origin`, which is `start` (the default), `current` or `end`. Not every channel can seek.

See also: [flush](#flush), [tell](#tell).

### tell

```tcl
tell channelId
```

Returns the access position in bytes, or -1 for a channel that cannot seek.

See also: [seek](#seek), [eof](#eof).

### eof

```tcl
eof channelId
```

Returns 1 if the last read reached the end of the input.

See also: [tell](#tell), [fblocked](#fblocked).

### fblocked

```tcl
fblocked channelId
```

Returns 1 if the last read on a non-blocking channel stopped because no more data was available.

See also: [eof](#eof), [fcopy](#fcopy).

### fcopy

```tcl
fcopy inChan outChan ?-size size? ?-command callback?
```

Copies data from one channel to the other, until the end of the input or until `size` bytes or characters. Without `-command` it copies immediately and returns the amount. With `-command`, it copies in the background and calls `callback` with the amount, and an error message if an error occurred, when it finishes.

```tcl
set in [open big.dat rb]
set out [open copy.dat wb]
fcopy $in $out
close $in; close $out
```

See also: [fblocked](#fblocked), [fconfigure](#fconfigure).

### fconfigure

```tcl
fconfigure channelId ?name? ?value name value ...?
```

Reads or sets a channel's options. With no name it returns all the options as a dictionary, and with one name it returns that option's value.

| Option | Values | Meaning |
|---|---|---|
| `-blocking` | boolean | Whether reads and writes wait. The default is 1. |
| `-buffering` | `full`, `line`, `none` | When output is written: when the buffer is full, at each newline, or immediately |
| `-buffersize` | bytes | The size of the buffer, from 1 to 1048576 |
| `-encoding` | an encoding name | How characters are converted to bytes. The default is the system encoding, UTF-8 on ROSLIN. |
| `-eofchar` | a character or empty | A character that marks the end of the input, from `\x01` to `\x7F`. The default is none. |
| `-profile` | `strict`, `tcl8`, `replace` | What to do with bytes that the encoding cannot convert: an error, the Tcl 8 behaviour, or a replacement character. See [encoding](08-binary-and-encodings.md#encoding). |
| `-translation` | `auto`, `binary`, `cr`, `crlf`, `lf` | How line endings are converted. `binary` also sets the encoding to `iso8859-1`. Reading in `auto` mode accepts any ending; writing on ROSLIN uses `lf`. |

A file channel has no other options. A socket has those listed under [socket](#socket). A serial device has `-mode`, `-handshake`, `-queue`, `-timeout`, `-ttycontrol`, `-ttystatus`, `-xchar`, `-closemode`, `-inputmode` and `-winsize`.

```tcl
fconfigure $f -translation binary
fconfigure stdout -buffering line
```

See also: [chan configure](#chan-configure).

## Events on channels

### fileevent

```tcl
fileevent channelId readable|writable ?script?
```

Sets the script that runs when the channel becomes readable or writable. An empty script removes it. Without a script, it returns the current one. The script runs only in the [event loop](../language/12-events.md). A readable handler is called at the end of the file too, so test [eof](#eof) in it.

```tcl
proc getline {ch} {
    if {[gets $ch line] < 0} {
        if {[eof $ch]} { close $ch; set ::done 1 }
        return
    }
    puts "got: $line"
}
fconfigure $sock -blocking 0
fileevent $sock readable [list getline $sock]
vwait ::done
```

On ROSLIN, while the program is a Wimp task, a readable handler's channel is watched inside the Wimp's poll, so windows and channels are served by the same wait. See [The one loop](../riscos/10-the-event-loop.md).

See also: [chan event](#chan-event), [fconfigure](#fconfigure), [vwait](../language/12-events.md#vwait).

## The chan command

### chan

```tcl
chan subcommand ?arg ...?
```

An ensemble that contains every channel operation. Several subcommands are the commands above under another name.

#### chan blocked

`chan blocked channelId` is the same as [fblocked](#fblocked).

See also: [chan](#chan), [chan close](#chan-close).

#### chan close

`chan close channelId ?direction?` is the same as [close](#close).

See also: [chan](#chan), [chan blocked](#chan-blocked), [chan configure](#chan-configure).

#### chan configure

`chan configure channelId ?name? ?value ...?` is the same as [fconfigure](#fconfigure).

See also: [chan](#chan), [chan close](#chan-close), [chan copy](#chan-copy).

#### chan copy

`chan copy inChan outChan ?-size size? ?-command callback?` is the same as [fcopy](#fcopy).

See also: [chan](#chan), [chan configure](#chan-configure), [chan create](#chan-create).

#### chan create

```tcl
chan create mode cmdPrefix
```

Creates a reflected channel, which is one whose data is supplied by Tcl code. `mode` is a list of `read` and `write`. `cmdPrefix` is called with a method name (`initialize`, `finalize`, `watch`, `read`, `write` and optionally `configure`, `cget`, `cgetall`, `blocking`, `seek`, `truncate`) and its arguments. It returns the new channel's name.

See also: [chan](#chan), [chan copy](#chan-copy), [chan eof](#chan-eof).

#### chan eof

`chan eof channelId` is the same as [eof](#eof).

See also: [chan](#chan), [chan create](#chan-create), [chan event](#chan-event).

#### chan event

`chan event channelId readable|writable ?script?` is the same as [fileevent](#fileevent).

See also: [chan](#chan), [chan eof](#chan-eof), [chan flush](#chan-flush).

#### chan flush

`chan flush channelId` is the same as [flush](#flush).

See also: [chan](#chan), [chan event](#chan-event), [chan gets](#chan-gets).

#### chan gets

`chan gets channelId ?varName?` is the same as [gets](#gets).

See also: [chan](#chan), [chan flush](#chan-flush), [chan isbinary](#chan-isbinary).

#### chan isbinary

```tcl
chan isbinary channelId
```

Returns 1 if the channel is in binary mode, so that reading returns bytes.

See also: [chan](#chan), [chan gets](#chan-gets), [chan names](#chan-names).

#### chan names

```tcl
chan names ?pattern?
```

Returns the names of the open channels, or those that match `pattern`.

See also: [chan](#chan), [chan isbinary](#chan-isbinary), [chan pending](#chan-pending).

#### chan pending

```tcl
chan pending input|output channelId
```

Returns the number of bytes buffered for reading or for writing.

See also: [chan](#chan), [chan names](#chan-names), [chan pipe](#chan-pipe).

#### chan pipe

```tcl
chan pipe
```

Creates an operating system pipe and returns a list of two channels: the end to read and the end to write.

See also: [chan](#chan), [chan pending](#chan-pending), [chan pop](#chan-pop).

#### chan pop

```tcl
chan pop channelId
```

Removes the topmost transformation pushed onto the channel.

See also: [chan](#chan), [chan pipe](#chan-pipe), [chan postevent](#chan-postevent).

#### chan postevent

```tcl
chan postevent channelId eventSpec
```

In a reflected channel's code, reports that the channel is readable or writable. `eventSpec` is a list of `read` and `write`.

See also: [chan](#chan), [chan pop](#chan-pop), [chan push](#chan-push).

#### chan push

```tcl
chan push channelId cmdPrefix
```

Pushes a transformation, written in Tcl, onto the channel. Data read and written then passes through `cmdPrefix`. [zlib push](08-binary-and-encodings.md#zlib) pushes compression the same way.

See also: [chan](#chan), [chan postevent](#chan-postevent), [chan puts](#chan-puts).

#### chan puts

`chan puts ?-nonewline? ?channelId? string` is the same as [puts](#puts).

See also: [chan](#chan), [chan push](#chan-push), [chan read](#chan-read).

#### chan read

`chan read ?-nonewline? channelId ?numChars?` is the same as [read](#read).

See also: [chan](#chan), [chan puts](#chan-puts), [chan seek](#chan-seek).

#### chan seek

`chan seek channelId offset ?origin?` is the same as [seek](#seek).

See also: [chan](#chan), [chan read](#chan-read), [chan tell](#chan-tell).

#### chan tell

`chan tell channelId` is the same as [tell](#tell).

See also: [chan](#chan), [chan seek](#chan-seek), [chan truncate](#chan-truncate).

#### chan truncate

```tcl
chan truncate channelId ?length?
```

Truncates the file to `length` bytes, or to the current position.

See also: [chan](#chan), [chan tell](#chan-tell).

## See also

- [Files and directories](06-files.md)
- [Binary data and encodings](08-binary-and-encodings.md)
- [The event loop](../language/12-events.md)
