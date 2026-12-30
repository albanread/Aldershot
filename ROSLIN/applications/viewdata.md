# !Viewdata

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Viewdata**

A caller for Viewdata boards, the kind of service that Prestel was. Pages have 24 rows of 40 characters in eight colours, drawn with RISC OS's teletext font. ROSLIN has a board of its own to call.

![!Viewdata: the index page of a teletext board](pictures/viewdata.jpg)

## How to start

1. Open [!Services](services.md), choose Viewdata and click Start. This is the board, on your own machine.
2. Open !Viewdata from the Internet tab of !Launch. It calls that board, on port 8023, and shows its first page.
3. Click on the screen, so that it has the keys.
4. Press 2 for the page about the keys, and 0 to go back up.

To call another board, type its address and port at the top and click Connect. !Viewdata remembers them.

## Keys

| Key | What it does |
| --- | --- |
| 1 to 9 | follow a route on the page |
| 0 | up to the page above |
| `*123#` | go to page 123 |
| `#` or Return | the next frame of this page |
| `*#` | the page before |
| `*00` | the same frame again |

The buttons under the screen do the same with the mouse. Index sends `*0#`.

## Writing a message

1. Go to page 3 and choose a message area.
2. Press 9.
3. Type your name and press Return, then the message and Return.

## Advice

- **Click the screen if nothing happens when you type.** The keys may still be going to the address field.
- **Go by page number once you know it.** `*31#` is quicker than two routes from the index.
- **Try `Reveal`, in the menu, on quiz pages.** Teletext pages can hide an answer, and this shows it.
- **Write your own pages in a browser.** The board on this machine answers on port 8024, and its page 6 explains how. Anyone on your local network can read and change the pages while it runs, so stop it in !Services when you have finished.

## More

- !Viewdata is a Tcl and Tk program to read: hold Shift, double-click it, and drag `!RunImage` to an editor. [Tk on ROSLIN](../ROSLINLANG/tcl/tk/01-tk-on-roslin.md) explains the parts.
- [Gleam](../languages/Gleam/README.md) is the language that the board is written in.
