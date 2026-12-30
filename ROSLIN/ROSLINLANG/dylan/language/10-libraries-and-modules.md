# Libraries and modules

A Dylan program is a library. A library contains modules, and a module is a set of names. Definitions state which names other modules may use.

On ROSLIN these forms are read, and a program that contains them works, but they do not yet separate names. Every name in a program's files is visible in all of them, and the whole of the language's own library is available from the start. Two definitions of the same name in two files are an error, whatever their modules.

## A program of one file

A program in one file needs no library definition. The `Module:` in its header may be any name.

```dylan
Module: tiny

define function main ()
  format-out("%d\n", 6 * 7);
end function;
```

```text
42
```

A program starts with the function `main`. Code written outside functions, such as the values of `define variable`, is evaluated before it, from the top down.

## Using a library

```
define library NAME
  use dylan;
  use declaritive;
end library;

define module NAME
  use dylan;
  use declaritive;
end module;
```

`use` in the library definition makes these libraries available to a program:

| Library | Provides |
|---|---|
| `declaritive` | windows and their events (see [Windows](../riscos/02-windows.md)) |
| `riscos` | RISC OS commands and the memory of C (see [Calling RISC OS and C](../riscos/03-calling-riscos-and-c.md)). `declaritive` uses it, so a program with windows has it too |
| `testworks` | tests (see [Testing](../library/10-testing.md)) |
| `json` | reading and writing JSON (see [JSON](../riscos/05-json.md)) |
| `gamepane`, `gamepad`, `gamekit` | the game pane, game controllers, and what ROSLIN's games share (see [The game pane](../riscos/06-game-pane.md)) |

`use dylan`, `use common-dylan`, `use io`, `use system` and similar clauses may be written, and have no effect. A program that is to run on another Dylan needs them.

Your own library is a file with the library's name, such as `shapes.dylan`, in a directory named by [`NOD_LIBRARY_PATH`](../guide/02-the-dylan-command.md#settings). `use shapes;` then compiles it with the program. It is simpler to pass the file to `*Dylan` with the others, or to name it in the `.lid`.

## Several files

The `*Dylan` command accepts several files, which form one program:

```
*Dylan library shapes main
```

A `.lid` file names the files of a program. `*Dylan` runs it, and `!DylanIDE` and `!Code` open it as one project. It is a text file:

```
Library: zoo
Files: library
       animals
       main
```

The names in it are written without `.dylan`, and the files are looked for beside the `.lid`. The order matters, because macros must come before the files that use them, and values that are calculated at the start are calculated in this order.

## Exporting

```
define module shapes
  use dylan;
  export <shape>, area, describe;
end module;
```

`export` states which names are intended for other modules. `import:`, `exclude:`, `rename:` and `prefix:` after a `use`, and `create`, are also read. Write them as the program intends, because they tell its readers, and other Dylans, what is public.
