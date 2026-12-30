# A first session

This chapter is a tour of Tcl on ROSLIN, from the prompt to a program with a window. Type the examples at Tcl's prompt as you read. Each step introduces one idea and links to the chapter that describes it fully.

## 1. Start Tcl

Double-click `!Tcl` in the Languages folder of `Apps`. A task window opens with the prompt, which shows the current directory:

```text
HostFS::Home.$ % 
```

## 2. Commands and words

A Tcl command is a line of words. The first word is the command.

```tcl
puts "Hello, ROSLIN"
```

```text
Hello, ROSLIN
```

Words are separated by spaces. Double quotes join several words into one, and variables and commands inside them are still substituted. Braces make one word in which nothing is substituted. See [Syntax](../language/01-syntax.md).

## 3. Variables

`set` gives a variable a value. `$name` reads it back.

```tcl
set name Ada
puts "Hello, $name"
set n 3
puts "$n times 7 is [expr {$n * 7}]"
```

```text
Hello, Ada
3 times 7 is 21
```

The square brackets run a command and are replaced by its result. `expr` does arithmetic. See [Variables](../language/03-variables.md) and [Expressions](../language/04-expressions.md).

## 4. RISC OS commands

RISC OS's `*` commands work as they are typed:

```tcl
Cat
Dir Work
Show Sys$Time
```

Tcl's variables work in them:

```tcl
set where Home.Work
Dir $where
```

The prompt shows the new directory. Tcl's `pwd` shows it as a Linux path:

```tcl
pwd
```

To capture a command's output as a value, use `star`:

```tcl
set listing [star Cat]
puts "[llength [split $listing \n]] lines"
```

`set` and `Set` are different commands: `set` is Tcl's, and `Set` is RISC OS's `*Set`. See [The shell](../riscos/01-the-shell.md).

## 5. Lists and loops

A list is a string of words. `foreach` visits each one.

```tcl
set fruit {apple pear plum}
foreach f $fruit {
    puts "I like ${f}s"
}
puts "[llength $fruit] kinds"
lappend fruit cherry
puts [lsort $fruit]
```

```text
I like apples
I like pears
I like plums
3 kinds
apple cherry pear plum
```

The prompt shows `> ` while the braces of the `foreach` are open. See [Lists](../library/03-lists.md) and [Control flow](../language/05-control-flow.md).

## 6. Procedures

`proc` defines a new command.

```tcl
proc square {x} {
    return [expr {$x * $x}]
}
square 12
```

```text
144
```

See [Procedures](../language/06-procedures.md).

## 7. Files

Tcl's file commands take Linux paths. `riscos::path` converts a RISC OS name into one.

```tcl
set path [riscos::path Home.Work.Shopping]
set f [open $path w]
puts $f "milk"
puts $f "bread"
close $f
riscos::file settype $path Text

foreachLine line $path { puts "- $line" }
riscos::file type Home.Work.Shopping
```

```text
- milk
- bread
FFF
```

The file is now a Text file, which the Filer shows and an editor opens. See [Files and directories](../library/06-files.md) and [Names, files and variables](../riscos/03-names-files-variables.md).

## 8. Errors

When a command fails, Tcl prints its message:

```tcl
open /no/such/file
```

```text
couldn't open "/no/such/file": no such file or directory
```

`try` catches an error and lets the program carry on:

```tcl
try {
    star Type Home.NoSuchFile
} trap {RISCOS 0xD6} {msg} {
    puts "That file is not there."
}
```

See [Errors](../language/09-errors.md).

## 9. A script

Put commands in a file to keep them. Open a text editor, type this, and save it as `Home.Work.count` with the file type Tcl:

```tcl
# count: says how many lines each text file in a directory has
set dir [expr {$argc > 0 ? [lindex $argv 0] : [riscos::name [pwd]]}]
foreach leaf [riscos::file list $dir] {
    set name $dir.$leaf
    if {[riscos::file type $name] ne "FFF"} continue
    set n 0
    foreachLine line [riscos::path $name] { incr n }
    puts [format "%-20s %5d" $leaf $n]
}
```

Run it at the prompt, or double-click it:

```tcl
*Tcl Home.Work.count Home.Work
```

```text
Shopping                 2
```

With no argument, the script lists the current directory, whose RISC OS name `riscos::name [pwd]` returns. See [Running programs](03-running-programs.md).

## 10. A window

The last step is a program with one of the desktop's own windows. Type this at the prompt, or save it as a script and double-click it:

```tcl
package require declaritive
declaritive::task Counter
set count 0
set w [declaritive::window {
    type window id counter title Counter
    children {
        {type text id shown text "Clicked 0 times"}
        {type row children {
            {type button id more text "Click me" default true}
            {type button id reset text Reset}
        }}
    }
}]
declaritive::bind $w more {
    incr count
    declaritive::set %W shown text "Clicked $count times"
}
declaritive::bind $w reset {
    set count 0
    declaritive::set %W shown text "Clicked 0 times"
}
```

A window opens with a line of text and two buttons. Each click runs the bound script. At the prompt, you can keep typing commands while the window is open. For example, try `declaritive::set $w {} title "Busy counter"`. Closing the window ends its task. See [Windows](../riscos/05-windows.md).

## Where next

- [The language reference](../language/01-syntax.md) describes Tcl completely.
- [The library reference](../library/01-strings.md) describes every command.
- [RISC OS and ROSLIN](../riscos/01-the-shell.md) describes what ROSLIN adds.
