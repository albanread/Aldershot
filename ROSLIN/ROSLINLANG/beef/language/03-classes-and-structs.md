# Classes, structs and interfaces

## A class

```beef
using System;

class Account {
	public static int sOpened;
	private int mPence;

	public String Owner { get; private set; }

	public this(String owner, int pence = 0) {
		Owner = owner;
		mPence = pence;
		sOpened++;
	}

	public ~this() {
		Console.WriteLine("{}'s account is closed", Owner);
	}

	public double Pounds => mPence / 100.0;

	public int Pence {
		get { return mPence; }
		set { mPence = value < 0 ? 0 : value; }
	}

	public void Pay(int pence) {
		mPence += pence;
	}
}

class Program {
	public static void Main() {
		Account a = new Account("Ann", 250);
		a.Pay(75);
		Console.WriteLine("{} has {}", a.Owner, a.Pounds);
		a.Pence = -5;
		a.Pence += 20;
		Console.WriteLine(a.Pence);
		delete a;

		Account b = scope Account("Bob");
		Console.WriteLine("{} and {} opened", b.Owner, Account.sOpened);
	}
}
```

```text
Ann has 3.25
20
Ann's account is closed
Bob and 2 opened
Bob's account is closed
```

`this` is the constructor, and `~this` the destructor, which runs when the object is freed. `Pounds` and `Pence` are properties, which are used like fields but are code. `{ get; set; }` alone keeps its value in a hidden field, and may be given an initial value, as in `public int Width { get; set; } = 8;`. The conventional names are `mName` for a field and `sName` for a static one.

A member is private unless it is marked `public` or `protected`, and only the class's own methods may use a private member. `protected` also admits the classes that inherit from it. A `readonly` field is set by the constructor, and by nothing afterwards. The compiler rejects anything else:

```beef refused
using System;

class Safe {
	public readonly int mNumber = 1;
	private int mGold = 100;
}

class Program {
	public static void Main() {
		Safe s = scope Safe();
		s.mNumber = 5;
		s.mGold = 0;
	}
}
```

```text
program.bf:11:5: error: cannot change `Safe.mNumber`: it is `readonly`, and only a constructor may set it
program.bf:12:5: error: `Safe.mGold` is private
```

A variable of a class refers to the object. Assigning it copies the reference, and both variables then refer to the same object.

An object's fields can be set as it is created, without a constructor for them:

```beef
using System;

class Book {
	public String mTitle;
	public int mPages;
}

class Program {
	public static void Main() {
		Book b = scope .() { mTitle = "Beef", mPages = 60 };
		Console.WriteLine("{}, {} pages", b.mTitle, b.mPages);
	}
}
```

```text
Beef, 60 pages
```

## A struct

A struct is a value, like a number. It is stored in its variable, and assigning it copies it. It needs no `new`, and therefore no `delete`.

```beef
using System;

struct Point {
	public int x, y;

	public this(int x, int y) {
		this.x = x;
		this.y = y;
	}

	public void Move(int by) mut {
		x += by;
	}

	public override void ToString(String text) {
		text.AppendF("<{}, {}>", x, y);
	}
}

class Program {
	public static void Main() {
		Point a = .(1, 2);
		Point b = a;
		b.Move(10);
		Console.WriteLine("{} {}", a, b);
	}
}
```

```text
<1, 2> <11, 2>
```

`mut` marks a method that changes the struct. `.(1, 2)` calls a constructor of the type that is expected there.

## Inheritance

A class may have one base class. `virtual` allows a method to be replaced, `override` replaces it, and `abstract` leaves it for derived classes to write. `base` refers to the base class.

```beef
using System;

abstract class Shape {
	public abstract int Area();
	public virtual String Name => "a shape";
}

class Rect : Shape {
	int mW, mH;
	public this(int w, int h) { mW = w; mH = h; }
	public override int Area() => mW * mH;
	public override String Name => "a rectangle";
}

class Square : Rect {
	public this(int side) : base(side, side) { }
	public override String Name => "a square";
}

class Program {
	public static void Main() {
		List<Shape> shapes = scope .();
		shapes.Add(scope Rect(3, 4));
		shapes.Add(scope Square(5));
		for (Shape s in shapes) {
			Console.WriteLine("{} of {}", s.Name, s.Area());
			if (s is Square)
				Console.WriteLine("that one is square");
			if (let r = s as Rect)
				Console.WriteLine("and a rectangle too");
		}
	}
}
```

```text
a rectangle of 12
and a rectangle too
a square of 25
that one is square
and a rectangle too
```

`is` tests the type of an object, and `as` returns `null` when the object is of another type. Prefer them to a cast, `(Rect)s`, which [stops the program](../guide/03-the-memory-guard.md#a-wrong-cast) when it is wrong. Without the memory guard a wrong cast is not even detected, and the program continues with the wrong object.

An `override` must have something to override, namely a method of that name in a base class. A misspelt name is rejected, because it would otherwise be a new method that is never called in place of the base's:

```beef refused
using System;

class Shape { public virtual void Draw() { Console.WriteLine("a shape"); } }
class Circle : Shape { public override void Drw() { Console.WriteLine("a circle"); } }

class Program {
	public static void Main() {
		Shape s = scope Circle();
		s.Draw();
	}
}
```

```text
program.bf:4:31: error: `Drw` is `override`, but no class that `Circle` derives from has a `Drw` to override
```

## Interfaces

An interface is a promise. A class or a struct may make several. A method in the interface that has a body is used by every type that does not write its own.

```beef
using System;

interface INamed {
	String Name { get; }
	void Greet() { Console.WriteLine("Hello, {}", Name); }
}

class Person : INamed {
	public String Name => "Ann";
}

struct Cat : INamed {
	public String Name => "Tom";
	public void Greet() { Console.WriteLine("{} looks away", Name); }
}

class Program {
	static void Meet(INamed who) {
		who.Greet();
	}

	public static void Main() {
		Meet(scope Person());
		Cat c = .();
		Meet(c);
	}
}
```

```text
Hello, Ann
Tom looks away
```

A struct used as an interface is copied into a box, and the method works on the copy.

A class that omits part of its promise is rejected, and the message names what is missing. So is one that omits an `abstract` method of its base, unless it is `abstract` itself.

## Operators and indexers

```beef
using System;

struct Money {
	public int mPence;
	public this(int pence) { mPence = pence; }

	public static Money operator+(Money a, Money b) => .(a.mPence + b.mPence);
	public static Money operator*(Money a, int n) => .(a.mPence * n);
	public static int operator<=>(Money a, Money b) => a.mPence <=> b.mPence;
	public static implicit operator Money(int pence) => .(pence);
}

class Grid {
	int[] mCells = new int[9] ~ delete _;

	public int this[int x, int y] {
		get { return mCells[y * 3 + x]; }
		set { mCells[y * 3 + x] = value; }
	}
}

class Program {
	public static void Main() {
		Money tea = 120, cake = 250;
		Money bill = tea * 2 + cake;
		Console.WriteLine(bill.mPence);
		Console.WriteLine(tea < cake);

		Grid g = scope Grid();
		g[1, 2] = 5;
		g[1, 2] += 1;
		Console.WriteLine(g[1, 2]);
	}
}
```

```text
490
True
6
```

`<=>` returns a number below, at or above zero, and from it are derived `<`, `>`, `==` and the others. A conversion marked `implicit` is applied when it is needed, and one marked `explicit` only by a cast. `~ delete _` after a field states what to do with it when the object is freed (see [Ownership](06-ownership.md#fields-that-own)).

## Adding to a type

An `extension` adds methods to an existing type. A method with the name and parameters of the type's own method replaces it, and can call it as `base.Name()`. A static method whose first parameter is marked `this` is called as if it belonged to the type.

```beef
using System;

namespace System {
	extension String {
		public int Vowels() {
			int n = 0;
			for (int i < Length)
				if ("aeiou".Contains(this[i]))
					n++;
			return n;
		}
	}
}

static class More {
	public static int Squared(this int n) => n * n;
}

class Program {
	public static void Main() {
		Console.WriteLine("education".Vowels());
		Console.WriteLine(12.Squared());
	}
}
```

```text
5
144
```
