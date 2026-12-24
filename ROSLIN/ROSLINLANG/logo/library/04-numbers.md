# Numbers

A number is a word that can be read as one. Whole numbers are exact up to 2 to the power of 53, and others have about 15 figures.

```logo
? print 7 + 3 * 2
13
? print (7 + 3) * 2
20
? print 10 / 4
2.5
? print quotient 10 4
2.5
? print remainder 17 5
2
? print modulo -17 5
3
? print power 2 10
1024
? print int 3.7
3
? print round 3.7
4
? print sqrt 2
1.4142135623731
```

`*` and `/` take precedence over `+` and `-`, and these over the comparisons.

**Minus.** A `-` with a space before it and none after marks a negative number. With a space on both sides, or on neither, it subtracts.

```logo
? print 5 - 3
2
? show (list 5 -3)
[5 -3]
? print minus 5
-5
```

| | |
|---|---|
| `sin`, `cos`, `arctan` | in degrees |
| `radsin`, `radcos`, `radarctan` | in radians |
| `exp`, `ln`, `log10` | |
| `random n` | a whole number from 0 to *n* - 1 |
| `(random a b)` | a whole number from *a* to *b* |
| `rerandom` | repeats the same numbers from here, for running a program twice |
| `iseq a b`, `rseq a b n` | the whole numbers from one to another, and *n* numbers evenly between |
| `form x width places` | a number as text |
| `bitand`, `bitor`, `bitxor`, `bitnot`, `ashift`, `lshift` | on the bits of whole numbers |

```logo
? print sin 30
0.5
? show iseq 3 7
[3 4 5 6 7]
? show rseq 0 1 5
[0 0.25 0.5 0.75 1]
? print form 3.14159 8 2
    3.14
? print bitand 12 10
8
```
