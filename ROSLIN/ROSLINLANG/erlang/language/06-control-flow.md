# Control flow

Erlang chooses between paths with pattern matching. Besides the clauses of a function, it has four expressions that choose: `case`, `if`, `maybe` and `receive`. This chapter describes each. Exceptions, and `try`, are described in [Errors and exceptions](08-errors-and-exceptions.md).

## case

```erlang
case Expression of
    Pattern1 [when Guard1] -> Body1;
    Pattern2 [when Guard2] -> Body2;
    ...
end
```

`case` evaluates the expression and matches its value against each pattern in turn. The first clause whose pattern matches, and whose guard is true, is chosen, and the value of its body is the value of the `case`. If no clause matches, the error `{case_clause, Value}` is raised.

```erlang
case file:read_file(Path) of
    {ok, Bin} -> byte_size(Bin);
    {error, enoent} -> 0;
    {error, Why} -> error({cannot_read, Path, Why})
end
```

A last clause `_ -> ...` catches every other value. Omit it where any other value would be a mistake, because the `case_clause` error then reports the value.

## if

```erlang
if
    Guard1 -> Body1;
    Guard2 -> Body2;
    ...
end
```

`if` tries its guards in order and runs the body of the first that is true. It has no expression to match. Each clause is a guard alone, with the limits of [guards](03-pattern-matching.md#guards). If no guard is true, the error `if_clause` is raised, so the last guard is often `true`:

```erlang
grade(Mark) ->
    if
        Mark >= 70 -> first;
        Mark >= 60 -> upper_second;
        Mark >= 50 -> lower_second;
        true -> other
    end.
```

Because a guard cannot call one of your own functions, `case` with a boolean is the usual choice when the test needs one:

```erlang
case is_valid(X) of
    true -> use(X);
    false -> skip
end
```

## maybe

`maybe` runs a sequence of steps, each of which may fail, and stops at the first failure. A step written `Pattern ?= Expression` succeeds if the value matches the pattern. Otherwise the value of the whole `maybe` is the value that did not match:

```erlang
read_setting(File, Key) ->
    maybe
        {ok, Bin} ?= file:read_file(File),
        {ok, Map} ?= decode(Bin),
        {ok, Value} ?= find(Key, Map),
        {ok, Value}
    end.
```

If `file:read_file/1` returns `{error, enoent}`, so does `read_setting/2`, and the later steps are not run. Ordinary expressions, and ordinary matches with `=`, can appear between the steps.

An `else` part handles the values that did not match, as a `case` would:

```erlang
maybe
    {ok, A} ?= parse(Text),
    true ?= A > 0,
    {ok, A}
else
    false -> {error, not_positive};
    {error, Why} -> {error, Why}
end
```

If no `else` clause matches, the error `{else_clause, Value}` is raised.

`maybe` is part of the language from OTP 27 onwards, with no `-feature` attribute needed. Its words `maybe` and `else` are reserved, so an atom of those names must be quoted, as `'maybe'`.

## receive

```erlang
receive
    Pattern1 [when Guard1] -> Body1;
    ...
after
    Timeout -> TimeoutBody
end
```

`receive` takes a message from the process's mailbox. It looks at the messages in the order they arrived, and takes the first that matches any of its patterns. Messages that match none are left in the mailbox for later. If no message matches, the process waits until one arrives.

```erlang
receive
    {From, {add, A, B}} -> From ! {self(), A + B};
    stop -> ok
after 5000 ->
    timeout
end
```

`after` specifies a time in milliseconds. If no matching message has arrived by then, the `after` body runs. `after 0` looks at the mailbox and does not wait, and `after infinity` waits for ever, as omitting `after` does.

A `receive` with only an `after` part is a pause:

```erlang
sleep(Ms) -> receive after Ms -> ok end.
```

[Processes](07-processes.md#receiving-messages) describes mailboxes and selective receive in more detail.

## Blocks

`begin ... end` groups expressions where one is allowed. Its value is that of the last expression.

## Loops

Erlang has no `for` or `while`. A loop is a recursive function, a comprehension, or a function from the `lists` module:

```erlang
%% Print each line with its number
number_lines(Lines) ->
    lists:foreach(fun({N, L}) -> io:format("~4B ~s~n", [N, L]) end,
                  lists:enumerate(Lines)).

%% Count down
countdown(0) -> io:format("go~n");
countdown(N) -> io:format("~p~n", [N]), countdown(N - 1).
```

## See also

- [Pattern matching](03-pattern-matching.md)
- [Errors and exceptions](08-errors-and-exceptions.md)
- [Processes](07-processes.md)
