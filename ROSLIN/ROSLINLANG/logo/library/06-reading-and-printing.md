# Reading and printing

## Printing

| | |
|---|---|
| `print x`, `pr` | prints, with a new line; a list has no outer brackets |
| `show x` | the same, with the brackets |
| `type x` | no new line |
| `cleartext` | clears the text, `ct` |

In round brackets they take several inputs.

```logo
? (print "x "= 5)
x = 5
? type "a type "b print "c
abc
? (type "line char 10)
line
```

## Reading

| | |
|---|---|
| `readlist`, `rl` | a line, as a list |
| `readword`, `rw` | a line, as one word |
| `readchar`, `rc` | one character, without Return |
| `readchars n` | *n* of them |
| `keyp` | whether a character has been typed |

```logo not
? to ask.name
> type [What is your name?\ ]
> print sentence "Hello, readlist
> end
? ask.name
What is your name? Ann Other
Hello, Ann Other
```

## Files

A file is opened by name, and then selected for reading or writing. `setwrite []` and `setread []` return to the window.

```logo
? to write.notes
> openwrite "notes
> setwrite "notes
> print [first line]
> print [second line]
> setwrite []
> close "notes
> end
write.notes defined
? to read.notes
> openread "notes
> setread "notes
> until [eofp] [show readlist]
> setread []
> close "notes
> end
read.notes defined
? write.notes
? read.notes
[first line]
[second line]
? erasefile "notes
? print filep "notes
false
```

`openappend` adds to the end. `eofp` is true when there is no more to read. `allopen` lists the open files, and `closeall` closes them. `readpos` and `setreadpos`, with `writepos` and `setwritepos`, read and set the position in a file.

`dribble "file` keeps a copy of all that is typed and printed, until `nodribble`.

## Time

`wait n` waits *n* sixtieths of a second. `timemilli` returns milliseconds from a clock that only goes forward, so the difference between two readings is how long something took.
