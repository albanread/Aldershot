# !Ferry

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Ferry**

!Ferry shows two folders side by side in one window, and copies or moves files from one to the other with a single key. It suits anybody who tidies a lot of files and likes to keep both hands on the keyboard. It works beside the Filer, and you can drag files between the two.

![!Ferry: Home at the left and Documents at the right, with the keys along the foot](pictures/ferry.jpg)

## How to start

1. Open !Ferry from Tools in !Launch, and click its icon on the icon bar.
2. The left side shows Home and the right side shows Documents. The side with the dark blue path is the active one.
3. Press Tab to change sides. Move with the cursor keys, press Return to go into a folder, and Delete to come out.
4. Put the marker on a file and press F5. It is copied to the folder on the other side.

## Choose several files

| To do this | Do this |
| --- | --- |
| select a file | Insert, or click it with ADJUST |
| select by name | type `+`, then a pattern after the `*`, such as `/txt`, and press Return |
| deselect by name | type `-` and do the same |
| select all, none, or the others | Ctrl-A, Ctrl-Z, Ctrl-V |

In a pattern, `*` stands for any letters and `#` for one. A selected file has a coloured row. When none is selected, the keys act on the file under the marker.

## Keys

The bar at the foot shows F1 to F10. Hold Shift or Ctrl and it shows what they do then. You can click it too.

| Key | What it does |
| --- | --- |
| F3, Shift-F3 | look at a file as text, or as hex |
| F4 | edit it |
| F5, F6 | copy, move |
| Shift-F5, Shift-F6 | copy under another name, rename |
| F7, F8 | new directory, delete (press Y to agree) |
| Shift-F9 | Compare: select what the other side lacks, or has older |
| Shift-F10 | Synchronise: copy those from the active side to the other |
| Shift-F7, Shift-F2 | add this folder to the hotlist, open the hotlist |
| Ctrl-F6 | use the other side to show the first lines of the marked file |
| Ctrl-F7 to Ctrl-F10 | sort by name, type, size or date |
| Ctrl-F | go to a name as you type it |

## Commands

Type a command at any time and press Return. It runs in the active folder, and what it prints appears above the line. Ctrl-N puts the marked file's name into the line, and Ctrl-T the other folder's path. Ctrl-Up brings back the last command, and Ctrl-O shows or hides the output.

## Advice

- **Look for the dark blue path before you press F6 or F8.** Both act on the active side.
- **Use Compare before Synchronise.** Shift-F9 selects the files and copies nothing. From rr40, Shift-F10 copies only what is still selected, so deselect what you want to leave out. In rr38 it compares again and copies them all, so press F5 there when you have left one out.
- **Open the folder pairs themselves when you synchronise.** A folder that both sides have already is not looked inside.
- **Open an archive like a folder.** Press Return on a Zip file, select what you want and press F5 to copy it out. From rr40 a folder comes out with all the folders inside it. In rr38 those are left out, although !Ferry says that the folder was copied. Open each one there and copy it too, and check that you have every file before you delete the archive.
- **Close the window when you like.** The icon stays, and both folders are where you left them, even after you quit.

## More

- [!Find](find.md) finds a file whose folder you have forgotten
- [!TaskWin](taskwin.md) is the place for longer work with commands
