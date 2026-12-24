# Ownership

Nothing tidies up after a Beef program. Each object has an owner, which is the part of the program responsible for freeing it, once, when nothing needs it. The language does not check this. [The memory guard](../guide/03-the-memory-guard.md) catches you when you free too soon, but nothing catches you when you never do.

There are two ways to create an object. `scope` frees it automatically, and `new` leaves that to you.

## scope

A `scope` object lives until the end of the block it is created in, however the block is left. It is the right choice most of the time.

```beef
using System;

class Noisy {
	int mN;
	public this(int n) { mN = n; Console.WriteLine("make {}", mN); }
	public ~this() { Console.WriteLine("free {}", mN); }
}

class Program {
	static void Work(bool early) {
		Noisy a = scope Noisy(1);
		{
			Noisy b = scope Noisy(2);
			Console.WriteLine("in the inner block");
		}
		if (early)
			return;
		Console.WriteLine("the rest of the work");
	}

	public static void Main() {
		Work(true);
		Work(false);
	}
}
```

```text
make 1
make 2
in the inner block
free 2
free 1
make 1
make 2
in the inner block
free 2
the rest of the work
free 1
```

In a loop, each round creates and frees its own object. `scope::` instead of `scope` keeps the object until the *method* ends.

## new and delete

```beef
using System;

class Node {
	public int mValue;
	public Node mNext;
	public this(int value, Node next) { mValue = value; mNext = next; }
}

class Program {
	public static void Main() {
		Node first = null;
		for (int i in 1...3)
			first = new Node(i, first);

		for (Node n = first; n != null; n = n.mNext)
			Console.Write("{} ", n.mValue);
		Console.WriteLine();

		while (first != null) {
			Node next = first.mNext;
			delete first;
			first = next;
		}
		Console.WriteLine("all freed");
	}
}
```

```text
3 2 1 
all freed
```

`next` is read before the `delete`. After that, `first.mNext` must not be read. `delete null` does nothing, and is harmless.

## defer

`defer` postpones a statement until the end of the block. Write it directly after the `new`, and no exit from the block can miss it.

```beef
using System;

class Program {
	static void Work(bool early) {
		int[] big = new int[1000];
		defer delete big;
		defer Console.WriteLine("leaving");

		if (early)
			return;
		Console.WriteLine("working on {} numbers", big.Count);
	}

	public static void Main() {
		Work(true);
		Work(false);
	}
}
```

```text
leaving
working on 1000 numbers
leaving
```

The last statement deferred runs first. `defer::` postpones it to the end of the method.

## Fields that own

An object that creates another with `new` is usually its owner, and frees it when it is freed itself. `~` after the field states how, and `_` stands for the field.

```beef
using System;

class Engine {
	public ~this() { Console.WriteLine("the engine goes"); }
}

class Car {
	Engine mEngine = new Engine() ~ delete _;
	String mName = new String() ~ delete _;

	public this(String name) { mName.Set(name); }
	public ~this() { Console.WriteLine("{} goes", mName); }
}

class Program {
	public static void Main() {
		Car c = new Car("Mini");
		delete c;
	}
}
```

```text
Mini goes
the engine goes
```

The car keeps a copy of its name in its own string. Keeping the string it was given would tie it to an object that other code may free.

## What a list holds

Deleting a `List` frees the list but not the objects in it. Whoever added them must free them. `DeleteContainerAndItems!` does both:

```beef
using System;

class Ticket {
	public int mNumber;
	public this(int n) { mNumber = n; }
	public ~this() { Console.WriteLine("ticket {} torn up", mNumber); }
}

class Program {
	public static void Main() {
		List<Ticket> tickets = new .();
		tickets.Add(new Ticket(1));
		tickets.Add(new Ticket(2));
		DeleteContainerAndItems!(tickets);
	}
}
```

```text
ticket 1 torn up
ticket 2 torn up
```

`ClearAndDeleteItems!` keeps the list, and `DeleteDictionaryAndKeysAndValues!` is for a `Dictionary`.

## Giving an object away

A method that returns an object created with `new` passes its ownership to the caller. State this in a comment, because nothing else will. Where it can be used, the library's approach is better. The caller creates the string and the method fills it, so the owner is never in doubt.

```beef
using System;

class Program {
	static void Describe(int n, String text) {
		text.AppendF("{} is {}", n, n % 2 == 0 ? "even" : "odd");
	}

	public static void Main() {
		String s = scope .();
		Describe(7, s);
		Console.WriteLine(s);
	}
}
```

```text
7 is odd
```
