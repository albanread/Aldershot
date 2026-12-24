# Worked examples

Each example starts at the prompt of a new Task window: press Ctrl-F12. Type each line exactly as shown, and press Return after it.

## 1. Look around

```
Cat
Dir Documents
Cat
Back
```

The first `*Cat` lists the current directory. `*Dir Documents` makes the folder `Documents` inside it the current directory, and the line at the foot and the window's title change to show this. The second `*Cat` lists that folder. `*Back` returns to the directory you were in before. If you have no `Documents` folder here, the second block fails with an error. In that case, use the name of a folder from the first catalogue instead.

## 2. Make a folder, and a file in it

```
CDir Practice
Dir Practice
Echo Hello from the Task window
Time
Cat
Back
```

`*CDir` creates a folder, and `*Dir` moves into it. `*Echo` prints its words, and `*Time` prints the day, the date and the time. Each has its own block, marked `ok`. The `*Cat` shows that the folder is still empty, because `*Echo` printed to the window and not to a file. Open the folder in the filer to see it.

## 3. Have a line back

1. Enter `Help Copy`.
2. Press Up. `Help Copy` is at the prompt again.
3. Press Ctrl-U to delete it, then type `Help Rename` and press Return.
4. Press Ctrl-R and type `cop`. The line at the foot shows `Find in history: cop`, and `Help Copy` returns to the prompt.
5. Press Escape. The search ends, and the prompt is empty again, as it was before you pressed Ctrl-R.

## 4. When a command fails

```
Dir NoSuchFolder
sh -c "exit 3"
```

The first block reports that there is no such folder, and is marked `failed`. The second runs a Linux program, the shell, which ends with the return code 3. Its block prints nothing, and is marked `failed (3)`. `*Show Sys$ReturnCode` prints that code.

## 5. Stop a command

```
sh -c "sleep 30"
```

The block's line shows `running` and counts the seconds, and the line at the foot shows `Escape stops it`. Press Escape. The program is stopped, and its block is marked `failed (130)`, which is 128 plus the number of the interrupt signal, 2.

## 6. Find a command you do not know

Suppose you want to create a folder, but do not know the command. Type `Mk`. The line at the foot tells you that no command starts with it, and that `*Help` lists the groups. Enter `Help`, then `Help Filing`, which is the group of commands for files and folders, and you will find `*CDir` there. Type `Dir` and look at the list. CDir is included, because a word inside its name starts with what you typed. Press Down until CDir is chosen, and the line at the foot shows `*CDir <directory>`. Press Tab, type ` Notes` and press Return.

To copy a file into the new folder, type `Copy letter No` and press Tab, which inserts `Notes.`. Type `letter` after it and press Return. The line entered is `*Copy letter Notes.letter`.

## 7. Several lines at once, and keeping the result

1. Select these three lines in this book, and copy them:

   ```
   Set Greeting Good morning
   Show Greeting
   Time
   ```

2. Click in the Task window and press Ctrl-Shift-V. The three lines appear at the prompt, with a `*` before each. Nothing has run yet.
3. Press Return. The three lines are entered one after another, each in its own block.
4. Click in the `*Show Greeting` block and choose **Session**, **Copy output**. The clipboard now contains the output of `*Show`.
5. Choose **File**, **Save**, and drag the icon to a filer window. The whole session is saved as a text file, `Session`.
