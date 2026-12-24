# Values and variables

## Variables

A variable is declared with its type, or with `var`, which takes the type of its initial value. `let` declares a name that is assigned its value once. A name may contain the letters of any language, for example `größe` or `naïve`.

```beef
int apples = 7;
var pears = 5;
let fruit = apples + pears;
pears++;
Console.WriteLine("{} {} {}", apples, pears, fruit);
```

```text
7 6 12
```

A `let` cannot be changed, and a variable cannot be read before it has a value. The compiler rejects both:

```beef refused
let fruit = 12;
fruit = 13;
int total;
Console.WriteLine(total);
```

```text
program.bf:6:3: error: cannot change `fruit`: it is a `let`, or a constant
program.bf:8:21: error: `total` is read before it has a value
```

## Numbers

| Type | What it holds |
|---|---|
| `int`, `uint` | whole numbers of 64 bits; `uint` is unsigned |
| `int8`, `int16`, `int32`, `int64` | whole numbers of that many bits |
| `uint8`, `uint16`, `uint32`, `uint64` | the same, unsigned |
| `float`, `double` | numbers with a fraction, of 32 and 64 bits |

```beef
int a = 7, b = 2;
Console.WriteLine("{} {} {}", a / b, a % b, a / 2.0);
Console.WriteLine("{} {}", -a / b, -a % b);
Console.WriteLine("{} {} {}", 0x1F, 0b101, 1_000_000);
uint8 small = 200;
small += 100;
Console.WriteLine(small);
Console.WriteLine(int32.MaxValue);
Console.WriteLine(0.1 + 0.2);
```

```text
3 1 3.5
-3 -1
31 5 1000000
44
2147483647
0.30000000000000004
```

Dividing whole numbers discards the fraction. A number that overflows its type wraps round silently, as `small` did. Dividing a whole number by zero stops the program with a message that names the line. With the guard off the division is not checked, and the result depends on the processor.

A cast converts a number to another type:

```beef
double price = 2.99;
Console.WriteLine((int)price);
int big = 300;
int8 narrow = (int8)big;
Console.WriteLine(narrow);
```

```text
2
44
```

A cast is required wherever information could be lost, that is, from a number with a fraction to a whole one, and from a wider type to a narrower one, including from `int` to `int32`. The opposite conversions need none. A number is never a truth value, nor a truth value a number, so write `if (n != 0)`.

```beef refused
int n = 2.5;
int32 small = n;
if (n)
	Console.WriteLine(small);
```

```text
program.bf:5:11: error: cannot convert `double` to `int` without a cast
program.bf:6:17: error: cannot convert `int` to `int32` without a cast
program.bf:7:7: error: cannot convert `int` to `bool`
```

`<<`, `>>`, `&`, `|`, `^` and `~` work on bits. The assignments `+=`, `-=`, `<<=` and the rest are available, as are `++` and `--`.

## Truth

`bool` is `true` or `false`, and is written out as `True` or `False`. `&&` and `||` evaluate their right side only when the left has not decided the result.

```beef
int n = 0;
bool safe = n != 0 && 10 / n > 1;
Console.WriteLine(safe);
Console.WriteLine(!safe || n == 5);
```

```text
False
True
```

## Characters

A `char8` is one byte of text, and is written in single quotes. `char16` and `char32` hold wider characters.

```beef
char8 c = 'A';
Console.WriteLine("{} is {}", c, (int)c);
Console.WriteLine(c + 1);
Console.WriteLine((int)c + 1);
```

```text
A is 65
B
66
```

A character with a number added is a character, whichever comes first. Cast the character if you want the number. One character minus another is a number, as in `c - 'A'`, and two characters cannot be added.

## Nothing

A variable of a class type may be `null`, which means no object at all. A number may not, but a `?` after its type allows it to have no value. `??` supplies a value in that case, and `?.` continues only when there is an object.

```beef
int? found = null;
Console.WriteLine(found ?? -1);
found = 4;
if (found.HasValue)
	Console.WriteLine(found.Value * 10);

String name = null;
Console.WriteLine(name?.Length ?? 0);
```

```text
-1
40
0
```

## Arrays

`new int[4]` creates an array on the heap, filled with zeros, and it must be deleted. `scope int[4]` is freed automatically. The first element is number 0, and `Count` gives the number of elements.

```beef
int[] marks = scope .(4, 9, 2);
marks[1] = 8;
Console.WriteLine("{} of them, the last is {}", marks.Count, marks[marks.Count - 1]);
int total = 0;
for (int m in marks)
	total += m;
Console.WriteLine(total);

int[,] board = new int[2, 3];
board[1, 2] = 7;
Console.WriteLine(board[1, 2]);
delete board;
```

```text
3 of them, the last is 2
14
7
```

`scope .(4, 9, 2)` is short for an array of the type on the left. `marks[^1]` is the last element, counted from the end.

An array knows its length, and an index outside it stops the program, as long as [the memory guard](../guide/03-the-memory-guard.md#past-the-end-of-an-array) is on.

With the length in the type, `int[3]`, the array is a value. It is stored in the variable itself, is copied when it is assigned, and is never deleted.

```beef
int[3] a = .(1, 2, 3);
int[3] b = a;
b[0] = 100;
Console.WriteLine("{} {}", a[0], b[0]);
```

```text
1 100
```

## Tuples

A few values can be grouped without declaring a type for them:

```beef
(int x, int y) place = (3, 4);
place.x += 10;
Console.WriteLine("{} {}", place.x, place.y);
let (across, down) = place;
Console.WriteLine(across + down);
```

```text
13 4
17
```

## Constants

A `const` is evaluated by the compiler, and may be declared in a method or in a class, for example `const int cWidth = 80;`
