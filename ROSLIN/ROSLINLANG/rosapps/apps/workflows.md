# !Workflows

!Workflows records the steps of a piece of work, so that they can be repeated in the same way, for example notes made into a typeset PDF by way of !Draft and !Scribe. A workflow states its inputs, its outputs, its stages and its tests. !Workflows shows it as a page, with the stages drawn as a flowchart, and runs it. A workflow is a Tcl script, and can be written by hand in the source view or recorded while you do the work yourself.

## The first five minutes

1. Double-click `Apps.Office.!Workflows`. A new workflow opens: "Notes in Markdown, typeset as a PDF". Its page shows the input (`notes`, a Markdown file) and the output (`report`, a PDF), its two stages drawn as a flowchart, and its test.
2. Drag a Markdown file from a Filer window onto the page. It becomes the workflow's input.
3. Click Run in the properties pane (or choose Workflow > Run). The stages are run one after another. Each is coloured on the page as it runs, and the pane shows how the run ended.
4. Click the toolbar's Source button to see the Tcl the workflow is made of.

![!Workflows with a new workflow](../pictures/workflows-01.jpg)

## Common tasks

### Running a workflow

1. Drop a file on the page for each of its inputs. Until each input has one, Run reports which is missing.
2. Choose Workflow > Run, or click Run in the pane. The stages run in the shell's task window, in order.
3. Each stage is coloured on the page according to its result. The pane's Run part shows when it last ran and the result.
4. Workflow > Stop stops a run.

### Testing it

Workflow > Test, or the pane's Test, runs the workflow's tests. Each test runs the workflow on its own files and checks the output. The page shows which passed.

### Recording one

1. Save the workflow first, because the recording is written to its file.
2. Choose Workflow > Record, or click Record in the pane.
3. Do the work in the other applications: open the input, change it, export it.
4. Choose Workflow > Stop. Your actions are written into the workflow as stages, before its first test, and the pane shows how many steps were recorded.

### Writing one by hand

Choose Show > Source, or click the toolbar's Source button, and write the Tcl. A new workflow contains this:

```
workflow "New workflow" {
    help "Notes in Markdown, typeset as a PDF"
    input  notes  -type md  -help "the notes, in Markdown"
    output report -type pdf

    stage "to HTML" {
        set d [rosapps::open Draft $notes]
        rosapps::export $d html [work notes.html]
        rosapps::close $d
    }
    stage "typeset" {
        set w [rosapps::open Scribe [work notes.html]]
        rosapps::export $w pdf $report
        rosapps::close $w
    }

    test "notes become a PDF" {
        run notes=Tests/notes.md
        check {[file size $report] > 1000} "the PDF is too small"
    }
}
```

Each `input` and `output` has a name and a type. A stage opens a document in an application (`rosapps::open`), exports it (`rosapps::export`) and closes it. `work` names a file in the run's own working directory. A test runs the workflow on its own files (`run`) and checks the output (`check`). The same workflow runs from a task window with `*Workflow run` and `*Workflow test`.

Show > Side by side shows the source and the page together, and the page is redrawn as you type.

## The window

- **The palette** has the selection tool and the text tool.
- **The properties pane** has the workflow's Name, how many Stages and Tests it has, its Inputs (and the file each has been given), Run (when it last ran, with Run, Test and Record), and the view.
- **The inspector** shows the view and the line containing the caret.

## The menus

| Menu | Items |
| --- | --- |
| Workflow | Run, Test, Record, Stop |
| Show | Page, Source, Side by side |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| Workflow (&A6C) | yes | saved: !Workflows' own type |
| any file | dropped on the page: an input | |
| HTML (&FAF) | | File > Export web page... |
| Text (&FFF) | | File > Export text... |

## Tips

- The page draws each stage with the applications it opens, as in "typeset (Scribe)".
- Run a workflow's tests after changing it, before running it on real work.
- A workflow is a text file of Tcl, so it can be kept in Git with the documents it makes.
