# !Code

!Code is the programmer's editor. It edits programs in C, C++ and Mojo above all, and in the other languages of ROSLIN, with each file in a tab. For C, C++, Mojo, Gleam, Dylan, Oberon, Modula-2 and Beef it has language servers, so it marks mistakes as you type, completes names and jumps to where a name is defined. It builds and runs a project, in a task window, in !GraphTask, in !GamePane or on the desktop, debugs it a step at a time, and keeps it in Git. New projects are created from templates and samples.

This chapter is about the editor. Each language's own book on the shelf explains how its programs are written.

## The first five minutes

1. Open `Apps.Editors` and double-click !Code. A window opens with an empty tab, Untitled 1.
2. Open the window's menu (Menu over the text), then Project > New from sample.... Choose a sample from the tiles, say a game in C (the badge on a tile shows its language, and Find narrows the choice), give it a name and click Create. The project opens, with its main file in front and the properties pane's Project tab showing its files.
3. Click the palette's Build button (the hammer). The build runs, and its output appears in the Output tab, beside the files' tabs. Any mistake is marked in the text, and the palette's next-error button moves to it.
4. Click the Run button (the green triangle). The program runs.
5. Change a line, and press Ctrl-S to save the file.

![!Code with an empty tab](../pictures/code-01.jpg)

## Common tasks

### Files and tabs

- Drop a file on !Code's icon or window to open it in a new tab. Drop a directory to open it as a project.
- The Tabs menu has New tab, Close tab, Next tab and Previous tab. Tabs > Save all saves every changed file.
- The properties pane's Files tab lists the open files and shows each one's language.
- Code > Go to file... opens a file of the project by its name, and Go to line... goes to a line.

### Finding and replacing

Ctrl-F shows the Find part of the properties pane. Type the text to look for and click Next. F3 finds the next match and Shift-F3 the previous one. Change replaces the selected match with the Replace with text, and Change all does so throughout the file.

- **Match case** distinguishes capitals from lower case letters. **Whole words** finds `plant` but not `plants`.
- **Regular expression** treats what you type as a pattern. For example, `count_\w+` finds every name that begins `count_`, and `^#` finds a line that begins with `#`. The text matched by a bracketed part of the pattern can be inserted by its number: `(\w+), (\w+)` replaced with `$2, $1` swaps two words, and `$1_old` adds `_old` after the first.

**In all of a project's files:** click Search project in the Find part, or choose Code > Search project. Ctrl-F3 searches for the selected text. The matches are listed file by file in a tab called Search. Click a line, or press Return on it, to go there, and use Code > Back to return to the list. Escape stops a long search. An open file is searched as it appears in its tab, whether saved or not. Files named in a `.gitignore`, files created by a build and files that are not text are omitted.

**To replace in all of them:** type the Replace with text and click Preview changes. The Search tab shows each line as it is, marked `-`, and as it will be, marked `+`. Put the caret on a line and press Delete to leave that line unchanged. Make changes then makes the remaining changes, with each file in its own tab. Nothing is saved until you save it. Tabs > Save all saves all the changes, and one Undo in a file reverses that file's changes.

### Help from the language servers

C, C++, Mojo, Gleam, Dylan, Oberon, Modula-2 and Beef have language servers. A language must be installed for its server to work, and a server need not answer every key here. Dylan's does not complete, rename or format, and Oberon's does not format.

| Key | What it does |
| --- | --- |
| F1 | information about the name at the caret (Code > Information) |
| Ctrl-Space | completes the name being typed (Code > Complete) |
| Tab, Shift-Tab | in a call just completed, moves to the next parameter, or the previous one |
| F4, or Alt-click | goes to where the name is defined (Code > Go to definition) |
| Shift-F4 | lists where it is used (Code > Find references) |
| F2 | renames it everywhere (Code > Rename...) |
| Ctrl-Shift-F | lays the file out tidily (Code > Format) |
| F8 | goes to the next marked mistake |
| Ctrl-F7, Ctrl-Shift-F7 | goes to the next change since the last commit, or the previous one (Git > Next change) |
| Ctrl-F8 | offers a fix for the mistake at the caret (Code > Quick fix) |
| Ctrl-F4 | switches between a C file and its header (Code > Header or source) |
| Ctrl-Shift-O | lists the file's functions and types (Code > Outline) |

When the completed name is a function's, its parameters are inserted with it and the first is selected. Type over it, press Tab, and type over the next. Tab after the last parameter moves the caret after the call, and Escape leaves the rest unchanged. If the name needs an `#include` or an import that the file does not have, the list shows what will be added, and it is inserted at the top of the file. One Undo removes the name and everything inserted with it.

Code > Back and Forward return to where the caret was before a jump. Code > Comment out turns the selected lines into a comment, or back into code.

### Folding

A block of lines can be shown as its first line only. A block is whatever is indented under a line, such as a function, a loop or a class.

- A line that begins a block has a small arrow beside it in the margin. Click the arrow to close the block, and again to open it. A closed block shows how many lines it contains, and a click there opens it too.
- Ctrl-K then Ctrl-L closes or opens the block the caret is in (Code > Fold or unfold). Ctrl-K then Ctrl-0 closes every block in the file, and Ctrl-K then Ctrl-J opens them all.
- A block opens automatically when you go to something in it, such as a match from Find, a mistake or a line you ask for.
- A click on a closed block's line number selects the whole block, ready to cut or copy.

### Projects

- Project > New, then a type, asks only for a name and creates the project. Project > New project... offers every choice, and New from sample... starts from one of ROSLIN's samples.
- Project > Open recent lists the projects opened previously. When !Code starts, it reopens the most recent.
- Build, Run, Build all, Clean and Stop are in the Project menu and on the palette. Project > Next error and Previous error move between the mistakes a build found.
- Project > Run in task window, Run in GraphTask, Run in GamePane and Run on the desktop choose where Run runs the program. Build for the desktop and Build for where Run runs build it for that place.
- Project > Build file and Run file build or run the front file on its own, without a project. For a Logo, Tcl or Lua file, which has nothing to build, Build and Build file are called Check and Check file, and they check it.
- Project > Deploy to Apps makes the project's application for the desktop and copies it into `Apps` in your Home, so that a double-click there starts it. If an application of the same name is there and !Code did not make it, it is left as it is.
- Project > New Gleam service creates a service for ROSLIN's service manager, and Install as a service installs it.

### Debugging

Programs in C, C++, Mojo, Beef, Modula-2, Python and Lua can be debugged.

1. Put the caret on a line and choose Debug > Toggle breakpoint, or click the palette's breakpoint button, to stop there.
2. Click the palette's debug button, or Debug > Start debugging. The program runs until it reaches a breakpoint.
3. Step over, Step into and Step out move a line at a time, Continue resumes the program, and Stop debugging ends it.
4. Debug > Watch... tracks the value of an expression, and Breakpoint condition... stops at a breakpoint only when a condition is true. Debug > Attach to a program... debugs a program already running.

### Languages that are not on this machine

!Stowage can remove a language that you do not use. !Code still opens, colours, edits and saves its files. What would build, run or debug them is shaded in the menus and the toolbar, and the line at the foot of the window says why, for example "Dylan is not on this machine: !Stowage puts it back". New project... offers the languages that are here.

Put the language back from !Stowage's Removed page, and !Code offers it again within a second or so. You do not have to restart either program.

C, C++ and Mojo come and go together, with make and the compiler for BBC BASIC.

### Git

The Git menu has Status, Changes and History; Commit... and Commit all...; Pull, Push and Fetch; New branch... and Switch to...; Clone...; Make a repository. The properties pane's Git part shows the same.

**What you have changed.** In a file that is in Git, the edge beside the line numbers shows what has changed since the last commit: a green bar beside added lines, a blue bar beside changed lines, and a red wedge where lines were removed. The marks follow what you type, whether saved or not, and disappear when you commit.

- Ctrl-F7 goes to the next change and Ctrl-Shift-F7 to the previous one (Git > Next change and Previous change).
- Git > Revert change restores the change at the caret to its state at the last commit. Undo restores your change.
- Git > Show changes lists this file's changes in a tab called Changes, showing each line as it was, marked `-`, and as it is now, marked `+`, with a few lines around them. Git > Changes lists those of every file in the repository. Click a line, or press Return on it, to go there.

## The window

- **The palette**: Build, Run and Stop; Start debugging, Continue, Step over, Step into, Step out and Stop debugging; Toggle breakpoint; Next error.
- **The tabs**, along the top of the text, one for each file.
- **The properties pane** has six parts: Files, Project, Find, Code, Debug and Git.
- **The inspector**: the line and column of the caret, and the file's language.

!Code has its own keys, so F3 and Ctrl-P do not open the shell's Save as box or print here. Use File > Save as... and File > Print instead.

## The keys for projects and debugging

| Key | What it does |
| --- | --- |
| Ctrl-Shift-B, Ctrl-F5 | builds, runs |
| F7 | changes where Run runs the program |
| Shift-F6 | builds for where Run runs |
| Ctrl-F6 | builds for the desktop |
| Shift-F8 | goes to the previous mistake |
| F9 | puts a breakpoint on the line, or removes it |
| F5, Shift-F5 | starts debugging or continues, stops debugging |
| F6 | pauses the program |
| F10, F11, Shift-F11 | steps over, into, out |
| Ctrl-P, Ctrl-G | goes to a file of the project, to a line |
| Ctrl-Tab | goes to the next tab |

## The menus

| Menu | Items |
| --- | --- |
| Code | Go to definition, Find references, Rename..., Information, Complete, Format, Outline; Comment out, Go to line...; Go to file..., Go to symbol...; Back, Forward; Quick fix, Header or source; Search project; Fold or unfold, Fold all, Unfold all |
| Tabs | New tab, Close tab, Next tab, Previous tab; Save all |
| Project | New, Open recent; Build, Run, Build all, Clean, Stop; Next error, Previous error; Compile flags; Build file, Run file; Run in task window, Run in GraphTask, Run in GamePane, Run on the desktop; Build for the desktop, Build for where Run runs; New Gleam service, Install as a service; New project..., New from sample...; Deploy to Apps |
| Debug | Start debugging, Continue, Step over, Step into, Step out, Stop debugging; Toggle breakpoint, Clear breakpoints; Breakpoint condition..., Watch...; Attach to a program... |
| Git | Status, Changes, History; Commit..., Commit all...; Pull, Push, Fetch; New branch..., Switch to...; Clone..., Make a repository; Next change, Previous change, Revert change, Show changes |

## Files

!Code opens program text of every language ROSLIN has: C and C++, Mojo, Gleam, BBC BASIC, Lua, Tcl, Python, Makefiles, and the rest, each coloured by its language. Mojo (&A6E) and Gleam (&A69) files open in it when double-clicked, and others are dropped on it. A file is saved with its own type. A new file gets the type of the extension it is named with: `hello.exs` is an Elixir script, `tool.py` a Python program, and a name without such an extension is Text. File > Export text... saves it as Text (&FFF). A directory dropped on it is opened as a project.

## Tips

- The samples in `Documents.Samples.Languages` can be viewed in the Filer. New from sample... makes your own copy of one to change, in `Home.projects`.
- A language server takes a moment to read a large project the first time, and the marks appear when it has finished.
- If another program changes a file that you have open, !Code reads it again. If you have changed it too, !Code asks before it saves, builds or runs, and offers Keep mine, Take the file's or Keep both, which saves your version in a file beside it with `-mine` after its name.
- Keep each project in Git (Git > Make a repository), and commit before a large change.
