# Functions on functions

These take functions and return new ones.

| Function | Returns a function that |
|---|---|
| `compose(F, G)` | calls G, and then F with its value |
| `curry(F, A, ...)` | calls F with A first, and then its own arguments |
| `rcurry(F, A, ...)` | calls F with its own arguments first, and then A |
| `complement(F)` | is true when F is false |
| `conjoin(F, G)` | is true when both are true |
| `disjoin(F, G)` | is true when either is |
| `always(X)` | returns X, whatever its arguments |

```dylan
map(curry(\*, 2), #(1, 2, 3))               // => #(2, 4, 6)
map(rcurry(\-, 1), #(1, 2, 3))              // => #(0, 1, 2)
choose(complement(even?), #(1, 2, 3))       // => #(1, 3)
compose(as-uppercase, reverse)("tip")       // => "PIT"
choose(conjoin(even?, positive?), #(-2, 2, 3))      // => #(2)
always(7)(1, 2, 3)                          // => 7
```

## apply

`apply(F, A, ..., S)` calls the function with the arguments, followed by the elements of the last one, which is a sequence, as separate arguments.

```dylan
apply(max, #(3, 9, 4))                      // => 9
```

## Operators as functions

`\+`, `\-`, `\*`, `\/`, `\^`, `\=`, `\==`, `\~=`, `\<`, `\>`, `\<=` and `\>=` are the functions that the operators call. `&`, `|`, `~` and `:=` have none, so write a `method` instead.

```dylan
reduce(\*, 1, #(2, 3, 4))                   // => 24
```
