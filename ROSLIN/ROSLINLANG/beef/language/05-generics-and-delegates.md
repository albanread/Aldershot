# Generics, delegates and lambdas

## Code for any type

A name in angle brackets stands for a type, which is supplied when the class or method is used. NewBF generates a copy of the code for each type.

```beef
using System;

class Stack<T> {
	List<T> mItems = new List<T>() ~ delete _;

	public int Count => mItems.Count;

	public void Push(T item) {
		mItems.Add(item);
	}

	public T Pop() {
		T top = mItems.Back;
		mItems.RemoveAt(mItems.Count - 1);
		return top;
	}
}

class Program {
	static void Swap<T>(ref T a, ref T b) {
		T t = a;
		a = b;
		b = t;
	}

	public static void Main() {
		Stack<int> numbers = scope .();
		numbers.Push(3);
		numbers.Push(4);
		Console.WriteLine("{} and {} left", numbers.Pop(), numbers.Count);

		Stack<String> words = scope .();
		words.Push("word");
		Console.WriteLine(words.Pop());

		double x = 1.5, y = 2.5;
		Swap(ref x, ref y);
		Console.WriteLine(x);
	}
}
```

```text
4 and 1 left
word
2.5
```

The type of a generic method is inferred from simple arguments. When it cannot be, NewBF reports this, and the type must be written out, as in `Swap<double>(ref x, ref y)`.

`where` states what the type must be able to do. Methods of one name may differ in their `where` alone, and the one that fits is chosen.

```beef
using System;

interface IScore {
	int Score();
}

class Player : IScore {
	int mPoints;
	public this(int points) { mPoints = points; }
	public int Score() => mPoints;
}

class Program {
	static int Total<T>(List<T> all) where T : IScore {
		int total = 0;
		for (T one in all)
			total += one.Score();
		return total;
	}

	static T Larger<T>(T a, T b) where bool : operator T > T {
		return a > b ? a : b;
	}

	public static void Main() {
		List<Player> team = scope .();
		team.Add(scope Player(5));
		team.Add(scope Player(8));
		Console.WriteLine(Total<Player>(team));
		Console.WriteLine(Larger(3, 8));
		Console.WriteLine(Larger("ham", "beef"));
	}
}
```

```text
13
8
ham
```

## Code as a value

A `delegate` type describes a method that can be kept in a variable and called later. `=>` before a method's name refers to the method itself. `(a, b) => ...` is a lambda, a method with no name.

```beef
using System;

delegate int Sum(int a, int b);

class Program {
	static int Add(int a, int b) => a + b;

	static int Use(Sum how, int a, int b) {
		return how(a, b);
	}

	public static void Main() {
		Sum plain = scope => Add;
		Console.WriteLine(Use(plain, 2, 3));

		int bonus = 100;
		Sum generous = scope (a, b) => a + b + bonus;
		bonus = 500;
		Console.WriteLine(Use(generous, 2, 3));

		int total = 0;
		Action<int> keep = scope [&] (n) => { total += n; };
		keep(5);
		keep(6);
		Console.WriteLine(total);
	}
}
```

```text
5
105
11
```

A lambda takes a copy of the variables it uses, as they are when it is created, which is why `bonus` was 100. With `[&]` before it, it uses the variables themselves, and can change them. It must then not outlive them.

A delegate is an object, so it is created with `scope` or `new`, and one created with `new` must be deleted. `Action<...>` is a ready-made type for one that returns nothing, and `Func<..., R>` for one that returns an `R`.

A `function` is simpler. It is the address of a method and carries nothing with it, so it is neither created nor deleted:

```beef
using System;

class Program {
	static int Twice(function int(int) f, int n) => f(f(n));

	public static void Main() {
		Console.WriteLine(Twice((n) => n * 3, 2));
		List<int> l = scope .() { 1, 2, 3, 4, 5 };
		List<int> even = l.Filter((n) => n % 2 == 0);
		defer delete even;
		Console.WriteLine(even.Count);
	}
}
```

```text
18
2
```

A lambda can be used in place of `=> Double`, as long as it uses nothing from its surroundings. A `function` is also what C calls a function pointer, so one of yours can be passed to C, and one from C can be called.

A library method often takes a lambda. This example sorts people by age, and those of the same age by name:

```beef
using System;

class Person {
	public String mName;
	public int mAge;
	public this(String name, int age) { mName = name; mAge = age; }
}

class Program {
	public static void Main() {
		List<Person> people = scope .();
		people.Add(scope Person("Cid", 30));
		people.Add(scope Person("Ann", 41));
		people.Add(scope Person("Bob", 30));
		people.Sort(scope (a, b) => a.mAge != b.mAge ? a.mAge <=> b.mAge : a.mName <=> b.mName);
		for (let p in people)
			Console.WriteLine("{} {}", p.mAge, p.mName);
	}
}
```

```text
30 Bob
30 Cid
41 Ann
```

## Events

An event is a list of delegates that are all called together. The object that owns the event frees them.

```beef
using System;

class Button {
	public Event<delegate void(int)> OnClick ~ _.Dispose();

	public void Click(int times) {
		OnClick(times);
	}
}

class Program {
	public static void Main() {
		Button b = scope Button();
		b.OnClick.Add(new (n) => Console.WriteLine("clicked {} times", n));
		b.OnClick.Add(new (n) => Console.WriteLine("so it was"));
		b.Click(2);
	}
}
```

```text
clicked 2 times
so it was
```
