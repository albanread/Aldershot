# Conditions and errors

When something fails, or is worth reporting, the program signals a condition. A condition is an object of a subclass of `<condition>`, and it carries the details. The handlers that the program has set for that class are then called, nearest first. An error is a condition after which a program cannot continue as if nothing had happened.

## Making an error

### error

```
error(MESSAGE, ARGUMENT, ...)
error(CONDITION)
```

Signals an error. If a string is given, the condition is a `<simple-error>`, and the arguments are inserted into the message as [`format-out`](../library/08-format-and-print.md) inserts them. `error` never returns.

```dylan
define function square-root (n)
  if (n < 0) error("%d has no square root", n) end;
  sqrt(n)
end function;

square-root(16)                     // => 4.0
square-root(-4)                     // error: -4 has no square root
```

### Errors of your own

Define a subclass of `<error>`, with slots for the details that a handler may need. A method on `condition-to-string` supplies the message.

```dylan
define class <overdrawn> (<error>)
  constant slot amount :: <integer>, required-init-keyword: amount:;
end class;

define method condition-to-string (e :: <overdrawn>) => (text :: <string>)
  format-to-string("the account is short by %d", e.amount)
end method;

error(make(<overdrawn>, amount: 30))        // error: the account is short by 30
```

## Handling an error

### exception

```
block (NAME)
  BODY
exception (VARIABLE :: CLASS)
  BODY
end block
```

If a condition of the class is signalled while the body is running, the block is left and the body after `exception` is evaluated instead. Its value becomes the value of the block. There may be several `exception` clauses, and the first whose class matches is used.

```dylan more
define function try (f)
  block ()
    f()
  exception (e :: <overdrawn>)
    e.amount
  exception (e :: <error>)
    condition-to-string(e)
  end block
end function;

try(method () 6 * 7 end)                                    // => 42
try(method () error(make(<overdrawn>, amount: 5)) end)      // => 5
try(method () 1 / 0 end)                                    // => "division by zero"
try(method () head(5) end)                                  // => "5 is not an instance of <list>"
```

Handle the class that you can do something about. `<error>` also catches mistakes in the program, and hides them.

### cleanup

```
block ()
  BODY
cleanup
  BODY
end block
```

The body after `cleanup` is always evaluated when the block is left, whether at its end, by an exit function, or by an error on its way to a handler outside. Its value is not used.

```dylan
define function work (fail?)
  block ()
    format-out("open ");
    if (fail?) error("stop") end;
    format-out("work ");
  cleanup
    format-out("close ");
  exception (e :: <error>)
    format-out("failed ");
  end block;
end function;

work(#f);                                   // prints open work close
```

[`with-open-file`](../library/07-streams-and-files.md#with-open-file) closes a file by this means.

### let handler

```
let handler (CLASS) = FUNCTION;
```

Sets a handler for the rest of the body that contains it. The handler is called at the point where the condition is signalled, before any block has been left. The function receives the condition and a function that calls the next handler outwards. If it returns, its value is returned by `signal`.

```dylan
define class <small-stock> (<warning>)
  constant slot left, init-keyword: left:;
end class;

define function sell (stock)
  if (stock < 5) signal(make(<small-stock>, left: stock)) else "fine" end
end function;

define function shop (stock)
  let handler (<small-stock>)
    = method (c, next-handler) format-to-string("order more than %d", c.left) end;
  sell(stock)
end function;

shop(50)                                    // => "fine"
shop(3)                                     // => "order more than 3"
```

## Signalling without an error

`signal(CONDITION)` calls the handlers and then returns, with the value of the handler, or `#f` if there was none. A subclass of `<warning>`, or of `<condition>` itself, is intended for this. Unlike `error`, this function must be given a condition and not a string.

## Going on after an error

Sometimes the part of a program that detects an error can continue in several ways, and another part knows which is correct. The first part offers a way as a restart, which is a condition of a subclass of `<restart>`, in a block:

```dylan
define class <use-zero> (<restart>) end class;

define function number-in (text)
  block ()
    string-to-integer(text)
  exception (r :: <use-zero>)
    0
  end block
end function;

define function total (texts)
  let handler (<error>) = method (e, next-handler) signal(make(<use-zero>)) end;
  reduce(\+, 0, map(number-in, texts))
end function;

total(#("10", "oops", "5"))                 // => 15
```

`cerror(WHAT-THEN, MESSAGE, ...)` signals an error that offers one way to continue. If a handler signals a `<simple-restart>`, `cerror` returns `#f` and the program continues from there.

## The classes of condition

```
<condition>
  <warning>
    <simple-warning>
  <serious-condition>
    <error>
      <simple-error>                      error("...") and most of the library
      <type-error>                        an object of the wrong type
      <no-applicable-methods-error>       no method fits a call
      <ambiguous-methods-error>           two fit equally well
      <no-next-method-error>              next-method() with no next method
      <wrong-number-of-arguments-error>
      <out-of-range-error>                an index outside a sequence
      <stream-error>                      see Streams and files
        <end-of-stream-error>
  <simple-condition>
  <restart>
    <simple-restart>
    <abort>
```

The [list of messages](../appendix/01-error-messages.md) shows the message for each mistake.

| Function | Returns |
|---|---|
| `condition-to-string(C)` | its message |
| `condition-format-string(C)`, `condition-format-arguments(C)` | the parts of a simple condition |
| `type-error-value(E)`, `type-error-expected-type(E)` | the object and the type of a `<type-error>` |

## An error that nothing handles

The message is written with the class of the condition, the `cleanup` clauses are run, and the program ends. In `!DylanIDE` the program can instead be stopped at that point and examined (see [The listener](../guide/07-dylanide-listener.md#when-an-error-stops-the-program)).
