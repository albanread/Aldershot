# The changes since rr38

[Home](../README.md) · [Download](../README.md#download) · [Machines](hardware/README.md) · [Applications](applications/README.md) · [Books](ROSLINLANG/README.md) · [Documents](README.md) · [What is new](whats-new.md) · [Licences](../LICENSES/README.md)

*1 January 2027*

This page is for somebody who reads ROSLIN's source. It says what changed between rr38 and rr41, part by part, and which document describes each part. [What is new](whats-new.md) has the same changes as somebody at the desktop sees them.

The downloads today are rr38, and the source in [roslin-source](https://github.com/albanread/roslin-source) is that of rr38.

On this page:

- [The size of it](#the-size-of-it)
- [The window server and input](#the-window-server-and-input)
- [The system](#the-system)
- [The libraries](#the-libraries)
- [Applications](#applications)
- [Games and sound](#games-and-sound)
- [Languages and editors](#languages-and-editors)
- [The build and the tests](#the-build-and-the-tests)
- [Comments and documents](#comments-and-documents)

## The size of it

About 1,700 source files differ. In about a thousand of those, comments were rewritten. Most of the new code is in six games, five applications and their tests.

| New folder | What it holds |
| --- | --- |
| `src/daybook` | the engine of !Daybook and !Contacts, in Rust |
| `src/ROSLIN/apps/daybook`, `stowage`, `tango`, `timeplanner` | the windows of !Daybook and !Contacts, !Stowage, !Tango and !TimePlanner |
| `src/ROSLIN/apps/gridkit` | the grid of cells, the line of text and the scrolling pane that !TimePlanner and !Daybook share |
| `src/ROSLIN/apps/slipwake`, `tugwhistle`, `volleytide`, `winterflight`, `galaxigans3d`, `tidewind3d` | the six games |
| `src/ROSLIN/apps/gamekit/band` | the player of the games' tunes on the synthesisers |
| `src/ROSLIN/gfx/tower3d-gl` | the painter of !Tower's solid view |

## The window server and input

- **Input devices.** When something was plugged in or taken away, wimpd closed every keyboard and pointer and opened them all again, and a key could be lost. It now keeps a device open as long as its node in `/dev/input` is the same. A device that goes away lets go of the keys and buttons it held. If the kernel reports that events were lost, wimpd asks it for the present state of the device. [K11](ROSLINSPEC/key/K11-presenter-display.md) has the rules.
- **The menus of the shared shell.** The entry Choices... is gone from applications that had no such window.

## The system

- **Linux** is 6.18.71 in place of 6.18.54 on the Intel Macs and in QEMU. It brings the second graphics card of a 2013 Mac Pro to its full speed.
- **Both cards of a 2013 Mac Pro.** !Movies can export on two matching cards at once. `src/ROSLIN/init/cards.h` wakes the second card when it is asked to, a second copy of the media helper runs there, and `src/A7232ToolChain/rosgd/ports/rosapps/libs/movie/src/export/split.rs` divides the film and joins it. If one card fails, the other finishes the film.
- **Changing the system's applications.** `roslin-stow` is a small program that runs as root and takes out, puts back, adds and updates applications for !Stowage. Only !Stowage's window is connected to it. It accepts a few exact requests and checks each one. A change that was cut off is completed at the next start, before the desktop. An update of the system keeps to what the user removed, added or updated. [ROSLIN security](ROSLINSPEC/02-security.md) describes it.
- **Services.** A service may now say `start kept`: once somebody has started it, it starts with the machine until somebody stops it. !Backup and !Daybook use this. The manager's `list` says whether each service starts with the machine, and !Services has a tick for it. [K21](ROSLINSPEC/key/K21-services.md) has the details.
- **Hardware keys.** The windows of !Install and !HardKey say that a second key must be enrolled while ROSLIN is being installed.
- **Updates.** `/roslin/install/system.list` has the SHA-256 of every file of the released system, so that an updater can tell which ones have been changed.

## The libraries

- **libriscos.** `languages.h` lists the languages and their applications. The `*` commands, a double click and !Code use it to say that a language is not on the machine. `srctypes.h` gives a new file of source the type of its language. OS_FSControl 3 runs a file, as RISC OS 5.30's does.
- **RISC OS programs in C.** The last error of the main thread is kept below 2 GB, because their library carries its address in an `int`.
- **Archives.** Copying a directory out of an archive takes everything inside it, goes on when one object fails, and names what was left out. !Ferry and the Filer share the rule, and neither replaces a locked file unasked.
- **Declaritive.** A program that has windows of its own receives all its events while it offers to recover unsaved work.
- **Speech.** `apps/speech` is the shared part of reading aloud. One program, `roslin-speak`, has the voice. !Scribe, !Books, !PageTurner and !PDF give it their text and shade the sentence that is heard.

## Applications

| Application | What changed |
| --- | --- |
| [!Daybook and !Contacts](ROSLINLANG/rosapps/apps/daybook.md) | New. One engine keeps each event, task and person in a file of its own, as iCalendar and vCard. A service sends the reminders |
| [!Stowage](ROSLINLANG/rosapps/apps/stowage.md) | New. It is the window to `roslin-stow` |
| [!Tango](ROSLINLANG/rosapps/apps/tango.md) | New. It has its own score, ABC reader, engraver and synthesiser, and reads and writes MIDI and Music files |
| [!TimePlanner](ROSLINLANG/rosapps/apps/timeplanner.md) | New. It has the critical path, people and costs, and seven charts |
| !Tower | The solid view: models made from the same drawings, lit and drawn by the graphics processor. The simulation is the same |
| !Postbag | Its people come from !Contacts, and invitations go to !Daybook |
| !Purlin | Thirty more calculations, 228 in all, each checked by a second method |
| !Present | The show plays transitions, keeps timings and can loop |
| !Publish, !FloorPlan, !Canvas | Nothing that puts another document in the place of an unsaved one does so without asking |
| !StrongED | What the user saves is in Choices, and the application's own files are only read |

## Games and sound

[M22](ROSLINSPEC/minor/M22-arcade-games.md) describes all the games, and [the outdoor games](ROSLINLANG/outdoor-games/README.md) is the book for players.

- **Six new games.** !Slipwake, !Tugwhistle and !Volleytide use the bay of !Kerbtide and !Driftwing. !Winterflight uses the mountain of !WinterGames. !Galaxigans3D and !Tidewind3D draw the rules of the flat games as scenes in three dimensions.
- **The parachute's rules** are in one header, which !Driftwing and !Winterflight share.
- **!DroneDefender** has a new flight model with weight, energy and stalls, and a computer that recovers from them. Its controller's sticks are the right way up.
- **!Shoalglass** has a second sea.
- **!Tidewind and !Tidewind3D** show everything that can hurt as it is in the rules, and a landing on a creature counts where the feet touch.
- **Music.** `apps/gamekit/band` plays the games' tunes on the music service's synthesisers. BBC BASIC now knows their calls by name. [Game sound synthesis](ROSLINLANG/game-sound/README.md) has five new chapters on them.

## Languages and editors

- **!Code** works when a language has been removed. It still opens and colours the files, and shades Build, Run and Debug with the reason.
- **New files** saved by !Code and !Edit under the name of a source file have that language's type. Erlang's files are Text.
- **The language editors** list every example under File > Examples.
- **`*Git`** refuses an option that it does not know.

## The build and the tests

- New suites cover the input devices, `roslin-stow`, !Stowage's window, !Code without a language, reading aloud, exports on two cards, and each new application and game.
- The two painters of a game, for the CPU and for the GPU, are compared on the same frame even when one of them is slow.

## Comments and documents

- The comments of the games, of Declaritive, of !Trammel and of several other parts were rewritten in plain English. The code was compared before and after, and is the same.
- The books, the Programmer's Reference Manual and [ROSLINSPEC](ROSLINSPEC/README.md) were read against the code of rr38 and corrected, and then extended for rr40 and rr41.
