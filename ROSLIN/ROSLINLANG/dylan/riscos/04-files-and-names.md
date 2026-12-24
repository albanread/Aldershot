# Files and their names

Dylan's functions for files take Linux names, with `/` between directories and `.` before an extension. A RISC OS name uses them the other way round, with a disc and `$` at the front, and a type that is not part of the name.

| RISC OS | Linux |
|---|---|
| `$.Home.Letters.Ada` | `/Home/Letters/Ada` |
| `Table/csv` | `Table.csv` |
| `Hello`, of type &A88 | `Hello,a88` |

A type that cannot be deduced from the name is written at its end, after a comma. A file that Dylan creates has no type, and is treated as text if it has none of the endings the system knows. Give the file such an ending, or set the type with [`os-cli`](03-calling-riscos-and-c.md#os-cli) and `SetType`.

Names that come from the desktop, in a `<dk-drop-event>` or in a save box, are RISC OS names. libriscos converts them to Linux names:

```dylan window
Module: names

define library names
  use dylan;
  use riscos;
end library;

define c-function linux-path (name :: <c-string>) => (path :: <c-string>)
  c-name: "dylan_linux_path"; library: "declaritive";
end;

define function main () => ()
  format-out("%s\n", linux-path("$.Home.Letters.Ada"));
end function main;
```

```text
/Home/Letters/Ada
```

It expands system variables, such as `<Choices$Write>.Tally`. It only converts the name, and does not look for the file, so if the file has its type after a comma, add it.

A name that does not begin with `/` is looked for in the working directory, which is the current directory of the task window. A program started from the desktop should not rely on it.

The lines of a text file end with a new line, `\n`, as Dylan writes them. A file from another system may have `\r\n`, and `read-line` then leaves the `\r`, which `trim-right` removes.
