# Files and path names

## The file type

A Lisp file on ROSLIN has the type LispText, &D22, which is RISC OS Open's
type for it. Where the filing system does not store a type, RISC OS derives it
from the file's name. A name ending `,fff` means Text, and otherwise the
extension decides, with `.lisp` and `.lsp` meaning LispText.
`riscos:file-type` returns ROSLIN's type for a path: 4095 is &FFF, Text; 2700
is &A8C, Markdown; 4096 is &1000, a directory; 3362 is &D22, LispText; and 0 means that nothing is
there.

```lisp
(riscos:file-type "README.md")   ; => 2700
(riscos:file-type "guide")   ; => 4096
(riscos:file-type "examples/hello.lisp")   ; => 3362
(riscos:file-type "examples/program.lisp,fff")   ; => 4095
(riscos:file-type "no-such-file")   ; => 0
```

The type matters in three places. !Lisp's !Boot makes a double-click on a
LispText file open it in !Lisp. A pane given a file of that type runs it as a
Lisp program. !Code also chooses Lisp as the language of a buffer of that
type.

## RISC OS names and pathnames

The SWIs take a filename in RISC OS form, and libriscos finds the file for
them. A RISC OS name such as `ADFS::HardDisc4.$.Apps.MyApp` is a directory on
the named disc, where `$.` is its root, and `HostFS::Host.$.tmp.x` is the
host's `/tmp/x`. A string or a pathname given to `riscos:swi` as a register
is passed as ROSLIN gives its name, and a pathname is converted to its
namestring first. Common Lisp's own functions, `open`, `load` and
`probe-file`, take the host's pathnames as SBCL reads them, such as `/tmp/x`
on the host filing systems.

## Where the engine looks

The engine is in !Lisp's directory, with ROSLIN's entry beside it, and
that directory is the working directory of the Lisp it starts. A file that is not
there is therefore given to `*Lisp --load` and `*Lisp --check` by its full path
name. A program reaches a file beside the engine through
`ROSLIN_LISP_HOME`, the variable the engine sets to its own directory:
`(merge-pathnames "riscos.lisp" (sb-ext:posix-getenv "ROSLIN_LISP_HOME"))`.
`XDG_CACHE_HOME` names where ASDF keeps what it compiles. The engine sets it
under the temporary directory (`$TMPDIR/lisp-cache`) when it is not already
set, because ROSLIN is not certain to have a home directory and ASDF stops
when it cannot create its cache.

## A directory

Common Lisp's `directory` returns the files of a directory with their host
pathnames. The call a RISC OS program would use, `OS_GBPB` 9 through
`riscos:os-gbpb`, reads the names into a block as the PRM describes, with the
reason code in R0 and the registers from R1 onwards.
