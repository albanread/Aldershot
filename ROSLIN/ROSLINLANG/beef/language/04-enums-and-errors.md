# Enums and errors

## Named values

```beef
using System;

enum Suit { Clubs, Diamonds, Hearts = 10, Spades }

enum Access { None = 0, Read = 1, Write = 2 }

class Program {
	public static void Main() {
		Suit s = .Hearts;
		Console.WriteLine(s);
		Console.WriteLine((int)s + 1);

		switch (s) {
		case .Hearts, .Diamonds: Console.WriteLine("red");
		case .Clubs, .Spades: Console.WriteLine("black");
		}

		Access a = .Read | .Write;
		Console.WriteLine(a.HasFlag(.Write));
	}
}
```

```text
Hearts
11
red
True
```

Where the type is known, the case can be written with only its dot, as in `.Hearts`.

## Values that carry others

A case may carry its own values. The enum is then one of several things, and `switch` determines which and names the values it carries.

```beef
using System;

enum Shape {
	case Circle(int radius);
	case Box(int w, int h);
	case Nothing;

	public int Area() {
		switch (this) {
		case .Circle(let r): return 3 * r * r;
		case .Box(let w, let h): return w * h;
		case .Nothing: return 0;
		}
	}
}

class Program {
	public static void Main() {
		Shape[3] shapes = .(.Circle(2), .Box(3, 4), .Nothing);
		for (Shape s in shapes)
			Console.WriteLine("{} has {}", s, s.Area());

		if (shapes[1] case .Box(let w, let h))
			Console.WriteLine("{} by {}", w, h);
	}
}
```

```text
Circle(2) has 12
Box(3, 4) has 12
Nothing has 0
3 by 4
```

`if (value case .Name(let x))` tests for a single case.

## Result

Beef has no exceptions, so there is no `try`, `catch` or `throw`. A method that may fail returns a `Result`, which is an enum of two cases, `.Ok` with the answer and `.Err`. `Result<T>` has an error that carries no information. `Result<T, E>` describes what went wrong, with an `E`.

```beef
using System;

enum Problem { Empty, NotANumber, TooLarge }

class Program {
	static Result<int, Problem> ReadAge(String text) {
		if (text.IsEmpty)
			return .Err(.Empty);
		int n;
		switch (int.Parse(text)) {
		case .Ok(let v): n = v;
		case .Err: return .Err(.NotANumber);
		}
		if (n > 150)
			return .Err(.TooLarge);
		return n;
	}

	public static void Main() {
		String[] tries = scope .("42", "", "x7", "900");
		for (String t in tries) {
			switch (ReadAge(t)) {
			case .Ok(let age):
				Console.WriteLine("{} next year", age + 1);
			case .Err(let why):
				Console.WriteLine("not an age: {}", why);
			}
		}
	}
}
```

```text
43 next year
not an age: Empty
not an age: NotANumber
not an age: TooLarge
```

`return n;` is enough, because a plain value becomes `.Ok(n)`. A method that has nothing to return but may still fail returns a `Result<void>`, and ends with `return .Ok;`.

### Try!

Often a method can do nothing about an error except pass it on to its own caller. `Try!` does that in one word. It yields the answer if there is one, and otherwise returns from the method with the error:

```beef
using System;

class Program {
	static Result<int> Total(StringView list) {
		int total = 0;
		for (StringView part in list.Split(','))
			total += Try!(int.Parse(part));
		return total;
	}

	public static void Main() {
		if (Total("4,5,6") case .Ok(let total))
			Console.WriteLine(total);
		if (Total("4,five,6") case .Err)
			Console.WriteLine("that list has something else in it");
	}
}
```

```text
15
that list has something else in it
```

The method that contains it must return a `Result` too. `Try!` may leave the method at any line, so free objects with `scope` and `defer`, and not at the end of the method.

### Taking the answer

`.Value` returns the answer without checking whether there is one, and stops the program if there is none. So does assigning a `Result<int>` to an `int`.

```beef stopped
int good = int.Parse("12").Value;
Console.WriteLine(good);
int bad = int.Parse("12x").Value;
Console.WriteLine(bad);
```

```text
12
Unhandled error in result
  exception            : SIGSEGV (access violation) (signal 11) at pc 0x104b247c4, address 0x0000000000000000
```

Use them where an error would be a mistake in the program itself. `GetValueOrDefault()` returns zero or `null` in place of an error, and `Get(5)` returns 5.

An error that is never examined stops the program too:

```beef stopped
int.Parse("twelve");
Console.WriteLine("not reached");
```

```text
Unhandled error in result:
```

If the error does not matter, say so explicitly: `int.Parse("twelve").IgnoreError();`.

## When nothing can be done

`Runtime.FatalError` writes a message and stops the program, and `Runtime.Assert` does so when its condition is false. The stop is a fault, and its report follows (see [other stops](../guide/03-the-memory-guard.md#other-stops)).

```beef stopped
int stock = -1;
Runtime.Assert(stock >= 0, "the stock is below nothing");
```

```text
the stock is below nothing
  exception            : SIGSEGV (access violation) (signal 11) at pc 0x104a5821c, address 0x0000000000000000
```
