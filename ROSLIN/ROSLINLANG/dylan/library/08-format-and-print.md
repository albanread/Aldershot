# Format and print

## format-out

```
format-out(CONTROL, ARGUMENT, ...)
format(STREAM, CONTROL, ARGUMENT, ...)
format-to-string(CONTROL, ARGUMENT, ...)
```

These write the control string, with each directive in it replaced by an argument. `format-out` writes to the screen, `format` writes to a stream, and `format-to-string` returns a string. None of them ends the line, so write `\n` where one is needed.

| Directive | Writes |
|---|---|
| `%s` | a string or a character unchanged, the message of a condition, and anything else as `%=` writes it but without quotes |
| `%=` | any object, as it would be written in a program where that is possible |
| `%d` | a number |
| `%x`, `%X`, `%o`, `%b` | an integer in base 16, 8 or 2 |
| `%c` | a character |
| `%%` | a per cent sign |

```dylan
format-to-string("%d apples at %s", 3, "20p")       // => "3 apples at 20p"
format-to-string("%s and %=", "a", "a")             // => "a and \"a\""
format-to-string("%x %b", 255, 5)                   // => "ff 101"
format-to-string("%=", list(1, "two", 'c', #"d"))   // => "#(1, \"two\", 'c', #\"d\")"
```

A number after the per cent sign is the minimum width. If a minus sign precedes it, the text is aligned to the left of the width.

```dylan
format-to-string("[%5d] [%-5d]", 42, 42)            // => "[   42] [42   ]"
format-to-string("[%6s] [%-6s]", "ab", "ab")        // => "[    ab] [ab    ]"
```

It is an error if there are too few arguments, if a directive is not one of these, or if `%d` is given a value that is not a number:

```dylan
format-to-string("%d", "three")                     // error: "three" is not an instance of <number>
```

No directive sets the number of digits of a float. Round it first:

```dylan
define function pounds (x) => (text :: <string>)
  let (whole, pence) = floor/(round(x * 100), 100);
  format-to-string("%d.%s", whole, integer-to-string(pence, size: 2))
end function;

pounds(3.14159)                                     // => "3.14"
pounds(2)                                           // => "2.00"
```

## print

`print(X, STREAM)` writes an object as `%=` does. `print-to-string(X)` returns it as a string. With `escape?: #f` strings and characters are written without quotes. `length:` is the maximum number of elements of a collection to write, and `level:` is the maximum depth of nested collections.

```dylan
print-to-string("a")                                // => "\"a\""
print-to-string(#(1, 2, 3, 4, 5), length: 3)        // => "#(1, 2, 3, ...)"
```

## How your own objects are written

Define a method on `print-object`. `%=`, `%s` and `print` all use it, and so does the listener of `!DylanIDE`.

```dylan
define class <point> (<object>)
  slot x = 0, init-keyword: x:;
  slot y = 0, init-keyword: y:;
end class;

format-to-string("%=", #(1))                        // => "#(1)"

define method print-object (p :: <point>, stream) => ()
  format(stream, "{%d, %d}", p.x, p.y)
end method;

format-to-string("%=", make(<point>, x: 3))         // => "{3, 0}"
list(make(<point>), make(<point>, y: 1))            // => #({0, 0}, {0, 1})
```

Without such a method, an object is written with its class and its identifying number, as in `{<point> 1}`.
