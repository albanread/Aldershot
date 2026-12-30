# Running Beef

## *Beef

`*Beef` with the name of a file compiles the program in memory and runs it immediately. Nothing is written to the disc.

```
*Beef Hello
```

It is an ordinary command for a task window. File names are RISC OS names, and a Linux path is accepted too.

| Command | What it does |
|---|---|
| `*Beef <file> [<file>...]` | compiles the files as one program and runs it, with [the memory guard](03-the-memory-guard.md) on |
| `*Beef <file> [...] -- <arg> [...]` | the same, with [arguments](#arguments) for the program |
| `*Beef -noguard <file> [...]` | runs it with the guard off, and without its checks |
| `*Beef -c <file> [...]` | only compiles, and reports any errors |
| `*Beef -build [-release] [-debug] [-o <program>] <file> [...]` | builds a program that runs without the compiler |
| `*Beef -D<name> ...` | any of these, with one more name for [`#if`](#leaving-parts-out) |
| `*Beef` | shows its version and how it is used |

A program starts at `Program.Main`, or if there is no class of that name, at any other static `Main`. `Main` is `void`, or it returns a whole number, which becomes the status the program ends with (its low byte).

```beef
using System;

class Program {
	public static int32 Main() {
		Console.WriteLine("this ends with the status 0");
		return 0;
	}
}
```

```text
this ends with the status 0
```

## Arguments

A `Main` that takes a `String[]` receives whatever follows `--` in the command. This is what `*Beef Greet -- Ann "Mary Jane"` writes, if the program is in `Greet`:

```beef given Ann "Mary Jane"
using System;

class Program {
	public static int Main(String[] args) {
		if (args.Count == 0) {
			Console.WriteLine("Whom shall I greet?");
			return 1;
		}
		for (String name in args)
			Console.WriteLine("Hello, {}", name);
		return 0;
	}
}
```

```text
Hello, Ann
Hello, Mary Jane
```

The first argument is the first word after `--`, and not the name of the program. The array and its strings are freed when `Main` ends, so do not delete them. The words are passed unchanged, so a RISC OS name among them is not converted to a Linux one.

## Several files

The files named form one program, and their order does not matter. A directory stands for every Beef file in it and in the directories below it, that is, those that have the type Beef (&A8D) and those whose names end in `.bf`.

A directory with upstream's `BeefProj.toml` in it (`BeefProj/toml`, as RISC OS writes the name) is a project, if it is the only thing named. Its program consists of the Beef files in its `src`, together with those of every project that its `Dependencies` name:

```
FileVersion = 1
Dependencies = {corlib = "*", Shapes = {Path = "../Shapes"}}
```

A project sees what it adds to a type itself, and what the projects it depends on add. Two other projects that know nothing of each other may each add a `mSize` to the same class, and each refers to its own. A directory with a `BeefSpace.toml` stands for the project that the file names as its `StartupProject`. From the rest of the two files, only the names that they define for `#if` are read (see [Leaving parts out](#leaving-parts-out)). A project that is named with `"*"` is searched for beside this one, in the workspaces of the directories above, and then in those that the environment variable `NEWBF_LIBS` lists, separated by `:`.

## Checking

`*Beef -c` compiles the program but does not run it. An error is reported with its file, line and column:

```beef refused
using System;

class Program {
	public static void Main() {
		int n = ;
		Console.WriteLine(n);
	}
}
```

```text
program.bf:5:11: error: expected an expression
```

The error is on line 5, at the 11th character. (The numbers count from 1, a tab is one character, and a letter such as `é` counts as two.) Every error that can be detected is reported in one pass. An error that follows from another may only be reported once the first is corrected, so check again then:

```beef refused
using System;

class Program {
	public static void Main() {
		Console.WriteLin("Hello");
		int length = "Hello";
	}
}
```

```text
program.bf:5:11: error: `Console` has no method `WriteLin`
program.bf:6:16: error: cannot convert `String` to `int`
```

There are warnings too. The compiler follows each `new` through its method, and warns when it can prove that an object is never freed, or is freed twice. A warning does not stop a program from running, but it causes `-c` to fail:

```beef warned
using System;

class Thing {
	public int mSize = 3;
}

class Program {
	public static void Main() {
		Thing t = new Thing();
		Console.WriteLine(t.mSize);
	}
}
```

```text
3
```

```text
program.bf:9:3: warning: provable leak: 't' is allocated with `new` but never deleted, moved, or scope-bound on the path to this exit
```

The first box shows what the program writes when it is run, and the second shows the warning.

Silence is not proof. The compiler examines one method at a time. When the object is passed to another method or added to a list, the compiler assumes that other code will free it, and gives no warning.

## Leaving parts out

The code between `#if` and `#endif` is compiled only when its condition holds:

```beef
#define LOUD
using System;

class Program {
	public static void Main() {
#if LOUD && BF_64_BIT
		Console.WriteLine("HELLO");
#elif LOUD
		Console.WriteLine("HELLO, on 32 bits");
#else
		Console.WriteLine("hello");
#endif
	}
}
```

```text
HELLO
```

A condition consists of names combined with `!`, `&&`, `||` and parentheses, and a name holds if it is defined. These names are defined:

| Name | Holds |
|---|---|
| `DEBUG` | in a run and in a build, but not with `-release` |
| `RELEASE` | in a build with `-release` |
| `BF_PLATFORM_LINUX` | on ROSLIN, as a Beef program there is a Linux program |
| `BF_MACHINE_AARCH64`, `BF_MACHINE_X64` | on an Arm machine, and on an Intel one |
| `BF_64_BIT`, `BF_LITTLE_ENDIAN` | always, on ROSLIN |
| `BF_RUNTIME_CHECKS` | when indices and casts are checked, that is, not with `-release` or `-noguard` |
| a name of your own | after `#define NAME` in the same file, or everywhere with `*Beef -DNAME` before the rest of the command |

`#undef NAME` removes a definition for the rest of the file. A project may define more names in its `BeefProj.toml`, and they hold in its own files only. The section is named after the configuration and the machine it is built for, which are `Debug` or `Release` and `Linux64` on ROSLIN:

```
[Configs.Debug.Linux64]
PreprocessorMacros = ["DEBUG", "TRACE"]
```

Such a list is the complete set, so `DEBUG` ceases to hold if the list omits it. An undefined name is not an error, so a misspelt name is only false. `#error` and `#warning`, followed by some words, produce an error and a warning when they are in a part that is compiled.

## Building a program

`*Beef -build Hello` creates a separate program, of type &FE6, beside the first file, and reports `Beef: built` and its name. `-o` sets its name. The program is a static Linux program and needs neither `!Beef` nor the compiler. Building requires ROSLIN's SDK (`System:sdk`), which links the program. Without the SDK, the command reports this and builds nothing.

A built program takes its arguments in the ordinary way, with no `--` before them. It includes the memory guard, as a run does. `-release` omits the guard and its checks, and the table that records where each object was created:

```
*Beef -build -release -o Fast Hello
```

The result is faster, especially in a program that creates many small objects. However, using freed memory, or indexing past the end of an array, is then not detected. Build with the guard until the program works, and with `-release` after that.

`-debug` puts debug information in the program, for a debugger. [!BeefIDE](04-beefide.md#debugging) and `!Code` use it when they debug a program.

## !Beef

Double-clicking `!Beef` opens a task window in which `*Beef` shows how it is used. `!Beef` has no window of its own and no editor. Double-clicking a file of type Beef (&A8D) runs it in a task window.

## The examples

The examples are in `!Beef.Examples`.

| Example | What it shows |
|---|---|
| `Hello` | writes one line |
| `Shapes` | an abstract class and three that inherit from it, in a `List`, deleted by hand |
| `Primes` | the sieve of Eratosthenes in an array, freed by `defer` |
| `Guard` | an object used after it is deleted, which the guard stops and reports |
| `Window` | [a window](../riscos/02-windows.md#a-window) on the desktop, with a field and a button |

`Shapes` ends with `total area: 58`, and `Primes` with `primes up to 100: 25`. `Guard` is meant to stop.
