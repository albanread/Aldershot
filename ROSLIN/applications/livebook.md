# !Livebook

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Livebook**

A notebook is a page of text with pieces of program in it, and each answer appears below its piece. !Livebook opens Livebook, the notebook for [Elixir](elixir.md) by its own makers, in [!Browser](browser.md). It runs on your machine alone, with no account.

## How to start

1. Open !Livebook from the Languages tab of !Launch. Its icon appears on the icon bar.
2. Wait a little. When Livebook is ready, !Browser opens on its first page.
3. Press MENU on the icon and choose `New notebook`.
4. Click in the code cell, type this, and press Ctrl-Return.

```elixir
for n <- 1..10, do: n * n
```

The ten squares appear below the cell. Add another cell under it, for text or for code. Later cells can use the names that earlier ones made.

## The icon's menu

| To do this | Choose |
| --- | --- |
| Go back to Livebook's first page | `Open Livebook`, or click the icon |
| Begin a notebook | `New notebook` |
| See your notebooks in the Filer | `Notebooks` |
| See why something failed | `Service > Log...` |
| Get back the disc space of packages | `Service > Clear package cache` |
| Keep Livebook going after you quit | `Choices...` |

## Files

Notebooks are `.livemd` files in `Notebooks`, in Home. Double-click one to open it. One from anywhere else is copied there first, and you work on the copy. They are Markdown inside, so [!Edit](edit.md) can read one that you drop on it.

## Advice

- **Save a new notebook into Notebooks.** That is the one folder of your Home that Livebook can see.
- **Copy your data there too.** A cell can read a file in Notebooks, and not one in Documents. For the same reason, a notebook from a stranger cannot read your letters.
- **Quit when you have finished.** Quit stops Livebook and gives its memory back. For a long calculation, open `Choices...` first and turn off "Stop Livebook when I quit".
- **Put packages in the first cell.** `Mix.install([{:kino, "~> 0.14"}])` fetches Kino, which has tables, inputs and pictures. It needs the network the first time.
- **Choose packages without parts in C.** VegaLite, for charts, and Req, for the web, work. Explorer and EXLA do not.
- **Do not close !Browser to stop a calculation.** The notebook goes on running. Stop it in Livebook, or quit !Livebook.

## More

- [The chapter on Livebook](../ROSLINLANG/elixir/riscos/05-livebook.md) says how it is arranged, and what a notebook can reach.
- [The Elixir book](../ROSLINLANG/elixir/README.md) teaches the language.
- [!Services](services.md) shows Livebook among the programs that run in the background.
