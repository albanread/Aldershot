# Control and methods

## Choosing

```beef
int n = 7;
if (n > 10)
	Console.WriteLine("large");
else if (n > 5)
	Console.WriteLine("middling");
else
	Console.WriteLine("small");

String word = n % 2 == 0 ? "even" : "odd";
Console.WriteLine(word);
```

```text
middling
odd
```

`switch` compares a value with each `case`. There is no `break` at the end of a case, because a case ends there automatically. `fallthrough;` continues into the next case. Strings are compared by their text.

```beef
String[] words = scope .("one", "three", "six");
for (String w in words) {
	switch (w) {
	case "one", "two":
		Console.WriteLine("{}: a few", w);
	case "three":
		Console.WriteLine("{}: exactly three", w);
		fallthrough;
	default:
		Console.WriteLine("{}: more than two", w);
	}
}
```

```text
one: a few
three: exactly three
three: more than two
six: more than two
```

A case may be a range, or a name with a condition after `when`. For a tuple, a case may fix one part and name another:

```beef
int[] ages = scope .(3, 15, 70);
for (int age in ages) {
	switch (age) {
	case 0...12: Console.WriteLine("a child");
	case let n when n >= 65: Console.WriteLine("old enough at {}", n);
	default: Console.WriteLine("something between");
	}
}

switch ((3, 4)) {
case (3, let y): Console.WriteLine("in column 3, row {}", y);
default: Console.WriteLine("elsewhere");
}
```

```text
a child
something between
old enough at 70
in column 3, row 4
```

When the value is [an enum](04-enums-and-errors.md), the `switch` must have every case or a `default`. The compiler rejects one that omits a case, and names the case.

## Repeating

```beef
for (int i = 0; i < 3; i++)
	Console.Write("{} ", i);
for (int i < 3)
	Console.Write("{} ", i);
for (int i in 1...3)
	Console.Write("{} ", i);
for (int i in (1..<4).Reversed)
	Console.Write("{} ", i);
Console.WriteLine();

int n = 1;
while (n < 100)
	n *= 3;
Console.WriteLine(n);
repeat {
	n -= 50;
} while (n > 0);
Console.WriteLine(n);
```

```text
0 1 2 0 1 2 1 2 3 3 2 1 
243
-7
```

`for (int i < 3)` is short for the loop above it. `1...3` includes its last number, and `1..<4` does not. `for` with `in` iterates over an array, a `List`, a `Dictionary`, a `HashSet`, a range, or the bytes of [a string](07-strings.md).

In such a loop, `@` before the name refers to the loop itself, and `@name.Index` gives its current index:

```beef
String[] days = scope .("Monday", "Tuesday");
for (String day in days)
	Console.WriteLine("{}: {}", @day.Index + 1, day);
```

```text
1: Monday
2: Tuesday
```

`break` leaves a loop and `continue` starts its next round. A label before a loop lets them act on an outer one:

```beef
Search: for (int a < 10) {
	for (int b < 10) {
		if (a * b == 42) {
			Console.WriteLine("{} times {}", a, b);
			break Search;
		}
	}
}
```

```text
6 times 7
```

To change the elements as you iterate, use `ref`. Without it the name refers to a copy.

```beef
int[3] a = .(1, 2, 3);
for (var x in ref a)
	x *= 10;

List<int> l = scope .() { 1, 2, 3 };
for (ref int x in ref l)
	x *= 10;
Console.WriteLine("{} {}", a[2], l[2]);
```

```text
30 30
```

## Methods

A method belongs to a class or a struct. A `static` method is called by the type's name, or by its own name from inside the type. `=>` is short for a body that only returns a value.

```beef
using System;

class Program {
	static int Double(int n) => n * 2;

	static int Sum(params int[] numbers) {
		int total = 0;
		for (int n in numbers)
			total += n;
		return total;
	}

	static void Line(String text, int times = 1) {
		for (int i < times)
			Console.Write(text);
		Console.WriteLine();
	}

	public static void Main() {
		Console.WriteLine(Double(21));
		Console.WriteLine(Sum(1, 2, 3, 4));
		Line("*");
		Line("-", 5);
		Line(times: 3, text: "=");
	}
}
```

```text
42
10
*
-----
===
```

`params` accepts any number of arguments. A parameter with a default value may be omitted. An argument may be passed by name.

Methods may share a name if their parameters differ, and the argument's type selects the closest match. Where an ordinary method and a [generic](05-generics-and-delegates.md) one fit equally well, the ordinary one is chosen. `int` and `int64` hold the same numbers here but are still two types, so methods may differ in that alone.

A method that returns a result must return one on every path. If it can reach its end without a `return`, the compiler rejects it.

## More than one result

`ref` passes the caller's own variable to a method. `out` is for a result, so the method must set it, and the caller may declare it in the call. A tuple is often clearer than either.

```beef
using System;

class Program {
	static void Swap(ref int a, ref int b) {
		int t = a;
		a = b;
		b = t;
	}

	static bool Half(int n, out int half) {
		half = n / 2;
		return n % 2 == 0;
	}

	static (int low, int high) Sorted(int a, int b) {
		return a < b ? (a, b) : (b, a);
	}

	public static void Main() {
		int x = 1, y = 2;
		Swap(ref x, ref y);
		Console.WriteLine("{} {}", x, y);
		if (Half(10, let h))
			Console.WriteLine(h);
		let (low, high) = Sorted(9, 4);
		Console.WriteLine("{} to {}", low, high);
	}
}
```

```text
2 1
5
4 to 9
```

## Methods inside methods, and mixins

A method may contain small local methods, which can use its variables. A `mixin` is called with `!` and is copied into the place where it is called, so it can do what a method cannot, which is to create something with the caller's `scope`.

```beef
using System;

class Program {
	static mixin Greeting(String name) {
		scope:mixin String("Hello, ")..Append(name)
	}

	public static void Main() {
		int count = 0;
		void Tick() { count++; }
		Tick();
		Tick();
		Console.WriteLine(count);

		String s = Greeting!("Ann");
		Console.WriteLine(s);
	}
}
```

```text
2
Hello, Ann
```

`x..Method()` calls the method and returns `x`, which is why it is at home there.
