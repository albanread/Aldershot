# Procedures

`to` begins a procedure, with its name and its inputs. `end`, on a line by itself, ends it. While you type a procedure the prompt is `>`.

```logo
? to greet :name
> print sentence "Hello, :name
> end
greet defined
? greet "Ann
Hello, Ann
```

`:name` is the value of the input called `name`. It is short for `thing "name`.

## Results

A procedure returns a result with `output`, or `op`, which also ends the procedure. `stop` ends one that has no result.

```logo
? to double :n
> output 2 * :n
> end
double defined
? print double 21
42
? to countdown :n
> if :n = 0 [print "go stop]
> print :n
> countdown :n - 1
> end
countdown defined
? countdown 3
3
2
1
go
```

A result has to be used. If nothing takes it, Logo reports this.

```logo
? double 4
You don't say what to do with 8
```

## How a line is read

A line is a sequence of instructions. Each begins with a procedure's name, and the procedure takes as many inputs as it has, so no commas or brackets are needed. However, you have to know how many that is.

```logo
? print sum 1 product 2 3
7
? print sqrt 9 + 7
4
? print (sqrt 9) + 7
10
```

In the second line, `sqrt` takes all of `9 + 7`, because operators take precedence over a procedure's name.

Some procedures take more inputs, or fewer, when the whole call is in round brackets.

```logo
? print (sum 1 2 3 4)
10
? (print "a "b "c)
a b c
? show (list 1 2 3)
[1 2 3]
```

## Inputs that may be left out

An input in square brackets has a default value, used when the input is not given. The last input may be one word in brackets, which takes all the remaining inputs as a list.

```logo
? to box :w [:h :w]
> print (list :w "by :h)
> end
box defined
? box 3
3 by 3
? (box 3 4)
3 by 4
? to all [:things]
> show :things
> end
all defined
? (all 1 2 3)
[1 2 3]
```

## Changing a procedure

`to` does not replace an existing procedure. Erase it first, or change it with `edit "greet`.

```logo
? to double :n
double is already defined
? erase "double
? to double :n
> output :n + :n
> end
double defined
? po "double
to double :n
output :n + :n
end
```

## Procedures are data

`text` returns a procedure as a list, and `define` creates one from such a list, so a program can write a program.

```logo
? show text "double
[[n] [output :n + :n]]
? define "triple [[n] [output 3 * :n]]
? print triple 5
15
```
