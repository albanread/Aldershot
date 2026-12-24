# Syntax

Tcl has very little syntax. A script is a sequence of commands. Each command is a list of words, and the first word names the command to run. Everything else in the language, including loops, procedures and conditions, is a command that follows these rules. This chapter states the rules in full.

## Scripts and commands

A script is text. Tcl reads it one command at a time, and runs each command before it reads the next.

- A newline or a semicolon (`;`) ends a command, unless it is inside braces, inside double quotes, or follows a backslash.
- The words of a command are separated by spaces or tabs. Several spaces count as one.
- The first word is the command's name. The other words are its arguments.
- Tcl passes the arguments to the command as strings. Each command decides for itself what its arguments mean.

```tcl
set greeting "Hello"
puts $greeting; puts "again"
```

The first line runs the command `set` with two arguments, `greeting` and `Hello`. The second line contains two commands, separated by `;`.

Because each command interprets its own arguments, `if`, `while` and `proc` are ordinary commands. They take scripts and expressions as arguments and evaluate them when they choose.

## Words

Tcl splits a command into words before it runs the command. A word is one of these:

| Form | Example | What Tcl does |
|---|---|---|
| A bare word | `abc`, `$x`, `[f]` | Performs substitutions inside it. The word ends at the next space, tab, newline or semicolon. |
| A quoted word | `"a $x b"` | Performs substitutions inside it. Spaces, tabs, newlines and semicolons inside it are ordinary characters. |
| A braced word | `{a $x b}` | Performs no substitution at all. The text between the outer braces is the word, exactly. |
| An expanded word | `{*}$list` | Substitutes the rest of the word, then splits the result as a list and makes each element a separate word. |

A double quote is special only at the start of a word. In `a"b` the quote is an ordinary character. A word that starts with a double quote must end with the matching double quote, followed by a space, a tab, the end of the command or a closing bracket. Otherwise Tcl reports the error `extra characters after close-quote`.

A brace is special only at the start of a word. Braces nest, so the word ends at the brace that matches the first one. A backslash before a brace prevents it from being counted, but the backslash stays in the word. A braced word must also be followed by white space or the end of the command, or Tcl reports the error `extra characters after close-brace`.

```tcl
set a {one {two three} four}   ;# one word: one {two three} four
set b "sum is [expr {1 + 2}]"  ;# one word: sum is 3
```

## Substitution

Tcl performs three kinds of substitution in bare and quoted words. Each is done once, from left to right. The result of a substitution is never scanned again, so a value that contains `$` or `[` is not substituted a second time.

### Variable substitution

A `$` followed by a name is replaced by the value of the variable with that name.

| Form | Meaning |
|---|---|
| `$name` | The scalar variable `name`. The name is the longest run of letters, digits, underscores and namespace separators (`::`). |
| `$name(index)` | The element `index` of the array `name`. Tcl performs substitutions inside `index`. |
| `${name}` | The variable whose name is everything between the braces. The name may contain any character except `}`. |

A `$` that is not followed by a valid name is an ordinary character. Reading a variable that does not exist is an error: `can't read "name": no such variable`.

```tcl
set n 3
puts "$n items"          ;# 3 items
puts "${n}rd"            ;# 3rd
set colour(sky) blue
puts $colour(sky)        ;# blue
```

On ROSLIN, RISC OS system variables have a `$` in their names, such as `Obey$Dir`. In a script, write such a name in braces or put a backslash before the `$`: `{Obey$Dir}` or `Obey\$Dir`. At the interactive prompt the shell has its own rule for these names. See [The shell](../riscos/01-the-shell.md#dollar-signs-in-a-command-line).

### Command substitution

Text between square brackets is a script. Tcl runs it and replaces the brackets and their contents with its result.

```tcl
set len [string length "hello"]    ;# 5
puts "Today is [clock format [clock seconds] -format %A]"
```

The script inside the brackets may contain several commands. The result is the result of the last one. Brackets nest, and the script may contain any of the other syntax.

### Backslash substitution

A backslash followed by certain characters is replaced by one character.

| Sequence | Replaced by |
|---|---|
| `\a` | Bell, U+0007 |
| `\b` | Backspace, U+0008 |
| `\f` | Form feed, U+000C |
| `\n` | Newline, U+000A |
| `\r` | Carriage return, U+000D |
| `\t` | Tab, U+0009 |
| `\v` | Vertical tab, U+000B |
| `\ooo` | The character whose code is the octal number `ooo`: one to three octal digits, at most `\377` |
| `\xhh` | The character whose code is the hexadecimal number `hh`: one or two hexadecimal digits |
| `\uhhhh` | The Unicode character `hhhh`: one to four hexadecimal digits |
| `\Uhhhhhhhh` | The Unicode character `hhhhhhhh`: one to eight hexadecimal digits, at most `10FFFF` |
| `\` and a newline | A single space. The newline and any spaces or tabs after it are removed. This joins two lines into one command. |
| `\` and any other character | That character. `\$` gives `$`, `\[` gives `[`, `\\` gives `\`. |

Backslash substitution happens in bare and quoted words. Inside braces only the backslash-newline sequence is replaced. Other backslashes are left unchanged, which matters when the braced text is later evaluated as a script.

```tcl
puts "Tab\there"
puts "Price: \$5"
set long "one two \
          three"            ;# one two three
```

## Comments

A `#` at the place where Tcl expects the first word of a command starts a comment. The comment runs to the end of the line. A backslash at the end of a comment line continues the comment on the next line.

```tcl
# This is a comment.
set x 1   ;# A comment after a command needs the semicolon.
```

A `#` anywhere else is an ordinary character. Inside a braced body, a comment's braces still count when Tcl looks for the end of the body. A comment that contains an unmatched brace can therefore break the body around it.

## Argument expansion

A word that starts with `{*}` and is followed by a non-blank character is an expanded word. Tcl substitutes the rest of the word as usual, then parses the result as a list. Each element of the list becomes a separate argument.

```tcl
set opts {-nocase -all}
regexp {*}$opts {o} "Foo Bar"     ;# same as: regexp -nocase -all o "Foo Bar"
file delete {*}[glob *.tmp]
```

An empty list expands to no arguments at all.

## The order of evaluation

When Tcl runs a command it performs these steps:

1. It splits the command into words, using the rules for bare, quoted, braced and expanded words.
2. It performs substitutions in each bare or quoted word, from left to right. Each word is substituted completely before the next.
3. It expands the words marked with `{*}`.
4. It finds the command named by the first word. If no command has that name, it calls the command `unknown` with the words as arguments. See [unknown](../library/11-introspection.md#unknown).
5. It calls the command with the words. The command's result becomes the result of the command.

```mermaid
flowchart LR
    A["Script text"] --> B["Split into words"]
    B --> C["Substitute variables, commands, backslashes"]
    C --> D["Expand {*} words"]
    D --> E["Look up the first word"]
    E -->|"found"| F["Run the command"]
    E -->|"not found"| G["Call unknown"]
    F --> H["Result"]
    G --> H
```

On ROSLIN, `unknown` first tries the word as a RISC OS `*` command. See [The shell](../riscos/01-the-shell.md).

## Results and return codes

Every command returns a result, which is a string, and a return code. The return codes are these:

| Code | Name | Meaning |
|---|---|---|
| 0 | `ok` | The command completed normally. |
| 1 | `error` | The command failed. The result is the error message. |
| 2 | `return` | A procedure is to return. Set by [return](06-procedures.md#return). |
| 3 | `break` | A loop is to stop. Set by [break](05-control-flow.md#break). |
| 4 | `continue` | A loop is to start its next pass. Set by [continue](05-control-flow.md#continue). |

A script stops at the first command whose code is not 0. The code passes up to the command that ran the script, which decides what to do with it. A loop catches `break` and `continue`. A procedure catches `return`. [catch](09-errors.md#catch) and [try](09-errors.md#try) catch any code. A program may use other integers as its own codes.

## Why braces matter

Braces delay substitution. A command that takes a script or an expression, such as `if`, `while`, `proc` or `expr`, usually receives it in braces, so that the command itself decides when to substitute.

```tcl
set i 0
while {$i < 3} {        ;# braces: $i is read on every pass
    incr i
}
```

Without braces, `$i` would be replaced once, before `while` started, and the condition would never change. Braces around expressions also let Tcl compile them, which makes them faster. See [expr](04-expressions.md#expr).

## See also

- [Values and types](02-values.md)
- [Variables](03-variables.md)
- [Expressions](04-expressions.md)
- [The shell](../riscos/01-the-shell.md), for how the interactive prompt treats `*` commands and `$` in RISC OS names.
