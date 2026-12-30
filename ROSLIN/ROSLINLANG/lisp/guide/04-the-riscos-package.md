# The riscos package

ROSLIN's Lisp runs in the process, so a program calls the operating system as
a RISC OS program does, with a SWI, through libriscos. There is no engine link
and no front end in between. The package `riscos` provides the SWIs and the
arguments a SWI takes.

## A SWI

`riscos:swi` calls a SWI by its number, or by its name as libriscos knows it,
without the `X`. The names come from libriscos's own table (`swi-names.lisp`).
The registers follow, from R0 onwards, up to ten. The call returns the ten
registers as a vector and, as a second value, whether the C flag was set.

```lisp
(riscos:swi-name 8)   ; => "OS_File"
(riscos:swi-number "OS_File")   ; => 8
```

`OS_ReadMonotonicTime` returns its result in R0, and the other registers
contain whatever the call left there:

```
CL-USER> (riscos:swi "OS_ReadMonotonicTime")
#(172539470 4374953060 192 549877144287 4 3 35749 1 134 549814224156)
NIL
```

The vector differs each time (the first number counts the centiseconds since
the machine started), and `riscos:r` reads one register from it:

```lisp
(multiple-value-bind (registers c) (riscos:swi "OS_ReadMonotonicTime")
  (list (type-of registers) (plusp (riscos:r registers 0)) c))   ; => ((SIMPLE-VECTOR 10) T NIL)
```

A register may be an integer, a string or a pathname. A string is copied below
2 GB for the call and passed as its address, which is how RISC OS expects a
filename:

```lisp
(riscos:os-file 17 "README.md")
```

That call is `OS_File` 17, which reports what a path is. R0 is 1 for a file
and 2 for a directory, R6 is its type (4095 here, Text), and the other
registers contain what the call left there. `riscos:os-file` and
`riscos:os-gbpb` call the two SWIs that have many reason codes. Each takes the
reason code as R0, followed by the registers from R1 onwards. A function that
returns the type alone is described in
[files and path names](07-files-and-path-names.md).

## An error

A SWI that fails does not stop the program. Instead it signals
`riscos:riscos-error`, which contains the error number, the message and the
call that caused it:

```lisp
(riscos:swi "NoSuchSWI")   ; signals RISCOS-ERROR
(handler-case (riscos:swi "NoSuchSWI")
  (riscos:riscos-error (c) (list (riscos:error-number c) (riscos:error-text c))))   ; => (0 "no SWI is known as NoSuchSWI")
```

A SWI that the kernel does not know is reported with its own number. For example, `(riscos:swi #x5FF00)` signals `SWI &5FF00 not known (error &1E6)`, and `error-number` is `486`.

## A block

RISC OS takes a block of memory by its address, and its words are 32 bits. A
block is therefore allocated below 2 GB, by a form that frees it however the
form ends:

```lisp
(riscos:with-block (block 64)
  (setf (riscos:block-ref block 0) 12345)   ; an unsigned 32-bit word at offset 0
  (riscos:block-ref block 0))   ; => 12345
```

`block-ref` reads and writes a word of the block, and `block-string` reads the
NUL-terminated string at an address. When the size of a second block is known only
inside the form, `(riscos:make-block size)` returns the address of another one,
cleared to zero, which is freed with the first. A file is read into such a block by two
SWIs, `OS_Find` to open it and `OS_GBPB` to read from it:

```lisp
(riscos:with-block (buffer 16)
  (let ((handle (riscos:r (riscos:swi "OS_Find" 77 "examples/hello.lisp") 0)))
    (unwind-protect
         (progn (riscos:os-gbpb 3 handle buffer 16 0)
                (subseq (riscos:block-string buffer) 0 3))
      (when (plusp handle) (riscos:swi "OS_Find" 0 handle)))))   ; => ";;;"
```

## VDU

`riscos:vdu` writes VDU codes to the standard output, as a program's own
would be written. In !GraphTask the pane reads them and draws, and in a task
window they are sent to the terminal.

```lisp
(riscos:vdu 22 27)   ; => NIL
```

Each argument is a byte. [Running a file](03-running-a-file.md) has a program
that draws two squares with them.

## The first calls, as functions

| Function | The SWI | What it does |
|---|---|---|
| `riscos:file-type` path | `OS_File` 17 | returns the type: 4095 for Text, 4096 for a directory, 3362 for LispText, 0 for none |
| `riscos:set-var` name value | `OS_SetVarVal` | sets a system variable and returns the value |
| `riscos:read-var` name | `OS_ReadVarVal` | returns the variable's value as a string, or `NIL` when there is none |
| `riscos:cli` command | `OS_CLI` | obeys the string as a `*` command |

```lisp
(riscos:set-var "LispManual$Greeting" "Hello")   ; => "Hello"
(riscos:read-var "LispManual$Greeting")   ; => "Hello"
(riscos:read-var "LispManual$NoSuch")   ; => NIL
```

## One at a time

libriscos is not designed for use by two threads. Every call to the package,
and to the `declaritive` package, is made under one lock, so a thread that
calls while another is in the library waits for it. When the poll loop of a
Declaritive program is waiting in its thread, a call from the REPL's thread
wakes it and is served, and the loop then waits again.
