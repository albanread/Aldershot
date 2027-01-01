# M25 System utilities: Install, GPU, DiskUsage and Ferry

The system utilities are four desktop programs that look after the machine and its files. !Install puts ROSLIN on a Mac's internal disc from a desktop started from an installer disc. !GPU chooses which graphics processor, or which way of showing the desktop, a Mac starts with next. !DiskUsage shows what Home's space is used for and how it grows. !Ferry is a filer with two directories side by side in one window, driven from the keyboard. Each is a [Declaritive](../key/K13-declaritive.md) or [Wimp](../glossary.md) task of its own, and none of them writes a disc, a boot entry or a firmware variable itself: each leaves that to a program with the rights to do it.

## 1. Purpose

This document specifies the four programs: what each shows, what it reads and writes, which other program does the work it asks for, and the rules each keeps. !Ferry has a detailed requirements document of its own, `apps/ferry/spec.md`, which this chapter summarises and does not repeat.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `apps/install/install.cpp` | 1010 | !Install: eight steps, a window each, over `roslin-install`; its key pages are !HardKey's (`apps/hardkey/hk_wizard.h`) |
| `tools/install-groups.tab` | 194 | What the installer disc offers: each item's id, group, default, needs and paths |
| `tools/mkcatalogue.py` | 155 | Writes the disc's `install/catalogue` from the table and the staged trees |
| `apps/gpu/gpu.cpp` | 356 | !GPU: the choice of boot entry for the next start |
| `init/bootnext.c`, `init/bootnext.h` | 348, 22 | roslin-init's side of !GPU: the boot entries published, and the choice carried out at a restart |
| `init/ros` | | `ros gpu`, the control shell's form of !GPU |
| `apps/diskusage/diskusage.cpp` | 740 | !DiskUsage |
| `apps/ferry/ferry.cpp` | 2368 | !Ferry |
| `apps/ferry/copyout.h` | 155 | Copying out of an archive |
| `apps/ferry/spec.md` | 348 | !Ferry's requirements, `FY-Rnn` |

The following terms are used throughout.

- The **installer disc** is a ROSLIN disc image written to an external disc, from which a Mac is started to install ROSLIN on its internal disc. [Building an image](../key/K20-build-test.md#810-building-an-image) describes how it is made.
- `roslin-install` is the program that writes the internal disc. [Installing onto an internal disc](../key/K20-build-test.md#813-installing-onto-an-internal-disc) specifies it. This chapter covers only how !Install drives it.
- The **catalogue** is the file `install/catalogue` on the installer disc's system partition. It lists every item the disc offers.
- An **item** is an application, a language, the SDK or a set of documents that the user may choose to install or leave out.
- A **boot entry** is a systemd-boot entry file in `loader/entries` on the EFI partition, such as `00-roslin.conf`. Each starts ROSLIN with its own kernel command line.
- A **bank** is one of !Ferry's two directory panes. The **active bank** is the one the keys act on. The other is the **far bank**.

## 2. Context

All four are ordinary Linux processes that the user starts from Apps. Each joins the desktop through [libriscos](../key/K03-libriscos-wimp.md). !Install, !GPU and !DiskUsage describe their windows in JSON through Declaritive. !Ferry draws its window itself with the Wimp client's calls.

```mermaid
flowchart LR
    inst["!Install"] -->|"child, --progress"| ri["roslin-install"]
    ri -->|"@ lines"| inst
    ri --> ssd["the internal disc"]
    gpu["!GPU"] -->|"next"| run["/run/roslin/boot"]
    init["roslin-init"] -->|"entries"| run
    init -->|"at a restart"| esp["EFI partition and firmware variables"]
    gpu -->|"taskmanager_shutdown"| tm["Task Manager"]
    du["!DiskUsage"] --> home["Home"]
    du --> hist["Choices/DiskUsage/History"]
    ferry["!Ferry"] -->|"start"| fa["Filer_Action"]
    ferry -->|"--cli DIR CMD"| cli["!Ferry's own program, as a process"]
```

The [privilege model](../01-high-level-design.md#10-security-and-privilege) shapes two of them. The EFI partition and the firmware's variables are root's, so !GPU never touches them: roslin-init, which is root, reads them at the start and writes them at a restart. !Install writes no disc: `roslin-install` does every write.

## 3. Behaviour

### 3.1 !Install's steps

!Install shows one window a step, each with Back, Cancel and Next. Its task name is `Install`.

1. **This Mac.** It reads the machine's product name from `/sys/class/dmi/id/product_name` and the kernel command line from `/proc/cmdline`. It knows three Macs by their product names and by `roslin.machine` names: `macbookpro16`, `macmini2018` and `macpro`. It refuses, and offers no Next, when the machine is none of the three (unless it runs under a hypervisor, as in a test), when the boot entry chosen at the start was another Mac's, or when the system was not started from an installer disc. A system was started from an installer disc when the command line has `roslin.sysuuid` and `/roslin/install/home` can be read. The step also has a list of keyboards and a field to try one in. The keyboard chosen is used at once, because a PIN is typed later, and goes to the new disc with `--keyboard`.
2. **Firmware.** It says whether the Wi-Fi firmware files that this Mac's radio needs are present in `.roslin/Firmware/brcm`, in the installer's Home to start with or in the Home of the running system, and names any that are missing. **Take them from macOS** then runs `roslin-firmware take`, which reads them from the Mac's own macOS before it is erased, or from a USB stick's `ROSLIN-Firmware` folder. Without the files, ROSLIN installs and starts on Ethernet. The Mac Pro needs none.
3. **Software.** It reads the catalogue and shows its groups as tabs of ticks, with each item's size and the total. Ticking an item ticks every item it needs. Unticking an item unticks every item that needs it. Choose all and As it was set every tick at once. The system group's items are shown as always installed. The group of items for one kind of Mac comes first, titled "This MacBook Pro" or "This Mac Pro", and is not shown on the mini. An item for other Macs is not offered.
4. **The disc.** It writes the choices file and runs `roslin-install --dry-run --progress --choices FILE`. It shows the internal disc, the partitions it has now (all of which will be lost), what is left out, and the log. A refusal is shown in `roslin-install`'s own words, with no Next.
5. **Your Home.** It starts `roslin-hardkey install-enrol` ([the hardware key](M17-hardkey.md#33a-home-made-at-install)) and shows whether a key is plugged in and will do, live. It offers Protect Home with this key, the default when one will do, or Plain Home, and says how one key can be enrolled later, and that a second can be enrolled only here. Protect, then Next, enrols the key on [!HardKey's](M17-hardkey.md#36-hardkey) own pages: the PIN, two touches, a second key or One key only, and the recovery code until it is copied. Cancel on those pages returns here with nothing enrolled. Plain Home ends the helper. With no helper on the disc, Home is made plain.
6. **Erase.** It names the disc again, and says whether Home is made encrypted or plain. Install is enabled only while the text field holds exactly `ERASE`.
7. **Installing.** It runs `roslin-install --wipe-internal --progress --choices FILE`, with `--keyboard FILE` when a keyboard other than the UK's was chosen and `--hardkey-fd 3` when a key is enrolled, and shows the phases on a bar with the bytes written and the log.
8. **Done.** It says what was read back, and offers Power off, which runs `ros poweroff`, or Later. An install that read back wrong says that the disc is not to be trusted. It says whether Home is encrypted, plain, or not protected after all and why, and how to protect a plain Home later.

The choices file holds, after a comment line, one line for each item that is ticked and is not a system item. It is written to a `.new` file and renamed. When the disc has no catalogue, no `--choices` option is passed.

### 3.2 !Install and roslin-install

!Install starts `roslin-install` as a child process, with its standard input from `/dev/null`, and reads its standard output line by line between Wimp polls. When a key is enrolled, the child's descriptor 3 is one end of a socket pair whose other end is the key's helper's, and !Install closes its own copy once the child has started. Every line for !Install begins `@ `. The kinds are `disc`, `target`, `part`, `leave`, `phase`, `bytes`, `refused`, `ready` and `hardkey` (`protected`, or `plain` and the reason). !Install adds its own `@ exit N` when the child has ended, with N the exit status, or 128 plus the signal. A child that cannot be started reports `@ refused` with the reason. The `@ ` lines go to standard output only, never to the install log.

`roslin-install --choices FILE` installs the items FILE names and every item whose default is `always`, and leaves out every item for another Mac with or without the option. It refuses, with status 2, a name the catalogue lacks, an item for another Mac, or a chosen item without an item it needs. It copies the system whole, then removes the items not chosen from the copy, names their paths in `/roslin/.deselected`, and copies Home to start with without their home paths. The read-back checks that the items not chosen are gone and that `.deselected` names them. `roslin-update` leaves out every staged file under a path in `.deselected`, so an update never brings back an item that was left out.

### 3.3 The catalogue

`tools/build-image.sh` runs `tools/mkcatalogue.py SYS HOME`, which writes `SYS/install/catalogue`. Its first line is `# ROSLIN install catalogue 1`. Each other line is tab-separated:

```
item ID GROUP DEFAULT NEEDS BYTES PATHS TITLE
```

| Field | Meaning |
|---|---|
| GROUP | `system`, `macbook`, `apps`, `classic`, `languages`, `games`, `examples`, `documents` or `tests` |
| DEFAULT | `always` (a system item), `on`, `off`, or `for:ID[,ID]`: an item for those Macs alone, on and shown there and never installed on another |
| NEEDS | the ids it needs, joined by commas, or `-` |
| BYTES | the size of the item's staged files, except files hard-linked elsewhere, which are shared and count nothing |
| PATHS | `sys:` or `home:` paths, joined by commas; only paths that are staged |

An application in `SYS/Apps` that the table does not name is added to `apps`, on, and named on standard error, so nothing on the disc escapes the choice. An item whose paths are none of them staged is left out. A title of `-` in the table takes the application's words from `tools/app-folders.tab`, which the Filer's folders and !Launch use too. The script exits with status 1 when the table is wrong: a bad group or default, a path that leaves the tree, an id twice, or a need that names no item.

### 3.4 !GPU

!GPU has one window. Its task name is `GPU`. The window shows the Mac, the boot entry this start came from, and the graphics processors the kernel found, each with its vendor, device and driver from `/sys/class/drm/*/device`. It offers a choice of this Mac's entries, starting at the entry the next start will come from (the one-shot entry if one is set, else the default), and **This time only** or **Always**. On a Mac with one entry to choose it says there is nothing to choose and offers no Restart. On a Raspberry Pi it names the board and its graphics processor, and there is nothing to choose.

**Restart** writes `/run/roslin/boot/next`:

```
entry NAME
when once|always
```

It then calls `taskmanager_shutdown()` with the restart flag (bit 5), so every task may object first, as at any shutdown ([the Task Manager](M01-desktop-tasks.md)). `ros gpu ENTRY once|always` in the control shell writes the same file, and `ros gpu` alone lists the entries.

### 3.5 roslin-init's side of !GPU

`roslin_boot_publish()` runs at each start once the EFI partition is mounted. It writes `/run/roslin/boot/entries` (the directory is root's, group desk, mode 0770). The first line is `# ROSLIN boot entries 1`. The rest are tab-separated:

| Line | Meaning |
|---|---|
| `machine ID` | the `roslin.machine=` of this start, or `-` |
| `entry NAME GPU PRESENT TITLE` | one of this Mac's entries: its file name, its `roslin.gpu=` (`amd`, `intel`, `none` or `-`), 1 when it starts the GPU presenter (`roslin.present=on`), and its title |
| `running NAME` | the entry this start came from: systemd-boot's `LoaderEntrySelected`, else the entry whose options are on the kernel command line |
| `default NAME` | the entry `loader.conf`'s default pattern chooses |
| `oneshot NAME` | the one-shot entry, only when one is set |

This Mac's entries are those whose `roslin.machine=` matches this start's, so an installer disc for every Mac shows each Mac only its own entries. At most 32 entries are read.

`roslin_boot_apply()` runs during a restart, after every program has ended and before the EFI partition is unmounted. It reads `next` and removes it. NAME must be a plain file name ending `.conf` and one of this Mac's entries, and `when` must be `once` or `always`. Anything else is refused and said on the console. Then:

- **always**: `loader.conf`'s `default` line becomes `default NAME`, written to a new file and renamed over the old, with the rest of the file kept. systemd-boot's `LoaderEntryDefault` and `LoaderEntryOneShot` variables are removed, because either would override the line.
- **once**: the variable `LoaderEntryOneShot` under systemd-boot's GUID is set to NAME in one write: the attributes, then the name in UTF-16LE with its terminating zero. efivarfs is mounted first if it is not, and an old variable's immutable flag is cleared before it is removed. systemd-boot starts that entry once and removes the variable.

The console then says `roslin-init: the next boot: NAME, this time only` or `NAME from now on`. `roslin-init --boot-publish ESP EFIVARS DIR` and `--boot-apply ESP EFIVARS DIR` run the two steps on folders given, for the tests.

### 3.6 !DiskUsage

!DiskUsage has one window, `Disk usage`, 1280 OS units wide. From the top it shows Up, the folder shown and Rescan; the Home disc's size, used and free space from `statvfs()`, with a bar; the scan's progress; a map of the folder shown, a tile for each subfolder sized by its share, largest first from the top left, and a grey tile for the folder's own files; a table of the same rows with each folder's size, share and, at Home's top, its growth since the last sample; and the history. A click on a tile, or a double click on a row, goes into that folder. Closing the window ends the program. The menu has Info, Rescan and Quit.

A size is the space a file takes on the disc (`st_blocks`), as `du` counts it. A symbolic link is counted as itself and never followed. A file with several hard links is counted once. A folder on another file system is shown, marked "another disc: not counted", and not entered. A folder that cannot be read is marked so.

The scan runs between polls. At each poll it examines entries for up to 15 ms and then returns to the Wimp. While it scans the window's tick is one centisecond, and between scans one second. The progress bar measures what has been counted against the space used on the disc. A rescan keeps the last result on show until the new one is complete.

A sample is taken when a scan ends: at the start, every 1800 seconds while the program runs, and at Rescan. Samples are kept in `<ROSLIN_HOME>/Choices/DiskUsage/History`, the newest 400, written to a new file and renamed over the old:

```
sample TIME DISC-USED DISC-SIZE HOME
f BYTES NAME        one for each of Home's own folders
here BYTES          the files in Home itself
```

The history line shows Home's size at the last 60 samples, then the first and current sizes and the folder that has grown most since the first.

### 3.7 !Ferry

!Ferry is a Wimp task named `Ferry` with an icon on the icon bar. Its window holds two banks side by side, an output area that can be shown or hidden, a command line that is always there, and a key bar of F1 to F10 that shows the plain, Shift and Ctrl layers. Each bank shows a directory in RISC OS form, with the Filer's sprites and names, sorted by name, type, size or date, directories first unless the user turns that off. Names that begin with a dot are left out, as the Filer does.

The keys move a cursor in the active bank. Tab swaps banks. Insert, `+`, `-`, Ctrl-A, Ctrl-Z and Ctrl-V select by row, by wildcard, all, none and inverted. The chosen objects are the selection, or the object under the cursor when nothing is selected. F5 copies and F6 moves them into the far bank's directory through a [Filer_Action](../key/K18-filer.md) task, with no question asked. Shift-F5 copies as, Shift-F6 renames, F7 makes a directory, F8 deletes through Filer_Action after a Y/N question, and Shift-F4 makes an empty Text file. F3 opens a viewer in text, wrapped or hex form, reading at most the first 16 MB. F4 passes a file to the editor command the choices name, or else runs it as Text so that the desktop's text editor loads it. Where libriscos's archive library is linked, an archive opens as a read-only directory, and files and whole directories can be copied out of it (`apps/ferry/copyout.h`). When anything could not be copied, the line says that not all was copied and the output area names it. A locked file that is there already is not replaced. A name in an archive that is not one plain leaf name is refused, and a file is not written through a link.

Text typed into the line is a `*` command. !Ferry runs it as a process, not a task, by starting its own program again as `!RunImage --cli DIR COMMAND`, which changes to DIR, obeys the command with `os_cli()` and prints any error on a line beginning `Error: `. !Ferry keeps polling while the command runs, then shows its output, keeping the last 2000 lines, and reads both banks again.

!Ferry takes files dropped on it (Message_DataLoad and Message_DataSave), drags its objects to the far bank or to another task, rereads a bank when Filer_Action sends Message_FilerChanged, and answers help requests. `apps/ferry/spec.md` states each of these behaviours as a numbered requirement.

## 4. Requirements

- **M25-R01** !Install shall offer Next on its first step only on one of the three Macs it knows, or under a hypervisor, started from an installer disc, from that Mac's own boot entry.
- **M25-R02** !Install shall not write a disc itself: every write shall be done by `roslin-install`, started as its child.
- **M25-R03** !Install shall start the install with `--wipe-internal` only after a dry run that `roslin-install` did not refuse, and only while the confirming field holds exactly `ERASE`.
- **M25-R04** Ticking an item in !Install shall tick every item it needs, and unticking an item shall untick every item that needs it.
- **M25-R05** !Install shall not offer an item whose default is for other Macs.
- **M25-R06** `mkcatalogue.py` shall add to the catalogue every application staged in the system's Apps, whether or not the table names it.
- **M25-R07** An update shall not install any staged file under a path that `/roslin/.deselected` names.
- **M25-R08** !GPU shall not read or write the EFI partition or the firmware's variables. It shall write only `/run/roslin/boot/next`.
- **M25-R09** !GPU shall restart the machine only through the Task Manager's shutdown, so that every task may object.
- **M25-R10** roslin-init shall carry out `next` only when its name is a plain `.conf` file name that is one of this Mac's entries and its `when` is `once` or `always`, and shall remove `next` in every case.
- **M25-R11** roslin-init shall carry out `next` only during a restart, after every program has ended and while the EFI partition is mounted.
- **M25-R12** For `always`, roslin-init shall replace `loader.conf` by writing a new file and renaming it, and shall remove the one-shot and default variables that would override it.
- **M25-R13** !DiskUsage shall not follow symbolic links, shall count a file with several hard links once, and shall not enter another file system mounted inside Home.
- **M25-R14** !DiskUsage shall scan for at most 15 ms between polls, so that the desktop never waits for a scan.
- **M25-R15** !DiskUsage shall keep at most 400 samples, and shall write its history by writing a new file and renaming it.
- **M25-R16** !Ferry shall do copies, moves and deletes through Filer_Action, not in its own process.
- **M25-R17** !Ferry shall run a typed command in a separate process and shall go on polling while it runs.
- **M25-R18** !Ferry shall treat the inside of an archive as read-only.
- **M25-R19** !Ferry shall copy nothing out of an archive whose name is not one plain leaf name, and shall not write through a symbolic link.
- **M25-R20** Where a Wi-Fi firmware file is missing, !Install shall offer to take it from the Mac's own macOS before the disc is erased.

## 5. Interfaces

### 5.1 Provided: programs

| Program | Installed as | Task name | Installer group and default |
|---|---|---|---|
| !Install | `Apps/!Install/!RunImage` | `Install` | `system`, on |
| !GPU | `Apps/!GPU/!RunImage` | `GPU` | `macbook`, `for:macbookpro16,macpro` |
| !DiskUsage | `Apps/!DiskUsage/!RunImage` | `DiskUsage` | `apps`, on |
| !Ferry | `Apps/!Ferry/!RunImage` | `Ferry` | `system`, on |

The `Makefile` lists `apps/install/install`, `apps/gpu/gpu`, `apps/diskusage/diskusage` and `apps/ferry/ferry` in `PROGS`, and Install, GPU, DiskUsage and Ferry in `APPDIRS`. `init/bootnext.c` is part of roslin-init.

### 5.2 Provided: files and messages

| Name | Written by | Read by | Format |
|---|---|---|---|
| `install/catalogue` | `mkcatalogue.py` | !Install, `roslin-install` | [Section 3.3](#33-the-catalogue) |
| `/home/.roslin/install-choices` | !Install | `roslin-install --choices` | one item id a line |
| `/home/.roslin/install-choices-keyboard` | !Install | `roslin-install --keyboard` | the keyboard's choices, as !Keyboard keeps them |
| `/roslin/.deselected` | `roslin-install` | `roslin-update` | one path a line |
| `/run/roslin/boot/entries` | roslin-init | !GPU, `ros gpu` | [Section 3.5](#35-roslin-inits-side-of-gpu) |
| `/run/roslin/boot/next` | !GPU, `ros gpu` | roslin-init at a restart | [Section 3.4](#34-gpu) |
| `Choices/DiskUsage/History` | !DiskUsage | !DiskUsage | [Section 3.6](#36-diskusage) |
| `Choices/Ferry` | !Ferry, the user | !Ferry | `left`, `right`, `editor`, `type`, `tool`, `hot` and `dirsfirst` lines; other lines kept and ignored |
| FerryQuery (&53D50), FerryReply (&53D51) | a test, !Ferry | !Ferry, a test | lists of zero-terminated texts, so a test can read what a user sees |

### 5.3 Used

| From | What |
|---|---|
| [Declaritive](../key/K13-declaritive.md) | The windows of !Install, !GPU and !DiskUsage |
| [libriscos, the Wimp](../key/K03-libriscos-wimp.md) | Polling, messages, `wimp_report_error()`; !Ferry's own drawing |
| [libriscos, the OS layer](../key/K04-libriscos-os.md) | RISC OS names and types, `ro_run()`, `os_cli()`, the archive library |
| [The Filer and Filer_Action](../key/K18-filer.md) | Filer_Action's start and messages, Message_FilerChanged |
| [roslin-init](../key/K12-init.md) | The boot entries, the restart, `ros poweroff` |
| [The Task Manager](M01-desktop-tasks.md) | `taskmanager_shutdown()` with the restart flag |
| [Build and test](../key/K20-build-test.md) | `roslin-install`, `roslin-update`, `build-image.sh` |

## 6. Configuration

| Variable | Program | Meaning |
|---|---|---|
| `ROSLIN_INSTALL_PROG` | !Install | The installer program and its first words, in place of `/roslin/bin/roslin-install` |
| `ROSLIN_INSTALL_ROOT` | !Install | In place of `/roslin/install` |
| `ROSLIN_INSTALL_DMI`, `ROSLIN_INSTALL_CMDLINE`, `ROSLIN_INSTALL_CPUINFO` | !Install | The files read for the product name, the command line and the processor |
| `ROSLIN_INSTALL_CHOICES` | !Install | The choices file, in place of `/home/.roslin/install-choices` |
| `ROSLIN_INSTALL_FIRMWARE` | !Install | In place of `/roslin/bin/roslin-firmware` |
| `ROSLIN_INSTALL_HOME` | !Install | The running system's Home, in place of `/home` |
| `ROSLIN_INSTALL_POWEROFF` | !Install | What Power off runs, in place of `/usr/bin/ros poweroff` |
| `ROSLIN_GPU_STATE` | !GPU | In place of `/run/roslin/boot` |
| `ROSLIN_GPU_SYS` | !GPU | In place of `/sys/class/drm` |
| `ROSLIN_GPU_BOARD` | !GPU | The file read for a Raspberry Pi's name, in place of `/proc/device-tree/model` |
| `ROSLIN_GPU_RESTART` | !GPU | `0` writes the choice and does not restart |
| `ROSLIN_BOOT_CMDLINE` | roslin-init `--boot-*` | The file read in place of `/proc/cmdline` |
| `ROSLIN_DISKUSAGE_HOME` | !DiskUsage | The folder looked at, in place of `$HOME` |
| `ROSLIN_DISKUSAGE_INTERVAL` | !DiskUsage | Seconds between samples, in place of 1800 |
| `ROSLIN_DISKUSAGE_SLOW` | !DiskUsage | `1`: one entry a step, so a scan can be watched |
| `ROSLIN_DISKUSAGE_DUMP` | !DiskUsage | A file written each time a folder is shown, with its rows and tiles |
| `ROSLIN_HOME` | !DiskUsage, !Ferry | The user's ROSLIN directory for Choices |

## 7. Errors and limits

| Condition | Result |
|---|---|
| `roslin-install` cannot be started | !Install says so on the step and offers no Next |
| `roslin-install` refuses | Its reason is shown in its own words |
| The install ends with a non-zero status, or the read-back fails | !Install says the install did not finish, or that the disc is not to be trusted |
| !GPU cannot write `next` | It says where it could not write and does not restart |
| `next` is malformed or names another Mac's entry | roslin-init refuses it on the console, removes it, and changes no boot setting |
| A folder cannot be read | !DiskUsage marks it and counts nothing in it |
| Filer_Action cannot be started | !Ferry shows an error box and does nothing |

| Item | Limit |
|---|---|
| Boot entries read | 32 |
| !DiskUsage scan slice | 15 ms |
| !DiskUsage samples kept | 400; 60 drawn |
| !Ferry output kept | 2000 lines |
| !Ferry viewer | the first 16 MB of a file |

Each program runs on one thread, except that !Ferry's commands run in child processes and !Install's installer is a child process.

## 8. Verification

The suites are rows of `tests/suites.tab`.

| Suite | Program | Tags | What it checks |
|---|---|---|---|
| `installtest` | `tests/installtest.cpp` | quick | !Install with stand-ins for `roslin-install` and `ros poweroff`: the Mac named, refusals for another Mac's entry and a system not started from an installer disc; the firmware found and missing; the groups, needs and dependents, Choose all and As it was; the dry run; Install only after ERASE; the phases; Done and Power off; a refusal; a failed read-back; Cancel |
| `gputest` | `tests/gputest.cpp` | quick | !GPU and `roslin-init --boot-publish` and `--boot-apply` on made-up Macs: the MacBook Pro's two processors with Always and This time only; refusals of a path and of another Mac's entry; the Mac Pro's two ways with the running entry from `LoaderEntrySelected`; the mini's one processor |
| `diskusagetest` | `tests/diskusagetest.cpp` | quick | !DiskUsage on a Home of its own tmpfs: sizes, tiles and rows, links not followed, hard links once, a mounted disc not entered; going in and Up; a slow scan with the window answering; samples at start, interval and Rescan, growth, and the history after a restart |
| `ferrytest` | `tests/ferrytest.cpp` | | !Ferry driven by its icon, keys, rows, key bar and menu; operations through Filer_Action; the viewer; views; the hotlist; Compare; drops; in a box, a Zip file opened as a directory |

`apps/ferry/spec.md` section 7 maps each of !Ferry's checks to its requirements, and names those the suite does not yet cover.

## 9. Known limitations

- !Install cannot add an item that was left out to an installed system. It must come from the next install.
- !Install does not start by itself on an installer disc. The user starts it from Apps.
- !Install knows three Macs only. Any other machine is refused at the first step.
- !GPU has no effect on a machine without systemd-boot's entries on its EFI partition.
- !DiskUsage looks at Home only. The system partition is fixed and the same on every machine.
- On the Mac host, !Ferry is built without the archive library, so an archive is a plain file there.
- !Ferry has no tree view and no built-in editor, and reaches remote places only when they are mounted, for example by `roslin-shares`.
- !Ferry's Synchronise does not look inside a directory that both banks have.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), in particular [security and privilege](../01-high-level-design.md#10-security-and-privilege)
- [The security chapter](../02-security.md)
- [roslin-init and the machine](../key/K12-init.md)
- [Declaritive](../key/K13-declaritive.md)
- [The Filer and Filer_Action](../key/K18-filer.md)
- [Build, packaging and test system](../key/K20-build-test.md), in particular [installing onto an internal disc](../key/K20-build-test.md#813-installing-onto-an-internal-disc) and [updating a machine](../key/K20-build-test.md#811-updating-a-machine)
- [Task Manager, Free, Pinboard and the Hourglass](M01-desktop-tasks.md)
- [The presenter and the displays](../key/K11-presenter-display.md), for what a boot entry's `roslin.present=on` starts
- `apps/ferry/spec.md`, !Ferry's requirements
