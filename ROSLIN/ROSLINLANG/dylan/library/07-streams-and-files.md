# Streams and files

A stream is a source to read from or a destination to write to, one element after another. It may be a file, a string, the screen or the keyboard.

## Files

### with-open-file

```
with-open-file (S = NAME, KEYWORD: VALUE, ...)
  BODY
end
```

Opens a file, evaluates the body with the stream in S, and closes the file however the body is left. Its value is that of the body.

| Keyword | Values |
|---|---|
| `direction:` | `#"input"`, which is the default, `#"output"`, or `#"input-output"` |
| `if-exists:` | for output, when the file exists: `#"truncate"` empties it, and is the default. `#"append"` adds to the end, `#"overwrite"` writes over it from the start, and `#"signal"` signals an error |
| `if-does-not-exist:` | `#"create"`, which is the default for output, or `#"signal"`, which is the default for input |
| `element-type:` | `<byte>` to read and write numbers from 0 to 255 instead of characters |

```dylan
with-open-file (f = "shopping", direction: #"output")
  write-line(f, "tea");
  write-line(f, "milk");
end;
with-open-file (f = "shopping", direction: #"output", if-exists: #"append") write-line(f, "bread") end;
with-open-file (f = "shopping") read-to-end(f) end          // => "tea\nmilk\nbread\n"
with-open-file (f = "nothing-here") read-line(f) end        // error: File nothing-here does not exist
```

A name is a Linux path. [Files and their names](../riscos/04-files-and-names.md) explains how to convert a RISC OS name to one.

To read a file a line at a time:

```dylan more
define function lines-of (name :: <string>) => (lines :: <sequence>)
  let lines = make(<stretchy-vector>);
  with-open-file (f = name)
    for (line = read-line(f, on-end-of-stream: #f) then read-line(f, on-end-of-stream: #f),
         while: line)
      add!(lines, line);
    end;
  end;
  lines
end function;

with-open-file (f = "two", direction: #"output") write(f, "one\ntwo\n") end;
lines-of("two")                                             // => {stretchy vector "one", "two"}
```

`make(<file-stream>, locator: NAME, ...)` also opens a file, with the same keywords. `close(S)` then closes it.

## Strings

### with-output-to-string

`with-output-to-string (S) BODY end` returns a string containing everything that the body writes to S.

### with-input-from-string

`with-input-from-string (S = STRING) BODY end` evaluates the body with a stream that reads the string.

```dylan
with-output-to-string (s)
  for (i from 1 to 3) format(s, "%d ", i * i) end;
end                                                         // => "1 4 9 "
with-input-from-string (s = "red,green") list(read-to(s, ','), read-to-end(s)) end      // => #("red", "green")
```

## The screen and the keyboard

`*standard-output*` is the screen, to which `format-out` writes. `*standard-input*` is the keyboard, and `*standard-error*` is also the screen, for error messages. They are variables, and other streams may be assigned to them.

```
define function ask (question :: <string>) => (answer)
  format-out("%s ", question);
  force-output(*standard-output*);
  read-line(*standard-input*, on-end-of-stream: #f)
end function;
```

## Reading

| Function | Returns |
|---|---|
| `read-element(s)` | the next character |
| `peek(s)` | the same, but leaves it in the stream |
| `unread-element(s, c)` | puts the character back |
| `read(s, n)` | the next n characters |
| `read-line(s)` | the text up to the end of the line, without the line ending |
| `read-to(s, c)` | the text up to a character, which is read and discarded. `read-through` returns it too |
| `read-to-end(s)` | everything that remains |
| `skip-through(s, c)` | whether the character was found, after reading past it |
| `stream-at-end?(s)` | whether nothing remains |

At the end of the stream they signal an `<end-of-stream-error>`. With `on-end-of-stream: X` they return X instead.

## Writing

| Function | Writes |
|---|---|
| `write-element(s, c)` | a character |
| `write(s, string, start: a, end: b)` | a string, or part of one |
| `write-line(s, string)` | a string and the end of the line |
| `new-line(s)` | the end of the line |
| `format(s, control, ...)`, `print(x, s)` | see [Format and print](08-format-and-print.md) |
| `force-output(s)` | immediately, whatever is still waiting to be written |

## Places in a stream

`stream-position(s)` is the current position in the stream, and can be set to a number, `#"start"` or `#"end"`. `stream-size(s)` is the size of the stream. `stream-contents(s)` is the whole contents of a stream over a string.

## Errors

`<file-does-not-exist-error>`, `<file-exists-error>` and `<invalid-file-permissions-error>` are kinds of `<file-error>`, whose `file-error-locator` is the name of the file. They are all kinds of `<file-system-error>`. Reading a closed stream signals a `<stream-closed-error>`.

```dylan
block ()
  with-open-file (f = "nothing-here") #t end
exception (e :: <file-does-not-exist-error>)
  "there is no such file"
end                                                         // => "there is no such file"
```
