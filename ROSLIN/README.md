# ROSLIN's documents

*These documents are those of ROSLIN rr31, copied from ROSLIN's repository on 24 December 2026.*

This folder holds the published documents of ROSLIN: the books about its
applications and languages, the Programmer's Reference Manual, the software
design description (ROSLINSPEC) and the detailed specifications of the
components. The [README](../README.md) at
the top of this repository says what ROSLIN is, and
[Supported hardware](hardware/README.md) lists what works on each of the Intel Macs.
[ROSLIN on the M4 MacBook Air](install/m4-macbook-air/README.md) is the guide
to installing it on that Mac.

---

## 1. The books

[ROSLIN's books](ROSLINLANG/README.md) are those that open in !Books on a
ROSLIN machine:

- [the guides to the applications](ROSLINLANG/rosapps/README.md), with
  pictures;
- [Programming for ROSLIN](ROSLINLANG/programming/README.md), the place to
  start for a programmer;
- [Declaritive and !Glazier](ROSLINLANG/declaritive/README.md), about making
  windows;
- a manual for each language, twenty-one of them, from
  [BBC BASIC](ROSLINLANG/bbcbasic/README.md) to
  [Gleam](ROSLINLANG/gleam/README.md).

---

## 2. The Programmer's Reference Manual

The manual is a reference for a programmer writing for ROSLIN, in the
manner of the RISC OS Programmer's Reference Manuals: what the system
gives a program, and exactly how to call it.

**[The manual of rr31](manuals/prm/README.md)** is here as Markdown, in five
volumes. It is the edition to use.

There is also an earlier edition as PDF files, made on 25 November 2026. Each
volume was laid out and exported by ROSLIN's own page layout program,
!Publish. The PDF files lack what has been written since, such as the chapters
on game controllers and 3D scenes.

| Volume | rr31 | Earlier edition |
| --- | --- | --- |
| 1 | [System](manuals/prm/vol1/README.md) | [PDF, 149 pages](manuals/ROSLIN-PRM-1.pdf) |
| 2 | [The Window Manager](manuals/prm/vol2/README.md) | [PDF, 164 pages](manuals/ROSLIN-PRM-2.pdf) |
| 3 | [Graphics and output](manuals/prm/vol3/README.md) | [PDF, 86 pages](manuals/ROSLIN-PRM-3.pdf) |
| 4 | [Sound, networking and services](manuals/prm/vol4/README.md) | [PDF, 76 pages](manuals/ROSLIN-PRM-4.pdf) |
| 5 | [Applications and languages](manuals/prm/vol5/README.md) | [PDF, 138 pages](manuals/ROSLIN-PRM-5.pdf) |

---

## 3. ROSLINSPEC, the design description

[ROSLINSPEC](ROSLINSPEC/README.md) is the software design description of
ROSLIN. It describes the system as the code builds it: what each part
does, what it offers the other parts, what it uses, and the rules it
keeps.

- [The high-level design](ROSLINSPEC/01-high-level-design.md): the purpose,
  the principles, the layers and processes, and a table of every component.
- [The key components](ROSLINSPEC/key/), K01 to K22: the parts the rest of
  the system is built on. Start with [wimpd](ROSLINSPEC/key/K01-wimpd.md),
  [the Wimp protocol](ROSLINSPEC/key/K02-wimp-protocol.md) and
  [the Wimp client library](ROSLINSPEC/key/K03-libriscos-wimp.md).
- [The minor components](ROSLINSPEC/minor/), M01 to M46: the applications
  and libraries that use the key components.
- [ROSLIN security](ROSLINSPEC/02-security.md): the threat model, what
  ROSLIN does against each kind of attack, and what it leaves open.
- [The glossary](ROSLINSPEC/glossary.md).

---

## 4. The component specifications

Each of these is a `spec.md` beside the source it describes in ROSLIN's
repository. Its requirements are written in EARS (the Easy Approach to
Requirements Syntax), each with an identifier, and each says where
the code does not yet keep a requirement.

| Specification | Component | Design |
| --- | --- | --- |
| [init/spec.md](init/spec.md) | roslin-init, process 1 | K12 |
| [wimpd/spec.md](wimpd/spec.md) | wimpd, the window server | K01, K02 |
| [libriscos/spec/wimp.md](libriscos/spec/wimp.md) | libriscos: the Wimp client | K03 |
| [libriscos/spec/os.md](libriscos/spec/os.md) | libriscos: the OS layer | K04 |
| [libriscos/spec/swi.md](libriscos/spec/swi.md) | libriscos: the SWI layer and the 32-bit-clean process | K05 |
| [libriscos/spec/swi-wimp-vdu.md](libriscos/spec/swi-wimp-vdu.md) | libriscos: the Wimp and VDU SWIs | K06 |
| [libriscos/spec/swi-graphics.md](libriscos/spec/swi-graphics.md) | libriscos: the graphics SWIs | K07 |
| [libriscos/spec/swi-system.md](libriscos/spec/swi-system.md) | libriscos: the system SWIs | K08 |
| [gfx/spec.md](gfx/spec.md) | gfx: the look and its rendering libraries | K10 |
| [presenter/spec.md](presenter/spec.md) | the presenter, roslin-present | K11 |
| [rlib/spec/ole.md](rlib/spec/ole.md) | Acorn OLE: the protocol, the shell and the application engines | K14 |
| [soundd/spec.md](soundd/spec.md) | soundd and the music service | K16 |
| [netd/spec.md](netd/spec.md) | roslin-netd, roslin-fetch, roslin-tls, roslin-shares | K17 |
| [tests/spec.md](tests/spec.md) | the build and test system | K20 |
| [tools/spec.md](tools/spec.md) | the image builder, the updater and the installer | K20 |
| [services/spec.md](services/spec.md) | the service manager and the firewall | K21 |
| [apps/keyring/spec.md](apps/keyring/spec.md) | the keyring keeper and !Keyring | M03 |
| [apps/runarm32/spec.md](apps/runarm32/spec.md) | runarm32, for 32-bit ARM programs | M14 |
| [apps/hardkey/spec.md](apps/hardkey/spec.md) | the hardware key, the protected Home and the lock screen's helper | M17 |
| [apps/runarm32/arm26/spec.md](apps/runarm32/arm26/spec.md) | runarm26, for 26-bit ARM programs | M19 |
| [apps/boardgames/spec.md](apps/boardgames/spec.md) | !Chess and !Go | M21 |
| [apps/nzap/spec.md](apps/nzap/spec.md) | !NZap, the editor Zap made again | M23 |
| [apps/ferry/spec.md](apps/ferry/spec.md) | !Ferry, two directories side by side | M25 |
| [apps/maps/spec.md](apps/maps/spec.md) | !Maps, the map viewer | M26 |

---

## 5. Notes

- The documents are copies. They are changed in ROSLIN's repository first
  and copied here again.
- The books, ROSLINSPEC and the specifications keep their paths from ROSLIN's
  repository. A path to a source file, or to a file in `docs/`, is given in
  words alone, because ROSLIN's source is not published in this repository.
- !NZap's specification refers to `commands.md`, a reference to the commands of
  the original Zap. It is not published here.
