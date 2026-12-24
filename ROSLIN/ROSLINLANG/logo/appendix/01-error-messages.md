# Error messages

A mistake stops what is running, and Logo reports what it was and, in a procedure, where it happened.

```logo
? to half :n
> output :n / "two
> end
half defined
? print half 5
/ doesn't like two as input  in half
[output :n / "two]
```

| Number | Message | What to look for |
|---:|---|---|
| 2 | Stack overflow | a procedure that calls itself and never ends, with something still to do after each call |
| 4 | ... doesn't like ... as input | a word where a number should be, or an item that does not exist |
| 5 | ... didn't output to ... | a procedure used for its result has none: an `output` is missing, or not reached |
| 6 | not enough inputs to ... | what comes after the name is too short |
| 6 | too many inputs to ... | one too many in round brackets |
| | You don't say what to do with ... | a result that nothing takes: put `print` before it |
| 11 | ... has no value | no variable of that name: check the spelling |
| 13 | I don't know how to ... | no procedure of that name: check the spelling, or look for a `"` or `:` left out |
| | ... is already defined | erase it first, or change it with `edit` |
| 22 | ... is a primitive | Logo's own names cannot be used for yours |
| 38 | Turtle out of bounds | the turtle reached the edge, after `fence` |
| 41 | I can't open file ... | no such file, or no such directory |

Here are the commonest, each caused deliberately:

```logo
? print first []
first doesn't like [] as input
? print
not enough inputs to print
? 3 + 4
You don't say what to do with 7
? print :nothing
nothing has no value
? frwd 100
I don't know how  to frwd
? to print :x
print is a primitive
```

`catch "error [...]` continues after a mistake, and `error` returns its number and message. See [Choosing and repeating](../language/04-control.md).
