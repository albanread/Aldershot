# The memory guard

In a language that frees memory by hand, the worst mistake is to use an object that has already been freed. Often the old value is still there and the program appears to work, until one day it does not. `*Beef` runs a program under a guard that stops it immediately.

The guard also checks every index the program uses, and every cast, and stops the program at a wrong one.

Under the guard each object has its own memory, and memory that has been freed is closed and never reused. Any access to it is therefore a fault, the first time and every time.

## Use after free

```beef stopped
using System;

class Node {
	public int mValue = 7;
}

class Program {
	public static void Main() {
		Node p = new Node();
		Console.WriteLine(p.mValue);
		delete p;
		Console.WriteLine(p.mValue);
	}
}
```

```text
7

============================================================
=== NEWBF CRASH DUMP =======================================
============================================================
  exception            : SIGBUS (access violation) (signal 10) at pc 0x1085ac454, address 0x000000010d1ec018
  use-after-free       : 0x000000010d1ec018 is in a freed (quarantined) object
  allocated at         : Program.Main @ program.bf:9
  build                : debug (memory guard active)
------------------------------------------------------------
MEMORY GUARD
  live allocations     : 0
  live bytes           : 0
  total allocations    : 2
  total frees          : 2
  last freed address   : 0x000000010d1ec010
============================================================

```

Two lines of it matter. `use-after-free` describes what happened. `allocated at` identifies the object by the method and the line where it was *made*. Here that is line 9, which contains the `new`. The report does not show which line used the object, or which line freed it. You have to find those yourself, and it helps to ask what other code had the object.

The rest is for whoever maintains the compiler, and includes a count of what was allocated and freed. The library allocates too, so the numbers are larger than your program's own. On ROSLIN a fault of this kind is `SIGSEGV (access violation) (signal 11)`, where a Mac may report `SIGBUS`, and `*Beef` adds its own line, `Beef: the program stopped: a memory fault (signal 11)`.

## Freed twice

```beef stopped
using System;

class Node {
	public int mValue = 7;
}

class Program {
	static void Finish(Node n) {
		delete n;
	}

	public static void Main() {
		Node p = new Node();
		Finish(p);
		Finish(p);
	}
}
```

```text
newbf guard: double free of 0x000000010dad0010 (allocated at Program.Main @ program.bf:13) -> abort
```

The program ends there, and the second `delete` has no effect.

## An object that went with its scope

An object that `scope` creates is freed at the end of its block. Passing it to code that keeps it longer is the same mistake, without a visible `delete`. From here on we show only the lines of a report that matter:

```beef stopped
using System;

class Program {
	static String Name() {
		String s = scope String("gone");
		return s;
	}

	public static void Main() {
		Console.WriteLine(Name());
	}
}
```

```text
  exception            : SIGBUS (access violation) (signal 10) at pc 0x108cec0b0, address 0x000000010d848018
  use-after-free       : 0x000000010d848018 is in a freed (quarantined) object
  allocated at         : Program.Name @ program.bf:5
```

The report names `Program.Name`, line 5, where the string was created. Create it with `new` and let the caller delete it, or do as the library does and let the caller pass a string to be filled (see [Ownership](../language/06-ownership.md#giving-an-object-away)).

## Past the end of an array

An array, a `List`, a `Span`, a `String` and a `StringView` know their length. An index that is below zero, or not below the length, stops the program before anything is read or written:

```beef stopped
int[] marks = scope .(4, 9, 2);
int last = marks.Count;
Console.WriteLine(marks[last]);
```

```text
program.bf:7: error: index 3 is out of range: the length is 3
  exception            : SIGSEGV (access violation) (signal 11) at pc 0x104d09518, address 0x0000000000000000
```

Here the line named is the one that contains the mistake. The fault in the report below it is raised deliberately, to stop the program, and the report gives no further information.

## A wrong cast

`(Dog)animal` asserts that the object is a `Dog`. If it is not, the program stops there:

```beef stopped
using System;

class Animal { }
class Dog : Animal { public int mBones = 3; }
class Cat : Animal { public int mLives = 9; }

class Program {
	public static void Main() {
		Animal a = scope Cat();
		Dog d = (Dog)a;
		Console.WriteLine(d.mBones);
	}
}
```

```text
program.bf:10: error: the object is not of type 'Dog'
  exception            : SIGSEGV (access violation) (signal 11) at pc 0x104c9c408, address 0x0000000000000000
```

If you are not sure, test first with [`is` or `as`](../language/03-classes-and-structs.md#inheritance).

## Other stops

`null` is not guarded, but using it is a fault too. The report has no `use-after-free` line, and the address is a small number:

```beef stopped
using System;

class Node {
	public int mValue = 7;
}

class Program {
	public static void Main() {
		Node p = null;
		Console.WriteLine(p.mValue);
	}
}
```

```text
  exception            : SIGSEGV (access violation) (signal 11) at pc 0x104674424, address 0x0000000000000008
```

The library stops a program in the same way, by a deliberate fault, after it has written the reason. Look above the report for it:

```beef stopped
Dictionary<String, int> ages = scope .();
ages["Ann"] = 41;
Console.WriteLine(ages["Bob"]);
```

```text
Key not found
  exception            : SIGSEGV (access violation) (signal 11) at pc 0x105120558, address 0x0000000000000000
```

`Runtime.Assert(condition, message)` and `Runtime.FatalError(message)` do this for you. Taking the value of a [`Result`](../language/04-enums-and-errors.md#result) that is an error is such a stop (`Unhandled error in result`), and so are changing or deleting a [string that stands in the program](../language/07-strings.md), `list.RemoveAt(7)` in a list of three, `PopBack` of an empty list, a `Substring` that extends past the end, and adding a key to a `Dictionary` that already has it. These stops do not depend on the guard, and also occur with `-noguard` and `-release`.

## What the guard does not do

- It does not check an index into a pointer, because a pointer has no length.
- It does not report what was never freed. A run that ends with objects left over ends without comment. The compiler's warnings find only the most obvious cases.
- It does not watch memory from your own allocator.
- It is absent from a program run with `-noguard` or built with `-release`, and so are the checks of indexes and casts. `marks[3]` then reads, or writes, whatever lies after the array.
- It costs time, and a lot of memory in a program that creates and frees many objects, because none of that memory is reused.
