# Errors and exceptions

An exception stops the normal path of evaluation. Erlang has three classes of exception, and two ways to catch them, `try` and `catch`. This chapter describes them, the reasons the emulator gives for its own errors, and stack traces. It also describes the Erlang habit of letting a process fail, rather than catching every error where it happens.

## The three classes

| Class | Raised by | Meant for |
|---|---|---|
| `error` | `error(Reason)`, and the emulator's own errors | Mistakes: a match that fails, a bad argument, a missing function |
| `exit` | `exit(Reason)` | Ending the process on purpose |
| `throw` | `throw(Value)` | A non-local return from deep inside a computation, which the caller is expected to catch |

An exception that is not caught ends the process. Its exit reason is:

- for `error`, `{Reason, StackTrace}`;
- for `exit`, the reason itself;
- for `throw`, `{{nocatch, Value}, StackTrace}`.

## try

```erlang
try Expressions of
    Pattern1 [when Guard1] -> Body1;
    ...
catch
    Class1:Reason1[:Stack1] [when Guard] -> Handler1;
    ...
after
    AfterBody
end
```

`try` evaluates the expressions. If they return a value, it is matched against the `of` clauses, as in `case`. With no `of` part, the value is the value of the `try`. If they raise an exception, it is matched against the `catch` clauses. The `after` part always runs last, and its value is ignored. It is the place to close a file or free a resource.

```erlang
safe_divide(A, B) ->
    try A / B of
        Q -> {ok, Q}
    catch
        error:badarith -> {error, divide_by_zero}
    end.
```

A `catch` pattern without a class, `Reason ->`, catches only `throw`. `_:_` catches every class. The third part, `:Stack`, binds the stack trace:

```erlang
try risky()
catch
    Class:Reason:Stack ->
        logger:error("~p:~p~n~p", [Class, Reason, Stack]),
        {error, Reason}
end
```

An exception raised in an `of` clause's body, or in a handler, is not caught by the same `try`.

```erlang
with_file(Path, Fun) ->
    {ok, Fd} = file:open(Path, [read, binary]),
    try Fun(Fd)
    after
        file:close(Fd)
    end.
```

### Raising an exception again

`erlang:raise(Class, Reason, Stack)` raises an exception of any class with a given stack trace, for a handler that examines an exception and passes it on.

## catch

`catch Expression` returns the value of the expression, or, if it raises an exception, a term that describes it:

| Exception | Value of `catch` |
|---|---|
| `throw(V)` | `V` |
| `exit(R)` | `{'EXIT', R}` |
| `error(R)` | `{'EXIT', {R, Stack}}` |

`catch` is older than `try`, and cannot distinguish a thrown `{'EXIT', ...}` from a real exit. It is deprecated, and the compiler of OTP 29 warns about each use unless the module contains `-compile(nowarn_deprecated_catch).` Use `try` in new code.

## The emulator's errors

| Reason | Raised when |
|---|---|
| `badarg` | A built-in function is given an argument of the wrong type or value |
| `badarith` | An arithmetic operator is given a non-number, or divides by zero |
| `{badmatch, V}` | A match with `=` fails; `V` is the value |
| `function_clause` | No clause of a function matches its arguments |
| `{case_clause, V}` | No clause of a `case` matches |
| `if_clause` | No guard of an `if` is true |
| `{try_clause, V}` | No `of` clause of a `try` matches |
| `{else_clause, V}` | No `else` clause of a `maybe` matches |
| `undef` | A function called does not exist, or is not exported, or its module cannot be loaded |
| `{badfun, F}` | Something that is not a fun is called as one |
| `{badarity, {F, Args}}` | A fun is called with the wrong number of arguments |
| `{badmap, V}` | A map operation is given a non-map |
| `{badkey, K}` | A map has no key `K`, for `:=` or `maps:get/2` |
| `{badrecord, V}` | A record operation is given the wrong record |
| `timeout_value` | An `after` time is not a non-negative integer or `infinity` |
| `noproc` | A process to link to, or call, does not exist |
| `system_limit` | A limit of the emulator is reached: atoms, processes, ports |
| `{nocatch, V}` | A thrown value is not caught |

[Error messages](../appendix/01-error-messages.md) shows how the shell and the logger print these.

### Extended error information

Many built-in functions report which argument was wrong and why. The shell prints this information:

```
1> atom_to_list(42).
** exception error: bad argument
     in function  atom_to_list/1
        called as atom_to_list(42)
        *** argument 1: not an atom
```

A program can read the same from the stack trace's `error_info`, through `erl_error:format_exception/3`.

## Stack traces

A stack trace is a list of the calls that were in progress, the most recent first. Each entry is `{Module, Function, ArityOrArgs, Location}`, where `Location` contains `{file, File}` and `{line, Line}`. Tail calls leave no entry, so a stack trace can skip steps.

## Let it fail

Erlang programs often do not catch errors where they occur. A process that meets a case it was not written for fails, with a reason that describes what went wrong, and a supervisor starts it again in a known state. Code then deals only with the cases it expects:

```erlang
%% The usual Erlang way: a missing file is an error that stops this process.
{ok, Bin} = file:read_file(Path)
```

Catch an error where the program can do something sensible about it, such as an expected `{error, enoent}` from a file a user named. Leave the unexpected to the supervisor. ROSLIN's service manager applies the same idea to whole programs, so a service that fails is started again, as [Writing a service](../riscos/04-writing-a-service.md) describes.

## See also

- [Processes](07-processes.md#links), for exit signals
- [OTP behaviours](../library/09-otp-behaviours.md#supervisor)
- [Error messages](../appendix/01-error-messages.md)
