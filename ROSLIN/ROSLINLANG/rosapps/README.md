# ROSLIN Applications

These are the guides to the applications that come with ROSLIN: the word processor, the spreadsheet, the drawing and painting programs, the film and sound editors, the programmer's editor and the games. Most of them are ROSAPPS, ROSLIN's own applications, which are all built in the same way, so what you learn in one applies to the others.

Each guide explains what the application is for, takes you through its first five minutes, and then describes the common tasks step by step, its windows and menus, the files it loads and saves, and some tips. The menus and windows they describe were checked on ROSLIN, and the pictures were taken on it.

Start with [Working with the applications](guide/01-working-with-the-applications.md). It describes the parts the ROSAPPS share: the icon bar menu, the document window, saving and opening, the File, Edit and View menus, and the keys. Each guide after it describes only what its application adds.

## Where the guides are

- In each application: **Help...** on its icon bar menu opens its guide here, in !Browser. Each application also has a `!Help` file, a short summary of its guide. To read it, Shift-double-click the application in a Filer window to open it as a directory, then double-click `!Help`.
- In !ViewHelp, which lists these guides on its front page with the other manuals and searches across them all.
- As files, in `Documents.ROSLINLANG.rosapps` in your Home, if the manuals were installed (!Install offers them with the documents).

## The applications

### Writing, figures and data

| Application | What it is for |
| --- | --- |
| [!Scribe](apps/scribe.md) | letters, reports and other documents: a word processor that reads and writes Word files |
| [!Ledger](apps/ledger.md) | budgets, accounts and tables of figures: a spreadsheet that reads and writes Excel files |
| [The functions of !Ledger](apps/ledger-functions.md) | Every function a formula can have, with an example of each |
| [!Present](apps/present.md) | slides, shown on the whole screen: presentations that read and write PowerPoint files |
| [!Publish](apps/publish.md) | page layout: newsletters, flyers, booklets and books, with frames of text and pictures |
| [!Folio](apps/folio.md) | PDF documents read, marked up, filled in and changed |
| [!PDF](apps/pdf.md) | PDF documents read, searched and printed: small and quick |
| [!Draft](apps/draft.md) | documents written in Markdown, with diagrams drawn from their text |
| [!PageTurner](apps/pageturner.md) | electronic books: read a page at a time, with a shelf |
| [!Workflows](apps/workflows.md) | the steps a document goes through, written down and run |
| [!DataExplorer](apps/dataexplorer.md) | databases: their tables, SQL, a browser of records, and forms |
| [!Daybook and !Contacts](apps/daybook.md) | your calendar, your tasks with reminders, and the people you know |
| [!Purlin](apps/purlin.md) | engineering calculations, worked and explained |

### Impression and Ovation Pro

These two are RISC OS programs, not ROSAPPS, so they have their own menus and keys. Both exchange documents with !Publish.

| Application | What it is for |
| --- | --- |
| Ovation Pro | page layout, with frames of any shape. It is not part of ROSLIN, but you can download it from its author |
| Impression Style | page layout and long documents. It is not part of ROSLIN, and you need your own copy |

### Drawings, pictures and plans

| Application | What it is for |
| --- | --- |
| [!Trace](apps/trace.md) | drawings and illustrations, and pictures traced to drawings |
| [!Palette](apps/palette.md) | photographs and pictures: retouching, effects and selections |
| [!Canvas](apps/canvas.md) | painting with brushes, as on paper |
| [!FloorPlan](apps/floorplan.md) | plans of a house, a flat or a small office, drawn to scale |
| [!Trammel](apps/trammel.md) | diagrams of processes, computers, networks, software, plans and circuits, with [two examples](apps/trammel-examples.md) and help with [choosing a stencil](apps/trammel-stencils.md). The symbols are shown in the pages for [processes](apps/trammel-processes.md), [computers](apps/trammel-computers.md), [networks](apps/trammel-networks.md), [software](apps/trammel-software.md), [planning](apps/trammel-planning.md) and [engineering](apps/trammel-engineering.md) |
| [!TimePlanner](apps/timeplanner.md) | plans of work: tasks, dates, people and money, with charts of them |
| [!Snazzy](apps/snazzy.md) | textures and text effects, with filters that you can write yourself |
| [!FlickBook](apps/flickbook.md) | drawings that move, a page at a time |

### The Internet

| Application | What it is for |
| --- | --- |
| [!Postbag](apps/postbag.md) | mail: read on your provider's server, written and sent |

### Films and sound

| Application | What it is for |
| --- | --- |
| [!Movies](apps/movies.md) | films for the web, made from clips, pictures, titles and sound |
| [!Studio](apps/studio.md) | sound in tracks: recordings and tunes arranged and mixed |
| [!Tango](apps/tango.md) | music written on a stave and in ABC together, played by voices that you can make |

### Tools

| Application | What it is for |
| --- | --- |
| [!Clipboard](apps/clipboard.md) | everything you copied, as tiles to drag into a window or paste again |
| [!CloseUp](apps/closeup.md) | a magnifier: small text and pictures enlarged on the screen |
| [!Stowage](apps/stowage.md) | the system's applications: removed to make room, put back, added and updated |

### Programming

| Application | What it is for |
| --- | --- |
| [!Code](apps/code.md) | programs in ROSLIN's languages, built, run and debugged |
| [The Task window](apps/taskwin.md) | `*` commands entered and programs run, with the output of each |
| [!Shell](apps/shell.md) | the frame the other applications are built on, with a test page. It is for programmers, and is not installed |

### Games

| Application | What it is for |
| --- | --- |
| [!Cards](apps/cards.md) | card games for one player and for two, and new ones that you add |
| [!Metropole](apps/metropole.md) | a city to plan and run |
| [!Antiquity](apps/antiquity.md) | games of 0 A.D., the strategy game of the ancient world, played and watched |

## Where the applications are

They are in the folders of `Apps`: Office, Media, Internet, Games, Editors and Tools. !Install installs them there unless they were left out when ROSLIN was installed. !Clipboard is on the icon bar. The documents the applications open first, and more to try, are in `Documents.Samples` in your Home. `Samples.Data` contains a database and a workbook, `Samples.Plans` two plans, `Samples.Documents` a document, a presentation and a PDF, `Samples.Trace` drawings, and `Samples.Metropole` cities.

## How your work is looked after

**If another program writes a document's file.** Each application checks its documents' files every two seconds. When another program has written one, a box tells you and offers to read it again, but nothing is read until you choose. If you have changed the document too, Save asks before it writes, and offers Keep mine, Take the file's (your version is discarded), Keep both (your version is saved beside the file, with `-mine` after its name) or Cancel.

**If an application is stopped by a fault, or the power goes.** While a document has changes that are not saved, the application writes a copy of it about once a minute. After a fault it opens a window called Work that was not saved, at once or when you next start the application. Open brings the work back, and Later keeps the copy for another time. Your own file stays as you last saved it until you save.
