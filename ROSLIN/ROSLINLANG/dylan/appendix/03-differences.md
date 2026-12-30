# Differences

A program written for the *Dylan Reference Manual*, or for Open Dylan, mostly runs unchanged. These are the places where it may not, or where it gives a different result. [Limits](02-limits.md) lists what is missing.

## From Open Dylan

| Open Dylan | ROSLIN |
|---|---|
| A program must have a `define library`, a `define module` and a `.lid` | One file is enough |
| A program begins with the calls at the end of its last file | It begins with `main`, or with the calls if there is no `main` in a library that has a `.lid` |
| `make` accepts any keyword and ignores those the class does not know | It is an error, as in the manual |
| `/` between integers is not available | It divides and discards the remainder |
| A sum of integers that is too large is an error | It wraps round |
| Floats are written with all their digits, as `1.5000000` | `1.5` |
| `1.5` is a `<single-float>` of 32 bits | All floats have 64 |
| Names are kept separate by their modules | All names are visible everywhere |

```dylan
7 / 2                               // => 3
instance?(1.5, <double-float>)      // => #t
1.5                                 // => 1.5
```

## From the Dylan Reference Manual

| The manual | ROSLIN |
|---|---|
| `member?`, `remove` and the like compare with `==` | with `=`, if no `test:` is given |
| `remove-key!` returns whether the key was there | It returns the table |
| `sort` returns a sequence of the kind it was given | It does so with a `test:`. Without one it returns a vector |
| `<string-table>` is not defined | It is provided, as in Open Dylan |
| `%`-directives of `format` | Those of Open Dylan's io library, with widths |

## ROSLIN's own

`for-each`, `take`, `drop`, `sum`, `product`, `maximum`, `minimum`, `zip`, `interpose`, `partition`, `find-element`, `inc!`, `dec!`, `trim`, `repeat-string`, `count-substrings`, and the libraries `declaritive`, `riscos`, `json`, `gamepane`, `gamepad` and `gamekit`. A program that is to run elsewhere should define them for itself.
