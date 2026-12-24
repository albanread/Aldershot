# Strings and formatting

A `String` is an object whose text can be changed. Like any object it has an owner. A string in quotes in the program belongs to the program. Deleting or changing it stops the program with a message. Create a string from it first, as the first line here does.

```beef
String s = scope .("Beef");
s.Append(" on ");
s.Append("ROSLIN");
s.Append('!');
Console.WriteLine(s);
Console.WriteLine(s.Length);
Console.WriteLine("{} {} {}", s.IndexOf("on"), s.Contains("LIN"), s.StartsWith("beef"));
s.Replace("Beef", "Forth");
s.ToUpper();
Console.WriteLine(s);
```

```text
Beef on ROSLIN!
15
5 True False
FORTH ON ROSLIN!
```

`Append`, `Replace`, `ToUpper`, `ToLower`, `Trim`, `Set` and `Clear` change the string. `==` compares the text of two strings, and `===` tests whether they are the same object. `<`, `>` and `<=>` compare them by their bytes, so all capitals come before all lower-case letters. `String.Compare(a, b)` returns the same as `a <=> b`, and `String.Compare(a, b, true)` ignores case in the letters A to Z.

The text is UTF-8, and `Length` counts bytes. So does `s[i]`, which is a `char8`:

```beef
String s = "tea";
for (char8 c in s.RawChars)
	Console.Write("{}.", c);
Console.WriteLine(s[^1]);
Console.WriteLine("café".Length);
Console.WriteLine("{} {}", "fig" < "pear", "Zebra" < "ant");
```

```text
t.e.a.a
5
True True
```

## Parts of a string

`Substring` and `Split` return a `StringView`, a view of part of another string. It owns nothing, so there is nothing to delete, and it is valid only while the string exists and is not changed. Create a `String` from it to keep it.

```beef
String s = "one,two,three";
StringView part = s.Substring(4, 3);
Console.WriteLine(part);

for (StringView w in s.Split(','))
	Console.Write("[{}]", w);
Console.WriteLine();

String mine = scope String(part);
mine.Append('!');
Console.WriteLine(mine);
```

```text
two
[one][two][three]
two!
```

A view can be examined in the same ways as a string, and a whole string is converted to a view where one is expected. `Trim` on a view shortens the view and leaves the string unchanged:

```beef
String line = scope .("name = Ann");
StringView view = line;
int at = view.IndexOf('=');
StringView name = view.Substring(at + 1);
name.Trim();
Console.WriteLine("<{}>", name);
Console.WriteLine(line[0...3]);

StringView list = "one,two,three";
for (StringView part in list.Split(','))
	Console.Write("[{}]", part);
Console.WriteLine();
```

```text
<Ann>
name
[one][two][three]
```

`line[0...3]` is a view too, of the bytes from number 0 to number 3. `Split` on a view yields views, one at a time, and creates no strings at all.

## Writing values into text

`{}` in a text stands for the next value. A number in it selects a value. A format follows a colon, and a width follows a comma.

```beef
Console.WriteLine("{} and {}", 1, "two");
Console.WriteLine("{0} {1} {0}", "tick", "tock");
Console.WriteLine("{:D4} {:X} {:F2} {:N0}", 42, 255, 3.14159, 1234567);
Console.WriteLine("[{,6}] [{,-6}]", 42, "left");

int n = 12;
Console.WriteLine($"{n} times {n} is {n * n}, or {n * n:X} in hex");

String s = scope .();
s.AppendF("{} {}", "kept in a", "string");
Console.WriteLine(s);
```

```text
1 and two
tick tock tick
0042 FF 3.14 1,234,567
[    42] [left  ]
12 times 12 is 144, or 90 in hex
kept in a string
```

A `$` before the quotes allows the values to be written in the text itself.

| Format | What it produces |
|---|---|
| `D4` | a whole number of at least four digits |
| `X`, `X2` | hexadecimal, and at least two digits of it |
| `F2` | two decimal places |
| `N0` | thousands separated, and no decimal places |
| `P1` | a percentage with one decimal place |
| `E3` | a power of ten, with three decimal places |
| `0.00`, `#,##0.##` | a pattern |

An unknown format, or a `{}` with no value for it, stops the program.

## Your own types as text

A type that has `ToString(String)` is written by that method, which receives a string and appends to it. Without one, the name of the type is written.

```beef
using System;

class Plain { }

class Person {
	public String mName = "Ann";
	public override void ToString(String text) {
		text.AppendF("a person called {}", mName);
	}
}

class Program {
	public static void Main() {
		Console.WriteLine("{}, {}", scope Plain(), scope Person());
	}
}
```

```text
Plain, a person called Ann
```

## Text into numbers

`Parse` returns a [`Result`](04-enums-and-errors.md#result), because a text need not be a number.

```beef
if (int.Parse("42") case .Ok(let n))
	Console.WriteLine(n + 1);
if (double.Parse("2.5") case .Ok(let d))
	Console.WriteLine(d * 2);
if (int.Parse("forty") case .Err)
	Console.WriteLine("that is no number");
```

```text
43
5
that is no number
```

## Long texts

```beef
Console.WriteLine("a tab\there, a quote \" and a backslash \\");
Console.WriteLine(@"no escapes in \this\ one");
Console.WriteLine("""
	Three quotes hold
	  several lines.
	""");
```

```text
a tab	here, a quote " and a backslash \
no escapes in \this\ one
Three quotes hold
  several lines.
```
