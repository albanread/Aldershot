# The workspace

The workspace is everything that you have made.

| To see | |
|---|---|
| `pots` | the procedures' first lines |
| `po "name` | one whole procedure; `po [a b]` several |
| `poall` | everything |
| `pons` | the variables |
| `popls` | the properties |

```logo
? to add :a :b
> output :a + :b
> end
add defined
? make "total 12
? pots
to add :a :b
? pons
Make "total 12
? show procedures
[add]
? print procedurep "add
true
? print primitivep "print
true
```

| To erase | |
|---|---|
| `erase "name`, `er` | a procedure; `erase [a b]` several |
| `ern "name` | a variable |
| `erpl "name` | its properties |
| `erall` | everything |

`bury "name` hides a procedure from `poall`, `erall` and `save`, and `unbury` shows it again.

## Finding out what happens

`trace` reports when a procedure is called and what it outputs. `untrace` stops the reports.

```logo
? trace "add
? print add 2 3
( add 2 3 )
add outputs 5
5
? untrace "add
```

`step "name` stops before each line of the procedure, until Return is pressed. `pause` in a procedure stops there with a prompt, where its variables can be examined, and `continue` resumes.
