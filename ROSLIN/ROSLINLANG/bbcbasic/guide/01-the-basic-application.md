# The !BASIC application

`!BASIC` is the desktop application that runs BBC BASIC on ROSLIN. It provides a window in which BASIC's own screen is drawn, with the `>` prompt where you type commands and program lines, and it runs BASIC programs that you open from the filer. This chapter describes the application: how to start it, what its window shows, which files it opens and how it behaves when a program starts and ends.

## What is inside the application

`!BASIC` is an [application directory](../glossary.md#a), which is a directory whose name starts with `!`. The filer shows it as a single object and starts it with a double-click. It contains these parts:

| File | What it is |
|---|---|
| `!RunImage` | ROSLIN's application shell, which creates the window and its menu |
| `Editor`, `Layout`, `Keywords` | [The editor](06-the-editor.md): its program, its window and the keywords it knows |
| `Engine-aarch64`, `Engine-x86_64` or `Engine-macos` | The engine, `basengine`: the BBC BASIC interpreter and the parts of RISC OS that it needs |
| `!Boot`, `!Run` | [Obey files](../glossary.md#o) that set the application up and start it |
| `!Sprites`, `!SpritesV`, `Types` | The application's icon and the icons of the BASIC file types |
| `AppConfig` | The settings that tell the shell how to behave for BASIC |
| `Examples` | Example programs, most of them desktop programs written with [Declaritive](../riscos/05-declaritive.md) |

The engine is a complete BBC BASIC system. It contains RISC OS 5's own BBC BASIC interpreter, translated into C, together with RISC OS's text and graphics drivers, the sprite, colour, drawing, font and sound modules, and a filing system. Each `!BASIC` window has its own engine process, so two windows never share variables, programs or screens.

```mermaid
flowchart LR
    Filer["Filer: double-click"]
    Shell["!BASIC shell: window and menu"]
    Engine["basengine: BBC BASIC and its RISC OS"]
    Wimpd["wimpd: the window server"]
    Sound["soundd: the sound server"]
    Filer --> Shell
    Shell -- "keys, mouse" --> Engine
    Engine -- "the screen" --> Shell
    Engine -- "SYS Wimp_..." --> Wimpd
    Engine -- "sound" --> Sound
```

## Starting BBC BASIC

1. Open the directory that holds `!BASIC` in the filer.
2. Double-click `!BASIC`.
3. A window opens. BASIC prints its banner and the amount of memory free, and then the `>` prompt.

The window reports the status `Ready` while BASIC waits at its prompt. Type a command at the prompt and press Return. [The prompt](02-the-prompt.md) describes what you can type there.

`QUIT` at the prompt ends BASIC, as it does on RISC OS. The window stays open with its screen unchanged, and the status becomes `Finished`. The next key you press is not passed to BASIC, but starts BASIC again. To close the window, click its close icon.

When the filer first shows `!BASIC`, it obeys the application's `!Boot` file. That file loads the icons and tells the desktop that `!BASIC` runs BASIC programs, so you can double-click a program even before you have started `!BASIC` yourself.

## The files that !BASIC opens

A RISC OS [file type](../glossary.md#f) is a 12-bit number, written in hexadecimal with `&`, that identifies what a file contains. On ROSLIN a file's type is kept with the Linux file, or is shown in its name by a suffix such as `,ffb`. `!BASIC` knows three types:

| Type | Name | What the file holds | How !BASIC handles it |
|---|---|---|---|
| &FFB | BASIC | A tokenised BBC BASIC program, as `SAVE` writes it | Double-click it, or drop it on the window |
| &FD1 | BASICTxt | A BBC BASIC program kept as plain text | Double-click it, or drop it on the window |
| &FFF | Text | Plain text | Drop it on the window or on the application |

A tokenised program stores each keyword as a single byte, called a [token](../glossary.md#t). A text program holds the keywords spelt out. BASIC reads both, and [program text](../language/01-program-text.md) describes the two forms in full.

The `!Boot` file sets the [aliases](../glossary.md#a) that connect the types to `!BASIC`:

| Variable | Effect |
|---|---|
| `Alias$@RunType_FFB` | A double-clicked &FFB program runs in `!BASIC` |
| `Alias$@RunType_FD1` | A double-clicked &FD1 program runs in `!BASIC` |
| `Alias$@EditType_FFB`, `Alias$@EditType_FD1` | Shift and a double-click opens the program in `!BASIC`'s editor |
| `Alias$BASIC` | `*BASIC -quit FILE` runs FILE without a window |
| `Alias$BASIC64` | The same, under RISC OS's other name for the command |

## Running a program from the filer

When you double-click a program, or drop one on the window, `!BASIC` runs it in this order:

1. The window's title becomes the program's leaf name, up to its first comma.
2. If BASIC or another program has the keyboard, the engine sends it Escape and then types `QUIT`, so that it ends.
3. The engine starts the program with `BASICVFP -quit` and the program's name. The status becomes `Running`.
4. The program draws on the window's screen and reads the keyboard and the mouse.
5. When the program ends, its screen stays as the program left it. The status becomes `Finished`.
6. The next key you press is not passed to BASIC. It starts BASIC again, and BASIC's prompt appears below the program's last output.

A program that ends with an error shows the error's message on the screen, as BASIC reports it.

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Running : program opened
    Running --> Finished : program ends
    Running --> Running : another program opened
    Ready --> Finished : QUIT typed
    Finished --> Ready : any key
    Finished --> Running : program opened
```

When `!BASIC` was started for a single program, for example by a double-click on a program while `!BASIC` was not running, the application ends when you close that program's window. When you start `!BASIC` on its own, it keeps running after its windows close, until you quit the application.

### Where an opened program runs

The engine runs a program in one of two ways, depending on where the file is:

- A program that is directly inside an application directory, such as `!MyApp.!RunImage`, runs where it is. Before it starts, the engine sets the [system variables](../glossary.md#s) `MyApp$Dir` to the application directory and `MyApp$Path` to that directory followed by `.`, as the application's own `!Run` file would.
- Any other program is copied into the engine's session directory and runs from the copy. The variable `BT$Dir` names the directory that holds the copy, and for a program called `Prog`, `Prog$Dir` names the directory that the program was opened from. A program kept as text whose name ends in `,fd1` or `,fff` is first copied to a name without the suffix, because BASIC would otherwise read the suffix as part of the file's name.

A program that runs from a copy and writes files beside itself writes them beside the copy, in a temporary directory that is removed when the window closes. To keep files, write them to the program's own directory, as in `"<Prog$Dir>.Results"`, to a directory named by a full path, or to the user's choices directory through `<Choices$Write>`. [Files and RISC OS names](../riscos/03-files-and-names.md) explains how names reach Linux files.

The program in the window has 16 MB of memory for its program and variables. An application's program, which runs where it is, has the same 16 MB, because `!BASIC` sets the slot for the next program to 16 MB when it starts. [Memory and indirection](../language/10-memory-and-indirection.md) describes how BASIC divides that memory.

## The window and the screen

BASIC has its own screen, which RISC OS calls the VDU screen. The screen has a [screen mode](../glossary.md#m), which is a size in pixels, a number of colours and a text grid. The window shows that screen, scaled to the window's size, and the window adjusts to the screen's shape whenever the mode changes. The engine starts with a screen of 640 by 480 pixels. The largest screen is 1920 by 1200 pixels.

- Text and graphics that BASIC draws appear in the window immediately. The engine redraws the window up to 50 times a second.
- The screen uses RISC OS's coordinates. A graphics point is given in [OS units](../glossary.md#o), with (0,0) at the bottom left, and a pixel is two OS units in most modes. [Screen modes and colours](../library/08-screen-modes-and-colour.md) and [drawing](../library/09-drawing.md) describe the details.
- The window's menu can save a picture of the screen, under the name `Screen`, and can print the screen. The screen is printed as a picture, a single 32-bit sprite at 90 dots per inch, on one page.

### Keys and the mouse

The window passes keys to BASIC only while it has the input focus, which RISC OS calls the [caret](../glossary.md#c).

- Ordinary characters, Return, Delete, Backspace, Tab and Escape reach BASIC as their character codes.
- The function keys, Copy (End on a PC keyboard) and the cursor keys reach BASIC as the codes &80 to &AF: &80 to &8F plain, &90 to &9F with Shift and &A0 to &AF with Ctrl. [Keys and characters](../appendix/05-keys-and-characters.md) lists them.
- While the caret is in the window, `INKEY` with a negative number, which tests one key, detects the keys you hold down.
- The pointer's position and the SELECT and ADJUST buttons reach `MOUSE`. A press is never missed. If you release the button before the program reads it, the engine keeps it pressed until the program has read it, or until a short time has passed.

## The examples

The `Examples` directory inside `!BASIC` contains programs that you can open straight away. Most of them show desktop programming through [Declaritive](../riscos/05-declaritive.md):

| Example | What it shows |
|---|---|
| `Hello` | A window from a description, a button and a reply when it is pressed |
| `Events` | One window that reports each kind of event |
| `Clock` | A window updated by a timer |
| `Board` | A drawing whose counters are dragged and clicked |
| `Notes` | Rich text, with bold, italic and headings |
| `Outline` | Two trees whose rows are dragged into order, and from one to the other |
| `Launcher` | Starting other tasks |
| `Loan` | A form with calculated results |
| `Science` | A calculator laid out as a grid |
| `Tasks` | A list that you add to and change |
| `Tree` | A tree of rows with columns |

To read an example, open it in a text editor. To change one, copy it out of the application first, because the application's directory can be replaced when ROSLIN is updated.

## Editing programs

`!BASIC` has its own editor, which [the editor](06-the-editor.md) describes. Hold Shift and double-click a program to edit it there, or choose **Program**, **Edit this program** from the window's menu. **Program**, **New program in the editor** starts a new one. The editor runs the program beside its text, takes you to the line of an error, and can stop the program at a line to show its variables.

Other editors work too:

- Edit, RISC OS's own text editor, opens a tokenised &FFB program as text and saves it tokenised again, so you can edit a `SAVE`d program directly.
- StrongED has a BASIC mode that colours the program, runs it with `BASIC -quit` and opens the help for the keyword under the caret.
- Any editor can write a program as text. Save it with the type &FD1 (BASICTxt) or &FFF (Text), and omit the line numbers if you wish, because BASIC numbers the lines as it loads them.

BASIC's own `EDIT` command expects RISC OS's full-screen BASIC editor. In `!BASIC` that editor is not present, and `EDIT` returns to the prompt without opening anything. Use **Program**, **Edit this program** instead.

## See also

- [The prompt](02-the-prompt.md), for working at BASIC's `>` prompt.
- [Running programs](03-running-programs.md), for running programs without a window, from task windows and from other programs.
- [A first session](04-a-first-session.md), for writing and running a first program step by step.
- [The editor](06-the-editor.md), for writing, running and debugging a program in `!BASIC`'s editor.
