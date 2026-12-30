# !Beef

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Beef**

Beef is a compiled language that looks like C#, in which you free your own memory. !Beef is its compiler here. It has no window of its own: you double-click a Beef program, or use the command `*Beef`. To write programs, open [!BeefIDE](beefide.md).

The language is BeefyTech's. The compiler is our own, called NewBF, and it is young.

![!Beef: the end of a list of prime numbers in a task window](pictures/beef.jpg)

## How to start

1. In the Filer, open Apps and then Languages. Hold Shift and double-click !Beef to look inside it.
2. Open Examples and double-click Shapes. A task window opens, and the program lists three shapes and their areas.
3. Double-click Guard. It uses an object after freeing it. It is stopped, and the report names the line where the object was made.

## A first program

Make this in [!BeefIDE](beefide.md) (choose "A program, its output here" for a new project) and press F5.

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

`scope` makes the string and frees it when `Main` ends.

## The command

| Type in a task window | What it does |
| --- | --- |
| `*Beef Hello` | compiles and runs it |
| `*Beef Greet -- Ann Mary` | the same, with words for the program |
| `*Beef -c Hello` | only looks for mistakes |
| `*Beef -build Hello` | makes a program that runs without !Beef |
| `*Beef -build -release Hello` | the same, faster and without the guard |

## Advice

- **Use `scope` first, `new` second.** What `scope` makes goes away by itself. Keep `new` and `delete` for objects that must live longer than the method.
- **Trust the memory guard, and look where it points.** It names the line that made the object. That is the object whose life you have to put right.
- **Use `-release` last.** It leaves out the guard and the checks on arrays, so a mistake then goes on silently.
- **Check again after you mend an error.** Some mistakes show only when the first is gone.
- **Expect to change a program from elsewhere.** The library is small, and a few things behave differently. The book lists what we know of.

## More

- [The Beef book](../ROSLINLANG/beef/README.md) begins from nothing. Read [Ownership](../ROSLINLANG/beef/language/06-ownership.md) if you read only one chapter.
- [What differs from Beef](../ROSLINLANG/beef/appendix/01-differences.md) is for those who know the language already.
- [!TaskWin](taskwin.md) is where commands are typed.
