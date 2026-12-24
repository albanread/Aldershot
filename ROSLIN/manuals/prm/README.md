# The ROSLIN Programmer's Reference Manual

The manual is a reference for a programmer who writes for ROSLIN, in the manner of the RISC OS Programmer's Reference Manuals. It describes what the system provides for a program, and exactly how to call it. These pages are the text of ROSLIN rr31, which !Books shows on ROSLIN itself.

| Volume | Title | Contents |
|---|---|---|
| [1](vol1/README.md) | System | The system's structure, booting, the program environment, `*` commands, SWIs, privilege, shared libraries, building and testing |
| [2](vol2/README.md) | The Window Manager | `wimpd`, the Wimp protocol, the Wimp calls, messages, Declaritive, the Filer and the desktop's tasks |
| [3](vol3/README.md) | Graphics and output | Graphics SWIs, sprites and fonts, Draw files, the presenter, printing, appearance, GraphTask, GamePane, game controllers and 3D scenes |
| [4](vol4/README.md) | Sound, networking and services | Sound, the synthesiser, music, networking, the keyring, services, the hardware key and power |
| [5](vol5/README.md) | Applications and languages | ROSAPPS and their engines, automation, RISC_OSLib, BBC BASIC, languages, development tools and ARM code |

## How the pages are arranged

A chapter begins with an introduction and the technical details. After them come its calls, SWIs, commands and messages, each under a heading of its own. A number after a name, as in `Wimp_Poll` (&400C7), is the number of the SWI, the message or the request. RISC OS hexadecimal numbers are written with `&`, and numbers from C with `0x`.

The manual names other chapters by their titles in italics. A path such as `docs/VIEW3D.md` or `libriscos/riscos_os.h` is a file of ROSLIN's own source, which is not published here.

## Licence

The manual is ours, under MIT OR Apache-2.0 (SPDX `MIT OR Apache-2.0`).
