# A first session

This chapter is a walk-through. It starts at the prompt, moves on to a program in a file, and ends with a program that draws in the game pane. Each step builds on the one before. The language itself is described fully in the [language reference](../language/01-lexical-structure.md).

## Step 1: open the prompt

1. Open the directory that contains `!Python3` in the Filer, so that its `!Boot` runs.
2. Double-click `!Python3`. A task window named `Python3` opens with the `>>> ` prompt.
3. Type an expression and press Return.

```
>>> 2 + 3 * 4
14
>>> 2 ** 100
1267650600228229401496703205376
>>> 7 / 2, 7 // 2, 7 % 2
(3.5, 3, 1)
```

Integers have no fixed size, so `2 ** 100` is exact. `/` always gives a floating-point result, `//` divides and rounds down, and `%` gives the remainder. A list of values separated by commas makes a tuple.

## Step 2: names and strings

A name is bound to a value by `=`. Strings are written in single or double quotes.

```
>>> city = "Cambridge"
>>> len(city)
9
>>> city.upper()
'CAMBRIDGE'
>>> city[0], city[-1], city[1:4]
('C', 'e', 'amb')
>>> f"{city} has {len(city)} letters"
'Cambridge has 9 letters'
```

Indexes count from 0, and a negative index counts from the end. `city[1:4]` is a slice, which contains the characters from index 1 up to, but not including, index 4. A string that starts with `f` is a formatted string, in which each `{expression}` is replaced by the expression's value.

## Step 3: lists and loops

A list holds any number of values in order. A `for` loop takes each value in turn.

```
>>> primes = [2, 3, 5, 7, 11]
>>> primes.append(13)
>>> for p in primes:
...     print(p, p * p)
...
2 4
3 9
5 25
7 49
11 121
13 169
>>> [p * p for p in primes if p > 5]
[49, 121, 169]
```

The body of the loop is the indented line. The empty line after it ends the statement. The last line is a list comprehension, which builds a new list from an old one.

## Step 4: a function

`def` defines a function. `return` gives its result.

```
>>> def is_prime(n):
...     if n < 2:
...         return False
...     for d in range(2, int(n ** 0.5) + 1):
...         if n % d == 0:
...             return False
...     return True
...
>>> [n for n in range(30) if is_prime(n)]
[2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
```

Leave the prompt with `exit()`, and the task window closes.

## Step 5: a program in a file

1. Open a text editor, such as `!Code` or StrongED.
2. Type this program:

   ```python
   """Counts the words in a text file and lists the commonest."""
   import sys
   from collections import Counter


   def words(text):
       for word in text.lower().split():
           word = word.strip(".,;:!?\"'()")
           if word:
               yield word


   def main():
       if len(sys.argv) != 2:
           sys.exit("usage: wordcount FILE")
       with open(sys.argv[1], encoding="utf-8") as f:
           counts = Counter(words(f.read()))
       for word, n in counts.most_common(10):
           print(f"{n:6d}  {word}")


   if __name__ == "__main__":
       main()
   ```

3. Save it as `wordcount.py` in your home directory. Because the name ends in `.py`, the Filer shows it with the Python icon.

The program reads the file named on its command line, splits it into words, and counts them with `collections.Counter`. The function `words` is a generator, and each `yield` passes one word to the loop. The test of `__name__` at the end runs `main()` only when the file is run as a program, and not when another file imports it.

## Step 6: run the program

A double-click passes no arguments to a program, so this program would print its usage line. Run it from a task window instead:

1. Press Ctrl-F12, or choose New task window from the Task Manager's icon bar menu, to open a task window.
2. Type these commands:

```
*Dir /home
*Python3 wordcount.py /home/Documents/notes.txt
    42  the
    17  python
    ...
```

If the file does not exist, Python reports the error and ends with the exit status 1:

```
*Python3 wordcount.py missing.txt
Traceback (most recent call last):
  File "/home/wordcount.py", line 23, in <module>
    main()
  ...
FileNotFoundError: [Errno 2] No such file or directory: 'missing.txt'
```

To report the error more kindly, catch it:

```python
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            counts = Counter(words(f.read()))
    except OSError as e:
        sys.exit(f"wordcount: {e.strerror}: {sys.argv[1]}")
```

## Step 7: draw in the game pane

The `gamepane` module draws on the game pane, a picture of 640 by 360 pixels. Save this program as `bounce.py`:

```python
import gamepane

pane = gamepane.attach()
pane.colour(1, 255, 200, 0)            # colour 1 is orange
x, y, dx, dy = 20, 20, 3, 2
while pane.getkey() != 27:             # until Escape is typed in the pane
    pane.begin()
    pane.clear(0)
    pane.rect(x, y, 16, 16, 1)
    pane.text(8, 8, "Escape ends", 255, 255, 255)
    pane.finish()
    pane.wait()
    x, y = x + dx, y + dy
    if not 0 <= x <= 640 - 16:
        dx = -dx
    if not 0 <= y <= 360 - 16:
        dy = -dy
```

Drag `bounce.py` onto `!GamePane`, or onto `!GraphTask`. An orange square bounces around the pane at sixty frames a second until you press Escape in the window.

If you double-click `bounce.py` instead, it runs in a Task window, which shows the picture among its text. The keys do not reach the program one at a time there, and Escape stops it with `KeyboardInterrupt`. In a task window of Edit, StrongED or `!Code` there is no pane, and `gamepane.attach()` raises `RuntimeError` with the message `this program is not in a game pane: drag it onto !GamePane or !GraphTask`.

## Where to go next

- [The language reference](../language/01-lexical-structure.md) describes every part of the language.
- [Built-in functions](../library/01-built-in-functions.md) lists the functions that need no import.
- [The module catalogue](../library/10-module-catalogue.md) lists the standard library.
- [The gamepane module](../riscos/04-gamepane.md) describes every call of the game pane.
- [Packages and pip](07-packages-and-projects.md) describes how to add packages from PyPI, to Home or to one project.
