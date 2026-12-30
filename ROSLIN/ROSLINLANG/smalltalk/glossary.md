# Glossary

This glossary explains the terms this manual uses. Each entry links to the chapter that covers the term. Entries are in alphabetical order, ignoring a leading `!`, `*`, `&` or `#`.

## A

**Accept.** To compile the method in the Browser's code pane into the running system, with Ctrl-S, and keep it as a new version in your layer. See [the Browser](guide/03-the-browser.md#changing-a-method).

**Alias.** A RISC OS command defined by a system variable of the form `Alias$Name`, which runs another command in its place. `*Smalltalk` is an alias that `!Smalltalk`'s `!Boot` file defines. See [the application](guide/01-the-application.md#the-smalltalk-command).

**Annotation.** A Strongtalk type, written in angle brackets after a variable or a method pattern, that the compiler accepts and ignores. See [classes and methods](language/04-classes-and-methods.md#type-annotations).

**App editor.** A window for one application's file, with buttons to file it in, run it and save it. See [the App editor](guide/02-the-workspace.md#the-app-editor).

**Application directory.** A RISC OS directory whose name starts with `!`, such as `!Smalltalk`, which the desktop shows as one object and runs by its `!Run` file. See [the application](guide/01-the-application.md).

**AppSpec.** The world's way of describing a window as a tree of nodes, answered by a render block and compared with the last tree to find what changed. See [AppSpec](library/09-appspec.md).

**Argument.** An object passed with a message, after a keyword or a binary selector. See [expressions](language/02-expressions.md#kinds-of-message).

**Association.** A key and a value, made with `->`. See [collections](library/04-collections.md#association).

## B

**Binary message.** A message whose selector is made of one or two binary characters, such as `+` or `<=`, with one argument. See [expressions](language/02-expressions.md#binary-message).

**Block.** Code in square brackets that becomes a `BlockClosure` object and runs when it is sent `value`. See [blocks and control](language/03-blocks-and-control.md#block).

**BOX layer.** The Smalltalk files in `!Smalltalk.boxworld` that link the world to the front end: the realizer, the editor, the IDE and the program runner. See [the IDE's classes](riscos/05-ide-classes.md).

**BOX.** A sister project of ROSLIN from which the Smalltalk engine and its RISC OS layer come. See [the engine and the front end](riscos/01-engine-and-front-end.md).

**Broker.** The ROSAPPS service that starts an engine, passes its lines to and from the front end, and binds its pixel slots to windows. See [the engine and the front end](riscos/01-engine-and-front-end.md).

**Bytecode.** The compact instructions into which the engine compiles each method before it interprets them or compiles them further to native code. See [the engine and the front end](riscos/01-engine-and-front-end.md).

## C

**Cascade.** Several messages to the same receiver, separated by `;`. See [expressions](language/02-expressions.md#cascade).

**Checkpoint.** A named point in your layer's history, which Go back returns to. See [the Browser](guide/03-the-browser.md#your-changes).

**Choices.** The directory in your Home where ROSLIN applications keep their settings. `!Smalltalk` keeps your layer there, in `Choices.Smalltalk`. See [your world](guide/04-your-world.md#the-layer).

**Class side.** The methods of a class itself, written `Name class >> selector`, kept in its metaclass. See [classes and methods](language/04-classes-and-methods.md#a-class-definition).

**Class variable.** A variable shared by a class, its subclasses and their instances, declared with `<classVars:>`. See [expressions](language/02-expressions.md#variables).

**Class.** An object that describes its instances: their variables and the methods they understand. See [classes and methods](language/04-classes-and-methods.md).

**Closure.** A block together with the variables of its surroundings that it uses. See [blocks and control](language/03-blocks-and-control.md#closure).

## D

**Declaritive.** ROSLIN's toolkit that makes windows from a JSON description and reports their events. `!Smalltalk`'s windows are Declaritive windows. See [windows on ROSLIN](riscos/02-windows.md).

**DeclRealizer.** The realizer that turns AppSpec windows into Declaritive windows. See [windows on ROSLIN](riscos/02-windows.md#declrealizer).

**Do it.** To run the selected text, or the caret's line, in a Workspace, with Ctrl-D. See [the Workspace](guide/02-the-workspace.md#running-code).

## E

**Engine.** The MACVM virtual machine as a separate program, `.engine/Engine-<arch>` in `!Smalltalk`, which compiles and runs all Smalltalk code. See [the engine and the front end](riscos/01-engine-and-front-end.md).

**Escape.** The key that interrupts what is running in a Smalltalk window. The running code ends with the error `Interrupted (Escape)`. See [the engine and the front end](riscos/01-engine-and-front-end.md#escape).

**Exception.** An object that describes a problem or a condition, signalled by code and caught by a handler. See [errors and exceptions](language/05-exceptions.md).

## F

**FFI.** The foreign function interface: methods that call C functions by name, with `<primitive: FFI ...>`. See [POSIX, files and sockets](library/10-posix-files-and-sockets.md).

**File it in.** To compile a whole Workspace's text as a file of classes and statements. See [the Workspace](guide/02-the-workspace.md#file-it-in).

**File type.** A twelve-bit number, written in hexadecimal with `&`, that RISC OS keeps with each file to identify its contents. Smalltalk programs are of type &A71, named `Smalltlk`. See [the application](guide/01-the-application.md#file-types).

**Front end.** `!Smalltalk.!RunImage`, the Wimp task that owns the icon, menus and windows and passes their events to the engine. See [the engine and the front end](riscos/01-engine-and-front-end.md).

## G

**Game pane.** The window of ROSLIN's `!GamePane` application, 640 by 360 pixels unless the program sets another size, in which a program draws. See [GamePane and GraphTask](riscos/03-gamepane-and-graphtask.md).

**GamePane.** The world's class for drawing in a game pane or a GraphTask window. See [GamePane and GraphTask](riscos/03-gamepane-and-graphtask.md#gamepane).

**Global.** A name bound in the system dictionary, such as a class, `Smalltalk` or `Transcript`. See [kernel classes](library/01-kernel.md#global-objects).

**GraphTask.** ROSLIN's application that runs a program in a window of VDU graphics and text. See [GamePane and GraphTask](riscos/03-gamepane-and-graphtask.md).

## H

**Handler.** The block given to `on:do:`, which runs when a matching exception is signalled. See [errors and exceptions](language/05-exceptions.md#handling).

## I

**Icon bar.** The strip along the bottom of the desktop that holds an icon for each running application that has one. See [the application](guide/01-the-application.md#the-icon-bar-menu).

**IDE.** The integrated development environment: the Workspace, Browser, Inspector and Transcript that `!Smalltalk` opens when it is started without a file. See [the application](guide/01-the-application.md).

**Inlined message.** A control message, such as `ifTrue:` or `whileTrue:`, that the compiler turns into jumps when its arguments are literal blocks. See [blocks and control](language/03-blocks-and-control.md#inlined-messages).

**Inspector.** A window that shows an object's variables and elements. See [the Workspace](guide/02-the-workspace.md#the-inspector).

**Instance variable.** A variable that each instance of a class has, declared between bars in the class body. See [expressions](language/02-expressions.md#variables).

**Instance.** An object, seen as a member of its class. See [classes and methods](language/04-classes-and-methods.md#instance-creation).

## J

**JIT.** The just-in-time compiler that turns a method into machine code after it has run 20 times. See [the engine and the front end](riscos/01-engine-and-front-end.md#how-the-engine-starts).

## K

**Keyword message.** A message whose selector is one or more keywords, each followed by an argument, such as `at:put:`. See [expressions](language/02-expressions.md#keyword-message).

## L

**Layer.** Your changes to the world, kept in the SQLite file `<Choices$Write>.Smalltalk.Changes` and compiled over the world at each start. See [your world](guide/04-your-world.md#the-layer).

**Linux path.** A file name as Linux writes it, with `/` between directories. The engine sees only Linux paths, and the front end converts RISC OS names into them. See [files and paths](riscos/04-files-and-paths.md#names-the-engine-is-given).

**Literal.** A value written in the source, such as `42`, `'text'` or `#(1 2)`. See [lexical structure](language/01-lexical-structure.md#literals).

## M

**MACVM.** The Smalltalk virtual machine that `!Smalltalk` runs, written in Rust, with an interpreter and an optimising compiler. See [differences](appendix/03-differences.md).

**Main class.** The class that `*Smalltalk` sends `start` or `start:` to. See [running programs](guide/05-running-programs.md#the-main-class).

**Menu button.** The middle mouse button, which opens a window's or an icon's menu on RISC OS. See [the application](guide/01-the-application.md#starting-the-ide).

**Message.** A request sent to an object: a selector and its arguments. See [expressions](language/02-expressions.md#objects-and-messages).

**Metaclass.** The class of a class, which holds its class-side methods. See [kernel classes](library/01-kernel.md#metaclass).

**Method.** The code that runs when an object receives a message with its selector. See [classes and methods](language/04-classes-and-methods.md#method-body).

## N

**Node.** One element of an AppSpec tree, such as a button or a stack, with a type, an id and properties. See [AppSpec](library/09-appspec.md#nodes).

**Non-local return.** A `^` inside a block, which returns from the method the block was written in. See [blocks and control](language/03-blocks-and-control.md#non-local-return).

## O

**OS unit.** RISC OS's unit of screen distance. On ROSLIN a pixel is 2 OS units. See [windows on ROSLIN](riscos/02-windows.md#what-each-node-becomes).

## P

**Package.** In the Browser, a file of the world's sources, `changes`, or a program file filed in. See [the Browser](guide/03-the-browser.md#the-window).

**Pane runner.** `!Smalltalk.bin.stpane`, which runs a Smalltalk program for `!GamePane` or `!GraphTask`. See [GamePane and GraphTask](riscos/03-gamepane-and-graphtask.md#how-a-program-runs-in-a-pane).

**Pane.** A part of a window that the program draws in itself, bound to a pixel slot. See [windows on ROSLIN](riscos/02-windows.md#panes).

**Pragma.** An annotation in angle brackets at the start of a method body or in a class body, such as `<primitive: 60>`. See [classes and methods](language/04-classes-and-methods.md#pragmas).

**Primitive.** An operation the virtual machine performs itself, called from a method with `<primitive: N>`. See [primitives](appendix/05-primitives.md).

**Print it.** To run the selection in a Workspace and insert its value's printed form after it, with Ctrl-P. See [the Workspace](guide/02-the-workspace.md#running-code).

**Pseudo-variable.** One of `self`, `super`, `nil`, `true` and `false`, which cannot be assigned. See [expressions](language/02-expressions.md#pseudo-variables).

## R

**Realizer.** The part of AppSpec that displays a spec on the screen. See [AppSpec](library/09-appspec.md).

**Receiver.** The object a message is sent to. See [expressions](language/02-expressions.md#objects-and-messages).

**Render block.** The block of an AppSpec window that answers its spec. See [AppSpec](library/09-appspec.md#a-window-in-a-program).

**Reopen.** To define a class that already exists, so as to add or replace its methods. See [classes and methods](language/04-classes-and-methods.md#reopening-a-class).

**RISC OS.** The desktop operating system, first made for Acorn computers, whose windows, file names and commands ROSLIN provides. See [files and paths](riscos/04-files-and-paths.md).

**ROSAPPS.** ROSLIN's system for applications whose engine is a separate program, reached by lines of text through a broker. See [the engine and the front end](riscos/01-engine-and-front-end.md).

**ROSLIN.** A desktop inspired by RISC OS, made of ordinary Linux programs, on which `!Smalltalk` runs. See [the manual's home page](README.md).

## S

**Selector.** The name of a message, such as `size`, `+` or `at:put:`. See [lexical structure](language/01-lexical-structure.md#selectors).

**Signal.** To raise an exception, so that a handler can catch it. See [errors and exceptions](language/05-exceptions.md#signalling).

**Slot.** One of the 16 parts of the engine's pixel buffer, each bound to one pane. See [windows on ROSLIN](riscos/02-windows.md#panes).

**Smalltalk.** The global object that stands for the running system, an instance of `SystemDictionary`. See [kernel classes](library/01-kernel.md#smalltalk).

**Spec.** A tree of AppSpec nodes that describes a window. See [AppSpec](library/09-appspec.md).

**Strongtalk.** A Smalltalk with optional type annotations and a fast virtual machine, whose design MACVM follows. See [classes and methods](language/04-classes-and-methods.md#type-annotations).

**SUnit.** The test framework of `TestCase`, `TestResult` and `TestRunner`. See [tests and reflection](library/08-sunit-and-reflection.md#sunit).

**Superclass.** The class that a class inherits from. See [classes and methods](language/04-classes-and-methods.md#a-class-definition).

**Symbol.** A unique string used for selectors and names, written `#name`. See [characters, strings and symbols](library/03-characters-and-strings.md#symbol).

**System variable.** A named string that RISC OS keeps for all programs, such as `Smalltalk$Dir`. See [files and paths](riscos/04-files-and-paths.md#system-variables).

## T

**Task Manager.** The desktop's list of running tasks, from which you can quit one. See [running programs](guide/05-running-programs.md#when-the-run-ends).

**Task.** A program running on the desktop, with its own entry in the Task Manager. Each start of `!Smalltalk`, and each program run with `*Smalltalk`, is a separate task. See [the application](guide/01-the-application.md#two-copies-at-once).

**Temporary.** A variable of a method or block, declared between bars at its start. See [expressions](language/02-expressions.md#variables).

**Transcript.** The global stream, and the window, where programs and the IDE write text. See [kernel classes](library/01-kernel.md#transcript).

## U

**Unary message.** A message with no arguments, such as `size`. See [expressions](language/02-expressions.md#unary-message).

## V

**Version.** One accepted state of a method, kept in your layer. Earlier versions can be used again. See [the Browser](guide/03-the-browser.md#versions).

## W

**Wimp.** The RISC OS window manager. A Wimp application is a desktop program with windows. See [running programs](guide/05-running-programs.md#where-a-program-runs).

**Worker.** A second virtual machine in the same process, which `!Smalltalk` does not provide. See [workers](library/12-workers.md).

**Workspace.** A window of Smalltalk text that is run a piece at a time. See [the Workspace](guide/02-the-workspace.md).

**World as shipped.** The world without your layer. See [your world](guide/04-your-world.md#the-world-as-shipped).

**World.** The class sources that ship with Smalltalk and are compiled at each start. See [your world](guide/04-your-world.md).
