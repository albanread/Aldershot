# Beef

Beef is a compiled language that looks like C# and manages its memory by hand. Whatever a program creates with `new` it frees with `delete`, and there is no garbage collector. It has classes, structs, generics, interfaces, lambdas and enums that carry values. On ROSLIN it is provided as `!Beef`, the `*Beef` command and a kind of project in `!Code`.

## Where it comes from

Beef is the work of BeefyTech LLC, who publish it under the MIT licence, with their own compiler, library and development environment ([beeflang.org](https://www.beeflang.org)). ROSLIN does not include their compiler. It has our own, NewBF, a new compiler written in Rust on LLVM 22, under MIT or Apache-2.0. Some parts of its library were taken from BeefyTech's, and those files are marked accordingly.

This is not the whole of Beef. Most of the language is present, but only a small part of the library. NewBF is at an early stage and incomplete. It rejects some programs that are valid Beef, and in a few places it compiles a program that then behaves differently from upstream. [What differs from Beef](appendix/01-differences.md) lists every such case we know of. Read it before you trust a program with anything you would not want to lose.

This book calls BeefyTech's compiler and library *upstream*.

## A first program

Save this in a file, set its type to Beef (&A8D) and double-click it, or run it with `*Beef`. Its output is shown below it:

```beef
using System;

class Program {
	public static void Main() {
		String name = scope String("ROSLIN");
		name.Append("!");
		Console.WriteLine("Hello, {}", name);
		for (int n in 1...3)
			Console.WriteLine("{} squared is {}", n, n * n);
	}
}
```

```text
Hello, ROSLIN!
1 squared is 1
2 squared is 4
3 squared is 9
```

`scope` created the string and frees it when `Main` ends. [Ownership](language/06-ownership.md) explains this, and is the chapter to read if you read only one.

## The chapters

| Chapter | What it covers |
|---|---|
| [Running Beef](guide/01-running-beef.md) | `*Beef` and `!Beef`: running, checking and building a program, its arguments, and the examples |
| [Beef in !Code](guide/02-beef-in-code.md) | a project, its keys, and errors at their lines |
| [The memory guard](guide/03-the-memory-guard.md) | what stops a program that uses memory it has freed, or indexes past the end of an array, and how to read the report |
| [!BeefIDE](guide/04-beefide.md) | a first program, step by step, and an application whose window is drawn in `!Glazier` |
| [Values and variables](language/01-values.md) | numbers, characters, `bool`, variables, arrays and tuples |
| [Control and methods](language/02-control-and-methods.md) | choosing, repeating, parameters and results |
| [Classes, structs and interfaces](language/03-classes-and-structs.md) | objects and values, properties, inheritance, operators |
| [Enums and errors](language/04-enums-and-errors.md) | named values, values that carry others, and `Result` |
| [Generics, delegates and lambdas](language/05-generics-and-delegates.md) | code for any type, and code as a value |
| [Ownership](language/06-ownership.md) | `new`, `delete`, `scope` and `defer` |
| [Strings and formatting](language/07-strings.md) | creating, changing and writing text |
| [What the library has](library/01-what-there-is.md) | lists, dictionaries, files, arithmetic, random numbers, a stopwatch, reflection, and what is not there |
| [SWIs and the desktop](riscos/01-swis-and-the-desktop.md) | SWIs, `*` commands and C functions, with the library `RiscOs` |
| [Windows](riscos/02-windows.md) | windows drawn by Declaritive, a class for each, a method for each event |
| [What differs from Beef](appendix/01-differences.md) | what is missing, and what is done differently |

## The examples

Every program in this book has been run, and the text below it is its output. A long example is a whole program. A short one, with no `Main` in it, belongs between the braces of `Main` in this program:

```beef not
using System;

class Program {
	public static void Main() {
	}
}
```

They were run on a Mac with the compiler that ROSLIN has. The few things that can only be seen on ROSLIN are described from its source, and are identified where they occur.
