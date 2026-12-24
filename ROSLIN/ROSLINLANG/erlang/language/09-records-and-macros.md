# Records and the preprocessor

Records give names to the elements of a tuple. The preprocessor, which runs before the compiler, defines macros, includes header files and compiles parts of a module only when asked. This chapter describes both, and OTP 29's native records.

## Records

A record is declared with its name and fields:

```erlang
-record(person, {name, age = 0, email = undefined :: string() | undefined}).
```

Each field can have a default value, used when a record is created without it, and a type. A field with no default is `undefined`.

### Making and reading records

```erlang
P = #person{name = "Ada", age = 36},      % {person,"Ada",36,undefined}
P#person.name,                             % "Ada"
P2 = P#person{age = 37},                   % a new record with age changed
#person{name = Name} = P,                  % matching; Name = "Ada"
is_record(P, person).                      % true
```

`#person.age` alone is the field's position in the tuple, 3. `#person{}` creates a record with every field at its default. `#person{_ = x}` sets every field not named to `x`.

A record is a tuple whose first element is the record's name. A record exists only at compile time, and the code sees the tuple. A record must therefore be defined in every module that uses it, usually by putting the definition in a header file that each module includes.

In the shell, `rr(Module)` reads a module's records so that the shell can show and create them.

### Records in guards and patterns

```erlang
adult(#person{age = A}) when A >= 18 -> true;
adult(#person{}) -> false.

name_of(P) when is_record(P, person) -> P#person.name.
```

## Native records

OTP 29 adds **native records**, records that are a separate data type instead of a tuple. They are declared with `#` before the name:

```erlang
-record #point{x = 0, y = 0}.
```

Their fields are accessed with the same syntax as a tuple record's, and are private to the declaring module unless the record is exported. Native records are experimental in OTP 29, and their behaviour may change in OTP 30. This manual uses tuple records everywhere else.

## Macros

`-define` defines a macro, and `?NAME` uses it:

```erlang
-define(TIMEOUT, 5000).
-define(SQUARE(X), ((X) * (X))).

wait() -> receive after ?TIMEOUT -> ok end.
area(S) -> ?SQUARE(S).
```

A macro's body is a sequence of tokens, substituted for `?NAME` before compiling. Put parentheses round a macro's arguments and body, as above, so that `?SQUARE(A + 1)` expands to `(A + 1) * (A + 1)`.

`??Arg` inside a macro expands to the text of an argument as a string:

```erlang
-define(SHOW(E), io:format("~s = ~p~n", [??E, E])).
?SHOW(6 * 7).                % prints 6 * 7 = 42
```

`-undef(NAME).` removes a macro.

### Predefined macros

| Macro | Value |
|---|---|
| `?MODULE` | The module's name, an atom |
| `?MODULE_STRING` | The module's name, a string |
| `?FILE` | The source file's name |
| `?LINE` | The current line's number |
| `?FUNCTION_NAME`, `?FUNCTION_ARITY` | The current function's name and arity |
| `?MACHINE` | `'BEAM'` |
| `?OTP_RELEASE` | The OTP release as an integer, 29 |
| `?FEATURE_AVAILABLE(F)`, `?FEATURE_ENABLED(F)` | Whether a language feature is known, and enabled |

## Include files

```erlang
-include("notes.hrl").
-include_lib("kernel/include/file.hrl").
```

`-include` reads a file relative to the source file's directory, then the directories named by `-I` to `erlc` or the `{i, Dir}` option. `-include_lib` takes a path whose first part is an application's name, and finds it in that application's directory. This is how a module reads the records of OTP, such as `#file_info{}` from `kernel`.

## Conditional compilation

```erlang
-ifdef(TEST).
-include_lib("eunit/include/eunit.hrl").
-endif.

-if(?OTP_RELEASE >= 29).
new_way() -> ok.
-else.
new_way() -> old_way().
-endif.
```

| Attribute | Compiles what follows |
|---|---|
| `-ifdef(M).` | If the macro `M` is defined |
| `-ifndef(M).` | If it is not |
| `-if(Expr).` | If the expression, of literals and macros, is true |
| `-elif(Expr).` | Else, if this one is true |
| `-else.` | Else |
| `-endif.` | Ends the part |

Define a macro for one compilation with `erlc -DTEST` or `c(Mod, [{d, 'TEST'}])`.

`-error("text").` and `-warning("text").` stop compiling, or warn, when the preprocessor reaches them.

## See also

- [Data types](02-data-types.md#records)
- [Types and specifications](10-types-and-specs.md)
