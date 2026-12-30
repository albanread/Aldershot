# !Find

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Find**

!Find finds files and folders by a part of their name. You give it a folder, it looks through every folder inside, and the table fills as it goes. The rest of the desktop carries on while it works.

![!Find: three files found in Documents](pictures/find.jpg)

## How to start

1. Open !Find from Tools in !Launch.
2. Drag a folder from a Filer window to the !Find window, for example Documents. Its name appears in **Look in**.
3. Type a part of the name in **Name has**. Capitals and small letters count as the same.
4. Click **Find**, or press Return.
5. Double-click a file in the table. It opens as it would from the Filer.

## The window

| To do this | Do this |
| --- | --- |
| search one folder and nothing inside it | turn off **Look inside folders** |
| end a long search and keep what it has found | click **Stop** |
| search the folder that a file is in | drag the file to the window |
| search the whole of Home | type `HostFS::Home.$` in **Look in** |

The table shows each name with its type and size. The line above it counts the folders looked in and the names found.

## Advice

- **Choose the folder first.** !Find opens with the whole machine in **Look in**, which is thousands of system files you did not write. Drag in the folder you mean.
- **Type a few letters, not the whole name.** `lett` finds Letter, OldLetters and Newsletter. The letters may be anywhere in the name.
- **Look for an ending with a stroke.** The desktop shows the Linux name `Notes.txt` as `Notes/txt`, so type `/txt` to find such files.
- **Leave the name empty to list everything.** With **Look inside folders** off, that gives you one folder with its types and sizes.
- **If it says "the first 400", ask for less.** The search ends at 400 names. Use a smaller folder or a longer piece of the name.

## More

- [!Ferry](ferry.md), when you want to copy or move what you find
- [!DiskUsage](diskusage.md), to find what takes up room
