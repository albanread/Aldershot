# Control

Each of the forms here ends with `end`. The word may be followed by the name of the form it ends, as in `end if`, and that name must then match.

## Choosing

### if

```
if (TEST) BODY
elseif (TEST) BODY
else BODY
end
```

Evaluates the body after the first test that is true, and returns its value. `elseif` may be repeated, and both it and `else` may be omitted. If no test is true and there is no `else`, the value is `#f`. Any value other than `#f` is true.

```dylan
define function sign-name (n)
  if (n < 0) "negative"
  elseif (n = 0) "zero"
  else "positive"
  end if
end function;

sign-name(-5)               // => "negative"
sign-name(0)                // => "zero"
if (#f) 1 end               // => #f
```

### unless

```
unless (TEST) BODY end
```

Evaluates the body if the test is false. Its value is that of the body, or `#f` if the test was true.

```dylan
unless (3 > 4) "as it should be" end        // => "as it should be"
```

### case

```
case
  TEST => BODY;
  TEST => BODY;
  otherwise => BODY;
end case
```

Tries a list of tests in order, and evaluates the body after the first that is true.

```dylan
define function grade (marks)
  case
    marks >= 70 => "distinction";
    marks >= 50 => "pass";
    otherwise => "fail";
  end case
end function;

grade(64)                   // => "pass"
```

### select

```
select (VALUE)
  MATCH, MATCH => BODY;
  otherwise => BODY;
end select

select (VALUE by TEST) ... end select
```

Compares a value with others, and evaluates the body for the one that matches. The comparison is `==`, which suits integers, characters and symbols. Another function can be given with `by`. Use `\=` for strings, and `instance?` to choose by class.

```dylan
define function vowel? (c)
  select (c)
    'a', 'e', 'i', 'o', 'u' => #t;
    otherwise => #f;
  end select
end function;

define function kind (x)
  select (x by instance?)
    <integer> => "an integer";
    <string> => "a string";
    <collection> => "some other collection";
    otherwise => "something else";
  end select
end function;

vowel?('e')                 // => #t
kind("abc")                 // => "a string"
kind(#(1, 2))               // => "some other collection"
kind('c')                   // => "something else"
```

If nothing matches and there is no `otherwise`, `select` signals an error.

## Repeating

### while, until

```
while (TEST) BODY end
until (TEST) BODY end
```

`while` repeats the body as long as the test is true, and `until` as long as it is false. The test is made before each iteration, so the body may never be evaluated.

```dylan
let n = 1;
while (n < 100) n := n * 2 end;
n                           // => 128
until (n < 10) n := truncate/(n, 2) end;
n                           // => 8
```

### for

```
for (CLAUSE, CLAUSE, ...)
  BODY
finally
  BODY
end for
```

Each clause creates a variable and states how it changes from one iteration to the next. The loop ends when the first clause is exhausted.

| Clause | The variable is |
|---|---|
| `i from A to B` | A, A + 1 and so on, up to B itself |
| `i from A below B` | the same, but B is not reached |
| `i from A to B by STEP` | stepped by STEP, which may be negative |
| `i from A above B by -STEP` | counted down, and B is not reached |
| `i from A` | counted with no end |
| `x in COLLECTION` | each element in turn |
| `x keyed-by k in TABLE` | each element, with its key |
| `x = FIRST then NEXT` | FIRST, then NEXT each time, which may use the variables of the previous iteration |
| `until: TEST`, `while: TEST` | no variable. It ends the loop, and must come last |

```dylan
let out = make(<stretchy-vector>);
for (i from 1 to 10 by 3) add!(out, i) end;
out                         // => {stretchy vector 1, 4, 7, 10}
for (c in "abc", i from 1) format-out("%d%c ", i, c) end;       // prints 1a 2b 3c
for (i from 3 above 0 by -1) format-out("%d ", i) end;          // prints 3 2 1
```

The body after `finally` is evaluated once at the end, and its value is the value of the loop. Without it the value is `#f`.

```dylan
for (i from 1 to 10, total = 0 then total + i)
finally total
end                         // => 55
for (n = 1 then n * 3, until: n > 1000) finally n end           // => 2187
```

All the variables take their next values together, so in `total + i` both have the values of the previous iteration.

The variables are new in each iteration. A function created in the body keeps the values of its own iteration.

### for-each

```
for-each (x in COLLECTION) BODY end
```

The same as `for (x in COLLECTION) BODY end`. It is specific to ROSLIN, and other Dylans do not have it.

### iterate

```
iterate NAME (VARIABLE = FIRST, ...)
  BODY
end iterate
```

Creates a function with the given name, and calls it with the first values. The body repeats by calling that function. This suits loops that can continue in several ways.

```dylan
define function digits (n)
  iterate next (n = n, so-far = #())
    if (n < 10) pair(n, so-far)
    else next(truncate/(n, 10), pair(modulo(n, 10), so-far))
    end
  end iterate
end function;

digits(1984)                // => #(1, 9, 8, 4)
```

## Leaving early

### block

```
block (NAME)
  BODY
end block
```

Creates a function with the given name, which leaves the block immediately when it is called. Its argument becomes the value of the block. The function may be called from anywhere the body reaches, including inside other functions and loops, but not after the block has ended.

```dylan
define function first-negative (numbers)
  block (return)
    for (n in numbers)
      if (n < 0) return(n) end;
    end for;
    #f
  end block
end function;

first-negative(#(3, 8, -2, -7))         // => -2
first-negative(#(3, 8))                 // => #f
```

A block with no name is written `block ()`. It may also have `exception` and `cleanup` clauses (see [Conditions](08-conditions.md)).

There is no `return` statement in Dylan. A function's value is that of its last expression, and `block (return)` covers the other cases.
