# Choosing and repeating

The instructions to be run are given as a list.

## Choosing

```logo
? make "n 7
? if :n > 5 [print "big]
big
? ifelse :n > 10 [print "big] [print "small]
small
? print ifelse :n > 5 ["big] ["small]
big
? print and :n > 5 :n < 10
true
? print not :n = 7
false
```

The comparison operators are `=`, `<>`, `<`, `>`, `<=` and `>=`. The result is the word `true` or `false`.

`case` chooses by a value and `cond` by the first test that is true.

```logo
? to vowel :c
> output case :c [[[a e i o u] "yes] [else "no]]
> end
vowel defined
? print vowel "e
yes
? print vowel "x
no
```

## Repeating

```logo
? repeat 3 [type repcount type "| |] print "
1 2 3 
? for [i 1 10 3] [type :i type "| |] print "
1 4 7 10 
? make "n 1
? while [:n < 100] [make "n :n * 3]
? print :n
243
? do.until [make "n :n - 50] [:n < 0]
? print :n
-7
```

`repcount` is the number of the current repetition of `repeat`. `for` takes a name, a start, an end and a step, which may be omitted. `forever` repeats until `stop`, `output`, `throw` or Escape.

## Recursion

A procedure may call itself. If the call is the last thing it does, the recursion can continue indefinitely and uses no more memory.

```logo
? to down :n
> if :n = 0 [print "done stop]
> down :n - 1
> end
down defined
? down 1000000
done
? to fact :n
> if :n = 0 [output 1]
> output :n * fact :n - 1
> end
fact defined
? print fact 10
3628800
```

## For each thing in a list

```logo
? foreach [red green blue] [print ?]
red
green
blue
? show map [? * ?] [1 2 3 4]
[1 4 9 16]
? show filter [? > 2] [1 2 3 4]
[3 4]
? show reduce "sum [1 2 3 4]
10
? show find [? > 2] [1 2 3 4]
3
? show (map [sentence ?1 ?2] [a b] [1 2])
[[a 1] [b 2]]
? show map "uppercase [red green]
[RED GREEN]
```

`?` stands for each thing in turn. A procedure's name can be used in place of the brackets. A list that begins with a list of names is a procedure without a name:

```logo
? show apply [[a b] :a * :b + 1] [6 7]
43
? show map [[x] :x + 100] [1 2 3]
[101 102 103]
```

## Running a list

`run` runs a list as if it had been typed.

```logo
? make "job [print sum 2 2]
? run :job
4
? print run [product 6 7]
42
```

## Leaving early, and errors

`catch` runs a list, and `throw` with the same name leaves it, from any depth. `catch "error` does the same for errors, and `error` then reports what the error was.

```logo
? to search :l
> foreach :l [if ? < 0 [throw "found]]
> print "none
> end
search defined
? catch "found [search [1 2 3]]
none
? catch "found [search [1 -2 3]]
? catch "error [print 1 / 0]
? show error
[4 / doesn't like 0 as input [] []]
```

The list that `error` returns contains the number of the error, its message, and the procedure and line in which it occurred.
