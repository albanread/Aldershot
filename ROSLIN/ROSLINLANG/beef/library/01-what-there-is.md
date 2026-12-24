# What the library has

NewBF's library is called corlib, as upstream's is, but is much smaller. What it contains mostly has upstream's names and works as upstream's does. Anything else is unknown to the compiler (see [what is not there](#what-is-not-there)).

Everything is in the namespace `System`. `using System;` at the top of a file is enough. Upstream keeps `List` and `Dictionary` in `System.Collections`, files in `System.IO`, `Stopwatch` in `System.Diagnostics` and `FieldInfo` in `System.Reflection`. Write those `using` lines as well if the program is also to be compiled upstream.

| Type | What it is for |
|---|---|
| `Console` | writing and reading text |
| `String`, `StringView` | [text](../language/07-strings.md), and a view of part of one |
| `List<T>` | a sequence of values that can grow |
| `Dictionary<K, V>`, `HashSet<T>` | finding a value by its key, and testing whether a value is present |
| `Queue<T>` | first in, first out: `Add` at one end, `PopFront` at the other |
| `LinkedList<T>`, `BinaryHeap<T>` | a chain with cheap changes in the middle, and a heap that returns the largest first |
| `Span<T>`, `Range`, `Index` | part of an array or a list |
| `Result<T>`, `Result<T, E>`, `Option<T>` | [an answer or an error](../language/04-enums-and-errors.md#result), a value or none |
| `Math`, `Random` | arithmetic, and random numbers |
| `Stopwatch` | how long something took |
| `DateTime`, `TimeSpan` | [a date and a time of day](#dates), and a length of time |
| `File`, `Directory`, `Path`, `FileStream`, `StreamReader`, `StreamWriter` | files |
| `Thread`, `Monitor`, `Task`, `ThreadPool` | [threads](#threads), and [work handed to them](#tasks) |
| `SpawnedProcess`, `ProcessStartInfo`, in `System.Diagnostics` | [starting other programs](#other-programs) |
| `Socket`, in `System.Net` | [the network](#the-network) |
| `MD5`, `SHA256`, in `System.Security.Cryptography` | [a short number for a long text](#hashes) |
| `Environment` | [environment variables](#the-environment), and ending the program |
| `Linq`, in `System.Linq` | [questions to a list](#questions-to-a-list) |
| `Action`, `Func`, `Event` | [delegates and events](../language/05-generics-and-delegates.md#code-as-a-value) |
| `Runtime`, `Debug` | `Assert` and `FatalError`. `Debug.WriteLine` writes to the error stream |
| `Type`, `FieldInfo`, `MethodInfo`, `Variant` | [looking at a type](#reflection) while the program runs |
| `RefCounted<T>` | an object freed when the last reference to it is released |
| `BumpAllocator` | memory for many small objects, which is all released together |
| `Pool`, `Handle<T>` | numbers that stand for objects, and yield `null` when the object is gone. Ours, not upstream's |
| `float2`, `float4`, `int32_4` and the like, in `System.Numerics` | a few numbers worked on together, as plain structs |

## Console

`Console.Write` and `Console.WriteLine` take a value, or a text with `{}` in it and the values for it. An object is written by its `ToString`. An array, a `List` or a `Dictionary` is written as the name of its type and not as its elements, so iterate over them yourself. `Console.ReadLine` appends a line of input to a string, and returns `.Err` at the end of the input:

```beef
String line = scope .();
int lines = 0;
while (Console.ReadLine(line) case .Ok) {
	lines++;
	line.Clear();
}
Console.WriteLine("{} lines read", lines);
```

```text
0 lines read
```

It was run here with no input at all. There is no way to clear the window, set a colour or place the caret.

## List

```beef
List<int> l = scope .() { 5, 3, 9 };
l.Add(1);
l.Insert(0, 7);
l.RemoveAt(2);
l.Sort();
for (int n in l)
	Console.Write("{} ", n);
Console.WriteLine();
Console.WriteLine("{} of them, from {} to {}", l.Count, l.Front, l.Back);
Console.WriteLine("{} {} {}", l[1], l.IndexOf(9), l.Contains(3));

List<int> large = l.Filter((n) => n > 4);
defer delete large;
Console.WriteLine(large.Count);

for (int n in l[1...2])
	Console.Write("{} ", n);
Console.WriteLine(l[^1]);
```

```text
1 5 7 9 
4 of them, from 1 to 9
5 3 False
3
5 7 9
```

`Reverse`, `Clear`, `Remove`, `PopBack`, `AddRange` and `ToArray` are available too. `Filter`, `Map` and `Fold` are ours. The first two create a new list, which you must delete. `l[1...2]` is a `Span`, the elements from the first number to the second without a copy, and `^1` counts from the end.

`Sort` by itself arranges numbers in order and strings by their [bytes](../language/07-strings.md), and works for any type of yours that has `<=>`. To sort by something else, pass it a lambda that compares two elements and returns a number below, at or above zero:

```beef
List<String> l = scope .() { "pear", "fig", "apple", "plum" };
l.Sort();
for (String s in l)
	Console.Write("{} ", s);
Console.WriteLine();
l.Sort(scope (a, b) => a.Length <=> b.Length);
for (String s in l)
	Console.Write("{} ", s);
Console.WriteLine();

int[] marks = scope .(4, 9, 2);
Array.Sort(marks, scope (a, b) => b <=> a);
Console.WriteLine("the best is {}", marks[0]);
```

```text
apple fig pear plum 
fig pear plum apple 
the best is 9
```

Elements that compare as equal keep their original order, as `pear` and `plum` did.

## Dictionary and HashSet

```beef
Dictionary<String, int> ages = scope .();
ages["Ann"] = 41;
ages.Add("Bob", 7);
ages["Ann"] += 1;

if (ages.TryGetValue("Ann", let age))
	Console.WriteLine("Ann is {}", age);
Console.WriteLine(ages.ContainsKey("Cid"));
for (let (name, years) in ages)
	Console.WriteLine("{}: {}", name, years);

HashSet<int> seen = scope .();
Console.WriteLine("{} {}", seen.Add(3), seen.Add(3));
Console.WriteLine(seen.Contains(4));
```

```text
Ann is 42
False
Ann: 42
Bob: 7
True False
False
```

Reading a key that is absent stops the program, and so does adding one that is present. Check with `TryGetValue` or `ContainsKey` first, or write `ages["Bob"] = 8`, which works in either case. `Add` returns `false` when a `HashSet` already has the value. The entries are kept in the order in which you added them. After a `Remove`, the next entry you add takes the empty place. A dictionary does not own its keys, so if you created them with `new`, you must free them. `Keys` and `Values` iterate over one side only.

A class or struct of your own can be a key if it has `GetHashCode()` and `==`.

## Questions to a list

`using System.Linq;` adds methods that select from a list, transform its elements, or summarise it. They work on anything that a `for` can iterate over. This line is needed here, as it is upstream:

```beef
using System;
using System.Collections;
using System.Linq;

class Program {
	public static void Main() {
		List<int> marks = scope .() { 4, 9, 2, 7, 6 };
		for (let m in marks.Where((m) => m > 4).Select((m) => m * 10))
			Console.Write("{} ", m);
		Console.WriteLine();
		Console.WriteLine("{} {} {}", marks.Sum(), marks.Max(), marks.Any((m) => m < 3));
	}
}
```

```text
90 70 60 
28 9 True
```

`Where` and `Select` create no new list. They pass on one value at a time, as the `for` requests it. `ToList` stores the values in a list of yours.

## Math

```beef
Console.WriteLine("{} {} {}", Math.Max(3, 8), Math.Abs(-5), Math.Clamp(12, 0, 10));
Console.WriteLine("{:F3} {}", Math.Sqrt(2.0), Math.Pow(2.0, 10.0));
Console.WriteLine("{} {} {}", Math.Floor(2.7), Math.Ceiling(2.1), Math.Round(2.5));
double pi = 4 * Math.Atan2(1.0, 1.0);
Console.WriteLine("{:F4} {:F4}", pi, Math.Sin(pi / 6));
```

```text
8 5 10
1.414 1024
2 3 3
3.1416 0.5000
```

The rest are `Min`, `Sign`, `Cos`, `Tan`, `Asin`, `Acos`, `Atan`, `Sinh`, `Cosh`, `Tanh`, `Exp`, `Log`, `Log10`, `Cbrt`, `Truncate` and `FusedMultiplyAdd`. Pi is `Math.PI_d` as a `double`, and `Math.PI_f` as a `float`.

## Random numbers and time

```beef
Random dice = scope Random(7);
for (int i < 5)
	Console.Write("{} ", dice.Next(1, 7));
Console.WriteLine();

Random other = scope Random();
double part = other.NextDouble();
Console.WriteLine(part >= 0 && part < 1);

Stopwatch watch = scope Stopwatch(true);
Thread.Sleep(20);
watch.Stop();
Console.WriteLine(watch.ElapsedMilliseconds >= 20);
```

```text
3 6 4 1 3 
True
True
```

`Next(1, 7)` returns 1 to 6, because the second number is never reached. `Random(7)` starts from 7, and produces the same numbers every time it does. `Random()` starts from a different value each time. Do not use either for passwords or keys.

`Stopwatch(true)` is started as it is created, and `Start`, `Stop` and `Restart` do what their names say. `ElapsedMicroseconds` is finer. `Thread.Sleep` waits for the given number of thousandths of a second.

A `TimeSpan` is a length of time:

```beef
TimeSpan t = .FromSeconds(90);
Console.WriteLine("{}, or {} minutes", t, t.TotalMinutes);
```

```text
00:01:30, or 1.5 minutes
```

## Dates

A `DateTime` is a date with a time of day. `DateTime.Now` is the present local time, and `DateTime.UtcNow` is the same moment in universal time. Adding to one produces a new one, and subtracting one from another produces a `TimeSpan`:

```beef
using System;

class Program {
	public static void Main() {
		DateTime start = .(2026, 12, 13, 20, 15, 0);
		DateTime end = start.AddDays(30);
		Console.WriteLine($"{start:yyyy-MM-dd HH:mm} is a {start.DayOfWeek}");
		Console.WriteLine($"{end:d MMMM yyyy}, day {end.DayOfYear}");
		Console.WriteLine((int)(end - start).TotalHours);
		Console.WriteLine(DateTime.Now > start ? "after" : "before");
	}
}
```

```text
2026-12-13 20:15 is a Sunday
12 January 2027, day 12
720
after
```

The text after the colon specifies how it is written. `MM` is the month and `mm` the minute. The names of days and months are in English.

## Threads

A thread runs part of the program alongside the rest. Pass it a delegate created with `new`, which the thread then owns and deletes.

Here four threads add to one number, and a `Monitor` ensures that only one of them does so at a time:

```beef
using System;

class Program {
	static int sTotal;

	public static void Main() {
		Monitor gate = scope .();
		List<Thread> threads = scope .();
		for (int i < 4) {
			let t = new Thread(new () => {
				for (int n < 1000) {
					using (gate.Enter())
						sTotal++;
				}
			});
			threads.Add(t);
			t.Start(false);
		}
		for (let t in threads) {
			t.Join();
			delete t;
		}
		Console.WriteLine(sTotal);
	}
}
```

```text
4000
```

`Enter` waits until no other thread is inside, and `using` leaves again at the end of its block. Without the monitor some of the additions would be lost. The thread that is inside may enter again, and must leave as many times.

`Start(false)` leaves you to delete the thread, after `Join` has waited for it to end. `Start()` makes the thread delete itself when it has finished. You must then not delete it, or use it at all once it has started.

When threads only count or exchange a number, `Interlocked` does this in one step, and needs no monitor. A `WaitEvent` is something to wait for:

```beef
using System;

class Program {
	static int32 sDone;
	[ThreadStatic]
	static int sMine;

	public static void Main() {
		WaitEvent ready = scope .();
		new Thread(new () => {
			sMine = 42;
			Interlocked.Increment(ref sDone);
			ready.Set();
		}).Start();
		Console.WriteLine(ready.WaitFor(5000));
		Console.WriteLine("{} {}", sDone, sMine);
	}
}
```

```text
True
1 0
```

`WaitFor` waits for at most the given number of thousandths of a second, and returns whether `Set` was called. Each thread has its own copy of a `[ThreadStatic]` variable, so the 42 is not seen here.

Some things to know:

- When `Main` returns, the program first waits for its threads to end. Set `IsBackground` on one that it should not wait for.
- Nothing in the library may be changed by two threads at once unless a monitor guards it. That applies to a `List` and a `String` as much as to a class of yours.
- The memory guard watches all threads, and a fault on any of them stops the whole program.
- On ROSLIN, make every RISC OS call from the main thread. [The desktop](../riscos/01-swis-and-the-desktop.md) is not designed for two threads at once. Let the other threads work, and let the main one display their results.

## Tasks

A `Task` is a piece of work for a thread that the library keeps for the purpose. `Task<int>` has a number as its result, and reading `Result` waits until it is ready:

```beef
using System;
using System.Threading.Tasks;

class Program {
	static int Sum(int to) {
		int sum = 0;
		for (int i <= to)
			sum += i;
		return sum;
	}

	public static void Main() {
		List<Task<int>> tasks = scope .();
		for (int i in 1...3) {
			let t = new Task<int>(new [=i] (state) => Sum(i * 100), null, default, .None);
			tasks.Add(t);
			t.Start();
		}
		for (let t in tasks) {
			Console.WriteLine(t.Result);
			delete t;
		}
	}
}
```

```text
5050
20100
45150
```

Create a task's delegate with `new`, because the task deletes it. Deleting a task that is still running waits for it. `Wait()` waits without reading a result, `Detach()` makes a task delete itself when it has finished, and `ContinueWith` calls a delegate with the task when its result is ready.

`ThreadPool.QueueUserWorkItem(new () => ...)` queues work that nothing will wait for by name. There are at most four such threads, so do not let many tasks sleep. Everything said about threads above applies to tasks too.

## Files

```beef
String path = scope .();
Path.GetTempPath(path);
Path.Combine(path, "beefbook.txt");

if (File.WriteAllText(path, "one\ntwo\n") case .Err(let why))
	Console.WriteLine("not written: {}", why);

StreamReader reader = scope .();
if (reader.Open(path) case .Ok) {
	String line = scope .();
	while (!reader.EndOfStream) {
		line.Clear();
		reader.ReadLine(line);
		Console.WriteLine("<{}>", line);
	}
	reader.Close();
}

File.Delete(path);
Console.WriteLine(File.Exists(path));

String text = scope .();
if (File.ReadAllText("nothing.txt", text) case .Err(let why))
	Console.WriteLine("not read: {}", why);
```

```text
<one>
<two>
False
not read: OpenError(NotFound)
```

A file error is returned in the `Result`. `.OpenError(.NotFound)` means that the file does not exist. Deleting a file that does not exist is not an error. Names are *Linux* names, with `/` between the parts and no RISC OS file type (see [SWIs and the desktop](../riscos/01-swis-and-the-desktop.md#files)).

`File.WriteAllText(path, text, true)` appends to a file. `File.Copy` and `File.Move` take two names, the old one first. `StreamWriter` has `Create`, `Write`, `WriteLine` and `Close`.

`Directory` has `Exists`, `CreateDirectory`, `Delete` for an empty directory and `DelTree` for a full one. `EnumerateFiles` iterates over the files of a directory, and `EnumerateDirectories` over the directories in it:

```beef
String dir = scope .();
Path.GetTempPath(dir);
Path.Combine(dir, "beefbook");
Directory.CreateDirectory(dir);
String path = scope .(dir);
Path.Combine(path, "notes.txt");
File.WriteAllText(path, "milk, eggs");

for (let entry in Directory.EnumerateFiles(dir)) {
	String name = scope .();
	entry.GetFileName(name);
	Console.WriteLine(name);
}
Directory.DelTree(dir);
Console.WriteLine(Directory.Exists(dir));
```

```text
notes.txt
False
```

`Path` splits names and joins them. It examines only the text, and fills a string of yours. It *adds* to what is in the string, so clear the string between uses.

```beef
String path = "/home/ann/letter.txt";
String part = scope .();
Path.GetFileName(path, part);
Console.WriteLine(part);
part.Clear();
Path.GetFileNameWithoutExtension(path, part);
Console.WriteLine(part);
part.Clear();
Path.ChangeExtension(path, ".old", part);
Console.WriteLine(part);
```

```text
letter.txt
letter
/home/ann/letter.old
```

A `FileStream` can move to any position in a file, and read and write there:

```beef
using System;
using System.IO;

class Program {
	public static void Main() {
		let path = "seek-test";
		File.WriteAllText(path, "abcdefgh");
		FileStream f = scope .();
		if (f.Open(path, .Open, .ReadWrite) case .Ok) {
			f.Position = 2;
			f.Write((uint8)'X');
			f.Position = f.Length - 1;
			Console.WriteLine("{} bytes, the last is {}", f.Length, (char8)f.Read<uint8>().Value);
			f.Close();
		}
		String all = scope .();
		File.ReadAllText(path, all);
		Console.WriteLine(all);
		File.Delete(path);
	}
}
```

```text
8 bytes, the last is h
abXdefgh
```

Text is written as UTF-8 unless another `Encoding` is named. A file that starts with UTF-8's mark is read without it. Writing a character that the encoding cannot represent is an error, and no file is then created:

```beef
using System;
using System.Collections;
using System.IO;
using System.Text;

class Program {
	public static void Main() {
		let path = "encoding-test";
		for (let encoding in Encoding[?](Encoding.UTF8, Encoding.UTF8WithBOM, Encoding.UTF16)) {
			File.WriteAllText(path, "Cost: €5", encoding);
			List<uint8> bytes = scope .();
			File.ReadAll(path, bytes);
			Console.WriteLine("{} bytes", bytes.Count);
		}
		File.Delete(path);
		if (File.WriteAllText(path, "€5", Encoding.ASCII) case .Err)
			Console.WriteLine("no € in ASCII, no file: {}", File.Exists(path));
	}
}
```

```text
10 bytes
13 bytes
16 bytes
no € in ASCII, no file: False
```

## The environment

An environment variable is a named text, which a program receives when it starts. A variable that you set is seen by this program and by those it starts:

```beef
using System;

class Program {
	public static void Main() {
		Environment.SetEnvironmentVariable("BEEF_COLOUR", "red");
		String colour = scope .();
		if (Environment.GetEnvironmentVariable("BEEF_COLOUR", colour) case .Ok)
			Console.WriteLine(colour);
		if (Environment.GetEnvironmentVariable("BEEF_NOTHING", scope String()) case .Err)
			Console.WriteLine("not set");
	}
}
```

```text
red
not set
```

`Environment.Exit(1)` ends the program immediately with the status 1. Nothing that is waiting for the end of a block is run.

## Other programs

`SpawnedProcess` starts a *Linux* program. The `ProcessStartInfo` specifies which program, its arguments, and what happens to its output:

```beef
using System;
using System.Diagnostics;
using System.IO;

class Program {
	public static void Main() {
		ProcessStartInfo info = scope .();
		info.SetFileName("echo");
		info.SetArguments("three words here | wc -w | tr -d ' '; exit 4");
		info.RedirectStandardOutput = true;

		SpawnedProcess p = scope .();
		if (p.Start(info) case .Err) {
			Console.WriteLine("not started");
			return;
		}
		FileStream output = scope .();
		p.AttachStandardOutput(output);
		String text = scope .();
		scope StreamReader(output).ReadToEnd(text);
		text.Trim();
		Console.WriteLine("it wrote <{}> and ended with {}", text, p.ExitCode);
	}
}
```

```text
it wrote <3> and ended with 4
```

A shell runs the line, so `|`, `;` and `*` have their shell meanings. Set `info.UseShellExecute = false` to start the program itself, named by its full path, without a shell. Do that whenever part of the line comes from someone else.

`AttachStandardInput` and `AttachStandardError` attach the other two streams, provided that you have set the corresponding `RedirectStandard...`. A stream that is not redirected goes where your own program's goes. `WaitFor(500)` waits for half a second at most and returns whether the program has ended. `Kill()` ends it. RISC OS commands are not programs of this kind (see [SWIs and the desktop](../riscos/01-swis-and-the-desktop.md)).

## The network

A `Socket` is one end of a connection (TCP). Here a program connects to itself, with a thread at the other end:

```beef
using System;
using System.Net;

class Program {
	public static void Main() {
		Socket.Init();
		Socket door = scope .();
		door.Blocking = true;
		if (door.ListenLocal(0) case .Err(let why)) {
			Console.WriteLine(why);
			return;
		}
		int32 port = door.LocalPort;

		Thread other = new Thread(new [=port] () => {
			Socket call = scope .();
			call.Blocking = true;
			if (call.Connect("127.0.0.1", port) case .Ok)
				call.Send("hello".Ptr, 5);
		});
		other.Start(false);

		Socket caller = scope .();
		caller.Blocking = true;
		if (caller.AcceptFrom(door) case .Ok) {
			char8[16] buffer = .();
			if (caller.Recv(&buffer, 16) case .Ok(let count))
				Console.WriteLine("{} bytes: {}", count, StringView(&buffer, count));
		}
		other.Join();
		delete other;
	}
}
```

```text
5 bytes: hello
```

Set `Blocking` as here, otherwise a call that has nothing to return yet returns `.Err(.WouldBlock)` immediately. `Recv` returns what has arrived, which may be less than was sent in one call, and `.Err(.ConnectionClosed)` when the other side has closed. `Send` may also accept only a part, and returns the number of bytes.

`Connect("example.org", 80)` connects to another machine by its name. `ListenLocal` accepts connections from this machine only, and `Listen` from the whole network. Port 0 stands for any free port, and `LocalPort`, which is ours, gives the one chosen. There is no encryption, and therefore no `https`, and no UDP.

## Hashes

```beef
using System;
using System.Security.Cryptography;

class Program {
	public static void Main() {
		String text = "Beef";
		Console.WriteLine(SHA256.Hash(.((uint8*)text.Ptr, text.Length)));
		Console.WriteLine(MD5.Hash(.((uint8*)text.Ptr, text.Length)));
	}
}
```

```text
BEA05E634CB6FB72739335FEF27DE877AC6F416D632ABDE70E013A29C7F349EF
8F1F76515C4EE9A16594EDA002337134
```

Two texts with the same SHA-256 are the same text, as far as anybody has found. That is not true of MD5, which is provided for old files that name it. For a long text in pieces, create a `SHA256`, pass it each piece with `Update`, and call `Finish()`.

## Reflection

A program can examine its own types while it runs, to find what fields and methods a class has, by name, and what they contain.

```beef
using System;

class Dog {
	public String mName = "Rex";
	public int mAge = 3;
	public int AgeIn(int years) => mAge + years;
}

class Program {
	public static void Main() {
		Dog rex = scope Dog();
		Type type = typeof(Dog);
		for (let field in type.GetFields())
			Console.WriteLine("{} {}", field.FieldType, field.Name);

		FieldInfo age = type.GetField("mAge").Value;
		age.SetValue(rex, 4).IgnoreError();
		MethodInfo method = type.GetMethod("AgeIn").Value;
		Variant answer = method.Invoke(rex, 10).Value;
		Console.WriteLine(answer.Get<int>());
		answer.Dispose();
	}
}
```

```text
System.String mName
int mAge
14
```

A `Variant` is a value of any type, with its type. `GetField` and `GetMethod` return a `Result`, because there may be none of that name, and so do `SetValue`, `GetValue` and `Invoke`, because the value may be of the wrong type.

Only a type that the program names in a `typeof`, or marks `[Reflect]`, has such a list. For any other type, `GetFields()` is empty. Static fields are included and constructors are not, and a method that takes or returns a pointer, an array, a delegate or an interface cannot be called in this way.

The cases of an enum can be listed too, and need no mark:

```beef
using System;

enum Colour { Red, Green, Blue }

class Program {
	public static void Main() {
		for (let c in Enum.GetValues<Colour>())
			Console.Write("{} ", c);
		Console.WriteLine();
		if (Enum.Parse<Colour>("Green") case .Ok(let c))
			Console.WriteLine((int)c);
	}
}
```

```text
Red Green Blue 
1
```

## What is not there

Many parts of upstream's library are missing. Among them are UDP, encryption, and the names and numbers of other countries.

A missing name is usually an error:

```beef refused
using System;

class Program {
	public static void Main() {
		Console.WriteLine(UdpClient.Count);
	}
}
```

```text
program.bf:5:21: error: the name `UdpClient` does not exist in the current context (in `Program.Main`)
```

C functions are the only way round this, and a limited one (see [C functions](../riscos/01-swis-and-the-desktop.md#c-functions)).
