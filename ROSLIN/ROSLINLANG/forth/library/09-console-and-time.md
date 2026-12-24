# Console and time

These words write text, read keys and lines, wait, and read the clock. Where the text is sent and where the keys come from depend on how the program is run:

| Run by | Output | Input |
|---|---|---|
| `*Forth` in a task window | The task window | Keys typed in the task window |
| `*Forth` under `!GraphTask` | GraphTask's screen, which draws VDU codes | Keys typed in GraphTask's window |
| The Forth shell | The shell's output pane | The shell's entry area and keys typed in its window |

Output appears as it is written. The run targets are described in [Running programs](../guide/04-running-programs.md).

## Output

### emit

```forth
emit ( c -- )
```

Writes the character with code `c`. Only the low 8 bits are used. A control code, such as 7 for the bell or 12 to clear the screen, is written unchanged, and its effect depends on the run target.

```forth
65 emit 66 emit   \ prints AB
```

See also: [`type`](#type), [`cr`](#cr).

### type

```forth
type ( c-addr u -- )
```

Writes `u` characters from `c-addr`.

```forth
s" Hello" type    \ prints Hello
```

See also: [`emit`](#emit), [`."`](05-strings-and-characters.md#-dot-quote).

### cr

```forth
cr ( -- )
```

Starts a new line by writing a line feed.

```forth
: two-lines ( -- ) ." one" cr ." two" cr ;
two-lines    \ prints one two — a line each
```

See also: [`emit`](#emit).

### space

```forth
space ( -- )
```

Writes one space.

```forth
." a" space ." b"    \ prints a b
```

See also: [`spaces`](#spaces), [`bl`](#bl).

### spaces

```forth
spaces ( n -- )
```

Writes `n` spaces. Nothing is written when `n` is 0 or negative.

```forth
." [" 5 spaces ." ]"   \ prints [     ]
```

See also: [`space`](#space).

### bl

```forth
bl ( -- 32 )
```

The code of a space, as a constant.

```forth
bl emit [char] x emit    \ prints  x
```

See also: [`space`](#space).

### at-xy

```forth
at-xy ( col row -- )
```

Moves the text cursor to column `col` of row `row`, both counted from 0 at the top left. It writes VDU 31, which a task window and GraphTask obey, but the Forth shell does not.

```forth
10 5 at-xy ." here"    \ prints here
```

See also: [`page`](#page), [`emit`](#emit).

### page

```forth
page ( -- )
```

Clears the screen. It writes VDU 12, which a task window and GraphTask obey, but the Forth shell does not.

```forth
: title ( -- ) page 10 0 at-xy ." Results" cr ;    \ prints nothing
```

See also: [`at-xy`](#at-xy).

## Input

### key

```forth
key ( -- c )
```

Waits for one key and returns its code. It returns -1 when the input has ended, and in the Forth shell also when Escape is pressed. In a task window, Return gives 13.

```forth
: yes? ( -- flag ) key dup emit cr  dup [char] y = swap [char] Y = or ;    \ prints nothing
```

See also: [`key?`](#key-1), [`accept`](#accept).

### key?

```forth
key? ( -- flag )
```

True when a key is waiting, so that the next `key` will not wait. A program can test it in a loop to keep working until a key is pressed.

```forth
: spin ( -- ) begin [char] . emit 100 ms key? until key drop ;    \ prints nothing
```

See also: [`key`](#key).

### accept

```forth
accept ( c-addr +n1 -- +n2 )
```

Reads a line of at most `n1` characters into the buffer at `c-addr`, and returns its length `n2`. The line end is not stored. A longer line is truncated to `n1` characters. At the end of the input, or when Escape is pressed in the Forth shell, the length is 0.

```forth
create answer 80 allot
: ask ( -- c-addr u ) ." Your name? " answer 80 accept answer swap ;    \ prints nothing
```

In the Forth shell, the line is typed into the entry area, and the status line shows that the program is waiting for it.

See also: [`key`](#key), [`>number`](06-numbers-in-and-out.md#number).

## Time

### ms

```forth
ms ( u -- )
```

Waits for `u` milliseconds. In the Forth shell the desktop continues to work during the wait, and Escape ends it.

```forth
: countdown ( -- ) 0 3 do i . 1000 ms -1 +loop ." Go" cr ;    \ prints nothing
```

See also: [`utime`](#utime).

### utime

```forth
utime ( -- ud )
```

Returns the time in microseconds since 00:00 on 1 January 1970 (UTC), as a double number whose high cell is 0.

```forth
: elapsed ( xt -- us ) utime drop >r execute utime drop r> - ;    \ prints nothing
```

See also: [`time&date`](#timedate), [`ms`](#ms).

### time&date

```forth
time&date ( -- sec min hour day month year )
```

Returns the local date and time. `month` runs from 1 to 12 and `year` is the full year.

```forth
: .date ( -- ) time&date . . . 3drop ;
.date    \ prints <year> <month> <day>
```

The SWI `OS_ReadMonotonicTime` returns the time since the machine started, in centiseconds. See [System services](../riscos/04-system-services.md#time).

See also: [`utime`](#utime).
