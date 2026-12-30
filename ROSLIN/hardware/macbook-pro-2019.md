# The 2019 16-inch MacBook Pro

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

*24 December 2026*

This page shows how the 16-inch MacBook Pro of 2019 (`MacBookPro16,1`) is
built, and which driver ROSLIN uses for each part of it. [Supported
hardware](README.md) compares it with the other Macs that ROSLIN runs on.

The diagrams describe the machine that we have, which has the eight-core
Core i9 and the Radeon Pro 5300M. Others of this model differ in their
processor, Radeon, memory and SSD.

---

## 1. Architecture

[![The 2019 16-inch MacBook Pro: the processor, the two graphics processors, the memory, the chipset, the T2 and the sockets, and the links between them](macbook-pro-2019/architecture.svg)](macbook-pro-2019/architecture.svg)

- **The processor** has eight cores and the Intel graphics on one chip,
  joined by a ring. The 16 MB level 3 cache is shared by all of them.
- **Memory** is 32 GB, soldered to the board, with 16 GB on each of two
  channels.
- **There are two graphics processors,** the Intel one in the processor and a
  Radeon Pro with 4 GB of memory of its own. A switch connects one or the
  other to the built-in screen. Apple's gmux, which is part of the T2 on this
  Mac, controls the switch.
- **Three PCI Express links** come straight from the processor. The widest
  is for the Radeon, and each of the others is for a Thunderbolt controller
  with two USB-C sockets.
- **The chipset** has Wi-Fi, Bluetooth and the T2.
- **Apple's T2** does more here than in the [Mac mini](mac-mini-2018.md). As
  well as the SSD, the sound and the fans, it has the keyboard, the trackpad,
  the Touch Bar, the camera and the light sensor, which it presents to Linux
  as USB devices.
- **There is no Ethernet socket.** Ours is on the network through a USB-C
  adapter.

The number on a link is the most that it can carry in one direction. We
calculated the PCI Express figures from the width and speed that each link
reported, and the memory's from its own speed. The figure for the
link to the chipset is from its specification. None of them is a
measurement.

---

## 2. Parts and drivers

[![A table of the parts of the 2019 16-inch MacBook Pro, where each is, and the Linux driver that ROSLIN uses for it](macbook-pro-2019/parts-and-drivers.svg)](macbook-pro-2019/parts-and-drivers.svg)

This was read from our MacBook Pro on 24 December 2026, running ROSLIN rr30.

- **Graphics.** ROSLIN uses one graphics processor at a time, and !GPU
  chooses which one it starts on. When it starts on the Intel graphics, it
  switches the Radeon off, which keeps the Mac cooler.
- **Screens on USB-C.** We have not tried one. Linux's own source says that
  on Macs with two graphics processors only the Radeon can drive an external
  screen, so we would expect to have to start ROSLIN on the Radeon.
- **Sound.** The speakers work, through the T2. Sound is off until you turn
  it on in !Appearance. ROSLIN does not yet move the sound to the headphone
  socket, although Linux has a driver for it.
- **Microphones.** Linux has a driver for them, but we have not used them
  with ROSLIN.
- **Camera.** Linux has a driver for it, but no ROSLIN program uses it yet.
- **Bluetooth.** Linux has a driver for it, but we do not count it as
  supported until we have used it with ROSLIN.

---

## 3. The files

We drew the diagrams with !Trammel, ROSLIN's diagram editor, and exported
them from it.

| File | Contents |
| --- | --- |
| [architecture.svg](macbook-pro-2019/architecture.svg) | the first diagram |
| [parts-and-drivers.svg](macbook-pro-2019/parts-and-drivers.svg) | the table |
| [macbook-pro-2019.pdf](macbook-pro-2019/macbook-pro-2019.pdf) | both, for printing |
| [MacBookPro,a93](macbook-pro-2019/MacBookPro,a93) | the !Trammel document, which can be edited |
