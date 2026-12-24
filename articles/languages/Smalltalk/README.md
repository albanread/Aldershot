# Smalltalk

*24 December 2026*

## Introduction

Smalltalk is the language in which everything is an object and every
action a message. ROSLIN's Smalltalk runs on MACVM, our own virtual
machine in the line of Self and Strongtalk, written in Rust. It is the
application !Smalltalk.

This article covers:

- the language and where it came from;
- MACVM, and how ROSLIN runs it;
- what it is good for;
- a small program;
- the screenshots.

---

## 1 The language

Smalltalk was created at Xerox's Palo Alto Research Center in the 1970s,
by Alan Kay, Dan Ingalls, Adele Goldberg and others of the Learning
Research Group. It was the language and the whole environment of the Alto,
with overlapping windows, menus and a mouse. Smalltalk-80, the version
released outside Xerox, was described in *Byte* in 1981 and in the
"Blue Book" of Goldberg and Robson.

- Everything is an object: numbers, classes, blocks of code and the
  compiler itself.
- Objects do things only by sending messages to one another.
- Classes inherit, and a program is written in a browser of classes and
  methods.
- Blocks are closures, and control structures such as `ifTrue:` are
  messages to objects.

Smalltalk shaped the graphical desktop, object-oriented programming and
the languages that followed: Objective-C, Ruby and Python among them.
Two research projects made it fast. Self, by David Ungar and Randall
Smith at Xerox PARC and then at Stanford and Sun, invented adaptive
compilation. Strongtalk, from Animorphic Systems, added optional types;
its team went on to build the HotSpot Java virtual machine.

---

## 2 Smalltalk in ROSLIN

| | |
| --- | --- |
| Application | !Smalltalk |
| Command | `*Smalltalk [-in wimp\|graphtask\|gamepane] [-class NAME] [FILE]` |
| File type | &A71 `Smalltlk` (`.st`, `.mst`) |
| Runs as | interpreted, and the methods that run most compiled to machine code, on `aarch64` and `x86_64` |
| Licence | MACVM and ROSLIN's Smalltalk front end: MIT OR Apache-2.0 |

MACVM is ours: a Smalltalk virtual machine written in Rust, first for
Apple silicon. It follows the designs of Self and Strongtalk; a file
adapted from either keeps its own notice. It interprets byte code, and
compiles a method to native code once it has run twenty times,
optimising it with what it has learnt.

The language is Smalltalk-80, written in the bracket syntax of GNU
Smalltalk, so that a class can be kept in a file. Strongtalk's type
annotations are read and ignored. There is no saved image: the system's
classes are compiled from source each time it starts, and the user's
changes are kept in a database in their Choices.

### The desktop

- Double-clicking !Smalltalk opens a Workspace. The Browser, Inspector and
  Transcript are Declaritive windows.
- A program's own windows are described with `AppSpec` and made into
  Declaritive windows.
- The `GamePane` class draws on the game pane or in !GraphTask; a program
  says where it runs.
- Double-clicking a Smalltalk file runs it, as a BASIC program is run.
- The examples include `Tally`, `Rosette` and `Bounce`, and the demonstrations
  include `Breakout`, `Life`, `MandelZoom` and `FreeCell`.

There is no debugger yet, and no SWI interface. The manual,
[*Smalltalk*](../../../ROSLIN/ROSLINLANG/smalltalk/README.md), covers the
tools, the language, the library, `AppSpec` and the game classes, and a
part on RISC OS and ROSLIN.

---

## 3 What it is good for

- Learning object-oriented programming in the language where the idea
  started.
- Small desktop programs, described with `AppSpec`.
- Games and simulations on the game pane.
- Exploring: a Workspace evaluates any expression, and the Inspector
  shows any object.

---

## 4 An example

`Tally`, from !Smalltalk's Examples: a window with a count and two
buttons.

```smalltalk
Object subclass: Tally [
    Tally class >> start [
        | n tool |
        n := 0.
        tool := AppToolWindow register: #tally title: 'Tally' width: 320 height: 140
            render: [ AppSpec window: 'Tally ' , n printString id: #tally
                        body: (AppSpec stack: {
                            AppSpec heading: 'Count: ' , n printString id: #count.
                            AppSpec row: {
                                AppSpec button: 'Add one' event: #add id: #add.
                                AppSpec button: 'Start again' event: #clear id: #clear } id: #buttons } id: #body) ]
            handler: [ :ev :v |
                ev == #add ifTrue: [ n := n + 1. tool rerender ].
                ev == #clear ifTrue: [ n := 0. tool rerender ] ].
        tool open
    ]
]
```

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![A Workspace, with three expressions evaluated by Ctrl-P](smalltalk-workspace.png)

*A Workspace, with three expressions evaluated by Ctrl-P.*

![The class Browser, showing a method of BlockClosure](smalltalk-browser.png)

*The class Browser, showing a method of `BlockClosure`.*

![Tally, the program above](smalltalk-tally.png)

*`Tally`, the program above.*

![The Breakout demonstration on the game pane](smalltalk-breakout.png)

*The `Breakout` demonstration on the game pane.*
