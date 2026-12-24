# Program text

This chapter describes how a BBC BASIC program is written: its lines and line numbers, its statements, keywords and names, how BASIC turns the text into tokens, and the two forms in which a program is kept in a file.

## Lines and line numbers

A program is a list of lines. Each line has a line number, from 0 to 65279, and the lines are kept in order of their numbers. A line contains one or more statements separated by colons (`:`).

```basic
10 REM Count to three
20 FOR i% = 1 TO 3 : PRINT i% : NEXT
30 END
```

Line numbers are labels as well as an order. `GOTO`, `GOSUB`, `RESTORE`, `ON ... GOTO` and `ON ... GOSUB` name lines by number, and `ERL` returns the number of the line where the last error happened.

You do not have to write line numbers. When BASIC loads a text program in which some lines have no number, it numbers every line afresh, so that the first line becomes 10, the next 11, and so on in single steps. It then corrects every line number written after `GOTO` and the other keywords above, so that each still names the same line, and prints `Program renumbered`. A number that names no line is reported as `Failed with N on line L` and is left unchanged. A blank line counts as a line.

When every line has a number, BASIC keeps the numbers. A later line with the same number as an earlier one replaces it, and a line that consists only of a number deletes the line with that number, just as at the prompt.

### Statements

A statement starts with a keyword, such as `PRINT` or `FOR`, or is an assignment such as `x = 1`. Colons separate statements on a line. A statement may be empty, so a line may begin or end with a colon, and two colons may follow each other.

Some statements use the rest of the line:

- `REM` makes the rest of the line a comment, colons included.
- `DATA` holds items up to the end of the line, and a colon is part of an item.
- `ON ERROR` takes the rest of its line as the statements to run when an error happens.
- A single-line `IF` takes the rest of its line as its `THEN` and `ELSE` parts.
- A `*` command, a line whose first character is `*`, passes the rest of the line to the operating system.

`DEF` must be the first statement on its line for BASIC to find the routine it defines. `DATA` must be the first statement on its line for `READ` to find it. Spaces before either are allowed.

### The length of a line

A line can contain at most 251 bytes once it is tokenised. Because a keyword shrinks to one or two bytes, a line of text can be longer than this. If a line is longer, BASIC stops loading the program with the error `Line too long`.

## Keywords

A keyword is a word of the language, such as `PRINT`, `FOR` or `SIN`. Keywords are written in capital letters, so `print` is a variable name, not a keyword. [Keywords and tokens](../appendix/02-keywords-and-tokens.md) lists every keyword.

### Abbreviations

You may abbreviate a keyword to its first letters followed by a full stop. `P.` is `PRINT`, `F.` is `FOR` and `REP.` is `REPEAT`. BASIC tries the keywords in the order of its table and takes the first one that matches the abbreviation, so the shortest abbreviation of each keyword is fixed. The keyword table in [keywords and tokens](../appendix/02-keywords-and-tokens.md#the-keyword-table) gives each one.

```basic
10 F. i%=1 TO 3:P. i%:N.
```

`LIST` always shows the keywords in full.

### Keywords inside names

Most keywords are recognised wherever they appear, even at the start of a longer word. A variable therefore cannot be called `TOTAL` or `PRINTER`, because BASIC reads `TO` followed by `TAL`, and `PRINT` followed by `ER`. Use lower case, or a name that does not start with a keyword, such as `total` or `Sum`.

A few keywords are recognised only when the next character cannot be part of a name. These are called conditional keywords. They are `TRUE`, `FALSE`, `PI`, `TIME`, `PAGE`, `PTR`, `LOMEM`, `HIMEM`, `END`, `ENDPROC`, `ENDIF`, `ENDWHILE`, `ENDCASE`, `ERR`, `ERL`, `EOF`, `EXT`, `BGET`, `BPUT`, `CLOSE`, `COUNT`, `POS`, `VPOS`, `RND`, `CLS`, `CLG`, `CLEAR`, `RUN`, `STOP`, `RETURN`, `REPORT`, `WAIT`, and the commands `NEW`, `OLD`, `HELP`, `LVAR` and `TWIN`. For example, `TIMER` and `ENDING` are names, while `TIME` and `END` are keywords.

### Names that are not keywords

Some words look like keywords but are a keyword followed by something more. BASIC reads them as their parts:

| Word | Read as |
|---|---|
| `TOP` | `TO` followed by `P` |
| `TIME$` | `TIME` followed by `$` |
| `REPORT$` | `REPORT` followed by `$` |
| `SUMLEN` | `SUM` followed by `LEN` |
| `LISTO` | `LIST` followed by `O` |
| `TEXTSAVEO` | `TEXTSAVE` followed by `O` |
| `BY` in `MOVE BY` and the like | The letters `B` and `Y` |

## Names

A name starts with a letter, `_` or `` ` `` and continues with letters, digits, `_` and `` ` ``. Every character counts, and upper and lower case differ, so `count`, `Count` and `COUNT` are three different names (the last one starts with the keyword `COUNT`). A name may end with `%` for an integer or `$` for a string, with nothing in between. [Variables](03-variables.md) describes the kinds of variable.

`PROC` and `FN` are followed immediately by the name of a procedure or function, with no space, as in `PROCdraw` and `FNarea(2)`.

## Spaces

Spaces may appear between the parts of a statement, where they are ignored. A space is needed only where two parts would otherwise run together, such as a name followed by a keyword: `IF a THEN` needs the space after `a`, because `aTHEN` is a name.

A space must not appear inside a part, because it splits a keyword (`PR INT`), a name and its suffix (`A %`), a name and the bracket of its subscript (`A (1)`), `PROC` and its name, and an operator of two characters (`< =`).

Only the space character counts as a space. A tab character outside a string makes the statement fail with an error.

## Comments

### REM

```basic
REM text
```

`REM` makes the rest of the line a comment, which BASIC ignores. It may follow other statements on the line. Anything after `REM` is part of the comment, so `REMARK` is a comment too.

The first line of a program is often `REM > name`. `SAVE` with no file name saves the program under that name, and an error inside a library is tagged with the text of the library's first `REM` line.

```basic
10 REM > Clock
20 PRINT TIME$ : REM the date and time
```

See also: [SAVE](../library/01-program-commands.md#save), [LIBRARY](08-libraries.md#library).

## Tokenising

When BASIC stores a line, it replaces each keyword with a token: one byte from &7F to &FF, or two bytes for the newer keywords, which start with &C6, &C7 or &C8. A line number after `GOTO` and the other keywords that take one is stored as a special four-byte form that starts with &8D, so that `RENUMBER` can find it.

Tokenising does not change text inside quotation marks, after `REM` or `DATA`, or in a `*` command.

`ELSE` at the start of a line is stored with a different token from `ELSE` inside a line, because a line that starts with `ELSE` belongs to a multi-line `IF`. [Control flow](06-control-flow.md#if) describes both.

## The two forms of a program file

A program can be kept in a file in two ways.

### Tokenised programs

`SAVE` writes the program exactly as BASIC holds it in memory, with the file type &FFB (`BASIC`). Each line is stored as:

| Bytes | Contents |
|---|---|
| 1 | 13, a carriage return |
| 2 | The line number, high byte first |
| 1 | The length of the line in bytes, including these four |
| any | The tokenised text |

The program ends with the bytes 13 and &FF. A tokenised file loads quickly and is the form in which RISC OS's own BASIC programs are kept. Edit opens such a file as text and saves it in the same form.

### Text programs

A text program is plain text, with one line of the program on each line of the file. `TEXTSAVE` writes one, with line numbers. Any text editor can write one, with or without line numbers. On ROSLIN, a text program has the type &FD1 (`BASICTxt`) or &FFF (`Text`).

When BASIC loads a text program:

- A line ends at a linefeed or a carriage return. A carriage return followed by a linefeed therefore ends a line and then an empty line, which makes BASIC renumber the program. Save text programs with one kind of line ending.
- The last line must end with a line ending.
- Spaces at the start of a line, after its number, are kept, so the program's indentation survives.
- Spaces at the end of a line are removed.

`LOAD`, `CHAIN`, `TEXTLOAD`, `BASICVFP -quit` and a double-click all accept either form.

## See also

- [Values and types](02-values-and-types.md), for how numbers and strings are written.
- [Program commands](../library/01-program-commands.md), for `LIST`, `RENUMBER`, `SAVE` and the other commands that work on program text.
- [Keywords and tokens](../appendix/02-keywords-and-tokens.md), for every keyword and its token.
