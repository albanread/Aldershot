# Printing

## Introduction and Overview

A program prints on ROSLIN as it does on RISC OS. It opens `printer:`, selects a job, gives the printer driver the rectangles of its document that make up each page, and draws each rectangle the driver asks for with the same drawing calls it uses in a redraw. The driver records the drawing as a page of a PDF, made with Skia's PDF back end. The PDF is a vector file: text remains text, in the desktop's outline fonts, paths remain paths, and sprites and pixels are images.

When the job is closed it is sent to the print queue and from there to the chosen printer:

- `PDF`, which is always present and writes the PDF to a directory;
- a network printer, by IPP, found by multicast DNS or added by its address;
- a CUPS printer, where the system has CUPS.

There are two interfaces to the same driver:

- the PDriver SWIs, for a program written for RISC OS (`libriscos/swix_pdriver.cpp`);
- the calls of `libriscos/riscos_pdriver.h`, for a ROSLIN program, one for each SWI (`libriscos/pdriver.cpp`), with the printers and the queue (`libriscos/printers.cpp`).

!Printers (`apps/printers/`) shows the printers and the queue, and `*Printers` and `*PrintTo` choose a printer from the command line (Volume 1, *Commands*). The driver runs inside the program that prints. The only other process is `roslin-ipp`, which is started for each job sent to a network printer.

## Technical details

### A job

```mermaid
sequenceDiagram
    participant A as Program
    participant D as Driver in the program
    participant Q as Print queue
    participant P as Printer
    A->>D: open, select job
    A->>D: give rectangles, draw page
    D-->>A: each rectangle to draw
    A->>D: drawing calls
    A->>D: end job, close
    D->>Q: the PDF
    Q->>P: PDF file, IPP or CUPS
```

*A print job from a program to a printer*

1. `pdriver_open("printer:", &h)` (OS_Find of `printer:`) opens a job. `printer:Name` gives the job the title Name in the queue. Any other name is a file, and the PDF is written there.
2. `pdriver_select_job(h, "Title", &old)` makes it the current job.
3. For each page, `pdriver_give_rectangle()` is called once for each part of the document on the page, with a transformation and a place on the paper.
4. `pdriver_draw_page()` returns the first rectangle to draw. The program draws it as it would in a redraw, and calls `pdriver_get_rectangle()` for the next, until there are no more.
5. `pdriver_end_job(h)` ends the job, or `pdriver_abort_job(h)` after an error.
6. `pdriver_close(h)` (OS_Find 0) queues a `printer:` job and sends it to the default printer, or moves a file's PDF into place.

An aborted job, or a file closed with no page in it, leaves no file.

### Drawing on the page

While a rectangle is being drawn, the painting calls of the Wimp client (`wimp_paint_rect()`, `wimp_paint_line()`, `wimp_paint_triangle()`, `wimp_paint_circle()`, `wimp_paint_text()`, `wimp_paint_sprite()`) draw on the page instead of in a window, in the rectangle's own coordinates, which are OS units with the origin at 0, 0. Three further calls draw a window's work area, an engine's page, or the program's own pixels.

A RISC OS program draws a rectangle with its usual SWIs. Drawing done by Font_Paint and the Draw module reaches the page as text and paths, and any other drawing (VDU plots, sprites) reaches it as pixels.

### Units on the paper

The page size and the place of each rectangle are in *millipoints*, 1/72000 inch, from the paper's bottom left. On the paper an inch is 180 OS units. The matrix of `pdriver_give_rectangle()` is fixed-point with 16 bits after the point, a b c d as in PDriver_GiveRectangle's R2 block: x' = x a + y c, y' = x b + y d.

PDriver_Info reports 600 dots per inch. The figure is nominal, because the page is vector.

### Where the choices are kept

The choices are files in `$ROSLIN_HOME/Choices/Printers`:

| File | Contents |
|---|---|
| `PrintTo` | The default printer: `printer <uri>` or `file <name>`. No file means Save as PDF |
| `Printers` | Printers added by their address |
| `Choices` | `paper A4` (or `Letter`, `A3`, `A5`), and `pdfdir PATH` |

They are read again at each use, so a change made by !Printers applies to every program immediately. The PDF printer writes to the `pdfdir` choice, or otherwise to `$ROSLIN_HOME/PrintOut`. The queue is `$ROSLIN_HOME/Printers/Queue`, and network printers found are kept in `Printers/Found` for every program to share.

With `ROSLIN_PRINT_FILES_ONLY` set, only the PDF printer works. `ROSLIN_MDNS=off` turns the network search off.

### Text sent to printer:

Bytes that a program writes to `printer:` without a job of its own (OS_BPut and OS_GBPB on a `printer:` handle) are printed as a text printer would print them: in Corpus, ten point on twelve, tabs every eight columns, long lines folded, and a form feed starting a new page. A handle may collect up to 64 MB of such text.

### Errors

The calls return 0 or an error number, which is one of these or a `WE_` error from the Wimp client. The numbers are ROSLIN's own and differ from RISC OS PDriver's. `pdriver_error_text()` returns the text.

| Error | Value | Text |
|---|---|---|
| `PE_NO_JOB` | 40 | No print job is selected |
| `PE_BAD_JOB` | 41 | That is not a print job |
| `PE_IN_JOB` | 42 | The page size cannot be changed while a job is selected |
| `PE_TOO_MANY` | 43 | Too many rectangles have been given for one page |
| `PE_CANCELLED` | 44 | The print job was cancelled |
| `PE_FEATURES` | 45 | The printer cannot do what this document needs |
| `PE_NOT_OPEN` | 46 | That printer: file is not open |
| `PE_ENDED` | 47 | That print job has ended |
| `PE_NO_PRINTER` | 48 | The printer cannot be found |
| `PE_OUTPUT` | 49 | The job could not be written |
| `PE_SEND` | 50 | The job could not be given to the printer |
| `PE_NOT_HERE` | 51 | This printer driver cannot do that |

### The driver

| Constant | Value | Meaning |
|---|---|---|
| `PDRIVER_TYPE` | 64 | PDriver_Info's driver number, the same as BOX's PDriver |
| `PDRIVER_VERSION` | 100 | Version 1.00 |
| `PDRIVER_DPI` | 600 | The resolution reported |

The features word (PDriver_Info R3) has these bits. This driver never sets those marked "not set":

| Constant | Bit | Meaning |
|---|---|---|
| `PF_COLOUR` | 0 | It prints in colour |
| `PF_LIMITED_COLOURS` | 1 | A limited set (not set) |
| `PF_DISCRETE_COLOURS` | 2 | No mixing (not set) |
| `PF_NO_FILLS` | 8 | Cannot fill shapes (not set) |
| `PF_NO_THICK_LINES` | 9 | (not set) |
| `PF_NO_OVERWRITE` | 10 | (not set) |
| `PF_TRANSFORMED_SPRITES` | 11 | Transformed sprites |
| `PF_NEW_FONTS` | 12 | The Font Manager's transforms and encodings |
| `PF_SCREEN_DUMP` | 24 | (not set) |
| `PF_ARBITRARY_TRANSFORMS` | 25 | Any matrix in PDriver_GiveRectangle |
| `PF_ILLUSTRATIONS` | 26 | (not set) |
| `PF_MISCOP` | 27 | (not set) |
| `PF_SETDRIVER` | 28 | (not set) |
| `PF_DECLARE_FONT` | 29 | PDriver_DeclareFont |

## The calls

### The driver

### `pdriver_info_block`

**Definition**

```
typedef struct {
    uint32_t version;
    int32_t xres, yres;
    uint32_t features;
    char name[24];
    int32_t xhalftone, yhalftone;
    int32_t printer;
} pdriver_info_block;
```

**Fields**

| Field | Register | Meaning |
|---|---|---|
| `version` | R0 | Driver number << 16, ORed with the version times 100 |
| `xres`, `yres` | R1, R2 | Dots per inch |
| `features` | R3 | The `PF_` bits |
| `name` | R4 | The printer's name, at most 20 characters |
| `xhalftone`, `yhalftone` | R5, R6 | As R1, R2 (no halftone) |
| `printer` | R7 | 0, or what PDriver_SetInfo set |

### `pdriver_info()`

**Prototype**

```
int pdriver_info(pdriver_info_block *info);
const char *pdriver_error_text(int err);
```

**Use**

`pdriver_info()` is PDriver_Info. `pdriver_error_text()` returns an error's text.

### `pdriver_set_info()`

**Prototype**

```
int pdriver_set_info(const char *name, int32_t printer);
```

**Use**

This is PDriver_SetInfo. It sets the printer's name (NULL leaves it unchanged) and number (R7).

### `pdriver_check_features()`

**Prototype**

```
int pdriver_check_features(uint32_t mask, uint32_t value);
```

**On exit**

Returns `PE_FEATURES` unless `(features & mask) == (value & mask)`.

### `pdriver_page_size()`

**Prototype**

```
int pdriver_page_size(int32_t *paper_x, int32_t *paper_y, int32_t *left, int32_t *bottom, int32_t *right, int32_t *top);
int pdriver_set_page_size(int32_t paper_x, int32_t paper_y, int32_t left, int32_t bottom, int32_t right, int32_t top);
```

**Use**

PDriver_PageSize returns the paper and its printable area, in millipoints from the paper's bottom left. While a job is selected, it returns the values the job started with. PDriver_SetPageSize sets them for this program's jobs started from then on, and fails with `PE_IN_JOB` while a job is selected.

### Jobs

### `pdriver_open()`

**Prototype**

```
int pdriver_open(const char *name, int32_t *handle);
int pdriver_close(int32_t handle, int32_t *queued);
```

**On entry**

*name* is `printer:`, `printer:Name` (Name is the job's title in the queue), or a file's path in RISC OS or Linux form.

**On exit**

`pdriver_open()` returns the job's handle, for `pdriver_select_job()`. `pdriver_close()` returns in `*queued` (which may be NULL) the job's number in the queue, or 0 for a file or when nothing was printed.

**Use**

These are OS_Find for output and OS_Find 0. Closing a `printer:` job queues it and sends it to the default printer, and a file's PDF is moved into place. A job that has not been ended is ended first.

### `pdriver_select_job()`

**Prototype**

```
int pdriver_select_job(int32_t handle, const char *title, int32_t *old);
int pdriver_current_job(int32_t *handle);
```

**Use**

This is PDriver_SelectJob. Handle 0 suspends the current job. `*old` (which may be NULL) receives the job that was current, or 0. PDriver_CurrentJob returns the current job.

### `pdriver_end_job()`

**Prototype**

```
int pdriver_end_job(int32_t handle);
int pdriver_abort_job(int32_t handle);
int pdriver_cancel_job(int32_t handle);
```

**Use**

PDriver_EndJob, PDriver_AbortJob and PDriver_CancelJob. After `pdriver_cancel_job()`, the job's later calls fail with `PE_CANCELLED` until it is aborted.

### `pdriver_enumerate_jobs()`

**Prototype**

```
int pdriver_enumerate_jobs(int32_t handle, int32_t *next);
int pdriver_declare_font(int32_t font, const char *name, uint32_t flags);
```

**Use**

This is PDriver_EnumerateJobs. Pass 0 for the first job, and `*next` is 0 after the last. PDriver_DeclareFont is accepted and ignored, because fonts are always embedded.

### Pages and rectangles

### `pdriver_give_rectangle()`

**Prototype**

```
int pdriver_give_rectangle(int32_t id, const wimp_box *r, const int32_t matrix[4], const int32_t pos[2], uint32_t bg);
```

**On entry**

*id* is the program's number for the rectangle. *r* is the rectangle, in OS units, x1 and y1 exclusive. *matrix* is a b c d in 16.16 fixed point, or NULL for the identity. *pos* is the position of the bottom left of *r*, in millipoints from the paper's bottom left. *bg* is the background, &BBGGRR00.

**Errors**

`PE_TOO_MANY` for too many rectangles on one page.

**Use**

PDriver_GiveRectangle.

### `pdriver_draw_page()`

**Prototype**

```
int pdriver_draw_page(int32_t copies, wimp_box *r, int32_t seq, const char *page, int32_t *more, int32_t *id);
int pdriver_get_rectangle(wimp_box *r, int32_t *more, int32_t *id);
```

**On exit**

`*more` is 0 when there is nothing to draw; otherwise `*r` and `*id` are the rectangle to draw now.

**Use**

PDriver_DrawPage and PDriver_GetRectangle. *seq* (the page's number in the document, or 0) and *page* (its number as text, or NULL) are ignored. Each copy is a separate page, and its rectangles are requested again.

### Drawing inside a rectangle

### `pdriver_paint_window()`

**Prototype**

```
int pdriver_paint_window(int32_t handle, const wimp_box *area);
```

**Use**

Draws part of a window's work area (*area*, in work-area coordinates) as a redraw would. It calls the painter last given to `wimp_redraw()` for that window, with origin 0, 0, and then draws the window's icons. A Declaritive window therefore prints as it looks. The background is the rectangle's. An engine's page bound to the window is not drawn, so use `pdriver_paint_page()` for it.

### `pdriver_paint_rgba()`

**Prototype**

```
int pdriver_paint_rgba(const uint8_t *rgba, int32_t w, int32_t h, const wimp_box *dest);
```

**Use**

Draws the program's own pixels: R G B A bytes, not premultiplied, *w* by *h*, top row first, stretched to *dest* (OS units).

### `pdriver_paint_page()`

**Prototype**

```
int pdriver_paint_page(int32_t session, int32_t slot, const wimp_box *dest);
```

**Use**

Draws a ROSAPPS engine's page, or a slot of it, in *dest* (Volume 5).

### Printers

### `pdriver_printer`

**Definition**

```
typedef struct {
    char name[64];
    char where[64];
    char state[64];
    int is_default;
    char title[64];
    char uri[256];
} pdriver_printer;
```

**Fields**

| Field | Meaning |
|---|---|
| `name` | `PDF` (`PDRIVER_PDF`), a CUPS queue's name, or a network printer's mDNS name |
| `where` | `a PDF file`, `CUPS`, `the network` or `its address` |
| `state` | `ready` (PDF); `idle`, `printing` or `disabled` (CUPS); `network` |
| `is_default` | Non-zero for the default printer |
| `title` | The name to show: CUPS's description if it has one, otherwise `name` |
| `uri` | Where jobs are sent: `ipp://...`, `cups:NAME`, or `""` for PDF |

### `pdriver_printers()`

**Prototype**

```
int pdriver_printers(pdriver_printer *out, int max, int *count, int search);
```

**Use**

Lists every printer a job can be sent to: `PDF` first, then those added by address, then those on the network that answer multicast DNS, then CUPS's, where there is CUPS. The network is searched in the background when the last search is over a minute old. A non-zero *search* searches immediately and waits for some seconds.

### `pdriver_print_to()`

**Prototype**

```
int pdriver_print_to(const char *tail, char *why, size_t n);
void pdriver_list_printers(int search);
```

**Use**

`pdriver_print_to()` obeys `*PrintTo [<number> | file [<file name>] | <address>]`. It chooses where jobs are sent, and keeps the choice in `Choices/Printers/PrintTo`. The printer at an address (`ipp://host[:port]/path`) is first queried to find what it is. The call prints what it did on standard output, and returns 0 or a `PE_` error with its reason in *why*. `pdriver_list_printers()` obeys `*Printers [search]`, printing the numbered list.

### `pdriver_default_printer()`

**Prototype**

```
void pdriver_default_printer(char *out, size_t n);
int pdriver_set_default(const char *name);
```

**Use**

These calls read the default printer's name, which is `PDF` when none has been chosen, and set it. `pdriver_set_default()` returns `PE_NO_PRINTER` if there is no printer of that name. The name may be an `ipp://` address.

### `pdriver_paper()`

**Prototype**

```
void pdriver_paper(char *out, size_t n);
int pdriver_set_paper(const char *name);
void pdriver_pdf_dir(char *out, size_t n);
```

**Use**

These calls read and set the paper, which is `A4`, `Letter`, `A3` or `A5` and is kept in `Choices/Printers/Choices`, and read the directory the PDF printer writes to.

### `pdriver_ipp_deliver()`

**Prototype**

```
typedef int (*pdriver_raster_fn)(const char *pdf, unsigned dpi, int colour, void **data, size_t *len, char *why, size_t whymax);
int pdriver_ipp_deliver(int32_t id, pdriver_raster_fn raster);
```

**Use**

Does the work of the sender `roslin-ipp` (`apps/printers/ippsend.cpp`), which is started for each job sent to a network printer. It sends the queue's job by IPP and follows it until it finishes, keeping its record up to date. *raster* converts the job's PDF into PWG Raster, at *dpi*, sRGB when *colour* is 1 and sGray when it is 0, for a printer that does not accept PDF. Returns 0 if the job was printed.

### The queue

### `pdriver_job`

**Definition**

```
typedef struct {
    int32_t id;
    char name[64];
    char app[32];
    char printer[64];
    char uri[256];
    int32_t pages;
    int64_t bytes;
    int64_t time;
    char state[16];
    char file[256];
    char note[128];
} pdriver_job;
```

**Fields**

| Field | Meaning |
|---|---|
| `id` | Its number in the queue |
| `name` | The job's title |
| `app` | The task that printed it |
| `printer`, `uri` | Its printer, and the printer's address (`""` for PDF) |
| `pages`, `bytes` | Its size |
| `time` | When it was queued, in seconds since 1970 |
| `state` | `waiting`, `sending`, `printing`, `done`, `failed` or `cancelled` |
| `file` | The PDF, for a job saved as a file |
| `note` | The printer's last message, or an error |

### `pdriver_queue()`

**Prototype**

```
int pdriver_queue(pdriver_job *out, int max, int *count);
int pdriver_queue_cancel(int32_t id);
int pdriver_queue_retry(int32_t id);
int pdriver_queue_remove(int32_t id);
int pdriver_queue_clear_done(void);
```

**Use**

`pdriver_queue()` returns the queue's jobs, newest first. Cancel cancels a job that is waiting or printing. Retry sends a failed or cancelled job again. Remove removes a finished job from the queue and deletes its spool file, but a PDF saved from it is kept. Clear removes every job that is done or cancelled.

### `pdriver_print_pdf()`

**Prototype**

```
int pdriver_print_pdf(const char *path, const char *title, int32_t *id);
int pdriver_print_text(const char *text, size_t n, const char *title);
```

**Use**

`pdriver_print_pdf()` queues a PDF file unchanged for the default printer, and returns its number. `pdriver_print_text()` prints text as a text printer would (see *Text sent to printer:*), and !Printers prints a text file this way.

### The PDriver SWIs

### `PDriver_Info` (&80140)

**ROSLIN**

The PDriver SWIs &80140 to &80155 are answered by the same driver: Info, SetInfo, CheckFeatures, PageSize, SetPageSize, SelectJob, CurrentJob, EndJob, AbortJob, Reset, GiveRectangle, DrawPage, GetRectangle, CancelJob, EnumerateJobs, CancelJobWithError, SelectIllustration and DeclareFont. FontSWI, ScreenDump, SetPrinter and InsertIllustration return the driver's `PE_NOT_HERE` error. PDriver_SelectDriver (&80158) returns &C01E6 `There is no printer driver` when no driver is linked. A `printer:` handle from OS_Find is a number from &C0 to &FF. Inside a rectangle, Font_Paint's text and the Draw module's paths are recorded as text and paths, and Wimp_PlotIcon draws with the work-area origin at 0, 0.

**Related SWIs**

OS_Find, OS_BPut, OS_GBPB (Volume 1)

## Application notes

### Printing a window's contents

A ROSLIN program prints one page of a window's work area as follows:

```
int32_t h, old, more, id;
wimp_box r = {0, -1000, 800, 0}, part;
int32_t pos[2] = {36000, 36000};                 /* half an inch in */
if (pdriver_open("printer:", &h)) return;
pdriver_select_job(h, "My document", &old);
pdriver_give_rectangle(1, &r, NULL, pos, 0xFFFFFF00);
pdriver_draw_page(1, &part, 0, NULL, &more, &id);
while (more) {
    pdriver_paint_window(window, &part);
    pdriver_get_rectangle(&part, &more, &id);
}
pdriver_end_job(h);
pdriver_close(h, NULL);
```

### Saving as PDF

The PDF printer is always present. A program that offers Save as PDF opens the file's path in place of `printer:`, and the job's PDF is written there when the job is closed.
