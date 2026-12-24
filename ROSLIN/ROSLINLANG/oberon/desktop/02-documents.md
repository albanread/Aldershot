# Documents

A document is a window that shows a file. It extends `Wimp.Document`, and defines how it is written to a file and read back.

```oberon
MODULE Jobs;
  IMPORT Wimp, Files;

  CONST Name* = "Jobs"; Purpose* = "What there is to do"; Type* = 046H;

  TYPE
    App = POINTER TO RECORD (Wimp.Application) END;
    List = POINTER TO RECORD (Wimp.Document)
      what: Wimp.Field;
      jobs: Wimp.Table;
      left: Wimp.Label
    END;

  VAR app: App;

  PROCEDURE (p: List) Build;
  BEGIN
    p.Row; p.what := p.Field("Job", 24); p.DefaultButton("Add", "add"); p.End;
    p.jobs := p.Table("Job|Done", 8);
    p.Row; p.left := p.Label("0"); p.Words("left to do"); p.Space; p.Button("Done", "done"); p.End
  END Build;

  PROCEDURE (p: List) Menu (m: Wimp.Menu);
  BEGIN
    m.Item("Done ^D", "done"); m.Item("Delete ^K", "delete")
  END Menu;

  PROCEDURE (p: List) Add (IN job, done: ARRAY OF CHAR), NEW;
    VAR row: INTEGER;
  BEGIN
    row := p.jobs.Add(); p.jobs.Put(row, 0, job); p.jobs.Put(row, 1, done)
  END Add;

  PROCEDURE (p: List) Do (IN command: ARRAY OF CHAR);
    VAR s: ARRAY 100 OF CHAR;
  BEGIN
    IF command = "add" THEN
      p.what.Get(s);
      IF s # "" THEN p.Add(s, ""); p.what.Put(""); p.Changed END
    ELSIF command = "done" THEN p.jobs.Put(p.jobs.Chosen(), 1, "Yes"); p.Changed
    ELSIF command = "delete" THEN p.jobs.Delete(p.jobs.Chosen()); p.Changed
    END
  END Do;

  PROCEDURE (p: List) Update;
    VAR row, n: INTEGER; s: ARRAY 100 OF CHAR;
  BEGIN
    n := 0;
    FOR row := 0 TO p.jobs.Rows() - 1 DO
      p.jobs.Get(row, 1, s);
      IF s = "" THEN INC(n) END
    END;
    p.left.PutInt(n);
    p.Enable("done", p.jobs.Chosen() >= 0); p.Enable("delete", p.jobs.Chosen() >= 0)
  END Update;

  (* In the file each job has two lines *)
  PROCEDURE (p: List) Write (VAR r: Files.Rider);
    VAR row: INTEGER; s: ARRAY 100 OF CHAR;
  BEGIN
    FOR row := 0 TO p.jobs.Rows() - 1 DO
      p.jobs.Get(row, 0, s); Files.WriteText(r, s); Files.WriteLn(r);
      p.jobs.Get(row, 1, s); Files.WriteText(r, s); Files.WriteLn(r)
    END
  END Write;

  PROCEDURE (p: List) Read (VAR r: Files.Rider; OUT ok: BOOLEAN);
    VAR job, done: ARRAY 100 OF CHAR;
  BEGIN
    ok := TRUE; Files.ReadLine(r, job);
    WHILE ok & ~r.eof DO
      Files.ReadLine(r, done); ok := ~r.eof & ((done = "") OR (done = "Yes"));
      IF ok THEN p.Add(job, done); Files.ReadLine(r, job) END
    END
  END Read;

  PROCEDURE (a: App) NewDocument (): Wimp.Document;
    VAR p: List;
  BEGIN
    NEW(p); RETURN p
  END NewDocument;

BEGIN
  NEW(app); app.Run(Name, Purpose, Type)
END Jobs.
```

`Wimp` does all of the following:

- Clicking on the icon opens a new document, and so does starting the program without a file.
- F3, and Save in the menu, open the RISC OS save box, which shows the file's name if the document already has a file. Return then saves it there.
- The title is the file's name, with a star while there are changes.
- A file is opened when it is double-clicked, or dragged to the icon or to a window. A file that is already open is brought to the front.
- Closing the window, Quit and the desktop's shutdown ask about unsaved work.

The program has three things to do:

- It calls `Changed` when the user has changed something. Opening a file is not a change.
- `Write` writes everything, from the beginning. If the disc is full, the user is told, and the old file is unchanged.
- `Read` sets `ok` to `FALSE` if the file is not one of the program's. The user is told, and no window opens. A file can be damaged, so check what is read before using it.

## The type of the files

`Type` is the [type](../glossary.md) of the program's files. Types from 000 to 0FF are for your own use, on your own computers, so choose one that nothing else there uses. For an application that you distribute, RISC OS Open allocates types, so that no two applications have the same one.

`Name`, `Purpose` and `Type` are exported, because Ctrl-F6 also reads them when it builds [the application](../riscos/01-programs-that-stand-alone.md).

## If the program has a mistake

If the program stops with a [trap](../glossary.md), a box reports where and why. Before that, each document with changes is written to a new file, beside its own and with `-kept` after its name. A document that has no file yet is saved in `Documents` in the user's home, under the application's name. The user's own file is not touched, because the contents of memory may be wrong.
