# Conditional compilation and pragmas

Before the compiler divides a file into tokens, a preprocessor reads it for directives that start with `%`. The directives keep or remove parts of the text, so one source can contain code for several systems. Pragmas, written between `<*` and `*>`, give the compiler other directions. This chapter describes both.

## Directives

The directives are `%IF`, `%ELSIF`, `%ELSE` and `%END`:

```
%IF expression %THEN
  text kept when the expression is true
%ELSIF expression %THEN
  text kept when this expression is true and no earlier one was
%ELSE
  text kept when no expression was true
%END
```

The `%ELSIF` and `%ELSE` parts are optional, and `%IF` blocks may nest. The text of a removed part is replaced by spaces, and its line breaks are kept, so the line numbers in error messages still match the file.

Directives may appear anywhere outside comments and strings: between declarations, inside a parameter list, or inside a statement. A `%` inside a comment, a string or a pragma is not a directive.

```modula2
MODULE Where;
FROM STextIO IMPORT WriteString, WriteLn;
BEGIN
%IF RISCOS %THEN
  WriteString("Running on RISC OS")
%ELSE
  WriteString("Running somewhere else")
%END;
  WriteLn
END Where.
```

### %IF

```
%IF expression %THEN
```

Starts a conditional part. The text after it is kept when the expression is true and the enclosing part, if any, is kept.

### %ELSIF

```
%ELSIF expression %THEN
```

Starts an alternative part, kept when its expression is true and no earlier part of the same `%IF` was kept.

### %ELSE

```
%ELSE
```

Starts the last part, kept when no earlier part of the same `%IF` was kept.

### %END

```
%END
```

Ends the innermost `%IF`.

### %THEN

```
%THEN
```

Ends the expression of `%IF` or `%ELSIF`.

### %AND, %OR and %NOT

```
expression %AND expression
expression %OR expression
%NOT expression
```

These are the logical operators of directive expressions. `%NOT` binds most tightly, then `%AND`, then `%OR`. Parentheses group.

### Directive expressions

A directive expression is built from:

- A name. It is true if the name is defined with a value other than `FALSE`, `0` or nothing. A name that is not defined is false.
- A comparison `name = value` or `name # value`, which compares the name's value as text with a name, a number or a quoted string.
- `%AND`, `%OR`, `%NOT` and parentheses.

```modula2
%IF RISCOS %AND %NOT IA32 %THEN ... %END
%IF WordSize = 64 %THEN ... %END
```

### Predefined names

These names are defined for every compilation on ROSLIN.

| Name | Value |
|---|---|
| `RISCOS` | `true` |
| `BOX` | `true` |
| `AMD64` | `true` |
| `Bits64` | `true` |
| `WordSize` | `64` |
| `WINDOWS`, `Windows` | `true` |
| `UNICODE` | `true` |
| `PROTECT` | `true` |
| `ALIGN8` | `true` |
| `IA32` | `false` |
| `Bits32` | `false` |
| `UNIX` | `false` |
| `MAC` | `false` |
| `DLL` | `false` |
| `InlineFpp` | `false` |

The compiler's base environment is the one it uses for 64-bit Windows, and the names `BOX` and `RISCOS` are added to it. `WINDOWS` and `AMD64` are therefore true on ROSLIN even on an `aarch64` machine. Test `RISCOS` to tell ROSLIN and BOX from other systems, and do not rely on `WINDOWS` or `AMD64`.

### Defining names in a file

The pragma `<*/VERSION:name,name*>` defines each listed name as true for the rest of the file. `VALIDVERSION:` and `VALIDVER:` are other spellings.

```modula2
<*/VERSION:Debug*>
...
%IF Debug %THEN WriteString("debugging"); WriteLn %END
```

### Directive errors

| Message | Cause |
|---|---|
| `unterminated %IF directive (missing %END)` | The file ends inside a `%IF` |
| `unterminated %IF expression (missing %THEN)` | An expression with no `%THEN` |
| `%ELSIF outside of %IF` | `%ELSIF` with no open `%IF` |
| `%ELSE outside of %IF` | `%ELSE` with no open `%IF` |
| `%END outside of %IF` | `%END` with no open `%IF` |
| `unknown directive %NAME` | A `%` followed by a word that is not a directive |
| `unexpected %NAME in %IF expression` | A directive word other than `%AND`, `%OR`, `%NOT` or `%THEN` in an expression |

They are reported as `<file>:0: error: preprocess: ...`.

## Pragmas

A pragma is text between `<*` and `*>`. Pragmas may appear before a module heading, after it, between declarations and between statements. The compiler warns about a pragma it does not recognise, with `unknown pragma: <*text*>`. However, a warning is shown only when the compilation also has an error.

The compiler recognises pragmas that begin with these words.

| Pragma | Effect on ROSLIN |
|---|---|
| `<*/VERSION:...*>` | Defines names for directives, as above |
| `<*INLINE*>` | Accepted |
| `<*NOOPTIMIZE*>` | Accepted |
| `<*NOCHECKS*>` | Accepted |
| `<*PROCATTR ...*>`, `<*RESOURCE ...*>`, `<*CALLS ...*>`, `<*GCPOLL*>`, `<*PINNED*>` | Accepted |
| `<*GUI*>` | Accepted, but applies to Windows programs only |
| `<*cocoa ...*>`, `<*selector ...*>` | Accepted, but apply to macOS programs only |
| `<*IF ...*>`, `<*ELSIF ...*>`, `<*ELSE*>`, `<*END*>` | Accepted |

This manual does not describe further effects of the accepted pragmas on ROSLIN. Use directives, not `<*IF*>`, for conditional compilation.

## See also

- [Lexical elements](01-lexical-elements.md)
- [Modules](08-modules.md)
