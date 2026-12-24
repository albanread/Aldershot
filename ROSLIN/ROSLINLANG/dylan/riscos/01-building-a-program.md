# Building a program

`*Dylan NAME` compiles a program and runs it, and keeps nothing. A built program is a separate file. It starts immediately, and needs neither `!Dylan` nor the source.

```
*Dylan -build Table
*Dylan -build -o $.Home.Bin.Table library table main
```

The first command creates the program `Table` beside `Table`'s source, as a file of type &FE6, which runs when double-clicked. `-o` gives it another name. The files form one program, as they do when it is run.

Building uses the linker of ROSLIN's SDK, which must be installed on the machine. If it is not, the command reports this.

A built program behaves as it does when `*Dylan` runs it. It runs only on the kind of processor it was built on. To have one for the other kind, build it there.

## Desktop programs

A program with windows is built in the same way. To make it an application, put it in a directory whose name starts with `!`, with a `!Run` file that runs it:

```
| !Tally: counts things
Set Tally$Dir <Obey$Dir>
Run <Tally$Dir>.Tally %*0
```

`!Code` creates such a directory for a project.

## Memory

A program creates objects and never frees them. When nothing refers to an object any more, its memory is reused. The garbage collector does this from time to time while the program runs.

There is nothing to set. A program's memory grows with what it keeps. It can keep a little less than half of the memory of the machine, which is about 3.5 GB on a machine with 8 GB. After that, creating the next object is an error, which a program can handle like any other:

```
block ()
  read-everything(name)
exception (e :: <error>)
  format-out("%s\n", e);
  #()
end block
```

The environment variable `NOD_HEAP_MB` sets a lower limit, for a program run by `*Dylan` and for one that is built. `NOD_HEAP_MB=200` is 200 MB, of which about 90 can be kept.
