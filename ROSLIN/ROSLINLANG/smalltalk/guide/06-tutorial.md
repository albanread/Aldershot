# A tutorial

This tutorial builds a small program step by step. It tries expressions in a Workspace, defines a class, changes it in the Browser, gives it a window, and runs it as a program and in a GraphTask window. Each step uses only what the earlier ones showed.

## 1. Expressions

Start `!Smalltalk`. In the Workspace, type each line, put the caret on it, and press Ctrl-P to print its value after it.

```smalltalk
3 + 4 * 2
3 + (4 * 2)
(1/3) + (1/6)
2 raisedTo: 100
'hello' asUppercase
#(5 3 9 1) asSortedCollection asArray
(1 to: 5) collect: [ :i | i * i ]
```

The answers are `14`, `11`, `1/2`, a 31-digit integer, `'HELLO'`, `#(1 3 5 9)` and `#(1 4 9 16 25)`. Binary messages are evaluated from left to right, so the first line is 14, and [expressions](../language/02-expressions.md#precedence) explains the order. Dividing integers gives an exact fraction, and integers grow as large as necessary.

Now assign a variable on one line and use it on the next:

```smalltalk
words := 'the quick brown fox' substrings.
words size
words inject: 0 into: [ :total :w | total + w size ]
```

The Workspace keeps `words` between Do its.

## 2. A class

Clear the Workspace, type this, and choose File it in from the menu:

```smalltalk
Object subclass: Temperature [
    | celsius |
    Temperature class >> celsius: c [ ^self new setCelsius: c ]
    setCelsius: c [ celsius := c ]
    celsius [ ^celsius ]
    fahrenheit [ ^celsius * 9 / 5 + 32 ]
    printOn: aStream [ aStream print: celsius; nextPutAll: ' C' ]
]
```

The Transcript shows `Filed in.` The class now exists and is kept in your layer. Try it:

```smalltalk
(Temperature celsius: 100) fahrenheit
(Temperature celsius: 37) printString
((1 to: 3) collect: [ :i | Temperature celsius: i * 10 ]) asArray
```

`fahrenheit` of 100 is 212. Because `printOn:` is defined, a temperature prints as `37 C`.

## 3. Changing it in the Browser

Choose Browser from the Workspace's menu. Choose the package `changes`, the class `Temperature`, and the method `fahrenheit`. Change its body so that it answers a rounded value:

```smalltalk
fahrenheit
    ^(celsius * 9 / 5 + 32) rounded
```

Press Ctrl-S. The method is compiled and kept as a new version, and the methods list marks it with a star. Back in the Workspace, `(Temperature celsius: 37.5) fahrenheit` answers `100`. Versions shows both versions of the method, and Use this one restores the old one.

## 4. A window

A program's window is an AppSpec window. It has a block that answers the window's contents as a tree of nodes, and a block that handles events (see [AppSpec](../library/09-appspec.md)). Open a new Workspace and type:

```smalltalk
"Converter -- Celsius to Fahrenheit.  Run in: Wimp"
Object subclass: Converter [
    Converter class >> start [
        | c tool |
        c := 20.
        tool := AppToolWindow register: #converter title: 'Converter' width: 320 height: 150
            render: [ AppSpec window: 'Converter' id: #converter
                body: (AppSpec stack: {
                    AppSpec slider: 'Celsius' value: c min: -40 max: 100 event: #c id: #c.
                    AppSpec heading: c printString , ' C is ' , (c * 9 / 5 + 32) rounded printString , ' F' id: #answer } id: #body) ]
            handler: [ :ev :v | ev == #c ifTrue: [ c := v rounded. tool rerender ] ].
        tool open
    ]
]
```

Choose Save as from the menu and save it as `Converter` in one of your directories. Give it the type `Smalltlk` (&A71) with the filer's Set type, or name it `Converter.mst`. Then choose Run as an application. A window opens with a slider. Moving the slider changes the heading, and only the heading's text is sent to the screen each time. Closing the window ends the program.

Double-clicking the file runs it in the same way, with `*Smalltalk`.

## 5. Drawing in GraphTask

Replace the Workspace's text with this, save it as `Thermo`, and choose Run in GraphTask:

```smalltalk
"Thermo -- a thermometer.  Run in: GraphTask"
Object subclass: Thermo [
    Thermo class >> start [
        | pane |
        pane := GamePane new.
        pane cls: GamePane midnight.
        -40 to: 100 by: 20 do: [ :t | | y |
            y := 320 - ((t + 40) * 2).
            pane line: 300 y: y to: 310 y: y color: GamePane white.
            pane text: t printString x: 320 y: y - 4 r: 255 g: 255 b: 255 scale: 1 ].
        pane fill: 290 y: 40 width: 8 height: 280 color: GamePane lightGrey.
        pane fill: 290 y: 320 - (60 * 2) width: 8 height: 60 * 2 color: GamePane red.
        pane disc: 294 y: 330 radius: 14 color: GamePane red.
        pane present.
        Transcript showCr: 'The thermometer shows 20 C'
    ]
]
```

`!GraphTask` opens and draws the picture, and the line written to the Transcript appears as the window's text. The same file runs in a game pane with Run in GamePane, or with `Run in: GamePane` in its comment. [GamePane and GraphTask](../riscos/03-gamepane-and-graphtask.md) describes the drawing messages and the frame loop for games.

## 6. Where next

- [The language](../language/01-lexical-structure.md), chapter by chapter.
- [The library](../library/01-kernel.md): every class the world provides.
- [Errors and exceptions](../language/05-exceptions.md), to handle what can go wrong.
- [Your world](04-your-world.md), to understand what is kept and how to go back.
