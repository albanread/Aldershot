# Lexical structure

This chapter describes how a Dylan program is written: the header of a file, comments, names, and the literal form of each kind of value.

## The header of a file

A Dylan file begins with a header, which consists of lines of the form `Keyword: text` and is ended by a blank line. The program follows the blank line.

```dylan
Module: greeting
Synopsis: Says hello

define function main ()
  format-out("Hello\n");
end function main;
```

```text
Hello
```

`Module:` names the module the file belongs to (see [Libraries and modules](10-libraries-and-modules.md)). Other keywords, such as `Synopsis:` and `Author:`, are for people to read. The blank line matters, because without it the first line of the program that contains a colon is taken as part of the header and is not compiled.

A file may have no header, in which case it is a complete program in one file.

## Comments

`//` starts a comment that continues to the end of the line. `/*` and `*/` enclose a comment that may be several lines long. These comments nest, so one may contain another.

```dylan
3 + /* a comment /* with another in it */ still going */ 4    // => 7
```

## Names

A name may contain letters, digits and any of `! & * < = > | ^ $ % @ _ - + ~ ? /`. It must contain a letter, and may begin with a digit if it goes on so. A minus sign is therefore part of a name, and an operator needs a space on each side: `a-b` is one name, and `a - b` is a subtraction.

Upper and lower case letters are equivalent in a name, so `Area`, `area` and `AREA` name the same thing.

Names follow some conventions, which tell a reader what kind of thing is named. The language does not require them.

| Written | It is | Examples |
|---|---|---|
| `<name>` | a class, or another type | `<integer>`, `<shape>` |
| `$name` | a constant | `$pi`, `$maximum-integer` |
| `*name*` | a variable of a module | `*standard-output*` |
| `name?` | a function that returns true or false | `empty?`, `even?` |
| `name!` | a function that may change its argument | `sort!`, `add!` |
| `name-setter` | the function that `:=` calls for `name` | `element-setter` |

A name that is also a reserved word or an operator can be written with a backslash before it. `\+` is the function that `+` calls, and it can be passed to another function:

```dylan
reduce(\+, 0, #(1, 2, 3, 4))      // => 10
```

## Words of the language

These words cannot be names: `define`, `end`, `handler`, `let`, `local`, `macro`, `otherwise`. The words that begin statements, such as `if`, `for`, `while`, `select`, `case`, `block`, `begin`, `method`, `unless` and `until`, should not be used as names either. The [syntax summary](../appendix/04-syntax-summary.md) lists them all.

## Numbers

```dylan
42                  // => 42
-17                 // => -17
#xFF                // => 255
#b1010              // => 10
#o17                // => 15
3.25                // => 3.25
2.5e3               // => 2500.0
```

An integer may be written in base 16 with `#x`, in base 2 with `#b` and in base 8 with `#o`. A number with a point or an exponent is a float. [Numbers](../library/02-numbers.md) gives their ranges.

## Characters and strings

A character is written between single quotes and a string between double quotes. A backslash begins a character that cannot be typed, or that would end the string.

| Written | Character |
|---|---|
| `\n` | new line |
| `\t` | tab |
| `\r` | carriage return |
| `\0` | the character with code 0 |
| `\\` | a backslash |
| `\"`, `\'` | a quote |
| `\<41>` | the character whose Unicode number is 41 in base 16. From 80 upwards, a string stores it in two or more bytes |

```dylan
'a'                 // => 'a'
"a\tb".size         // => 3
"\<41>\<42>"        // => "AB"
```

Strings written one after another form a single string, so a long string can be written over several lines:

```dylan
"one, "
"two, "
"three"             // => "one, two, three"
```

## Symbols

A symbol is a name used as a value. It is written `#"name"` or `name:`, which are the same symbol. Upper and lower case letters are equivalent in it.

```dylan
#"red" == red:      // => #t
#"Red" == #"red"    // => #t
#"red"              // => #"red"
```

`name:` is the form written before a keyword argument. For example, `make(<point>, x: 3)` passes the symbol `x:` and the value 3.

## True, false, lists and vectors

`#t` is true and `#f` is false. Wherever a program tests a value, only `#f` is false. 0, the empty string and the empty list are all true.

`#(1, 2, 3)` is a list and `#[1, 2, 3]` is a vector. Their elements must also be literals. `#(1 . 2)` is a pair whose tail is not a list. `#()` is the empty list, and `#[]` is the empty vector.

```dylan
#(1, "two", #(3, 4))      // => #(1, "two", #(3, 4))
#[1, 2].size              // => 2
if (0) "true" else "false" end      // => "true"
```

If the elements must be calculated, create a new list or vector with `list(a, b)` or `vector(a, b)`.
