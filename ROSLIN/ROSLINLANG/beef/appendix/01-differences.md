# What differs from Beef

This chapter compares NewBF, as it is in this release, with upstream's compiler and library. NewBF is young. The chapter has three parts: what is missing, what behaves differently from upstream, and smaller differences.

The first causes the least trouble, because the compiler reports it. Read the second.

## What is missing

NewBF has been tested on upstream's own language tests. Of their 79 files it compiles 69, which contain 190 tests, of which 189 pass. A program brought from upstream may therefore not compile unchanged. Some large ones do. Of upstream's own libraries, NewBF compiles Beefy2D (45,000 lines), SDL2, FMOD, MiniZ, libgit2 and curl without an error. MiniZ has been run. The others need a C library that ROSLIN does not have, so they have only been compiled.

### Partly there

**Code that runs while compiling.** A `[Comptime]` method can compute a constant, and can write code into a type:

```beef
using System;

class Squares {
	[OnCompile(.TypeInit), Comptime]
	static void Make() {
		Compiler.EmitTypeBody(typeof(Self), "public static int Nine() { return 9; }");
	}
}

class Program {
	[Comptime]
	static int Factorial(int n) => n < 2 ? 1 : n * Factorial(n - 1);

	const int cLarge = Factorial(10);

	public static void Main() {
		Console.WriteLine("{} {}", cLarge, Squares.Nine());
	}
}
```

```text
3628800 9
```

Some of the attributes that act on a type, a method or a field work too. Much of what upstream's generators do does not. A method that fails while compiling, for example by reading through a `null` pointer, is reported as an error on the line that calls it. Such a method cannot start a thread.

**Reflection.** A running program can list the fields and methods of a type, read and set the fields, and call the methods. [Reflection](../library/01-what-there-is.md#reflection) explains how, and for which types. `CreateObject` creates an object from its `Type`, and `GetCustomAttribute` finds the attributes of a type, a field or a method. Constructors are not in the lists, and much else of upstream's is absent.

**Allocators.** `new:a Thing()` takes the memory from an object `a` of yours that has `Alloc` and `Free`, or from a `BumpAllocator`. A mixin can supply the memory too, as upstream's `new:ScopedAlloc!` does. The memory guard does not watch memory from an allocator.

```beef
using System;

class Counting {
	int mBytes;
	public int Bytes => mBytes;

	public void* Alloc(int size, int align) {
		mBytes += size;
		return Internal.Malloc(size);
	}

	public void Free(void* p) {
		Internal.Free(p);
	}
}

class Point {
	public int mX = 3, mY = 4;
}

class Program {
	public static void Main() {
		Counting a = scope .();
		Point p = new:a Point();
		Console.WriteLine("{} bytes, {}", a.Bytes, p.mX + p.mY);
		delete:a p;
	}
}
```

```text
24 bytes, 7
```

**Projects.** `*Beef` reads a `BeefProj.toml` for the files of a program and what it depends on, and for nothing else (see [several files](../guide/01-running-beef.md#several-files)). Members that two projects add under one name are kept apart, but not two types of one name, nor two mixins or operators that take the same. Those are errors.

### Not there, and NewBF says so

| This is refused | Write this instead |
|---|---|
| an array in an `Object` | its own type, or a class of yours that contains it |
| `new E(5)`, where the enum `E` has a constructor | `E(5)`, or `.(5)` |
| a Beef method whose parameters end in `...` | `params int[] numbers` |

Most messages describe the error in the terms of your program. A few do not. `undefined value reaches code` means that NewBF could not work out the value on that line, and `not a storable place` means that it could not work out where to store one. Neither means that the program is wrong. Split the line into parts, and give each part a name.

The type arguments of a generic method are inferred from its arguments, from what a list contains and from what a lambda returns. If NewBF cannot infer them it reports this, and you must write them.

When a type does not meet the `where` of a generic method, the message is given at the call:

```beef refused
using System;

interface IScore {
	int Score();
}

class Program {
	static int Twice<T>(T one) where T : IScore {
		return one.Score() * 2;
	}

	public static void Main() {
		Console.WriteLine(Twice(21));
	}
}
```

```text
program.bf:13:21: error: `Twice` wants `T : IScore`, which `int` is not
```

## What is done differently

NewBF compiles such a program without comment. Upstream would treat it differently, or reject it.

### What generic code may do

The compiler checks generic code when it knows the types, whereas upstream checks it before that. Some generic code is therefore accepted here that upstream rejects, because it could not be correct for every type.

State in a `where` what the type must support, even if the program compiles without it. There may be other places where the compiler cannot determine the type of something, and then accepts it. We know of no others.

## Smaller differences

- `Lazy` calls the delegate you give it to create its value. Upstream's accepts it and does not call it.
- `yield return` is ours. It works in a method that returns a `List<T>`.
- A string can be iterated directly, as in `for (let c in text)`, and yields its bytes. This is ours. Upstream requires `text.RawChars`, which works here too.
- Deleting or changing a string that stands in the program stops it with a message. Upstream does not say what happens.
- `String.Compare(a, b, true)`, which ignores case, recognises only the letters A to Z:

```beef
Console.WriteLine(String.Compare("BEEF", "beef", true) == 0);
Console.WriteLine(String.Compare("É", "é", true) == 0);
```

```text
True
False
```

- The fields of a class or struct are arranged in upstream's order, the largest first, so a struct is usually smaller than it looks. Mark a struct that C is to read with `[CRepr]`, which keeps the order in which you wrote it:

```beef
using System;

struct Plain { public int8 a; public int b; public int8 c; }
[CRepr] struct ForC { public int8 a; public int b; public int8 c; }

class Program {
	public static void Main() {
		Console.WriteLine("{} {}", sizeof(Plain), sizeof(ForC));
	}
}
```

```text
10 24
```
- The `set` of a `[Bitfield]` does not check a `ValueRange`. Upstream's debug build does.

```beef
using System;

struct Dice {
	[Bitfield(.Public, .ValueRange(0..<6), "Face")]
	public int32 mBits;
}

class Program {
	public static void Main() {
		Dice d = .();
		d.Face = 7;
		Console.WriteLine(d.Face);
	}
}
```

```text
7
```

- `Interlocked.Min` and `Interlocked.Max` respect the sign of a number. Upstream compares as if the numbers were unsigned.
- With the guard off, an index and a cast are not checked. The same is true of upstream's release build.

If you find something that is not in this list, it is not known to us. The best report is a short program that shows it, with what it writes and what it should write.
