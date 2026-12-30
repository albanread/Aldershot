# M45 !ModulaIDE, Modula-2's IDE

!ModulaIDE is where Modula-2 programs and desktop applications are written, run and corrected. This chapter specifies the IDE, the compiler's language server, its debug information, and the samples. The design, with the reasons for it, is `docs/MODULAIDE.md`. The classes of the language are in `docs/MODULA2-CLASSES.md`.

## 1. Purpose

A user makes a program of several modules, or an application whose window is drawn, and sees mistakes as they are typed.

| Path | Content |
|---|---|
| `apps/modulaide/` | The program, its window, its help and its templates |
| `apps/ideshell/`, `apps/dap/dapclient.hpp` | What it shares with the other graphical IDEs |
| `apps/glazier/Languages/modula2` | How a drawn window becomes Modula-2 |
| `src/MacModula2/box/src/lsp.rs` | The language server, `modula2 lsp` |
| `src/MacModula2/src/newm2-llvm/src/debug.rs` | Debug information |
| `samples/modula2/` | The samples |

- A **project** is a directory in `Home.projects.modula2`.
- The **made module** is what !Glazier writes from a window, `MainLayout`. Nobody edits it.
- The **library** is !Modula2's own modules.

## 2. Context

```mermaid
flowchart LR
    U[the user] --> I["!ModulaIDE"]
    I <-->|"LSP, over pipes"| S["modula2 lsp"]
    I -->|"runs, builds"| C["modula2"]
    I <-->|"DAP, over pipes"| D["lldb-dap, from the SDK"]
    D --> P["the program, built with -g"]
    G["!Glazier's editor, in the IDE"] -->|"MainLayout"| F["the project's files"]
    I --> F
    S -->|"reads"| F
```

The window is made with [Declaritive](../key/K13-declaritive.md).

## 3. Behaviour

1. The editor's text goes to the server when typing pauses. The server answers with the errors of every file of the program, and the IDE shows them in Problems and under their lines.
2. A file is saved before a run, a check or a build, and never otherwise without the user's asking.
3. When a window is saved, the made module is written again. An event that has no procedure in the user's module has an empty one added there.
4. Debug builds the program with debug information, without optimisation, beside the project's code. The program made is taken away when debugging ends.
5. A sample is copied into `Home.projects.modula2` before it is opened. A name that is there already is given a number.
6. While a project has changes that are not saved, a copy of it is written to `Choices/ModulaIDE.Recovery` once nothing has changed for five seconds, and at least each minute. If the application is stopped by a fault, its next start offers the copy, to open, to leave for later or to delete. One copy has all the files and windows of the project with changes. A save, Discard and a quit that has asked remove it. The user's own file is written only by a save (`docs/UNSAVED.md`).

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M45-R01 | The errors shown as text is typed shall be those that the compiler gives for the same text. | |
| M45-R02 | The server shall go on answering after a request about a program that is incomplete or wrong. | |
| M45-R03 | A new name shall be written at every use in the project, or nowhere. | |
| M45-R04 | A file of the library shall be shown to read, and shall not be changed. | |
| M45-R05 | Saving a window shall change nothing that is in the user's module already. | |
| M45-R06 | The tree of classes shall show each class under its base, and say which procedures it must still have. | |
| M45-R07 | A shutdown, a quit or another project shall not lose a change without the user's word. | |
| M45-R08 | A program built with `-g` shall have debug information for its own modules: a line for each statement, and each procedure, parameter and variable with its type. | |
| M45-R09 | A program built without `-g` shall have none. | |
| M45-R10 | Every sample shall run, and shall build into a program that runs without the compiler. | |
| M45-R11 | While !ModulaIDE has a change that is not saved, it shall keep a copy of it in Choices, and shall offer the copy after it has stopped without a proper end. | |

## 5. Tests

| Suite | What |
|---|---|
| `modulaidetest` | R01, R03 to R08, by keys and clicks |
| `recover-modulaide` | R11: killed with two files changed, and started again |
| `samples-modula2`, `samples-modula2x` | R10 |
| `src/MacModula2/tests/lsp/run.py` | R01 to R03, R06 |
| `src/MacModula2/tests/debug/run.py` | R08 and R09, read back with LLVM |
| `src/MacModula2/tests/classes/run.py` | the rules of classes, and the error for each one broken |

## 6. Limits

- Building and debugging need the SDK. Running does not.
- An open array is shown in the debugger by its first element.
- An application's name has nine letters at most, because the Wimp finds its icon by it.
