# !Workflows

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Workflows**

For work that you do again and again in the same steps, such as notes made into a PDF by way of !Draft and !Scribe. You write the steps down once, or let !Workflows record them. After that one click does them all, and the applications' windows stay shut.

![!Workflows: a workflow that turns notes into a PDF, drawn as a flowchart](pictures/workflows.jpg)

## How to start

1. Write a few lines in [!Draft](draft.md), and save them as a Markdown file.
2. Open !Workflows from the Office tab of !Launch. A workflow opens that makes a PDF from notes in Markdown. Its two stages are drawn as a flowchart.
3. Press F3, type a name, and drag the icon to a Filer window. A workflow is run from its file, so it needs a name first.
4. Drag your Markdown file onto the page. It becomes the input.
5. Click Run in the properties pane, at the right. Each stage turns green as it is done, or red if it fails.

The end of the log at the foot of the page gives the PDF's name and place. Each run has a directory of its own, in Choices.Tcl.Runs in Home.

## Recording your own

1. Save the workflow, and drop its input on the page.
2. Choose Workflow > Record.
3. Do the work in the other applications: open the file, change it, export it.
4. Choose Workflow > Stop. What you did is now in the workflow, a stage for each document.

## What a workflow looks like

The toolbar's last button changes between the page and the source, which is a script in Tcl. A stage opens a document, exports it and closes it:

```
stage "typeset" {
    set w [rosapps::open Scribe [work notes.html]]
    rosapps::export $w pdf $report
    rosapps::close $w
}
```

Show > Side by side has both, and the page follows as you type.

## Advice

- **Change the one that opens.** Your first workflow is probably the sample with another application or another export in it.
- **Give each input a type, as in `-type md`.** A file that you drop then goes to the input it suits.
- **Keep the stages small.** When one turns red, you know which part to look at, and the log at the foot says why.
- **Write a test, with a small file of its own.** The sample's test looks for `notes.md` in a directory called `Tests`, beside the workflow, so put a file there. Workflow > Test then says whether all is still well after a change.
- **Copy the result out of the run's directory.** The runs collect in Choices, and you will want to clear them now and then.
- **Run it from a task window too.** Type `*Workflow run`, the workflow's file name, and `notes=` with the name of your notes. The same line can go in an Obey file.

## More

- [The full guide to !Workflows](../ROSLINLANG/rosapps/apps/workflows.md).
- [Workflows in the Tcl book](../ROSLINLANG/tcl/riscos/08-workflows.md) has every command that a stage can use.
- [!Draft](draft.md) and [!Scribe](scribe.md) are the two that the sample uses. [!Tcl](tcl.md) is the language, and [!TaskWin](taskwin.md) the task window.
