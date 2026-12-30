# Glossary

This glossary defines the terms used in this manual, from Python, from RISC OS and from ROSLIN. The entries are in alphabetical order, ignoring a leading `!`, `*`, `&` or `_`. Each entry links to the chapter that covers its term.

## A

**Access attributes.** RISC OS's permissions on a file: owner read, owner write, locked, public read and public write. ROSLIN keeps them in the Linux mode bits and the extended attribute `user.riscos.attr`. See [File names and file types](riscos/02-file-names-and-types.md#access-attributes).

**Alias.** A RISC OS `*` command defined as text in a system variable named `Alias$Name`. `*Python3` is an alias that `!Boot` sets. See [The !Python3 application](guide/01-the-application.md#what-boot-sets).

**Annotation.** An expression attached to a parameter, a return value or a variable to describe its type. Python keeps annotations but does not check them. See [Annotations and types](language/12-annotations-and-types.md).

**Application directory.** A RISC OS directory whose name starts with `!`, such as `!Python3`. The desktop shows it as one icon, and runs its `!Boot` and `!Run` files. To Python it is an ordinary directory. See [The !Python3 application](guide/01-the-application.md).

**Argument.** A value passed to a function in a call. See [Functions](language/06-functions.md#parameters).

**Attribute.** A named value that belongs to an object, reached as `object.name`. See [Classes](language/07-classes.md#attributes).

## B

**!Boot.** An Obey file inside an application directory that the Filer runs when it first sees the application. `!Python3`'s `!Boot` defines `*Python3` and the run action for Python files. See [The !Python3 application](guide/01-the-application.md#what-boot-sets).

**Bound method.** A function looked up through an instance, which remembers that instance as its `self`. See [Classes](language/07-classes.md#self).

**BOX.** A sister project of ROSLIN, from which ROSLIN takes its build of CPython and the design of the `gamepane` module. See [Differences from standard Python](appendix/03-differences.md#differences-from-other-pythons-for-risc-os).

**Built-in.** A function, class, constant or exception that is always available without an import, from the module `builtins`. See [Built-in functions](library/01-built-in-functions.md).

**Bytecode.** The compiled form of Python source that the interpreter runs, kept in `.pyc` files. See [Modules and packages](language/09-modules-and-packages.md#compiled-files).

**Bytes-like object.** An object whose memory can be read as bytes: `bytes`, `bytearray`, `memoryview` and others. See [Bytes and buffers](library/05-bytes-and-buffers.md#bytes-like-objects).

## C

**Callable.** Any object that can be called with `()`: a function, a method, a class, or an instance with `__call__`. See [Objects, values and types](language/02-data-model.md#callables).

**Cell.** The part of the system that the service manager arranges for one service: its own user, its own state folder, its own `/tmp`, and only the folders of Home its description names. See [Writing a service](riscos/06-writing-a-service.md#where-it-runs).

**Class.** A type defined with the `class` statement, whose instances share its methods. See [Classes](language/07-classes.md).

**Closure.** A function that keeps the variables of the function it was defined in. See [Functions](language/06-functions.md#closures).

**!Code.** ROSLIN's editor for programs, which edits, runs and debugs Python files. See [Editing Python](guide/05-editing.md#code).

**Comprehension.** An expression that builds a list, set or dictionary from loops and conditions, such as `[x * x for x in data]`. See [Expressions](language/03-expressions.md#comprehensions).

**Context manager.** An object with `__enter__` and `__exit__` methods, used by the `with` statement to set up and tidy up. See [Compound statements](language/05-compound-statements.md#with).

**Coroutine.** A function defined with `async def`, which can pause at `await` while other coroutines run. See [Iterators, generators and coroutines](language/08-iterators-generators-async.md#coroutines).

**CPython.** The reference implementation of Python, written in C. `!Python3` contains CPython 3.14. See [Differences from standard Python](appendix/03-differences.md).

## D

**Decorator.** A callable, written after `@` above a `def` or `class`, that receives the function or class and returns a replacement. See [Functions](language/06-functions.md#decorators).

**Descriptor.** An object in a class that controls access to an attribute of the class's instances, through `__get__`, `__set__` or `__delete__`. See [Classes](language/07-classes.md#descriptors).

**Dictionary.** A mapping from hashable keys to values, of type `dict`. See [Sets and dictionaries](library/07-sets-and-dicts.md#dict).

**Documentation string.** A string literal at the start of a module, class or function, kept in its `__doc__` and shown by `help()`. See [Functions](language/06-functions.md#documentation-strings).

## E

**Environment variable.** A named string that a Linux process holds and passes to the processes it starts, read in Python through `os.environ`. It is not a RISC OS system variable. See [The environment and processes](riscos/03-environment-and-processes.md).

**Epoch.** The moment from which Linux counts time: 00:00:00 UTC on 1 January 1970. RISC OS counts from 1900. See [Time and date modules](library/18-time-modules.md).

**Escape.** On ROSLIN, the key that interrupts a program in a task window, raising `KeyboardInterrupt`. See [Task windows](guide/04-task-windows.md#escape).

**Exception.** An object that describes an error, raised to stop the code that was running until something handles it. See [Errors and exceptions](language/10-exceptions.md).

**Exception group.** An exception that contains several others, handled with `except*`. See [Errors and exceptions](language/10-exceptions.md#exception-groups).

**Exit status.** The number a program returns when it ends, which is 0 for success. In a task window it becomes `Sys$ReturnCode`. See [Running programs](guide/02-running-programs.md#how-a-program-ends).

## F

**f-string.** A string literal with the prefix `f`, in which expressions in braces are replaced by their values. See [Lexical structure](language/01-lexical-structure.md#formatted-string-literals).

**File descriptor.** The number by which a Linux process refers to an open file, pipe or socket. A service receives its sockets as descriptors 3, 4 and so on. See [Writing a service](riscos/06-writing-a-service.md#its-ports).

**File type.** RISC OS's 12-bit number for the kind of a file, written in hexadecimal, such as &A73 for Python. ROSLIN keeps it in a `,xxx` suffix on the Linux name, or takes it from the name's extension. See [File names and file types](riscos/02-file-names-and-types.md#file-types).

**Filer.** The desktop's file manager, which shows directories in windows and runs files when you double-click them.

## G

**Game pane.** A picture of 640 by 360 pixels in 256 colours, for games and animation, shown by `!GamePane`, on GraphTask's screen or in the Task window. See [The gamepane module](riscos/04-gamepane.md).

**!GamePane.** The ROSLIN application that runs a program in the game pane when the program's file is dropped on it. See [The gamepane module](riscos/04-gamepane.md#where-the-pane-is).

**Generator.** An iterator made by calling a function that contains `yield`. It computes each value when it is asked for one. See [Iterators, generators and coroutines](language/08-iterators-generators-async.md#generators).

**Global interpreter lock.** The lock in CPython that lets only one thread run Python code at a time. This build has it. See [Programs, processes and threads](library/20-processes-and-threads.md#threading).

**GP escape.** A drawing call written to standard output as `ESC _ GP<Name> numbers ESC \`, which `!GamePane` draws. The `gamepane` module uses it. See [The gamepane module](riscos/04-gamepane.md#under-gamepane).

**!GraphTask.** The ROSLIN application that gives a program a RISC OS screen in a window, drawing its standard output as a VDU stream. See [GraphTask and the VDU](riscos/05-graphtask-and-vdu.md).

## H

**Hashable.** Having a hash value that never changes and an equality test, so that the object can be a dictionary key or a set member. Immutable built-in objects are hashable. See [Objects, values and types](language/02-data-model.md#sets).

## I

**Immutable.** Unable to change its value after it is created, as numbers, strings and tuples are. See [Objects, values and types](language/02-data-model.md#mutable-and-immutable-objects).

**Import.** Loading a module and binding a name to it, with the `import` statement. See [Modules and packages](language/09-modules-and-packages.md).

**Indentation.** The spaces at the start of a line, which group statements into blocks. See [Lexical structure](language/01-lexical-structure.md#indentation).

**INKEY number.** A negative number that BBC BASIC's `INKEY` uses to ask whether one key is held, such as -99 for Space. `Pane.key()` takes one. See [The gamepane module](riscos/04-gamepane.md#panekey).

**Instance.** An object made by calling a class. See [Classes](language/07-classes.md#instances).

**Interpreter.** The program that reads Python source and runs it. On ROSLIN it is `!Python3`'s `bin/python3`. See [The !Python3 application](guide/01-the-application.md).

**Iterable.** An object that can supply its items one at a time, as a `for` loop needs. See [Iterators, generators and coroutines](language/08-iterators-generators-async.md#iterables-and-iterators).

**Iterator.** The object that supplies the items of an iterable, through `next()`. See [Iterators, generators and coroutines](language/08-iterators-generators-async.md#iterables-and-iterators).

## K

**Keyword.** A word reserved by the language, such as `if` or `def`, that cannot be used as a name. See [Keywords and tokens](appendix/04-keywords-and-tokens.md).

**Keyword argument.** An argument passed by the name of its parameter, as in `print(x, end="")`. See [Expressions](language/03-expressions.md#calls).

## L

**Lambda.** An anonymous function made by a `lambda` expression. See [Expressions](language/03-expressions.md#lambda).

**libriscos.** ROSLIN's library through which programs make SWIs and talk to the desktop. Python on ROSLIN does not use it. See [Python on ROSLIN](riscos/01-python-on-roslin.md).

**Linux path.** A file name in the Linux form, with `/` between components, such as `/home/Documents/notes.txt`. Python's functions take Linux paths. See [File names and file types](riscos/02-file-names-and-types.md#two-ways-of-naming-a-file).

**List.** A mutable sequence of any objects, of type `list`. See [Lists, tuples and ranges](library/06-sequences.md#list).

## M

**Method.** A function defined in a class and called through an instance or the class. See [Classes](language/07-classes.md#kinds-of-method).

**Method resolution order.** The order in which a class and its bases are searched for an attribute, kept in `__mro__`. See [Classes](language/07-classes.md#method-resolution-order).

**MODE 28.** The RISC OS screen mode of 640 by 480 pixels in 256 colours, in which GraphTask starts. See [GraphTask and the VDU](riscos/05-graphtask-and-vdu.md).

**Module.** A file of Python code, or a part of the interpreter, that can be imported. See [Modules and packages](language/09-modules-and-packages.md).

**musl.** The C library of ROSLIN and of `!Python3`. A compiled package must be built for it, and its wheel then has `musllinux` in its name. See [Differences from standard Python](appendix/03-differences.md#how-it-is-built).

**Mutable.** Able to change its value, as lists, dictionaries and sets can. See [Objects, values and types](language/02-data-model.md#mutable-and-immutable-objects).

## N

**Name.** An identifier bound to an object. See [Lexical structure](language/01-lexical-structure.md#identifiers).

**Namespace.** A mapping from names to objects, such as a module's globals or a function's locals. See [Functions](language/06-functions.md#scopes).

**None.** The single object that means "no value". See [Built-in constants](library/02-built-in-constants.md#none).

## O

**Obey file.** A RISC OS file of `*` commands, of type &FEB, run one line at a time. `!Boot` and `!Run` are Obey files. See [Running programs](guide/02-running-programs.md#running-a-program-in-an-obey-file).

**Object.** Any value in Python. Each has an identity, a type and a value. See [Objects, values and types](language/02-data-model.md#objects).

**OS unit.** RISC OS's unit of screen measurement. In MODE 28 a pixel is 2 OS units each way. See [GraphTask and the VDU](riscos/05-graphtask-and-vdu.md#writing-vdu-codes).

## P

**Package.** A directory of modules, imported like a module. See [Modules and packages](language/09-modules-and-packages.md#packages).

**Palette.** The table of 256 colours that colour numbers refer to, in the game pane and on GraphTask's screen. See [The gamepane module](riscos/04-gamepane.md#coordinates-and-colours).

**Parameter.** A name in a function's definition that receives an argument. See [Functions](language/06-functions.md#parameters).

**Prompt.** The interactive mode of Python, which reads a statement, runs it and prints the result. It is also called the REPL. See [The prompt](guide/03-the-prompt.md).

**Property.** An attribute whose reading and setting run methods. See [Classes](language/07-classes.md#properties).

**Pseudo-terminal.** A Linux device that behaves as a terminal for the programs that use it. A task window gives one to Python. See [Task windows](guide/04-task-windows.md).

**\*Python3.** The command that runs Python's interpreter. See [The !Python3 application](guide/01-the-application.md#python3).

## R

**REPL.** Read, evaluate, print loop: the [prompt](guide/03-the-prompt.md).

**RISC OS.** The operating system, first made for Acorn computers, whose desktop ROSLIN rebuilds.

**RISC OS name.** A file name in the RISC OS form, with `.` between components, such as `HostFS::Home.$.Documents.Notes`. Python does not understand these names. See [File names and file types](riscos/02-file-names-and-types.md#two-ways-of-naming-a-file).

**ROSLIN.** A desktop inspired by RISC OS, made of ordinary Linux programs. This manual describes Python on ROSLIN. See [Python on ROSLIN](riscos/01-python-on-roslin.md).

**ROSLIN_TARGET.** The environment variable that tells a program where it can draw. `!GamePane` sets it to `gamepane`, and `!GraphTask` and the Task window set it to `graphtask`. See [The environment and processes](riscos/03-environment-and-processes.md#the-variables-roslin-sets).

**!Run.** The Obey file inside an application directory that runs when the application is double-clicked. See [The !Python3 application](guide/01-the-application.md#double-clicking-the-application).

**Run action.** The command that RISC OS runs for a double-click on a file of a given type, kept in `Alias$@RunType_XXX`. See [The !Python3 application](guide/01-the-application.md#double-clicking-a-python-file).

## S

**Scope.** A region of a program in which a name has one meaning: local, enclosing, global or built-in. See [Functions](language/06-functions.md#scopes).

**Sequence.** An ordered collection whose items are numbered from 0, such as a list, tuple, string or range. See [Lists, tuples and ranges](library/06-sequences.md).

**Service.** A program that the service manager runs in the background, described by a `!Service` file in `Home.Services` or `System.Services`. See [Writing a service](riscos/06-writing-a-service.md).

**Service manager.** `roslin-services`, the program that runs ROSLIN's services, binds their ports and keeps their logs. See [Writing a service](riscos/06-writing-a-service.md).

**!Services.** The desktop's window on the service manager, which shows the services, their states and logs, and the firewall. See [Writing a service](riscos/06-writing-a-service.md#starting-and-watching-it).

**Set.** An unordered collection of distinct hashable objects. See [Sets and dictionaries](library/07-sets-and-dicts.md#set).

**Signal.** A notice that Linux delivers to a process, such as `SIGINT` for Escape or `SIGHUP` when a task window closes. See [The environment and processes](riscos/03-environment-and-processes.md#signals).

**Slice.** A part of a sequence selected by `s[start:stop:step]`. See [Expressions](language/03-expressions.md#slicings).

**Soft keyword.** A name that is a keyword only in one place in the grammar: `match`, `case`, `_` and `type`. See [Lexical structure](language/01-lexical-structure.md#soft-keywords).

**Standard library.** The modules that come with Python, in `!Python3/lib/python3.14` or built into the interpreter. See [The module catalogue](library/10-module-catalogue.md).

**Standard streams.** A program's standard input, standard output and standard error, `sys.stdin`, `sys.stdout` and `sys.stderr`. See [The sys module](library/11-sys.md#standard-streams).

**Statement.** A unit of a program that does something, such as an assignment or a loop. See [Simple statements](language/04-simple-statements.md) and [Compound statements](language/05-compound-statements.md).

**StrongED.** A RISC OS text editor that can edit Python files and show task windows. See [Editing Python](guide/05-editing.md#stronged-and-edit).

**SWI.** Software interrupt: a numbered RISC OS system call. Python on ROSLIN cannot make SWIs. See [Python on ROSLIN](riscos/01-python-on-roslin.md#what-python-does-not-provide-on-roslin).

**Sys$ReturnCode.** The RISC OS system variable that holds the exit status of the last program run in a task window. See [The environment and processes](riscos/03-environment-and-processes.md#the-exit-status-and-sysreturncode).

**System variable.** A named value held by RISC OS for every program, such as `Python3$Dir`. A Python program cannot read system variables. See [The environment and processes](riscos/03-environment-and-processes.md#environment-variables-and-system-variables).

## T

**t-string.** A template string literal, with the prefix `t`, whose value keeps its literal parts and evaluated fields apart. See [Lexical structure](language/01-lexical-structure.md#template-string-literals).

**Task window.** A window in which a command line runs inside the desktop, on a pseudo-terminal. Python's prompt and most Python programs run in one. ROSLIN's own is `!TaskWin`, the Task window, and editors can show one too. See [Task windows](guide/04-task-windows.md).

**Tk.** The window toolkit of Tcl, which `tkinter` uses. ROSLIN's Tk 9.1 draws on the desktop, and its scripts are in `!Tcl`. See [tkinter](riscos/06-tkinter.md).

**tkinter.** Python's module for windows, widgets and menus, over Tk. See [tkinter](riscos/06-tkinter.md).

**Traceback.** The report that Python prints for an exception that is not handled, showing the calls that led to it and its message. See [Errors and exceptions](language/10-exceptions.md#the-traceback).

**Tuple.** An immutable sequence of any objects. See [Lists, tuples and ranges](library/06-sequences.md#tuple).

**Type suffix.** The `,xxx` at the end of a Linux file name that gives the file its RISC OS type, such as `,a73`. See [File names and file types](riscos/02-file-names-and-types.md#setting-a-files-type).

## U

**Unicode.** The standard set of characters, of every script, that Python's strings hold. See [Character set](appendix/05-character-set.md).

**UTF-8.** The encoding of Unicode as bytes that Python uses on ROSLIN for source files, file names and standard streams. See [Character set](appendix/05-character-set.md#encodings-on-roslin).

## V

**VDU.** RISC OS's screen drivers, and the stream of codes they take: printable characters and control codes for colours, modes and graphics. See [GraphTask and the VDU](riscos/05-graphtask-and-vdu.md#the-control-codes).

**Virtual environment.** A directory with its own site packages. A Python project on ROSLIN has one, its hidden folder `.venv`, which its programs use however they are run. See [Packages and pip](guide/07-packages-and-projects.md#a-projects-own-environment).

## W

**Wimp.** RISC OS's window manager. A Python program on ROSLIN does not call the Wimp itself. Declaritive and Tk open its windows. See [Python on ROSLIN](riscos/01-python-on-roslin.md#what-python-does-not-provide-on-roslin).
