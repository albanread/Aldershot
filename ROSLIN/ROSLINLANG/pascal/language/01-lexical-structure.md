# Lexical structure

Upper and lower case letters are equivalent in names and reserved words, so `Writeln`, `writeln` and `WRITELN` are the same name. Spaces and line ends separate words, and there may be any number of them.

## Names

A name begins with a letter or `_`, and continues with letters, digits and `_`. It can be of any length, and every character is significant.

These words are reserved and cannot be names:

```
and array asm begin case const div do downto else end external file for
forward function goto if implementation in inline interface label mod nil
not of or packed procedure program record repeat set shl shr string then
to type unit until uses var while with xor
```

`Integer`, `Write` and the other [names of the library](../appendix/05-names.md) are not reserved. A program may declare them for another purpose, and then cannot use the library's.

`absolute` and `assembler` each have a special meaning in one place, and are ordinary names elsewhere.

## Numbers

| Written | Is |
|---|---|
| `123` | a whole number |
| `$1F` | a whole number in hexadecimal |
| `1.5`, `2E10`, `2.5E-3` | a real number. There must be a digit on each side of the point |

```pascal
$FF                     { => 255 }
2.5E-3:0:4              { => 0.0025 }
$FFFFFFFF               { => -1 }
5000000000              { => 5000000000 }
```

A hexadecimal number of up to eight digits has 32 bits, so `$FFFFFFFF` is -1. With more digits it has 64.

## Strings and characters

A string is written between single quotes, on one line. A quote inside it is written twice. A string of one character is also a character.

`#` followed by a number is the character with that code. It is written outside the quotes, with no space between them. `^` followed by a letter is a control character, so `^G` is `#7`.

```pascal
'It''s here'                { => It's here }
'A'#66#$43'D'               { => ABCD }
Length('one'#13#10'two')    { => 8 }
Ord(^G)                     { => 7 }
```

A character occupies one byte, and the codes from 128 are RISC OS's Latin 1 alphabet.

## Comments

A comment is between `{` and `}`, or between `(*` and `*)`. Comments do not nest. The first closing sign of either kind ends a comment, so `{ ... *)` is a complete comment.

```pascal
program Comments;
{ a comment }
(* another,
   on two lines *)
begin
  Writeln('a' { in the middle } , 'b')
end.
```

```text
ab
```

A comment that begins with `$` is a [directive](10-directives.md). There must be no space before the `$`.

## Other signs

`(.` and `.)` may be written for `[` and `]`.
