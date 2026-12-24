# ROSLIN

RISC OS's desktop as ordinary 64-bit Linux programs.

*Each application is a Linux process of its own: pre-emptively scheduled,
protected from every other, on Intel Macs, on the M4 MacBook Air, and in
virtual machines on Arm and Intel Macs.*

**This is not RISC OS.** ROSLIN is a RISC OS desktop and application
environment running on a Linux kernel. It is not RISC OS, it is not a port
of RISC OS, and it does not claim to be either. It gives the user RISC
OS's desktop, and gives programs the calls they expect.

ROSLIN succeeds BOX. BOX's README, with its releases, is kept as
[BOX.md](BOX.md).

![ROSLIN's desktop on a MacBook Pro, with the Apps directory open](screenshots/roslin/apps.jpg)

## Introduction

This page covers:

- what ROSLIN is (section 1);
- how it grew out of BOX (section 2);
- the hardware it supports, with the guide to
  [installing it on the M4 MacBook Air](ROSLIN/install/m4-macbook-air/README.md)
  (section 3);
- its applications, with pictures (section 4);
- its documents: the Programmer's Reference Manual, the design description
  and the component specifications (section 5).

---

## 1. What ROSLIN is

ROSLIN is the RISC OS desktop built as ordinary Linux programs. Linux is
the operating system, and ROSLIN adds no kernel code.

- **Every application is a process.** Linux schedules each one
  pre-emptively and protects its memory. A program that faults ends alone,
  and the rest of the desktop carries on. A program that computes or
  stops responding holds up no other.
- **The window manager is a process too.** `wimpd` owns the screen and the
  stack of windows. A program draws its own windows and icons, in its own
  process, into memory it shares with `wimpd` alone.
- **The RISC OS calls are answered inside each program.** A library,
  `libriscos`, gives every program the Wimp, the SWIs and the file calls it
  expects. There are no modules, no shared module area and no global lock.
- **Everything is built from source.** ROSLIN runs only programs that its
  own build makes. Classic ARM programs run under `runarm32`, or under
  `runarm26` when they are 26-bit code, and both of those are built from
  source too.
- **One build makes the whole system,** for `aarch64` and `x86_64`: the
  kernel, process 1, the services, the desktop and every application.

ROSLIN also has the parts a machine of today needs:

- an inbound firewall, on from the first start;
- a hardware key (a FIDO2 security key) that protects the user's Home,
  unlocks the lock screen and opens the keyring;
- Wi-Fi, network time, network printing and file sharing;
- services written in Gleam and Erlang, such as !Livebook and !Feeds.

---

## 2. From BOX to ROSLIN

BOX ran RISC OS translated to C as one Linux process: the kernel, the
modules and the Wimp, with every task in one shared 4 GB arena, multi-tasking
co-operatively as RISC OS does. It worked well, and it showed what the
translated components could do. It also kept RISC OS's limits: one task
that misbehaves can stop the desktop, and every program shares one address
space.

We decided to keep the desktop and the calls, and to leave the single
process behind.

| | BOX | ROSLIN |
| --- | --- | --- |
| Tasks | co-operative, in one process | each its own Linux process, pre-emptive |
| Memory | one shared 4 GB arena, 32-bit pointers | each program's own, 64-bit |
| The Wimp | RISC OS's Window Manager, translated to C | `wimpd`, a window server, with RISC OS's Wimp protocol |
| RISC OS calls | modules, the RMA and SWI handlers | `libriscos`, linked into each program |
| ARM programs | an emulator inside the box | `runarm32` and `runarm26`, one process to a program |
| Start-up | BOX's `/init` | `roslin-init`, process 1 |
| Built by | BOX's build on the Mac | one build, from source, in a Linux build machine |

Much of BOX carries over unchanged. ROSLIN uses BOX's themes, sprites and
fonts, and compiles some of BOX's sources as they are. BOX's own
applications run on ROSLIN: their Rust engines unchanged, their Mojo
shells translated to C++. So does BBC BASIC V, translated to C from
RISC OS's own interpreter.

---

## 3. Supported hardware

| Machine | How ROSLIN runs |
| --- | --- |
| [MacBook Pro, 16-inch (2019)](ROSLIN/hardware/macbook-pro-2019.md) | on its own disc, as the machine's operating system |
| [Mac mini (2018)](ROSLIN/hardware/mac-mini-2018.md) | on its own disc, or beside BOX |
| Mac Pro (2013) | on its own disc |
| [MacBook Air, 15-inch (M4, 2025)](ROSLIN/install/m4-macbook-air/README.md) | on its own disc, beside Gravity Linux and macOS |
| Other Apple silicon Macs | in a QEMU virtual machine, `aarch64` |
| Intel Macs | in a QEMU virtual machine, `x86_64` |

One installer disc covers all three Intel Macs. It puts on each the right
kernel, drivers and firmware.

[Supported hardware](ROSLIN/hardware/README.md) lists what works on each of
the three, part by part. There are also diagrams of
[the Mac mini](ROSLIN/hardware/mac-mini-2018.md) and
[the MacBook Pro](ROSLIN/hardware/macbook-pro-2019.md), drawn with ROSLIN's
own diagram editor, !Trammel. This is the Mac mini:

[![The architecture of the 2018 Mac mini](ROSLIN/hardware/mac-mini-2018/architecture.svg)](ROSLIN/hardware/mac-mini-2018.md)

### 3.1 The M4 MacBook Air

[ROSLIN on the M4 MacBook Air](ROSLIN/install/m4-macbook-air/README.md) has the
packages to download, and explains how to install them. You first install
Gravity Linux with its small Sway desktop, working over ssh from another
computer, and then install ROSLIN beside it. macOS stays on the Mac.

[![ROSLIN on an M4 MacBook Air](ROSLIN/install/m4-macbook-air/images/classics.jpg)](ROSLIN/install/m4-macbook-air/README.md)

- [Installing Linux over ssh](ROSLIN/install/m4-macbook-air/install-linux.md)
- [Installing ROSLIN](ROSLIN/install/m4-macbook-air/install-roslin.md)
- [What works on the Air, and what does not yet](ROSLIN/install/m4-macbook-air/README.md#4-what-works-and-what-does-not-yet)
- [Pictures](ROSLIN/install/m4-macbook-air/README.md#5-pictures)

---

## 4. Applications

ROSLIN carries RISC OS's own applications (Edit, Draw, Paint, StrongED,
PipeDream, ChangeFSI, NetSurf), BOX's applications, and languages:
BBC BASIC, FasterBASIC, Modula-2, BCPL, Forth, Lisp, Scheme, Smalltalk,
Python 3, Lua, Tcl and Tk, Erlang, Elixir, Gleam and Mojo.

### 4.1 Classic RISC OS applications

**Ovation Pro**, the desktop publisher, runs under `runarm32`. Here it has
a newsletter open, a page of two columns with styled text and frames.

![Ovation Pro on ROSLIN, with a newsletter open](screenshots/roslin/ovation.jpg)

Ovation Pro is not part of ROSLIN and is not distributed with it. You can
download it from its author and
[install it for your own use](ROSLIN/install/m4-macbook-air/ovation-pro.md).

**Impression Style** runs under `runarm26`, which runs 26-bit ARM code.
Here it shows *First Steps in Programming RISC OS Computers* by Martyn Fox,
in the author's own Impression file. Impression is not part of ROSLIN and
is not distributed with it: it is shown here running from our own copy.

![Impression Style on ROSLIN, showing a book](screenshots/roslin/impression.jpg)

**StrongED**, the programmer's editor, with a BBC BASIC program open and
coloured by StrongED's BASIC mode.

![StrongED on ROSLIN, editing a BBC BASIC program](screenshots/roslin/stronged.jpg)

### 4.2 ROSLIN's own applications

These are BOX's applications, now running on ROSLIN. On BOX each is a
Wimp task written in Mojo. ROSLIN translates that Mojo to C++: one shell
program, built on Declaritive, serves every application and reads a
description made from each application's Mojo. Under the shell is the
application's Rust engine, BOX's own and unchanged, which understands the
documents the rest of the world uses.

**!Scribe** is a word processor. It opens and saves Word documents.

![!Scribe on ROSLIN, with a Word document open](screenshots/roslin/scribe.jpg)

**!Ledger** is a spreadsheet. It opens and saves Excel workbooks and CSV
files.

![!Ledger on ROSLIN, with a workbook of household accounts](screenshots/roslin/ledger.jpg)

**!Trace** is a drawing program. It opens and saves SVG, and imports Draw
and ArtWorks files.

![!Trace on ROSLIN, with an SVG drawing open](screenshots/roslin/trace.jpg)

**!Metropole** is a city simulation.

![!Metropole on ROSLIN, with a city of 108,700 people](screenshots/roslin/metropole.jpg)

The others are !Folio (PDF), !Present (presentations), !Publish (page
layout), !Draft, !Canvas, !Palette, !FloorPlan, !Studio (sound), !Movies,
!Music, !DataExplorer, !Code (the programmer's IDE), !Tower and !Antiquity.

---

## 5. Documents

The documents are in [ROSLIN](ROSLIN/README.md).

**The ROSLIN Programmer's Reference Manual**, in five volumes, in the
manner of the RISC OS Programmer's Reference Manuals. Each was laid out
and exported to PDF by ROSLIN's own !Publish.

| Volume | Title |
| --- | --- |
| [1](ROSLIN/manuals/ROSLIN-PRM-1.pdf) | System |
| [2](ROSLIN/manuals/ROSLIN-PRM-2.pdf) | The Window Manager |
| [3](ROSLIN/manuals/ROSLIN-PRM-3.pdf) | Graphics and output |
| [4](ROSLIN/manuals/ROSLIN-PRM-4.pdf) | Sound, networking and services |
| [5](ROSLIN/manuals/ROSLIN-PRM-5.pdf) | Applications and languages |

**[ROSLINSPEC](ROSLIN/ROSLINSPEC/README.md)**, the software design
description. Start with the
[high-level design](ROSLIN/ROSLINSPEC/01-high-level-design.md).

**[The component specifications](ROSLIN/README.md#3-the-component-specifications)**,
twenty of them, each with its requirements written in EARS.

BOX's documents are still here: [the articles](articles/README.md),
[docs](docs/README.md), and [BOX.md](BOX.md).

---

## 6. Licences and source

See [LICENSES](LICENSES/README.md) for the licence of every component, and
[gpl](gpl/README.md) for the source of the components under the GNU GPL,
GNU LGPL, MPL 2.0 and CDDL. Code translated from RISC OS keeps RISC OS
Open Ltd's Apache License 2.0.

The source published so far is BOX's, in [src](src): see [BOX.md](BOX.md).
The packages for the M4 MacBook Air have the source of ROSLIN's components
under the GNU GPL, GNU LGPL, MPL 2.0 and CDDL beside them, in the same
release. The rest of ROSLIN's source is not published here yet.
