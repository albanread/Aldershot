# Programs and source files

A Forth program is a source file that defines words and then uses them. This chapter describes how a file is read, how one file loads another, how part of a file can be skipped, how definitions can be removed, and how a program ends.

## A program's shape

A typical Forth program defines its words first and runs its main word on the last line:

```forth
\ Squares: a table of squares
: square ( n -- n*n ) dup * ;
: .row ( n -- ) dup . space square . cr ;
: table ( n -- ) 1+ 1 ?do i .row loop ;
10 table    \ prints 1 1 2 4 3 9 4 16 5 25 6 36 7 49 8 64 9 81 10 100
```

A definition must come before the words that use it, because a word is looked up when it is compiled. A word that must call a word defined later can use a [`defer`](05-defining-words.md#defer).

## How a file is read

A file is read and run one line at a time, from the top. Each line is interpreted as it would be at the prompt, except that Forth does not print ` ok` after it. A definition may run over several lines. [Lexical rules](01-lexical-rules.md#lines-and-files) describes what else may.

When a line contains an error, the file stops there. The message names the file and the line, and the lines after it are not read. The words defined by the earlier lines remain defined.

The file types and the commands that run a file are described in [The Forth command](../guide/02-the-forth-command.md).

## Loading other files

### include

```forth
include filename ( -- )
```

Reads the next word as a file name, and runs that file, line by line, as if its text stood in place of the `include`. The name may be a RISC OS name, which may use system variables, or a Linux path, as [Files and names](../riscos/02-files-and-names.md) describes. A name with spaces cannot be given, so use `included` for such a name.

```forth
include <Forth$Dir>.Library.Declaritive    \ needs !Forth: Library.Declaritive is a file of the application
\ prints nothing
```

The file is run each time it is included, so including a file twice defines its words twice. Use `require` to load a file once.

Errors: a file that cannot be found reports `non-existent file: NAME`. An error in the file ends it, and the line that included it, as [Errors and exceptions](07-exceptions-and-errors.md#how-errors-are-reported) describes.

See also: [`included`](#included), [`require`](#require).

### included

```forth
included ( i*x c-addr u -- j*x )
```

Runs the file whose name is the string `c-addr u`.

```forth
s" two.fs" w/o create-file throw constant out
s" 1 1 + ." out write-line throw  out close-file throw
s" two.fs" included    \ prints 2
```

See also: [`include`](#include), [`include-file`](#include-file).

### require

```forth
require filename ( -- )
```

Reads the next word as a file name, and runs that file unless it has been run already, by any of these words and by the same name. The case of letters does not matter. A file that was loaded after a `marker` can be required again once the marker has run.

```forth
s" once.fs" w/o create-file throw constant out
s" .( loaded)" out write-line throw  out close-file throw
require once.fs  require once.fs    \ prints loaded
```

See also: [`include`](#include), [`required`](#required).

### required

```forth
required ( i*x c-addr u -- j*x )
```

Runs the file whose name is the string `c-addr u`, as `require` does, unless it has been run already.

```forth
s" once2.fs" w/o create-file throw constant out
s" .( first)" out write-line throw  out close-file throw
s" once2.fs" required  s" once2.fs" required    \ prints first
```

See also: [`require`](#require), [`included`](#included).

### include-file

```forth
include-file ( i*x fid -- j*x )
```

Runs the rest of the open file `fid` as Forth source, from its current position, and closes it.

```forth
s" three.fs" w/o create-file throw constant out
s" 1 2 + ." out write-line throw  out close-file throw
s" three.fs" r/o open-file throw include-file    \ prints 3
```

See also: [`included`](#included), [`open-file`](../library/08-files.md#open-file).

## Conditional compilation

These words skip part of the source, according to a flag on the stack. They work at the top level of a file and at the prompt.

### [if]

```forth
[if] ( flag -- )
```

When `flag` is false, skips the words that follow up to the matching `[else]` or `[then]`. When it is true, does nothing, so the words that follow are run. `[if]` structures may be nested. In a file a structure may run over several lines, but at the prompt it must be on one line.

```forth
[undefined] gap [if]
  : gap ( -- ) 3 spaces ;
[else]
  .( gap is there already)
[then]
." [" gap ." ]"    \ prints [ ]
```

Errors: a structure that is not closed reports `unexpected end of file`.

See also: [`[else]`](#else), [`[then]`](#then).

### [else]

```forth
[else] ( -- )
```

When it is reached after the true part of an `[if]`, skips the words up to the matching `[then]`.

```forth
[defined] f66-extras [if] ." extras present" [else] ." no extras" [then]    \ prints no extras
```

See also: [`[if]`](#if).

### [then]

```forth
[then] ( -- )
```

Ends an `[if]` structure. It does nothing itself.

```forth
[undefined] square [if] : square ( n -- n*n ) dup * ; [then]
7 square .    \ prints 49
```

See also: [`[if]`](#if).

### [defined]

```forth
[defined] name ( -- flag )
```

True when `name` is a word that the interpreter can find. A local variable is not.

```forth
[defined] fconstant .  [defined] no-such-word .   \ prints -1 0
```

See also: [`[undefined]`](#undefined), [`find-name`](../library/10-system-words.md#find-name).

### [undefined]

```forth
[undefined] name ( -- flag )
```

True when `name` is not a word.

```forth
[undefined] no-such-word .  [undefined] dup .    \ prints -1 0
```

See also: [`[defined]`](#defined).

## Taking definitions back

### marker

```forth
marker name ( -- )
```

Defines a word `name` that, when it runs, forgets `name` itself and everything defined after it, and releases the data space and the code space. It also restores the search order, and forgets that the files loaded after it were loaded, so that `require` loads them again.

```forth
marker scratch
: test1 ( -- ) 1 . ;  : test2 ( -- ) 2 . ;
scratch
[defined] test1 .    \ prints 0
```

Put a marker at the top of a file that you load repeatedly while you work on it, and run the marker before each new load.

See also: [`forget`](#forget).

### forget

```forth
forget name ( -- )
```

Forgets `name` and every word defined after it. Unlike a marker, it does not release the space they used.

```forth
: scratch1 1 ;  : scratch2 2 ;
forget scratch1
[undefined] scratch2 .    \ prints -1
```

Errors: an unknown `name` reports `undefined word: NAME`, and one of Forth's own words reports `invalid FORGET`.

See also: [`marker`](#marker).

## Ending

### bye

```forth
bye ( -- )
```

Ends the Forth. The rest of the line and of the file is not run, and no `catch` stops it.

- In a file run by `*Forth`, `bye` ends the program immediately, even with `-i`.
- At the `*Forth` prompt, it ends the program and closes the task window when the window was opened with `-quit`.
- In the Forth shell, it starts a new Forth, with only the built-in words, and prints `bye: the Forth is started again`. The shell itself stays open.

```forth
." done" cr bye    \ prints done
```

See also: [`quit`](#quit).

### quit

```forth
quit ( -- )
```

Ends the line or file that is being run, with no message and no error, and returns to the prompt. It passes every `catch`. The data stack and the float stack are unchanged, and an open definition is discarded. A file run by `*Forth` ends there with status 0.

```forth
: stop-here ( -- ) ." stopping" quit ;
stop-here ." not printed"    \ prints stopping
```

See also: [`bye`](#bye), [`abort`](07-exceptions-and-errors.md#abort).
