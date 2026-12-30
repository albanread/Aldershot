# K19 Printing

This component is ROSLIN's printer driver, print queue and printer manager. A program prints as it does on RISC OS: it opens `printer:`, selects a job, gives the parts of each page as rectangles and redraws each rectangle when asked. Each page becomes a page of a vector PDF. Closing `printer:` puts the job in a shared queue on disc and sends it at once to the default printer, which is a directory of PDF files, a CUPS queue or a network printer reached by IPP.

## 1. Purpose

RISC OS programs print through PDriver, RISC OS's printer driver interface, which programs call as [SWIs](../glossary.md#s). On RISC OS, PDriver is a [module](../glossary.md#m) that intercepts the program's drawing while a page is redrawn, and the printer manager `!Printers` chooses where jobs go. ROSLIN has no modules (see [the SWI layer](K05-swi-layer.md)). This component gives ROSLIN's own programs a typed C interface with one call for each PDriver SWI. It gives programs written for RISC OS the PDriver SWIs and the `printer:` file name, answered inside the program. It also gives the desktop a printer manager that speaks RISC OS's printer messages, so that RISC OS applications such as Edit and Draw print from their menus.

The component turns every job into a PDF. A PDF can be kept as a file, read by any PDF reader, handed to CUPS or sent to a printer that accepts PDF. For a network printer that accepts no PDF, the component converts the PDF to PWG Raster, the raster format that every driverless printer accepts.

## 2. Scope and context

The component covers:

- the printer driver: the job and rectangle calls, the building of the PDF and the drawing of each rectangle on the page (`libriscos/pdriver.cpp`, `libriscos/riscos_pdriver.h`);
- the printers, the choices and the queue: listing printers, choosing the default, queueing and delivering jobs, and following them (`libriscos/printers.cpp`, `libriscos/printers_internal.h`);
- the IPP client and the multicast DNS search for network printers (`libriscos/ipp.c`, `libriscos/ipp.h`, `libriscos/mdns.c`, `libriscos/mdnsfind.c`, `libriscos/mdnscell.c`, `libriscos/mdns.h`, `libriscos/printtext.h`);
- the register-layer veneer that serves the PDriver SWIs and the `printer:` file handles (`libriscos/swix_pdriver.cpp`);
- the sender `roslin-ipp` (`apps/printers/ippsend.cpp`);
- the printer manager `!Printers` (`apps/printers/printers.cpp`);
- the commands `*PrintTo` and `*Printers`.

BBC BASIC programs reach the same jobs through `apps/basic/print_bridge.c`, which [BBC BASIC](K15-bbc-basic.md) describes.

It does not cover the painting calls that a rectangle's drawing uses, which [the Wimp client](K03-libriscos-wimp.md) describes, or the VDU picture into which RISC OS programs draw, which [the Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) describes. The Font Manager and the Draw module belong to [the graphics SWIs](K07-swi-graphics.md). The PDF rasteriser that `roslin-ipp` uses belongs to [web and documents](../minor/M11-web-documents.md).

Terms used throughout:

- **Skia** is the 2D graphics library that ROSLIN draws with. Its PDF back end, SkPDF, writes each page as a PDF page.
- **CUPS** is the Common Unix Printing System, the usual print service on Linux. Its commands `lp`, `lpstat` and `cancel` submit, list and cancel jobs.
- **Multicast DNS** and **DNS-SD** (DNS service discovery) are the protocols by which printers on the local network announce themselves without a DNS server.
- A **millipoint** is 1/72000 inch. On paper an [OS unit](../glossary.md#o) is 400 millipoints, so an inch is 180 OS units.
- The **rectangle loop** is PDriver's way of drawing a page. The program gives each part of the page as a rectangle with an id, a box in OS units, a transformation matrix, a position on the paper in millipoints and a background colour. It then calls DrawPage, draws the rectangle it is given, and calls GetRectangle until it is told there are no more.
- A **spool file** is the PDF being made for an open job, `Queue/spool-PID-N.pdf`, where PID is the process id. It becomes `Queue/N.pdf` once the job is queued.
- A **job record** is the text file `Queue/N.job` that describes queue job N.
- The **PDF printer** is the printer named `PDF`, which is always present. It writes each job's PDF into a directory.
- The **default printer** is the printer that every job goes to. It is the printer named in the choice file `PrintTo`, or the PDF printer when there is no such file.
- A **driverless printer** is an IPP Everywhere or AirPrint printer. It needs no driver on the computer, because it accepts standard document formats over IPP.
- **IPP** is the Internet Printing Protocol: binary requests and replies carried in HTTP POST messages, usually on TCP port 631.
- **PWG Raster** is the format `image/pwg-raster` (PWG 5102.4): a stream of page headers and run-length coded lines of pixels.
- The **printer protocol** is the set of Wimp [messages](../glossary.md#m) &80140 to &80147 by which a RISC OS application asks the printer manager to print a file.

The data base under `$ROSLIN_HOME` is described in [the file layout](../01-high-level-design.md#111-the-layout-of-a-machine).

```mermaid
flowchart LR
    App["ROSLIN program"]
    RApp["RISC OS program"]
    Swix["swix_pdriver.cpp: SWIs and printer:"]
    Drv["pdriver.cpp: jobs, rectangles, SkPDF"]
    Q["printers.cpp: choices and queue"]
    Dir["Queue directory on disc"]
    PDF["PDF directory"]
    Cups["CUPS: lp, lpstat, cancel"]
    Ipp["roslin-ipp"]
    Net["Network printer"]
    Mgr["!Printers"]
    App --> Drv
    RApp --> Swix
    Swix --> Drv
    Drv --> Q
    Q --> Dir
    Q --> PDF
    Q --> Cups
    Q -- "fork and exec" --> Ipp
    Ipp -- "IPP over HTTP" --> Net
    Mgr --> Q
    RApp -- "printer protocol" --> Mgr
```

## 3. Responsibilities

The component:

1. implements the PDriver calls Info, SetInfo, CheckFeatures, PageSize, SetPageSize, SelectJob, CurrentJob, EndJob, AbortJob, CancelJob, EnumerateJobs, DeclareFont, GiveRectangle, DrawPage and GetRectangle as a C interface, one call per SWI;
2. draws each rectangle straight onto a page of a PDF made by SkPDF, so that shapes become paths, outline-font text stays text that a PDF reader can search, and sprites and pixels become images;
3. sends [libriscos](../glossary.md#l)'s painting calls to the page while a rectangle is drawn;
4. prints a window's work area, a block of the program's own pixels or a page of a [ROSAPPS](K14-rosapps.md) engine;
5. answers the PDriver SWIs and opens `printer:` as a file for programs written for RISC OS, keeping their drawing in order on the page;
6. prints, as plain text, the bytes written to a `printer:` handle that drew no page;
7. keeps the printer choices in files and reads them afresh at each use, so that a change applies to every program at once;
8. lists the printers: the PDF printer, the printers added by address, the printers found by multicast DNS and the CUPS printers;
9. keeps the print queue as a directory shared by every program, delivers each job to its printer, follows its state, and lets the user cancel, retry and remove jobs;
10. speaks IPP/2.0 over plain HTTP to driverless printers;
11. runs `roslin-ipp`, a detached sender that delivers one network job, follows it and makes PWG Raster for a printer that takes no PDF;
12. provides the commands `*PrintTo` and `*Printers`;
13. runs `!Printers`, which shows the printers and the queue and speaks the printer protocol;
14. prints text files as a text printer would, and prints PDF files as they are.

## 4. Requirements

The high-level requirements are listed in [the design requirements](../01-high-level-design.md#3-design-requirements).

- **K19-R01** Each PDriver call shall be served inside the calling process, with no printing daemon (HLD-R01).
- **K19-R02** A page shall be written as a PDF page whose size in points is the paper size in millipoints divided by 1000.
- **K19-R03** Text painted by the [Look](../glossary.md#l) or by Font_Paint while a rectangle is drawn shall appear in the PDF as text that can be extracted through ToUnicode.
- **K19-R04** Rectangles, lines, triangles, circles and Draw module fills and strokes shall appear in the PDF as vector paths, except a Draw path drawn with a GCOL action.
- **K19-R05** The driver shall accept at most 16 rectangles for one page and shall refuse the 17th with PE_TOO_MANY.
- **K19-R06** PDriver_SetPageSize shall fail with PE_IN_JOB while any job of the process is selected.
- **K19-R07** A job that is aborted or cancelled, or that is closed with no page printed, shall leave no file and no queue entry.
- **K19-R08** A job opened on a name other than `printer:` shall write its PDF to that file and shall not be queued.
- **K19-R09** Closing a `printer:` job that printed pages shall add it to the queue and deliver it to the default printer.
- **K19-R10** A job record shall be written atomically, through a new file that is then renamed.
- **K19-R11** Numbering a job and changing a record during cancel, retry, remove and network delivery shall happen under an exclusive lock on `Queue/lock` (HLD-R03).
- **K19-R12** When a job is queued, every finished job older than the newest 50 jobs in the queue shall be removed.
- **K19-R13** With `ROSLIN_PRINT_FILES_ONLY` set, a job for any printer other than the PDF printer shall fail without being sent.
- **K19-R14** When `PrintTo` names no file, the PDF printer shall never overwrite an existing file, and shall add a number to the leaf name instead.
- **K19-R15** A job sent to a network printer shall be delivered by a separate process in its own session, so that the printing program can end before the job does (HLD-R01).
- **K19-R16** A job cancelled in the queue while `roslin-ipp` follows it shall be cancelled at the printer with IPP Cancel-Job.
- **K19-R17** A network printer that accepts PWG Raster but not PDF shall be sent the job as PWG Raster.
- **K19-R18** The IPP client shall stop reading a reply once it holds more than 8 MB, shall reject a reply that is malformed or not HTTP 200, and shall not read past the data received.
- **K19-R19** Text received from the network shall have its control characters replaced and shall be cut only on UTF-8 character boundaries.
- **K19-R20** Bytes written to a `printer:` handle that printed no page shall be printed as text, up to 64 MB.
- **K19-R21** `!Printers` shall answer Message_PrintSave by broadcasting Message_PrintFile, and shall follow the printer protocol through PrintTypeOdd, PrintTypeKnown, DataSaveAck and DataLoad as the replies require.
- **K19-R22** `!Printers` shall delete a file after printing it only when the file is its own scrap file or the `Printer$Temp` file.
- **K19-R23** `!Printers` shall broadcast Message_SetPrinter when the default printer or the paper changes.
- **K19-R24** A printer choice made by any program shall apply to the next job of every program.
- **K19-R25** The printing tests shall never send a job to a real printer.

## 5. Interfaces provided

### 5.1 The driver calls

Each call is declared in `libriscos/riscos_pdriver.h` and returns 0 or an error number. `pdriver_error_text()` gives an error's text.

| Call | PDriver SWI | What it does |
|---|---|---|
| `pdriver_info(info)` | Info | Fills `pdriver_info_block`: version `64 << 16 \| 100`, 600 by 600 dpi, the features word `0x22001801`, and the printer's name |
| `pdriver_set_info(name, printer)` | SetInfo | Sets the name (NULL leaves it) and the printer number returned in R7 |
| `pdriver_check_features(mask, value)` | CheckFeatures | Returns PE_FEATURES unless `(features & mask) == (value & mask)` |
| `pdriver_page_size(...)` | PageSize | Gives the paper size and printable area in millipoints from the paper's bottom left |
| `pdriver_set_page_size(...)` | SetPageSize | Sets the page for this process's later jobs |
| `pdriver_open(name, &h)` | OS_Find for output | Opens a job on `printer:`, `printer:Name` or a file |
| `pdriver_close(h, &queued)` | OS_Find 0 | Ends the job if needed, then queues it or moves its PDF to its file |
| `pdriver_select_job(h, title, &old)` | SelectJob | Makes a job current. Handle 0 suspends the current job |
| `pdriver_current_job(&h)` | CurrentJob | Gives the current job's handle, or 0 |
| `pdriver_end_job(h)` | EndJob | Closes the job's document |
| `pdriver_abort_job(h)` | AbortJob | Discards the job |
| `pdriver_cancel_job(h)` | CancelJob | Makes the job's later calls fail with PE_CANCELLED |
| `pdriver_enumerate_jobs(h, &next)` | EnumerateJobs | Walks the open jobs, skipping ended and aborted ones |
| `pdriver_declare_font(...)` | DeclareFont | Accepts the call and ignores it |
| `pdriver_give_rectangle(id, r, matrix, pos, bg)` | GiveRectangle | Adds a rectangle to the page |
| `pdriver_draw_page(copies, &r, seq, page, &more, &id)` | DrawPage | Begins the page and gives the first rectangle |
| `pdriver_get_rectangle(&r, &more, &id)` | GetRectangle | Gives the next rectangle |

The features word is `PF_COLOUR | PF_TRANSFORMED_SPRITES | PF_NEW_FONTS | PF_ARBITRARY_TRANSFORMS | PF_DECLARE_FONT` (`libriscos/pdriver.cpp`). The name is at most 20 characters. It is the default printer's name unless SetInfo has set one.

### 5.2 Drawing helpers

These calls draw inside the rectangle being drawn. Each returns PE_NO_JOB when no rectangle is being drawn. `pdriver_paint_rgba()` returns WE_BAD_REQUEST when it is given no pixels or a size of 0. `pdriver_paint_page()` returns WE_BAD_HANDLE when the engine has no pixels for the session and slot.

| Call | What it draws |
|---|---|
| `pdriver_paint_window(handle, area)` | A window's work area, through `riscos::draw_window_work()`: the painter last given for the window, then its icons |
| `pdriver_paint_rgba(rgba, w, h, dest)` | Unpremultiplied RGBA pixels, top row first, stretched to `dest` in OS units |
| `pdriver_paint_page(session, slot, dest)` | A ROSAPPS engine's page, or one slot of it, through `rosapps_pixels()` |

### 5.3 Printers, choices and the queue

| Call | What it does |
|---|---|
| `pdriver_printers(out, max, &count, search)` | Lists the printers (see [listing printers](#87-listing-and-choosing-printers)) |
| `pdriver_print_to(tail, why, n)` | The work of `*PrintTo` |
| `pdriver_list_printers(search)` | The work of `*Printers` |
| `pdriver_default_printer(out, n)` | Gives the default printer's name, `PDF` when none is chosen |
| `pdriver_set_default(name)` | Makes a printer the default, or returns PE_NO_PRINTER |
| `pdriver_paper(out, n)` / `pdriver_set_paper(name)` | Reads or sets the paper: `A4`, `Letter`, `A3` or `A5` |
| `pdriver_pdf_dir(out, n)` | Gives the PDF printer's directory |
| `pdriver_queue(out, max, &count)` | Gives the queue's jobs, newest first |
| `pdriver_queue_cancel(id)`, `pdriver_queue_retry(id)`, `pdriver_queue_remove(id)`, `pdriver_queue_clear_done()` | Manage queue jobs |
| `pdriver_print_pdf(path, title, &id)` | Queues an existing PDF file as it is |
| `pdriver_print_text(text, n, title)` | Prints text as a text printer would |
| `pdriver_ipp_deliver(id, raster)` | Sends queue job `id` by IPP and follows it. This is the work of `roslin-ipp` |

The raster function given to `pdriver_ipp_deliver()` has the type `pdriver_raster_fn`: `int (*)(const char *pdf, unsigned dpi, int colour, void **data, size_t *len, char *why, size_t whymax)`. It turns the PDF at `pdf` into PWG Raster at `dpi`, in sRGB when `colour` is 1 and in grey when it is 0, and returns the bytes in `data` and `len`. When the function is NULL, a printer that takes no PDF cannot be printed to.

The C++ namespace `riscos::print` (`libriscos/printers_internal.h`) gives the driver and the veneer `home()`, `queue_dir()`, `queue_spool()`, `move_spool()`, `paper_size()` and `draw_on_page()`.

### 5.4 The PDriver SWIs

`libriscos/swix_pdriver.cpp` registers these SWIs through `swix_register()`, from the list of `libriscos/swix_tables.c` (K05-R24). The [register layer](../glossary.md#r) turns each into a typed call. A non-zero handle in R0 that is not a `printer:` handle makes SelectJob fail with PE_NOT_OPEN, and makes EndJob, AbortJob, CancelJob and EnumerateJobs fail with PE_BAD_JOB.

| SWI | Number | Behaviour |
|---|---|---|
| PDriver_Info | &80140 | R4 points at a static name buffer |
| PDriver_SetInfo | &80141 | Uses only R4 (the name, 0 leaves it) and R7 |
| PDriver_CheckFeatures | &80142 | As `pdriver_check_features()` |
| PDriver_PageSize | &80143 | As `pdriver_page_size()` |
| PDriver_SetPageSize | &80144 | As `pdriver_set_page_size()` |
| PDriver_SelectJob | &80145 | R0 is a `printer:` handle; returns the old job's RISC OS handle |
| PDriver_CurrentJob | &80146 | As `pdriver_current_job()` |
| PDriver_FontSWI | &80147 | Fails with PE_NOT_HERE |
| PDriver_EndJob | &80148 | As `pdriver_end_job()` |
| PDriver_AbortJob | &80149 | As `pdriver_abort_job()` |
| PDriver_Reset | &8014A | Aborts every job of the program |
| PDriver_GiveRectangle | &8014B | Fails with error &1E6 when R1 is 0 |
| PDriver_DrawPage | &8014C | Writes the first rectangle to R1's block |
| PDriver_GetRectangle | &8014D | Writes the next rectangle to R1's block |
| PDriver_CancelJob | &8014E | As `pdriver_cancel_job()` |
| PDriver_ScreenDump | &8014F | Fails with PE_NOT_HERE |
| PDriver_EnumerateJobs | &80150 | As `pdriver_enumerate_jobs()` |
| PDriver_SetPrinter | &80151 | Fails with PE_NOT_HERE |
| PDriver_CancelJobWithError | &80152 | As CancelJob; R1 is ignored |
| PDriver_SelectIllustration | &80153 | As SelectJob |
| PDriver_InsertIllustration | &80154 | Fails with PE_NOT_HERE |
| PDriver_DeclareFont | &80155 | Ignored |

### 5.5 The `printer:` file

OS_Find with an output reason on a name whose [GSTrans](../glossary.md#g) expansion starts with `printer:`, in any case, opens a job. `libriscos/swix_fs.c` offers every OS_Find to `swix_pdriver_find()` first, and offers OS_BPut and OS_GBPB writes to `swix_pdriver_write()`.

| Event | Result |
|---|---|
| Open for output or update | A RISC OS file handle from &C0 to &FF (64 slots) |
| Open for input | Error &C5, "printer: is for output only" |
| No free slot | Error &C0, "Too many open files" |
| Close (R1 = 0 closes every `printer:` handle) | The job is ended and queued |
| Write | The bytes are kept and printed as text if no page was queued. A write that would take the total past 64 MB is dropped |

### 5.6 Hooks for the graphics SWIs

These internal calls are declared in `libriscos/swix_internal.h`.

- `swix_pdriver_text_canvas()` gives Font_Paint the page's recording as its paper while a rectangle is drawn (`libriscos/swix_fontmgr.cpp`).
- `swix_pdriver_vectors()` tells the Draw module that its fills and strokes may go to the page (`libriscos/swix_draw.c`).
- `swix_pdriver_path()` puts one Draw path on the page, in 1/256 OS unit coordinates, clipped to the graphics window. It returns 0, and the caller plots the path as pixels, when a GCOL action is set, when the VDU is redirected, or when no VDU picture is in use for the rectangle. A thin stroke is drawn as a hairline, and an even-odd fill keeps its fill rule.
- `swix_pdriver_image()` puts RGBA pixels on the rectangle being drawn, over what is there. BASIC's printing uses it, since a BASIC program draws a page in a sprite of its own.

### 5.7 The IPP and DNS-SD calls

| Call | What it does |
|---|---|
| `ipp_t_ask()` | Get-Printer-Attributes |
| `ipp_t_print()` | Print-Job |
| `ipp_t_job()` | Get-Job-Attributes |
| `ipp_t_cancel()` | Cancel-Job |
| `ipp_t_cups_printers()` | CUPS-Get-Printers. No caller outside `libriscos/ipp.c` uses it |
| `ipp_format_name()` | Names a format bit. No caller outside `libriscos/ipp.c` uses it |
| `mdns_find_printers(out, max, ms)` | Searches in a cell (`roslin-printers`) and fills `struct mdns_printer` with name, URI, model and location, up to `MDNS_MAX` (32) |

Each IPP call returns 0, or -1 with a reason as text in `why`. The calls are thread-safe and hold no lock.

`libriscos/ipp.h` declares the results:

| Structure | Fields |
|---|---|
| `struct ipp_printer` | `formats` (the bits `IPP_FMT_PDF`, `IPP_FMT_PWG`, `IPP_FMT_URF` and `IPP_FMT_JPEG`), `colour` (`IPP_COLOUR_SRGB`, `IPP_COLOUR_SGRAY`), `dpi` (0 when the printer states none), `state`, and the texts `model`, `info`, `location` and `media` (64 bytes each) and `message` (96 bytes) |
| `struct ipp_job` | `id`, `state` (an `IPP_JOB_` value from 3, pending, to 9, completed, or 0 when the printer states none), `pages_done` and `message` (96 bytes) |
| `struct ipp_found` | `uri` (256 bytes), `name`, `info` and `model` (64 bytes each) and `state` |

An `ipp://` address becomes an `http://` URL. When the address gives no port, the client adds port 631, and also the path `/ipp/print` when there is no path. A request to an address in `10.0.2.` carries the header `Host: localhost:PORT`. That network is QEMU's user network, by which a test box running under the QEMU emulator reaches its host, and the host's CUPS answers only to the name `localhost`. Print-Job and Cancel-Job carry the requesting user name `ROSLIN`. Print-Job names the job `RISC OS print job` when it is given no name.

### 5.8 Commands and programs

- `*PrintTo [<number> | file [<name>] | <address>]` chooses where jobs go. With no argument, or with `file` and no name, it chooses the PDF printer by removing `PrintTo`. `file NAME` writes `file NAME`. A number chooses that entry of the `*Printers` list, counted from 0, and the command prints "Jobs now go to NAME.". An `ipp://` or `ipps://` address is asked what it is first, must take PDF or PWG Raster, and the command prints a line describing the printer. Anything else is taken as a file name.
- `*Printers [search]` prints a table numbered from 0: a `*` against the default, then the number, title, kind (PDF, CUPS, network or address), state, and the URI on the next line. The state is left blank for a network printer. When `PrintTo` names a file, a line says which file the PDF printer writes. `search` searches the network first.
- `roslin-ipp JOB` sends queue job JOB by IPP. It exits with status 0 when `pdriver_ipp_deliver()` returns 0, which is when the job printed, was cancelled in the queue or was not heard of again. It exits with 1 if the job failed and 2 for bad arguments. `roslin-ipp --pwg IN.pdf OUT DPI [grey]` only converts a PDF to PWG Raster.

The commands are in the command table in `libriscos/commands.cpp`, in the help group `Printing`. Their entry points are `oscmd_printto()` and `oscmd_printers()` in `libriscos/os.cpp`.

### 5.9 `!Printers`

`!Printers` is a [Wimp](../glossary.md#w) [task](../glossary.md#t) named `Printers`. It puts the [sprite](../glossary.md#s) `!printers` on the [icon bar](../glossary.md#i), with the default printer's name under it. SELECT (the left mouse button) opens the printers window, ADJUST (the right button) opens the queue window and MENU (the middle button) opens a menu of `Printers...`, `Print queue...` and `Quit`. It handles these messages:

| Message | Number |
|---|---|
| Message_PrintFile | &80140 |
| Message_WillPrint | &80141 |
| Message_PrintSave | &80142 |
| Message_PrintInit | &80143 |
| Message_PrintError | &80144 |
| Message_PrintTypeOdd | &80145 |
| Message_PrintTypeKnown | &80146 |
| Message_SetPrinter | &80147 |

It also handles Message_DataSave, DataSaveAck, DataLoad, DataLoadAck and Quit. It sets the [system variable](../glossary.md#s) `Printer$Temp` to `$ROSLIN_HOME/Printers/Temp`.

## 6. Interfaces required

| From | What |
|---|---|
| Skia | `SkPDF::MakeDocument()`, `SkDocument` pages, `SkFILEWStream`, `SkCanvas`, `SkPictureRecorder`, `SkImages::RasterFromPixmapCopy()` and `SkPathBuilder`. Skia's PDF back end is built from source into `skpdf.a` by `gfx/skia/skpdf.mk`, because the pinned `libskia.a` has no PDF back end |
| [The Wimp client](K03-libriscos-wimp.md) | The painting calls and their redirection through `riscos::set_paint_target()`, `riscos::draw_window_work()`, the font calls, `wimp_send_message()`, the poll calls, the icon bar and menu calls, and the WE_ error codes |
| [The look](K10-gfx-look.md) | `rolook::Look` through `riscos::paint_look()`, and `Look::set_print()`, which makes drawn text carry its UTF-8 so that the PDF has searchable text |
| [The OS layer](K04-libriscos-os.md) | `ro_host_path()`, `ro_leaf_name()`, `ro_type_name()`, `os_gstrans()`, `os_read_var()`, `os_set_var()`, `os_cli()` and the command table |
| [The SWI layer](K05-swi-layer.md) | `swix_register()`, `swix_fail()`, the register block, and `lowmem.c`, which places `roslin-ipp`'s heap and stack below 2 GB for the 32-bit PDF core |
| [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md) | The VDU begin, end and take hooks, `swix_vdu_var()`, `swix_vdu_gcol()` and `swix_vdu_redirected()`: the picture each printed rectangle is drawn into |
| [The graphics SWIs](K07-swi-graphics.md) | Font_Paint and the Draw module, which call the print hooks |
| [The system SWIs](K08-swi-system.md) | OS_Find, OS_BPut and OS_GBPB in `libriscos/swix_fs.c`, which route `printer:` handles here |
| [Declaritive](K13-declaritive.md) | `!Printers`' windows and the picture-grid, table, select, button and text widgets |
| [ROSAPPS](K14-rosapps.md) | `rosapps_pixels()` for `pdriver_paint_page()`, and task names |
| [Web and documents](../minor/M11-web-documents.md) | The ROSPDF core (`librospdf_core.a`), which `roslin-ipp` uses to rasterise a PDF |
| [roslin-init](K12-init.md) | `HOME` and `ROSLIN_HOME` set to `/home` on a [disc boot](../glossary.md#d) |
| Linux | `posix_spawnp()`, `fork()`, `setsid()`, `execv()`, `flock()`, `rename()`, `pipe2()`, `poll()`, `getaddrinfo()`, TCP and UDP sockets and `/proc/self/exe` |
| CUPS (optional) | The commands `lpstat`, `lp` and `cancel` |

## 7. Data structures

### 7.1 The job handle

Each process keeps its jobs in a `std::map` of `Handle` records in `libriscos/pdriver.cpp`, keyed by a handle that counts up from 1. A handle holds:

- the job's name (from `printer:Name`) or its target file;
- the spool path, the `SkFILEWStream` and the `SkDocument`;
- the title, cut at the first character below 32 or above 126;
- the paper size and printable area, fixed when the job is first selected;
- the rectangles of the current page (at most 16), the index of the one being drawn, and the copies left;
- the page count;
- the flags `job`, `ended`, `aborted` and `cancelled`.

One handle is the current job. SetInfo's name and SetPageSize's page are kept in statics in the same file, so they belong to the process.

### 7.2 A rectangle

| Field | Meaning |
|---|---|
| id | The program's number for the rectangle |
| r | The box in OS units, x1 and y1 exclusive |
| matrix | Four 16.16 fixed-point numbers a, b, c, d: x' = xa + yc, y' = xb + yd |
| pos | Where the box's bottom left goes, in millipoints from the paper's bottom left |
| bg | The background colour, &BBGGRR00 |

### 7.3 The paper

`riscos::print::paper_size()` (`libriscos/printers.cpp`) gives the paper in millipoints:

| Paper | Width | Height |
|---|---|---|
| A4 (the default) | 595276 | 841890 |
| Letter | 612000 | 792000 |
| A3 | 841890 | 1190551 |
| A5 | 419528 | 595276 |

The printable area has a margin of 28346 millipoints (10 mm) on every side.

### 7.4 The files

Every path below is under `$ROSLIN_HOME`, which is `$HOME/.roslin` when it is not set.

| Path | Contents |
|---|---|
| `Printers/Queue/N.pdf` | Queue job N's PDF |
| `Printers/Queue/N.job` | Queue job N's record |
| `Printers/Queue/lock` | The file locked with `flock()` to guard the queue |
| `Printers/Queue/next` | The next job number; 1 when absent |
| `Printers/Queue/spool-PID-K.pdf` | The spool file of an open job |
| `Printers/Queue/spool-PID-copy.pdf` | The copy made by `pdriver_print_pdf()` |
| `Printers/Found` | The network printers found by the last search |
| `Printers/Scrap/PID-K` | `!Printers`' scrap files |
| `Printers/Temp` | The file named by `Printer$Temp` |
| `Choices/Printers/PrintTo` | One line: `printer <uri>` or `file <name>` |
| `Choices/Printers/Printers` | Lines `printer <uri> <name>`, one for each printer added by address |
| `Choices/Printers/Choices` | Lines `key value`: `paper` and `pdfdir`; `#` starts a comment |
| `PrintOut/` | The PDF printer's directory when `pdfdir` is not set |

Each choice file is written to `X.new` and then renamed. `Choices/Printers` may also be a single file of `default NAME`, `paper` and `pdfdir` lines. In that case `migrate()` turns it into the directory above, and maps the default to `printer cups:NAME`.

The `Found` file starts with a line `time <seconds since 1970>`. Each following line is `printer <uri>`, a tab, the name, a tab, the model, a tab and the location. Tabs and newlines inside values are replaced by spaces.

### 7.5 The job record

`N.job` holds lines of the form `key value`. It is read into `pdriver_job`.

| Key | Field size | Meaning |
|---|---|---|
| name | 64 | The job's title, or `Print job` |
| app | 32 | The name of the task that printed it |
| printer | 64 | The printer's name |
| uri | 256 | The printer's address (`ipp://...`, `cups:NAME`), empty for the PDF printer |
| pages | | The page count |
| bytes | | The PDF's size |
| time | | When it was queued, in seconds since 1970 |
| state | 16 | waiting, sending, printing, done, failed or cancelled |
| file | 256 | Where the PDF printer saved it |
| note | 128 | The printer's last word, or an error |

A job is **finished** when its state is done, cancelled or failed.

### 7.6 A printer entry

`pdriver_printer` has the fields `name`, `where`, `state` and `title` (64 bytes each), `uri` (256 bytes) and `is_default`. The URI of a CUPS queue is `cups:NAME`. The PDF printer's URI is empty.

### 7.7 The SWI drawing state

`libriscos/swix_pdriver.cpp` keeps, for the rectangle being drawn by a RISC OS program:

- whether drawing is on, and whether a VDU picture is in use;
- the `SkPictureRecorder` and its canvas, in OS units with y upwards from the rectangle's bottom left;
- the saved font work origin;
- a suspended rectangle, kept when the job is deselected in mid-draw;
- the background colour of each rectangle id;
- for each of the 64 `printer:` slots, its job handle, its name and its raw bytes.

The picture starts filled with the colour CLEAR, &01FE0300. A pixel still of that colour has not been drawn, and becomes transparent on the page.

### 7.8 `!Printers`' transfer record

An **Xfer** is `!Printers`' record of one file passing through the printer protocol. Its kind is PRINTSAVE, DATASAVE or ODD. It is matched to replies by the references of the PrintFile, PrintTypeOdd or DataSaveAck message that `!Printers` sent, and it holds the scrap file's path when there is one.

## 8. Behaviour

### 8.1 A program prints a document

1. `pdriver_open("printer:Title", &h)` creates a handle. A name that starts with `printer:` or `Printer:` gives the job's name, with leading `$` and `.` characters removed. `pdriver_open()` recognises only those two spellings, although the SWI veneer accepts `printer:` in any case. Any other name is a file, converted by `ro_host_path()`. The spool file is opened at once. If it cannot be opened, the call fails with PE_OUTPUT.
2. `pdriver_select_job()` suspends any other current job. On the first select the title is stored and the page settings are copied into the job: SetPageSize's settings if this process made them, otherwise the paper choice.
3. For each page the program calls `pdriver_give_rectangle()` once for each part. An empty rectangle is ignored. A NULL matrix means the identity {65536, 0, 0, 65536}, and a NULL position means 0, 0.
4. `pdriver_draw_page()` ends any page left open. With no rectangles, or with copies of 0 or less, it returns `more` = 0. Otherwise it makes the PDF document on first use, with the title (the name or the job title), the creator (the task name), the producer `ROSLIN PDriver`, a raster resolution of 600 dpi and no JPEG encoding. It begins a page, counts it and starts the first rectangle.
5. Starting a rectangle sets the canvas matrix, clips to the box, fills the box with the background, points the painting calls at the page and turns the Look's print mode on.
6. The program paints. Rectangles, lines, triangles and circles become Skia paths. Lines, triangles and circles are moved by 1 OS unit in x and y, so that they run through the middle of the VDU's 2-unit pixels. Lines and unfilled circles are stroked 2 OS units wide with square caps. Text and sprites are drawn through the Look. Pixels are copied into an image.
7. `pdriver_get_rectangle()` ends the current rectangle and starts the next. After the last rectangle the page ends. If copies remain, a new page begins and the rectangles are asked for again. Otherwise `more` is 0 and the rectangles are cleared.
8. `pdriver_end_job()` closes the document, flushes the stream and deselects the job.
9. `pdriver_close()` ends a job that has not ended. If the job printed pages, a file job's spool is moved to its file (renamed, or copied across file systems), and a `printer:` job is queued and its queue number returned. If no page was printed, the spool is deleted and the call returns 0.

The canvas matrix of step 5 is built as follows: the page's base matrix, translated by the paper height in points, flipped in y, translated by the position in points, scaled by 0.4 (400 millipoints to an OS unit), multiplied by the rectangle's matrix, and translated by the box's negated bottom-left corner.

```mermaid
sequenceDiagram
    participant P as Program
    participant D as pdriver.cpp
    participant S as SkPDF document
    participant Q as printers.cpp
    P->>D: pdriver_open(printer:)
    D->>D: open spool file
    P->>D: pdriver_select_job
    P->>D: pdriver_give_rectangle
    P->>D: pdriver_draw_page
    D->>S: make document, begin page
    D-->>P: first rectangle, more = 1
    loop while more
        P->>D: painting calls
        D->>S: paths, text, images
        P->>D: pdriver_get_rectangle
    end
    D->>S: end page
    P->>D: pdriver_end_job
    D->>S: close
    P->>D: pdriver_close
    D->>Q: queue_spool
    Q-->>P: queue number
```

### 8.2 The job lifecycle

```mermaid
stateDiagram-v2
    [*] --> Opened : pdriver_open
    Opened --> Selected : select_job
    Selected --> Suspended : select 0 or another job
    Suspended --> Selected : select_job
    Selected --> PageOpen : draw_page
    PageOpen --> Selected : last get_rectangle
    Selected --> Ended : end_job
    Selected --> Aborted : abort_job
    Selected --> Cancelled : cancel_job
    Cancelled --> Aborted : end_job or abort_job
    Ended --> [*] : close#58; queued or moved
    Aborted --> [*] : close#58; no file
```

Selecting an ended or aborted job fails with PE_ENDED. A cancelled job's later calls fail with PE_CANCELLED. `pdriver_end_job()` on a cancelled job discards it and returns PE_CANCELLED. `pdriver_abort_job()` ends the rectangle, aborts the document, deletes the spool and deselects the job. PDriver_Reset aborts every job of the program.

### 8.3 A RISC OS program prints

1. OS_Find opens `printer:` through `swix_pdriver_find()`, which calls `pdriver_open()` and returns the handle &C0 plus the slot.
2. PDriver_SelectJob takes the handle in R0 and the title in R1. A job left in the middle of a rectangle is kept as the suspended rectangle, and what it has drawn so far goes onto the page. When that job is selected again, drawing resumes without painting the background. Ovation Pro, a RISC OS desktop publishing program, deselects its job in this way between the bands of a page.
3. PDriver_GiveRectangle records the rectangle's background colour against its id.
4. PDriver_DrawPage and PDriver_GetRectangle end the drawing in progress, call the C function, and, when there is more, write the box to R1's block and begin drawing.
5. Beginning to draw starts a VDU picture of the rectangle filled with CLEAR, unless a window redraw is in progress. A picture recorder starts. A background that is not white is painted on the recording. The font work origin is saved and set to 0, 0.
6. The program draws. VDU, OS_Plot, sprites, DrawFile and Wimp_PlotIcon draw into the picture, one pixel to two OS units. Before each Font_Paint text and each Draw path, the pixels drawn so far are added to the recording as an image, cropped to the drawn area and transparent where they are still CLEAR. The text or path then goes onto the recording itself. Drawing order is kept.
7. Ending the drawing restores the font work origin, takes the rest of the picture, finishes the recording and puts it on the page with `riscos::print::draw_on_page()`.
8. Closing the handle calls `pdriver_close()`. If nothing was queued and bytes had been written, the bytes are printed with `pdriver_print_text()`, with the name after `printer:` as the title. StrongED and Edit print text in this way.

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> On : begin drawing
    On --> On : flush pixels before text or path
    On --> Suspended : job deselected
    Suspended --> On : job reselected, no background
    On --> Off : end drawing
```

### 8.4 Queueing and delivering a job

1. Under the queue lock, the next job number is read from `Queue/next` and the number plus 1 is written back.
2. The spool is moved to `Queue/N.pdf`. The record is filled with the title, the task name, the default printer, the page count, the size and the time, with the state `waiting`, and written.
3. The job is delivered:
   - For the PDF printer, the queue's PDF is moved (renamed, or copied and deleted across file systems) to the PDF directory as `LEAF.pdf`, where LEAF is made from the title. In that leaf `/` and control characters become `_`, leading dots and spaces are removed, the length is cut to 80 characters, and an empty leaf becomes `Print`. If the name exists, ` 2`, ` 3` and so on up to 9999 are added. If `PrintTo` says `file NAME`, NAME is used instead, relative to the PDF directory unless it is absolute, and an existing file of that name is replaced. The state becomes `done`, with `file` set, or `failed` with the note "The PDF could not be written in DIR: REASON".
   - If `ROSLIN_PRINT_FILES_ONLY` is set, a job for any other printer fails with the note "Printing to printers is turned off here (ROSLIN_PRINT_FILES_ONLY)".
   - For an `ipp://` or `ipps://` URI, the state becomes `sending` with the note "To \<uri\>", and `roslin-ipp N` is started.
   - For a CUPS queue that `lpstat` lists, the state becomes `sending` and `lp -d NAME -t TITLE -- Queue/N.pdf` runs with a 30 s limit. An exit status of 0 with a reply `request id is X` makes the state `printing` with the note X. Any other result makes the state `failed`, with `lp`'s output as the note, or "lp could not be run" when there is no output.
   - Any other printer makes the job `failed` with the note "The printer NAME cannot be found".
4. The record is written again. A failed job makes the call return PE_OUTPUT for the PDF printer and PE_SEND for the others. The job stays in the queue so that it can be retried.
5. The queue is pruned. Every finished job that is not among the newest 50 jobs is removed, with its record and its PDF. An unfinished job is never pruned.

`roslin-ipp` is started by forking twice, with `setsid()` and with standard input and output on `/dev/null`, so that it outlives the printing program. It is found at `$ROSLIN_IPP`, then at `/roslin/bin/roslin-ipp`, then as `roslin-ipp`, `../roslin-ipp` or `../../roslin-ipp` relative to the directory of the running program's own executable (`/proc/self/exe`). When it cannot be found or forked, the job fails with a note that says so.

```mermaid
stateDiagram-v2
    [*] --> waiting : queued
    waiting --> done : PDF written
    waiting --> failed : error
    waiting --> sending : CUPS or IPP
    sending --> printing : accepted
    sending --> failed : refused
    printing --> done : completed
    printing --> failed : aborted
    waiting --> cancelled : cancel
    sending --> cancelled : cancel
    printing --> cancelled : cancel
    failed --> waiting : retry
    cancelled --> waiting : retry
    done --> [*] : remove or prune
    failed --> [*] : remove or prune
    cancelled --> [*] : remove or prune
```

### 8.5 Following and managing jobs

- `pdriver_queue()` reads every record. If any job is `printing`, it runs `lpstat -o` with a 3 s limit, and each printing job whose request id does not start any line of the output becomes `done`. It returns the jobs newest first.
- `pdriver_queue_cancel()` works under the lock. It leaves a finished job alone. For a printing CUPS job it runs `cancel <id>` with a 5 s limit, unless the note starts with `-`. The state becomes `cancelled`. A running `roslin-ipp` sees this at its next update.
- `pdriver_queue_retry()` returns PE_BAD_JOB when there is no record, and does nothing and returns 0 for a job that is not failed or cancelled. For a failed or cancelled job whose queue PDF has gone it returns PE_OUTPUT. Otherwise the state returns to `waiting` under the lock, and the job is delivered again outside the lock. The call returns PE_SEND if that delivery fails.
- `pdriver_queue_remove()` works only for a finished job, and returns PE_IN_JOB otherwise. It deletes the record and the queue's PDF. A PDF that the PDF printer saved elsewhere is kept.
- `pdriver_queue_clear_done()` removes the jobs that are done or cancelled, and keeps the failed ones.

### 8.6 Sending to a network printer

`pdriver_ipp_deliver()` is the work of `roslin-ipp`.

1. It reads the record, or returns PE_BAD_JOB. Every later change to the record re-reads it under the lock and is refused if the job has meanwhile been cancelled.
2. It sends Get-Printer-Attributes with a 30 s limit. A failure makes the job `failed` and returns PE_SEND.
3. If the printer takes PDF, it sends the whole PDF as `application/pdf`. If the queue's PDF cannot be opened, the job fails with the note "The job's PDF has gone" and the call returns PE_OUTPUT. Otherwise, if the printer takes PWG Raster and a raster function was given, it converts the PDF at the printer's resolution, or at 300 dpi when the printer states none, in sRGB colour when the printer supports it or lists no colour spaces, and in grey otherwise. The state becomes `sending` with the note "Made PWG Raster at D dpi for MODEL" before the conversion starts. A failed conversion makes the job `failed` with the converter's reason. Otherwise the job fails with the note that the printer takes neither PDF nor PWG Raster. Before Print-Job the note becomes "Sent to MODEL as FORMAT".
4. It sends Print-Job with a 300 s limit, with the job name, the format, the user name `ROSLIN` and 1 copy.
5. It follows the job for up to 600 rounds. Each round first looks at the job state last reported. A completed job becomes `done`. An aborted or cancelled job becomes `failed` and the call returns PE_SEND. Otherwise the state becomes `printing`, with the note "The printer's job N" followed by the printer's message. If that change is refused because the job has been cancelled in the queue, Cancel-Job is sent and the call returns 0. The round then sleeps 1 s and sends Get-Job-Attributes with a 20 s limit. A failed enquiry keeps the last state reported.
6. After the last round the job is marked `done`, with the note "The printer took it; how it went was not heard".

```mermaid
sequenceDiagram
    participant R as roslin-ipp
    participant Q as Queue record
    participant P as Printer
    R->>Q: read N.job
    R->>P: Get-Printer-Attributes
    P-->>R: formats, resolution, colour
    opt no PDF, PWG Raster accepted
        R->>R: rasterise PDF
    end
    R->>P: Print-Job
    P-->>R: job id
    loop up to 600 rounds, 1 s apart
        R->>P: Get-Job-Attributes
        P-->>R: job state
        R->>Q: update state under lock
    end
    R->>Q: done or failed
```

### 8.7 Listing and choosing printers

`pdriver_printers()` builds its list in this order:

1. the PDF printer, titled `PDF file`, in the state `ready`;
2. the printers kept in `Choices/Printers/Printers`;
3. the printers in `Printers/Found` that are not already listed;
4. the CUPS printers, with URIs `cups:NAME`;
5. the default URI, when it is not otherwise listed and is not a `cups:` URI.

The entry whose URI equals the one in `PrintTo` is marked as the default, or the PDF printer when there is no `PrintTo`.

The network list works as follows. With `ROSLIN_MDNS=off` it is empty. With `search`, a search thread starts and the caller waits up to 8 s, in 80 steps of 100 ms. Without `search`, a background search starts when `Found` is over 60 s old, and the old list is returned at once. A search runs `mdns_find_printers()` for up to 32 printers over 1500 ms and writes `Found`.

The CUPS list comes from `lpstat -l -p`, run with a 3 s limit and kept for 10 s. A line `printer NAME ...` gives the state: `disabled`, or `printing` when the line says "now printing", or otherwise `idle`. An indented `Description:` line gives the title. A CUPS queue named `PDF` is left out.

`pdriver_set_default(name)` works as follows:

1. `PDF` removes `PrintTo`.
2. An `ipp://` address is asked what it is. An `ipps://` address is not taken here, and is looked for in the list instead. The printer must answer and must take PDF or PWG Raster. Its name is its `printer-info`, else its model, else its URI. It is added to `Printers` unless the network search lists it, and `PrintTo` is written.
3. A listed name or URI writes `printer <uri>`.
4. Otherwise, after a fresh CUPS list, a CUPS name writes `printer cups:NAME`.
5. If nothing matches, the call returns PE_NO_PRINTER.

### 8.8 Printing text

`pdriver_print_text()` prints text as a text printer would.

1. The title is `Text` when none is given. The font is `Corpus.Medium` at 10 pt. The printable area in OS units is the area in millipoints divided by 400. The column width is the width of `M`, or 15 OS units when there is no font. The number of columns is the width divided by the column width, or 80 when the column width is 0, and is at least 8. The line pitch is 30 OS units (12 pt), and there is at least 1 row.
2. A carriage return is dropped. A line feed ends a line. A form feed ends a line and starts a new page. A tab moves to the next multiple of 8 columns. Other control characters become spaces. The text is UTF-8: a byte that is no part of a UTF-8 character is taken as Latin-1. A line longer than the columns, counted in characters, is folded.
3. A page up to 5/4 of the rows long is printed on one page at a closer pitch. A longer page is split every full page of rows.
4. Each page is one rectangle at the printable area's bottom left, with a white background. On an error the job is aborted and closed.

### 8.9 Printing a PDF file

`pdriver_print_pdf()` queues an existing PDF.

1. The file must start with `%PDF-`. The call returns WE_BAD_PATH when the file cannot be opened, and WE_BAD_REQUEST when it does not start with `%PDF-` or the copy cannot be created.
2. The file is copied to `Queue/spool-PID-copy.pdf`. The call returns PE_OUTPUT if the copy cannot be closed.
3. The pages are counted as the occurrences of `/Type`, any number of spaces, carriage returns and line feeds, and `/Page` not followed by `s`.
4. The copy is queued with the given title, or the file's leaf name.

### 8.10 PDF to PWG Raster

`pdf_to_pwg()` in `apps/printers/ippsend.cpp` converts a PDF for a raster printer.

1. It reads the PDF into memory below 2 GB and opens it with the ROSPDF core. A panic in the core is caught with `setjmp()` and reported as "The rasteriser stopped: ...".
2. It writes the four bytes `RaS2`.
3. For each page it writes a 1796-byte header with the resolution, the page size in points and pixels, 8 bits a colour, 24 or 8 bits a pixel, the colour space sRGB (19) or sGray (18), the page count and the page size name. Five sizes have names: A4, Letter, A5, A3 and Legal, matched within 2 points in either orientation.
4. It renders the page in strips of 128 lines, starting white. Grey is (54R + 183G + 19B) >> 8.
5. It codes each line as a line-repeat byte (0 to 255) followed by runs. A run of 2 to 128 equal pixels is the count less 1 followed by the pixel. A literal of up to 128 pixels is 257 less the count, followed by the pixels.

### 8.11 `!Printers` and the printer protocol

On start, `!Printers` initialises Declaritive, loads its sprites, registers the painter `printer` for its cards, creates its two windows, sets `Printer$Temp`, puts its icon on the icon bar and broadcasts Message_PrintInit. Another printer manager quits when it receives PrintInit, and `!Printers` itself exits at once when it receives a PrintInit from another task. `!Printers` runs its own poll loop and handles printer messages before Declaritive sees the event.

A RISC OS application that prints a document file follows this exchange:

1. The application sends Message_PrintSave. If the default printer is not the PDF printer and is not listed, `!Printers` replies with Message_PrintError, whose data word is 1 followed by the text "The printer X cannot be found". Otherwise `!Printers` broadcasts Message_PrintFile, as a [recorded message](../glossary.md#r), and keeps an Xfer.
2. If a task answers with Message_WillPrint, that task prints and the Xfer is dropped.
3. If PrintFile returns unanswered, `!Printers` sends Message_PrintTypeOdd to the application.
4. If the application answers with Message_PrintTypeKnown, it prints to `printer:` or to `<Printer$Temp>`. `!Printers` prints the `Printer$Temp` file, as PDF when it starts with `%PDF-` and otherwise as text, and deletes it.
5. If PrintTypeOdd returns unanswered, `!Printers` sends Message_DataSaveAck with a scrap file in `Printers/Scrap` and an estimated size of -1, which tells the application that the file is not a safe copy. The application saves the file and sends Message_DataLoad. `!Printers` replies with Message_DataLoadAck, prints the file by its type and deletes its scrap file. If the DataSaveAck returns unanswered, the Xfer is dropped.

A task that answers PrintFile with a Message_DataLoad of a file it has made also has that file printed.

A document dragged from a save box to the icon bar icon arrives as Message_DataSave and has the kind DATASAVE. The default printer is not checked. PrintFile is broadcast, and when it returns unanswered `!Printers` sends DataSaveAck at once, without PrintTypeOdd. A file dragged from the Filer arrives as Message_DataLoad to the icon. It is acknowledged and printed by its type, and it is never deleted.

`print_file()` prints a file by its [file type](../glossary.md#f):

| Type | How it is printed |
|---|---|
| &FFF (Text), &FEB (Obey), &FFE (Command), &FD7 (TaskObey), &FEA (Desktop), &A8C (Markdown) | As text |
| &FF9 (sprite) | One sprite to a page, scaled down to fit, at the top left, through `pdriver_paint_rgba()` |
| &ADF (PDF) | As it is, through `pdriver_print_pdf()` |
| Any other | Offered to the other tasks with a recorded broadcast of PrintTypeOdd |

When an offered file of another type is not taken, `!Printers` runs `@PrintType_XXX <file>` if `Alias$@PrintType_XXX` is set. Otherwise it reports that no program that is loaded can print files of that type. A DataLoad file is found as given, then with `,xxx` added, then by a scan of its directory for the leaf followed by a comma and three characters.

```mermaid
sequenceDiagram
    participant A as Application
    participant M as !Printers
    participant O as Other tasks
    A->>M: PrintSave
    M->>O: PrintFile, recorded broadcast
    O-->>M: returns unanswered
    M->>A: PrintTypeOdd
    alt application prints itself
        A->>M: PrintTypeKnown
        A->>A: print to Printer$Temp
        M->>M: print and delete Temp
    else returns unanswered
        M->>A: DataSaveAck with scrap file
        A->>M: DataLoad
        M->>A: DataLoadAck
        M->>M: print by type, delete scrap
    end
```

### 8.12 `!Printers`' windows

The printers window (`printers_spec`) shows a picture grid of cards, three to a row, one for each printer and a final card that searches the network again. Each card shows a lamp: a green disc for ready or idle, an amber diamond for printing and a red triangle for disabled. The window also has a status line, a Test page button and a paper menu. Choosing a printer's card calls `pdriver_set_default()`. On success it broadcasts Message_SetPrinter and remakes the icon when the name changed. On failure it shows the error in the status line. Choosing the Find card searches the network again. Choosing a paper calls `pdriver_set_paper()` and then broadcasts Message_SetPrinter.

The queue window (`queue_spec`) shows a table of jobs, eight rows high, with the columns Job, Name, Program, Printer, Pages, Size, State, Time and Notes. Size is in bytes below 4096 and otherwise in K rounded up. Time is the hour, minute and second the job was queued. Notes shows the job's note, or its file when there is no note. Its buttons are Cancel, Try again, Remove and Clear done. Cancel, Try again and Remove act on the job last chosen in the table, and show any error in the window's own status line.

Every 100 centiseconds `!Printers` refreshes both windows and its icon, and sets a window's contents again only when they have changed. The Test page button writes `~/.printers-testpage`, prints it as text with the title `Test page` and deletes it. Message_Quit or the menu's Quit removes the icon, closes Declaritive and ends the program.

## 9. Concurrency and resources

- Each process has its own job table, current job, SetInfo and SetPageSize state and `printer:` slots. None of these are locked, so the driver is single-threaded within a process.
- The queue directory is shared by every program of the user. It is guarded by an exclusive `flock()` on `Queue/lock` when a job is numbered and when a record changes during cancel, retry, remove and network delivery (HLD-R03). The first record writes in `queue_spool()` and the updates made by `pdriver_queue()` from `lpstat -o` are not under the lock.
- Every record and choice file is written to a new file and renamed, so a reader sees either the old file or the new one.
- The network search runs on a detached `std::thread`, guarded by an atomic flag, and writes `Found` atomically.
- The IPP and DNS-SD calls hold no locks. IPP request ids come from an atomic counter.
- `roslin-ipp` is a separate process in its own session, one for each network job. It runs for up to about 10 minutes and sees a cancellation through the record.
- The cached CUPS list is a process-wide static with no lock.
- A CUPS job blocks the closing program while `lp` runs, for up to 30 s.
- `!Printers` is a single-threaded Wimp task.

Child processes are started by `run_capture()` with `posix_spawnp()`, standard input from `/dev/null` and output to a pipe opened with `O_CLOEXEC`. The output is read until the limit. The child is then given 1 s to exit, in 100 steps of 10 ms, and is killed with SIGKILL if it has not.

## 10. Errors and failure

The library calls return 0, a PE_ error or a WE_ error from `libriscos/riscos_wimp.h`. The PE_ numbers are ROSLIN's own, not RISC OS PDriver's.

| Error | Number | Text |
|---|---|---|
| PE_NO_JOB | 40 | No print job is selected |
| PE_BAD_JOB | 41 | That is not a print job |
| PE_IN_JOB | 42 | The page size cannot be changed while a job is selected |
| PE_TOO_MANY | 43 | Too many rectangles have been given for one page |
| PE_CANCELLED | 44 | The print job was cancelled |
| PE_FEATURES | 45 | The printer cannot do what this document needs |
| PE_NOT_OPEN | 46 | That printer: file is not open |
| PE_ENDED | 47 | That print job has ended |
| PE_NO_PRINTER | 48 | The printer cannot be found |
| PE_OUTPUT | 49 | The print job could not be written |
| PE_SEND | 50 | The print job could not be given to the printer |
| PE_NOT_HERE | 51 | This printer driver cannot do that |

`pdriver_error_text()` also gives "The file cannot be found" for WE_BAD_PATH and "Bad handle" for WE_BAD_HANDLE. Any other number gives the text "Printing failed". The SWI veneer turns an error into a RISC OS error with `swix_fail()` and `pdriver_error_text()`.

Failures in the queue are kept in the job record as the state `failed` with a note that a person can read. Examples are `lp`'s output, the IPP client's reason, a PDF that could not be written in its directory, a missing `roslin-ipp`, and a printer that cannot be found. `pdriver_close()` returns PE_OUTPUT or PE_SEND when delivery failed at once, and the job stays in the queue.

The IPP client gives plain-text reasons: the address is not a printer's address, the printer did not answer at its address, stopped taking the job, did not answer in time, cut its answer off, answered with another HTTP status, did not answer in HTTP, sent an answer that could not be read, or refused the operation with an IPP status of &100 or more. It also reports lack of memory and refuses `ipps://`.

An aborted job, a cancelled job and a job with no page leave no file. An error on close deletes the spool. A panic in the ROSPDF core inside `roslin-ipp` is caught and reported as "The rasteriser stopped: ...". `!Printers` reports its errors on standard error, prefixed `printers:`, and in the status line of its windows.

## 11. Configuration

| Setting | Effect |
|---|---|
| `$ROSLIN_HOME` | The root of `Printers/`, `Choices/Printers/` and `PrintOut/`. It is `$HOME/.roslin` when unset |
| `ROSLIN_PRINT_FILES_ONLY` | When set to any value, only the PDF printer works. The tests set it. `init/machine.c` leaves it unset on a disc boot |
| `ROSLIN_MDNS=off` | Turns the network search off |
| `ROSLIN_IPP` | The path of `roslin-ipp` |
| `ROSLIN_PRINTERS` | The path of `roslin-printers`, the printer finder. Without it, the finder is the one beside the running program, or `/roslin/bin/roslin-printers` |
| `ROSLIN_SWI_TRACE` | Makes `!Printers` log each DataLoad path on standard error |
| `Choices/Printers/PrintTo` | The default printer |
| `Choices/Printers/Printers` | The printers added by address |
| `Choices/Printers/Choices` | The paper (`A4`, `Letter`, `A3` or `A5`) and the PDF directory |
| `Printer$Temp` | The file a task prints to after Message_PrintTypeKnown |
| `Alias$@PrintType_XXX` | The command that prints a file of type XXX |

`pdriver_paper()` falls back to A4 for any other paper name. `pdriver_set_paper()` returns WE_BAD_REQUEST for any other name.

## 12. Security

- The tests never send a job to a real printer. They set `ROSLIN_PRINT_FILES_ONLY` and use IPP printers simulated on the test host (K19-R25).
- The IPP client does not trust a printer's reply. A chunk size is plain hexadecimal of at most 8 digits and is compared by subtraction. The body is taken from the data received, whatever Content-Length says. Reading stops once the reply holds more than 8 MB, and the buffer always has a NUL after the data.
- Text from the network, from IPP attributes and from DNS labels and TXT records, is kept as UTF-8 with control codes replaced by `?` and is cut only on character boundaries (`libriscos/printtext.h`).
- `pdriver_queue_cancel()` never passes a note that starts with `-` to `cancel`, so a record cannot make it cancel every job.
- `*PrintTo` numbers are parsed with `strtol()` and checked against the list.
- Child processes receive pipes opened with `O_CLOEXEC` and standard input from `/dev/null`. `roslin-ipp` runs in its own session with its standard streams on `/dev/null`.
- `!Printers` deletes only its own scrap file, matched against the recorded path with or without `,xxx`, or the `Printer$Temp` file. A dropped file is never deleted, even if its name resembles a scrap file. DataLoad names are read with `strnlen()` bounded by the message size.
- Job titles are made safe as file names before the PDF printer uses them.
- The queue and the choices are the user's own files, protected only by the file system.
- IPP traffic is plain HTTP, because `ipps://` is not supported. The requesting user name is always `ROSLIN`, never the user's name.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Rectangles on one page | 16 |
| `printer:` handles in a process | 64 (&C0 to &FF) |
| Raw bytes kept on a `printer:` handle | 64 MB |
| Newest jobs kept when the queue is pruned | 50 |
| Printers from one network search | 32 |
| Network search listening time | 1500 ms, plus further rounds for missing records |
| Age at which the network list is searched again | 60 s |
| Wait for a requested search | 8 s |
| CUPS list cache | 10 s |
| IPP connect limit | 10 s for each address |
| IPP limits: ask, print, job, cancel, CUPS list | 30 s, 300 s, 20 s, 20 s, 15 s |
| IPP reply size | 8 MB |
| Following an IPP job | 600 rounds of 1 s |
| `lp`, `cancel`, `lpstat` limits | 30 s, 5 s, 3 s |
| PWG resolution | 300 dpi when the printer states none. A stated resolution from 72 to 2400 dpi is used |
| PWG strip height | 128 lines |
| PWG page header | 1796 bytes |
| Printer name in PDriver_Info | 20 characters, in a 24-byte buffer |
| PDF printer leaf name | 80 characters, with an added number of at most 9999 |
| Draw path elements | 1 << 22 |
| Text printing | 10 pt Corpus, 30 OS unit pitch, tabs of 8, at least 8 columns |

`pdriver_set_default()`, `*PrintTo`, `*Printers` and `!Printers`' printers window use arrays of 64 printers. `!Printers` uses 32 when it checks the default printer for Message_PrintSave. The queue window shows at most 64 jobs.

## 14. Verification

The suites are named in `tests/suites.tab` (HLD-R28). The [build and test system](K20-build-test.md) runs them.

| Test | What it covers | Requirements |
|---|---|---|
| `tests/printtest.cpp` (suite `printtest`, 300 s on the host and in a box) | Info, PageSize and CheckFeatures values; PE_NO_JOB without a job; PE_NOT_OPEN for an unknown handle; a two-page job read back for page count, A4 MediaBox, text, images, fills and strokes; PE_IN_JOB for SetPageSize in a job; two copies giving two pages; an aborted job leaving no file; a job to a named file not queued; `pdriver_paint_window()` and `pdriver_paint_page()` | K19-R02 to R09 |
| `tests/printtest.cpp`, the `!Printers` part | PrintInit on start, the icon, the windows, one card for each printer, SetPrinter on a change of default or paper; the printer protocol in each of its orders, PrintError, an unknown type printed through `Printer$Temp`, a look-alike scrap directory left in place, a sprite file printed one sprite to a page, a dragged text file left in place; queue Remove keeping the PDF, Clear done and Message_Quit | K19-R12, R21 to R24 |
| `tests/printtest.cpp`, the network part | A printer that sends four malformed HTTP replies, each refused without a crash; out-of-range `*PrintTo` numbers refused; delivery to two simulated IPP printers, one taking PDF and one taking only PWG Raster, with the raster's page count and size checked | K19-R13, R15, R17, R18, R25 |
| `tests/printtest.cpp`, the BBC BASIC part | A program run by !BASIC's engine that prints a page and a text: the picture over the rectangle's background, and the text sent to `printer:` | K19-R09, R20 |
| `tests/rosapps_print.h` (suite `ports-print`, 400 s, box only) | StrongHelp printing through the PDriver SWIs; Draw printing through the printer protocol and RISC_OSLib, with paths, text and images checked; Edit printing 2.5 pages of text as 3 pages | K19-R03, R04, R20, R21 |
| `tests/mdnstest.c` (suite `mdnstest`) | The search in its cell: damaged answers, a finder that lies, dies or says nothing, and, in a box, the network but no Home and no files | K19-R19 |
| `tests/smalltest.c` | `libriscos/mdns.c` and `libriscos/printtext.h` built on their own | K19-R19 |

The tests read the PDFs back with `tests/pdfread.h`, a small PDF reader that understands objects, Flate streams, MediaBox, images, fills, strokes and text through ToUnicode. `tests/run-box.sh` starts two `ippeveprinter` instances for `printtest`, on ports 8640 + 2 × the slot index and the port after it, and stages `roslin-ipp`. In box mode `printtest` sets `ROSLIN_PRINT_FILES_ONLY`, `ROSLIN_MDNS=off` and `ROSLIN_IPP`, and unsets `ROSLIN_PRINT_FILES_ONLY` only while it prints to the simulated printers. Run by hand, it sets `ROSLIN_PRINT_FILES_ONLY` and refuses to run when `ROSLIN_HOME` lies outside its output directory.

## 15. Known limitations

- Only `ipp://` is printed to. `ipps://` (IPP over TLS) is refused by the IPP client, although the network search lists `_ipps` printers and `*PrintTo` accepts the scheme.
- PDriver_FontSWI, ScreenDump, SetPrinter and InsertIllustration fail with PE_NOT_HERE. DeclareFont is ignored, and CancelJobWithError ignores its error block.
- PDriver_SetInfo ignores the resolution and the features. The 600 dpi resolution is nominal.
- DrawPage's sequence number and page text are ignored.
- Fonts are not subset. Outline fonts become Type 3 fonts with ToUnicode. There is no JPEG encoder, so images are compressed with Deflate.
- Through the SWIs, VDU, OS_Plot and sprite output is rasterised at 2 OS units to a pixel. Only Font_Paint text and Draw module fills and strokes stay vector. A Draw path with a GCOL action is rasterised. While a window redraw is in progress, no VDU picture is used for the rectangle.
- VDU state such as colours and the cursor is not kept across a suspension.
- Every job goes to the default printer. A program cannot choose a printer for one job. Print-Job always asks for 1 copy, because each copy is already a page of the PDF.
- The PWG conversion reads only the cross-feed resolution and assumes dots per inch. Only five paper sizes have PWG names.
- There is no daemon. A CUPS job blocks the closing program while `lp` runs. A CUPS job's completion is seen only when some program calls `pdriver_queue()`.
- `pdriver_print_pdf()` counts pages by a text scan.
- Text printing replaces control characters with spaces.
- What a BBC BASIC program draws on a page is a picture in the PDF, its text too, so that it cannot be searched.
- `ipp_t_cups_printers()` and `ipp_format_name()` have no callers.
- QEMU's user network carries no multicast, so the network search finds nothing in a test box.

## 16. Related documents

- [The high-level design](../01-high-level-design.md) and [the glossary](../glossary.md)
- [The Wimp client](K03-libriscos-wimp.md): the painting calls and the paint target
- [The OS layer](K04-libriscos-os.md): file names, GSTrans, system variables and the command table
- [The SWI layer](K05-swi-layer.md): SWI registration and the 32-bit-clean process
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md): the VDU picture
- [The graphics SWIs](K07-swi-graphics.md): Font_Paint and the Draw module
- [The system SWIs](K08-swi-system.md): OS_Find and the file handles
- [RISC_OSLib and RISC OS's own C programs](K09-risc-oslib.md): RISC_OSLib's print module
- [The look](K10-gfx-look.md): print mode and text in the PDF
- [roslin-init](K12-init.md): `ROSLIN_HOME` on a disc boot
- [Declaritive](K13-declaritive.md): `!Printers`' windows
- [ROSAPPS](K14-rosapps.md): engine pages
- [netd and networking](K17-netd.md): the network the printers are reached over
- [The Filer](K18-filer.md): files dragged to `!Printers`
- [Build, packaging and test](K20-build-test.md): the suites and the IPP test rig
- [RISC OS's applications](../minor/M10-riscos-apps.md): Edit, Draw and StrongED as printing programs
- [Web and documents](../minor/M11-web-documents.md): the ROSPDF core
