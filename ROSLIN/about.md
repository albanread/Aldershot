# How ROSLIN works

[Home](../README.md) · [Download](../README.md#download) · [Machines](hardware/README.md) · [Applications](applications.md) · [Books](ROSLINLANG/README.md) · [Documents](README.md) · [What is new](whats-new.md) · [Licences](../LICENSES/README.md)

ROSLIN is a desktop inspired by RISC OS. It is made of Linux, with a window
manager that has evolved from RISC OS 5.30's Wimp into a compositing one. **It is not RISC OS**, a port of it or a version
of it. It works in the manner that RISC OS users know, and gives programs the
calls that they expect.

This page has two parts:

- [what ROSLIN is](#1-what-roslin-is);
- [how it grew out of BOX](#2-from-box-to-roslin).

For the whole design, read [the high-level design](ROSLINSPEC/01-high-level-design.md).

---

## 1. What ROSLIN is

ROSLIN is a desktop inspired by RISC OS, made of ordinary Linux programs.
Linux is the operating system, and ROSLIN adds no kernel code.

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
- game controllers, by USB and Bluetooth, for every program;
- a control shell for use from another computer, which stays off in public
  packages made from rr32 on until the person at the machine turns it on;
- a control for 3D views that any program can put in its window;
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
| The Wimp | RISC OS's Window Manager, translated to C | `wimpd`, a compositing window server that has evolved from RISC OS 5.30's Wimp |
| RISC OS calls | modules, the RMA and SWI handlers | `libriscos`, linked into each program |
| ARM programs | an emulator inside the box | `runarm32` and `runarm26`, one process to a program |
| Start-up | BOX's `/init` | `roslin-init`, process 1 |
| Built by | BOX's build on the Mac | one build, from source, in a Linux build machine |

Much of BOX carries over unchanged. ROSLIN uses BOX's themes, sprites and
fonts, and compiles some of BOX's sources as they are. BOX's own
applications run on ROSLIN: their Rust engines unchanged, their Mojo
shells translated to C++. So does BBC BASIC V, translated to C from
RISC OS's own interpreter.
