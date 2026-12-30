# ROSLIN's applications

[Home](../README.md) · [Download](../README.md#download) · [Machines](hardware/README.md) · **Applications** · [Books](ROSLINLANG/README.md) · [Documents](README.md) · [What is new](whats-new.md) · [Licences](../LICENSES/README.md)

ROSLIN has RISC OS's own applications, those that we wrote for BOX, and many written
for ROSLIN itself. In Apps they are in nine folders, by kind. The
[guides to the applications](ROSLINLANG/rosapps/README.md) explain most of them, with
pictures.

This page covers:

- [programs that RISC OS users know](#1-programs-that-risc-os-users-know);
- [the rest, by folder](#2-the-rest-by-folder);
- [games in three dimensions](#3-games-in-three-dimensions);
- [pictures](#4-pictures).

---

## 1. Programs that RISC OS users know

| Program | What it is |
| --- | --- |
| !Draw, !Paint and !Edit | RISC OS's own drawing program, sprite editor and text editor |
| !BASIC | BBC BASIC V, RISC OS's own interpreter translated to C, with an editor |
| !StrongED | The programmer's editor |
| !PipeDream and !Fireworkz | Colton Software's word processors and spreadsheets in one |
| !NetSurf | The small web browser |
| !ChangeFSI | Turns pictures of other kinds into sprites |

A RISC OS program in ARM code runs in a process of its own. `runarm32` runs those
for 32-bit ARM, and `runarm26` those for the older 26-bit ARM.
[Installing Ovation Pro](install/m4-macbook-air/ovation-pro.md) explains how to
fetch that desktop publisher from its author and use it here.

![!StrongED on ROSLIN, editing a BBC BASIC program](pictures/stronged.jpg)

---

## 2. The rest, by folder

Settings, Examples and some smaller programs are not in this table.

| Folder | Applications |
| --- | --- |
| Office | !Scribe (word processor), !Ledger (spreadsheet), !Publish (page layout), !Present (slides), !Draft (documents in Markdown), !Folio and !PDF, !PageTurner (electronic books), !Trammel (diagrams), !DataExplorer (databases), !Workflows, !PipeDream, !Fireworkz |
| Media | !Trace (drawing), !Draw, !Paint, !Palette (photographs), !Canvas (painting), !Snazzy (textures and lettering), !FlickBook (drawings that move), !FloorPlan, !Capture (the screen), !Reel and !Movies (films), !Studio (sound), !Music, !ChangeFSI, !Viewer |
| Internet | !Browser, !NetSurf, !Postbag (mail), !Maps, !Weather, !Terminal, !Viewdata |
| Languages | BBC BASIC and !WimpBASIC, FasterBASIC, C and C++ with !CppIDE, Modula-2 with !ModulaIDE, Pascal, Oberon with !OberonIDE, BCPL, Beef with !BeefIDE, Mojo, Forth, Common Lisp with !LispIDE, Scheme, Logo with !LogoIDE, Smalltalk, Dylan with !DylanIDE, Python 3 with !IDLE and !Turtle, Lua, Tcl and Tk, Erlang, Elixir with !Livebook, and Gleam |
| Editors | !Code (projects in every language), !Edit, !StrongED, !NZap, !Nvim, !Lem, !Glazier (programs' windows), !Diorama (3D scenes) |
| [Games](games/README.md) | !Antiquity, those of [section 3](#3-games-in-three-dimensions), !Metropole, !Tidewind, !Reefhawk, !Hivebane, !Spindrift, !Gemsmith, !Blightward, !Lamplighter (pinball), !Puttlewick (crazy golf), !Cards, !Chess, !Go, !Galaxigans |
| Tools | !TaskWin (commands), !Launch, !Books, !Find, !Ferry (files between two folders), !Purlin (198 engineering calculations), !Graph, !Units, !CloseUp (a magnifier), !Performance, !DiskUsage, !Git |

[The language articles](languages/README.md) introduce most of the
languages, each with a picture.

---

## 3. Games in three dimensions

[The games](games/README.md) has a page for every game, flat or in three dimensions,
with a picture, the controls and advice for players.

Six of these games share a warm bay, and four share a snowy valley. In most of
them you play as Finn or as Skye.

**!Kerbtide** is skateboarding beside the bay, with six events and free skating.

![!Kerbtide: a kickflip on the promenade](ROSLINLANG/outdoor-games/pictures/kerbtide-kickflip.jpg)

**!Shoalglass** is a coral reef in the same bay, and a camera. You swim about with
a snorkel or a tank, and take pictures of 35 real kinds of fish, corals and other
animals. There are no points and no clock.

![!Shoalglass: floating over the reef with a snorkel](ROSLINLANG/outdoor-games/pictures/shoalglass-snorkel.jpg)

| Place | Games |
| --- | --- |
| The warm bay | !Kerbtide (skateboarding), !Surftide (surfing), !Sandspoke (BMX), !Driftwing (a flight with an electric motor on your back), !Leewhistle (a small sailing boat, or a kayak), !Shoalglass (diving with a camera) |
| The snowy valley | !WinterGames (snowboarding, a sledge run and ski jumping), !Rimemere (the frozen lake), !Combfell (a snow groomer at night), !Sixpaw (six huskies and a sledge) |
| Elsewhere | !Daredown (stunt cars), !Puttlewick3D (crazy golf), !Lamplighter3D (pinball), !Reefhawk3D and !Hivebane3D (shooting games), !DroneDefender ([Drone Defender](ROSLINLANG/drone-defender/README.md), defending London against drones) |

[The outdoor games](ROSLINLANG/outdoor-games/README.md) is a guide to five
of them, with an article on how they are made. [Game sound
synthesis](ROSLINLANG/game-sound/README.md) shows how our games make
their sounds.

---

## 4. Pictures

These applications each have two parts. One draws the windows and menus. The other, the
engine, is written in Rust and understands the documents that the rest of the world uses.

**!Scribe** is a word processor. It opens and saves Word documents.

![!Scribe on ROSLIN, with a Word document open](pictures/scribe.jpg)

**!Ledger** is a spreadsheet. It opens and saves Excel workbooks and CSV
files. It helps you to write a formula: it lists the functions as you type,
shows what goes in each part, and colours the cells that the formula uses.

![!Ledger on ROSLIN, with a formula being written](ROSLINLANG/rosapps/pictures/ledger-02.jpg)

**!Trace** is a drawing program. It opens and saves SVG, and imports Draw
and ArtWorks files.

![!Trace on ROSLIN, with an SVG drawing open](pictures/trace.jpg)

**!Metropole** is a city simulation.

![!Metropole on ROSLIN, with a city of 108,700 people](pictures/metropole.jpg)
