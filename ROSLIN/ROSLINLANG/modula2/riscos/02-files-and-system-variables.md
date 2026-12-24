# Files, names and system variables

This chapter describes how a Modula-2 program names files on ROSLIN, how it reads and writes them, both through the ISO library and through RISC OS SWIs, and how it reads and sets system variables.

## RISC OS names

A RISC OS file name is a path of names separated by `.`:

| Part | Meaning |
|---|---|
| `$` | The root directory of a disc |
| `.` | The separator between directories and the leaf |
| `/` in a leaf | Stands for the `.` of a Linux name: `Notes/txt` is `Notes.txt` |
| `<Name$Var>` | The value of a system variable, such as `<Wimp$ScrapDir>` |
| `Path:` | A path variable: `Name:Leaf` looks for `Leaf` in each directory of `Name$Path` |
| `@` | The current directory |
| `^` | The parent directory |

On ROSLIN, RISC OS names are mapped onto the Linux file system, and a file's type is the suffix `,xxx` of its Linux name. RISC OS programs, including the ISO file modules and the SWIs, see the name without the suffix and the type separately.

These names are often useful:

| Name | What it is |
|---|---|
| `<Wimp$ScrapDir>` | A directory for temporary files |
| `<Modula2$Dir>` | The `!Modula2` application |
| `<Obey$Dir>` | The directory of the Obey file that is running, in an application's `!Run` |

## Files through the ISO library

`SeqFile`, `StreamFile` and `RndFile` take RISC OS names. [Channels and files](../library/05-channels-and-files.md) describes them. In short:

```modula2
MODULE Notes;
IMPORT SeqFile, TextIO, IOResult, IOConsts;
FROM ChanConsts IMPORT OpenResults;
FROM STextIO IMPORT WriteString, WriteLn;
CONST Name = "<Wimp$ScrapDir>.M2Notes";
VAR cid: SeqFile.ChanId; res: OpenResults; line: ARRAY [0..79] OF CHAR;
BEGIN
  SeqFile.OpenWrite(cid, Name, SeqFile.write, res);
  IF res # SeqFile.opened THEN WriteString("cannot write"); WriteLn; HALT(1) END;
  TextIO.WriteString(cid, "first line"); TextIO.WriteLn(cid);
  SeqFile.Close(cid);

  SeqFile.OpenRead(cid, Name, SeqFile.read, res);
  IF res # SeqFile.opened THEN WriteString("cannot read"); WriteLn; HALT(1) END;
  LOOP
    TextIO.ReadString(cid, line);
    IF IOResult.ReadResult(cid) # IOConsts.allRight THEN EXIT END;
    TextIO.SkipLine(cid);
    WriteString(line); WriteLn
  END;
  SeqFile.Close(cid)
END Notes.
```

The text procedures store text in UTF-8. Opening for writing does not shorten an existing file. To replace a file, delete it first or use `RndFile.OpenClean`.

## Files through SWIs

The SWIs `OS_File`, `OS_Find`, `OS_GBPB` and `OS_Args` provide full control. The example `Catalogue` uses them.

### OS_File

`OS_File` acts on whole files. R0 is the reason code.

| R0 | Action | Other registers |
|---|---|---|
| 6 | Delete a file | R1 the name |
| 8 | Create a directory | R1 the name, R4 0 |
| 10 | Save a block of memory as a typed file | R1 the name, R2 the file type, R4 the start address, R5 the end address |
| 16 | Load a file into memory | R1 the name, R2 the address, R3 0 |
| 17 | Read a file's information | R1 the name. Out: R0 the object type (0 none, 1 file, 2 directory), R2 the load address, R3 the exec address, R4 the length |
| 18 | Set a file's type | R1 the name, R2 the type |

A file's type is in bits 8 to 19 of its load address, which is `r[2] DIV 100H MOD 1000H` after reason 17.

```modula2
(* save "data" as a Text file *)
r[0] := 10; r[1] := SWI.Str(Name); r[2] := 0FFFH;
r[4] := SWI.Addr(ADR(data)); r[5] := r[4] + n;
SWI.CallName("OS_File", r);

(* does it exist, and how long is it? *)
r[0] := 17; r[1] := SWI.Str(Name); SWI.CallName("OS_File", r);
IF r[0] = 1 THEN WriteCard(r[4], 1); WriteString(" bytes") END
```

### OS_GBPB 10

`OS_GBPB` with reason 10 lists a directory a few entries at a time. Each entry contains the load and exec addresses, the length, the attributes, the object type and the name, on a word boundary.

```modula2
VAR dir: ARRAY [0..1023] OF CARDINAL8; offset, count: CARDINAL64;
offset := 0;
REPEAT
  r[0] := 10; r[1] := SWI.Str("<Modula2$Dir>.Examples"); r[2] := SWI.Addr(ADR(dir));
  r[3] := 8;                          (* at most 8 entries *)
  r[4] := offset; r[5] := SIZE(dir); r[6] := 0;
  SWI.CallName("OS_GBPB", r);
  count := r[3]; offset := r[4];
  (* read count entries from dir: the name of each starts 20 bytes in *)
UNTIL offset = 0FFFFFFFFH
```

The full loop, which prints each name, is in the example `Catalogue`.

## Program files and the search path

The program's own source files are found by the rules of [Source files and the search path](../guide/03-source-files.md). Those rules do not apply to the files that a running program opens. A program that opens `Data` opens it in the current directory, not in the program's directory. To open a file beside the program, build its name from the program's directory. When the program runs from its application's `!Run`, `<Obey$Dir>` names that directory. Otherwise, pass the directory as an argument.

## System variables

A system variable is a named value that RISC OS keeps for all programs, such as `Sys$Year` or `Modula2$Dir`. A name with `$` in it is the convention for a variable that belongs to an application.

### Reading a variable

`OS_ReadVarVal` reads a variable into a buffer. It returns the length of the value in R2 and does not add a terminator.

```modula2
PROCEDURE GetVar (name: ARRAY OF CHAR; VAR value: ARRAY OF CHAR): BOOLEAN;
VAR r: SWI.Regs; buf: ARRAY [0..255] OF ACHAR;
BEGIN
  r[0] := SWI.Str(name); r[1] := SWI.Addr(ADR(buf)); r[2] := 255; r[3] := 0; r[4] := 3;
  IF SWI.XCallName("OS_ReadVarVal", r) # NIL THEN RETURN FALSE END;   (* not set *)
  buf[r[2]] := 0C;
  SWI.GetStr(SWI.Addr(ADR(buf)), value);
  RETURN TRUE
END GetVar;
```

R4 = 3 requests the value as a string, with any expression or macro expanded.

### Setting a variable

`OS_SetVarVal` sets a variable. R2 is the length of the value, and R4 is its type: 0 for a string, 1 for a number, 2 for a macro.

```modula2
PROCEDURE SetVar (name, value: ARRAY OF CHAR);
VAR r: SWI.Regs;
BEGIN
  r[0] := SWI.Str(name); r[1] := SWI.Str(value); r[2] := LENGTH(value);
  r[3] := 0; r[4] := 0;
  SWI.CallName("OS_SetVarVal", r)
END SetVar;
```

### Commands

`OS_CLI` runs a `*` command, as if typed at the command line:

```modula2
r[0] := SWI.Str("Set MyApp$State running"); SWI.CallName("OS_CLI", r)
```

## See also

- [Channels and files](../library/05-channels-and-files.md)
- [SWIs](01-swis.md)
- [System recipes](06-system-recipes.md)
