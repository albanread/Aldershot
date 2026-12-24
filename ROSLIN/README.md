# ROSLIN's documents

*Copied from ROSLIN's repository on 25 November 2026.*

This folder holds the published documents of ROSLIN: the Programmer's
Reference Manual, the software design description (ROSLINSPEC) and the
detailed specifications of the components. The [README](../README.md) at
the top of this repository says what ROSLIN is, and
[Supported hardware](hardware/README.md) lists what works on each of the Intel Macs.
[ROSLIN on the M4 MacBook Air](install/m4-macbook-air/README.md) is the guide
to installing it on that Mac.

---

## 1. The Programmer's Reference Manual

The manual is a reference for a programmer writing for ROSLIN, in the
manner of the RISC OS Programmer's Reference Manuals: what the system
gives a program, and exactly how to call it. Each volume was laid out and
exported to PDF by ROSLIN's own page layout program, !Publish.

| Volume | Title | Pages |
| --- | --- | --- |
| [1](manuals/ROSLIN-PRM-1.pdf) | System | 149 |
| [2](manuals/ROSLIN-PRM-2.pdf) | The Window Manager | 164 |
| [3](manuals/ROSLIN-PRM-3.pdf) | Graphics and output | 86 |
| [4](manuals/ROSLIN-PRM-4.pdf) | Sound, networking and services | 76 |
| [5](manuals/ROSLIN-PRM-5.pdf) | Applications and languages | 138 |

---

## 2. ROSLINSPEC, the design description

[ROSLINSPEC](ROSLINSPEC/README.md) is the software design description of
ROSLIN. It describes the system as the code builds it: what each part
does, what it offers the other parts, what it uses, and the rules it
keeps.

- [The high-level design](ROSLINSPEC/01-high-level-design.md): the purpose,
  the principles, the layers and processes, and a table of every component.
- [The key components](ROSLINSPEC/key/), K01 to K21: the parts the rest of
  the system is built on. Start with [wimpd](ROSLINSPEC/key/K01-wimpd.md),
  [the Wimp protocol](ROSLINSPEC/key/K02-wimp-protocol.md) and
  [the Wimp client library](ROSLINSPEC/key/K03-libriscos-wimp.md).
- [The minor components](ROSLINSPEC/minor/), M01 to M20: the applications
  and libraries that use the key components.
- [The glossary](ROSLINSPEC/glossary.md).

---

## 3. The component specifications

Each of these is a `spec.md` beside the source it describes in ROSLIN's
repository. Its requirements are written in EARS (the Easy Approach to
Requirements Syntax), each with an identifier, and each section 8 names
the code that keeps each requirement.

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

Specifications of RISC_OSLib, Declaritive, the application shell, BBC
BASIC, the Filer and printing are being written, and will be added here.

---

## 4. Notes

- The documents are copies. They are changed in ROSLIN's repository first
  and copied here again.
- Each file keeps its path from ROSLIN's repository, so the links between
  the documents work here. A link to a source file does not: ROSLIN's
  source is not published in this repository.
