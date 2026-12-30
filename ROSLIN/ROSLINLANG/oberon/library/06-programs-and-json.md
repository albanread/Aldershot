# Other programs, and JSON

## Processes

A program can start another, write to it and read its output, while continuing to run itself.

```oberon
MODULE Sorted;
  IMPORT Out, Processes;
  VAR p: Processes.Process; line: ARRAY 40 OF CHAR; res: INTEGER;
BEGIN
  p := Processes.New("/bin/sh"); p.Arg("-c"); p.Arg("sort -r"); p.Start(res);
  IF res = 0 THEN
    p.Write("pear" + 0AX + "apple" + 0AX + "plum" + 0AX); p.EndInput;
    WHILE p.ReadLine(line) DO Out.String(line); Out.Ln END
  END
END Sorted.
```

```text
plum
pear
apple
```

A ROSLIN computer has a shell, `/bin/sh`, and the shell contains `sort`, `cat`, `grep` and many more. They are not separate programs, so they are started through the shell, as here.

| Before it is started | |
|---|---|
| `New(program)` | the program, by its Linux name |
| `Arg(s)` | the next word after its name, passed unchanged, so nothing in it has a special meaning |
| `Variable(name, value)` | a variable of its environment, or `""` for none |
| `Directory(path)` | the directory that it starts in |
| `Terminal` | gives it a terminal, so its output arrives a line at a time |
| `NoErrors` | its error output is discarded. Otherwise it is read with the rest |
| `Start(res)` | `res` is 0, or a number that `Files.ErrorText` explains |

| As it runs | |
|---|---|
| `Write(s)`, `WriteBytes(b, n)` | sends it text, or bytes, without waiting for it |
| `EndInput` | tells it that there is no more input |
| `ReadLine(s)` | waits for a line, and returns `FALSE` when there are no more |
| `ReadBytes(b, n)` | reads what is available now, which may be nothing |
| `Waiting()` | there is output that has not been read |
| `AtEnd()` | there is no more output, and all of it has been read |
| `Running()`, `Status()` | `Status` is its return code, 128 plus the signal if it was stopped, or -1 while it runs |
| `Stop(now)` | asks it to end, or forces it to, with everything that it started |

Anything still running when your program ends is stopped with it.

A desktop application must not wait. Instead it extends `Wimp.Watcher`, and after `Wimp.Watch(p, w)` its procedure `Ready` is called whenever there is something to read.

## Json

```oberon
MODULE People;
  IMPORT Out, Json, Strings;
  VAR v, new: Json.Value; error: ARRAY 80 OF CHAR; i: INTEGER; b: Strings.Buffer;
BEGIN
  Json.Read('{"people": [{"name": "Ann", "age": 30}, {"name": "Bo"}]}', v, error);
  FOR i := 0 TO v.Get("people").count - 1 DO
    Out.String(v.Get("people").At(i).Get("name").text^); Out.Int(v.Get("people").At(i).Get("age").Int(), 4); Out.Ln
  END;
  new := Json.Object(); new.SetText("name", "Cy"); new.SetInt("age", 41); v.Get("people").Add(new);
  v.Write(b); Out.String(b.t^); Out.Ln
END People.
```

```text
Ann  30
Bo   0
{"people":[{"name":"Ann","age":30},{"name":"Bo"},{"name":"Cy","age":41}]}
```

No value is ever `NIL`. A missing value has the kind `null`, with no text and the number 0, so a deeply nested value can be requested in one expression.

| | |
|---|---|
| `Read(s, v, error)` | `error` is empty, or describes what is wrong and where |
| `kind`, `text`, `number`, `on`, `count` | what a value is and contains. `kind` is `null`, `bool`, `number`, `string`, `list` or `object` |
| `Get(name)`, `At(i)`, `NameAt(i)`, `Int()` | a member; an element, or a member by its number; its name; the number as an INTEGER |
| `Object()`, `List()`, `String(s)`, `Number(x)`, `Bool(b)`, `Null()` | new values |
| `Set(name, v)`, `SetText`, `SetInt`, `SetBool`, `Add(v)` | set a member of an object, and add to a list |
| `Write(b)`, `Quote(s, b)` | append to a `Strings.Buffer` |
