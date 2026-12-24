# Files and names

ROSLIN keeps its files in the Linux file system, and shows them to programs under RISC OS names. Forth's file words, `include`, and the `*Forth` command all accept either kind of name. This chapter describes the two kinds, how Forth finds a file, and the file type of the files it creates.

## RISC OS names

A RISC OS file name is a path whose parts are separated by `.`, not `/`. Some parts have a special meaning:

| Part | Meaning |
|---|---|
| `$` | The root directory of a disc, as in `$.Work.Notes` |
| `@` | The current directory |
| `^` | The parent directory |
| `<Name$Var>` | The value of the system variable `Name$Var`, as in `<Forth$Dir>.Examples.Hello` |

Because `.` separates directories, a dot in a Linux file name appears as `/` in its RISC OS name. For example, the Linux file `notes.txt` is `notes/txt` to a RISC OS program.

Each RISC OS file has a file type, a 12-bit number written in hexadecimal with `&` in front, such as &FFF for text and &A74 for Forth source. ROSLIN carries the type in a suffix of the Linux name, so the Forth file `Hello` is stored as `Hello,a74`. A RISC OS name omits the suffix.

System variables in names are the usual way for a program to find its own files and the shared places of the desktop:

| Variable | Holds |
|---|---|
| `Forth$Dir` | The `!Forth` application directory |
| `Wimp$ScrapDir` | A directory for temporary files |
| `Obey$Dir` | The directory of the Obey file being run |

## How Forth finds a file

When Forth is given a name, by a file word, `include` or `*Forth`, it looks for the file in this order:

1. When the name is the path of an existing Linux file or directory, as it is written, that file is used. Both `/home/me/test.fs` and a path relative to the program's current directory therefore work.
2. Otherwise the name is read as a RISC OS name. System variables are replaced by their values, the parts are converted to a Linux path, and the file is looked for with any `,xxx` type suffix.
3. When no file is found, an error is reported, except when a file is being created.

```forth
\ needs !Forth: Examples.Hello and Library.Declaritive are files of the application
\ needs RISC OS: the names of its files
s" <Forth$Dir>.Examples.Hello" r/o open-file throw   \ a RISC OS name
s" /tmp/data.txt" r/o open-file throw              \ a Linux path
include <Forth$Dir>.Library.Declaritive
\ prints nothing
```

## Making files

`create-file` creates a file that does not exist, but `open-file` never does. The new file is created at the place that the RISC OS name specifies, as a text file of type &FFF. To give it another type, set the type afterwards with the SWI `OS_File` 18:

```forth
\ needs RISC OS: it calls a SWI
create zname 256 allot
: >z ( c-addr u -- z-addr ) zname swap 2dup + >r move 0 r> c! zname ;
: set-type ( c-addr u type -- ) >r >z 18 swap r> 3 swi" OS_File" sys ;
s" <Wimp$ScrapDir>.Script" $A74 set-type   \ make it a Forth file
\ prints nothing
```

## Reading a file's information

`OS_File` 17 reads what the filing system knows about a file. It returns in R0 the object type (0 for not found, 1 for a file, 2 for a directory), in R2 the load address, which holds the file type, and in R4 the length.

```forth
\ needs RISC OS: it calls a SWI
: .info ( c-addr u -- )
  >z 17 swap 2 swi" OS_File" sys
  ." type " r0 . ." length " r4 .
  r2 $FFF00000 and $FFF00000 = if ." file type &" r2 8 rshift $FFF and hex. then cr ;
s" <Forth$Dir>.Examples.Hello" .info
\ prints type 1 length 234 file type &A74
```

A file's type is in bits 8 to 19 of its load address when the top 12 bits are all set.

## Listing a directory

`OS_GBPB` 10 reads the entries of a directory a few at a time. Each entry contains the load address, the execution address, the length, the attributes and the object type as 32-bit words, then the name, and starts on a 4-byte boundary. The Files example in `!Forth.Examples` lists a directory this way:

```forth
\ needs RISC OS: it calls a SWI
create entries 1024 allot
: entry-name ( a -- z-addr ) 20 + ;
: next-entry ( a -- a' ) entry-name zcount + 1+ 3 + -4 and ;
: list ( z-dir -- )
  0 begin                                    ( dir offset )
    >r 10 over entries 8 r> 1024 0 7 swi" OS_GBPB" sys
    entries r3 0 ?do dup entry-name zcount type cr next-entry loop drop
    r4 dup s>32 $FFFFFFFF =
  until 2drop ;
z" <Forth$Dir>.Examples" list
\ prints Bounce Calc Defining Files Greeter Guess Hanoi Hello Machine Pane RPN Shapes Sieve Spiral SWIs ToDo
```

R3 holds the number of entries read, and R4 the offset to start the next read from, which is -1 when the directory has been read to its end. The example compares the low 32 bits of R4 with `$FFFFFFFF`, so that it works whether the -1 is returned as a 32-bit or a 64-bit value.

## Line ends

`read-line` treats a line feed as the end of a line, and discards a carriage return just before it, so it reads both RISC OS and Windows text files. `write-line` writes a line feed alone, as RISC OS text files use.
