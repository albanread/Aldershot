# The 2018 Mac mini

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

*24 December 2026*

This page shows how the 2018 Mac mini (`Macmini8,1`) is built, and which
driver ROSLIN uses for each part of it. [Supported hardware](README.md)
compares it with the other Macs that ROSLIN runs on.

The diagrams describe the machine that we have, which has the six-core Core
i7 and Apple's 10 Gb Ethernet option. Other 2018 minis differ in their
processor, memory, SSD and Ethernet.

---

## 1. Architecture

[![The 2018 Mac mini: the processor, the memory, the chipset, the T2 and the sockets, and the links between them](mac-mini-2018/architecture.svg)](mac-mini-2018/architecture.svg)

- **The processor** has six cores and the graphics on one chip, joined by a
  ring. The 12 MB level 3 cache is shared by all of them.
- **Memory** is two 8 GB modules, one on each channel.
- **Three PCI Express links** come straight from the processor. One is for
  the Ethernet, and each of the others is for a Thunderbolt controller with
  two sockets.
- **The chipset** has everything else: USB-A, Wi-Fi, Bluetooth and the T2.
- **Apple's T2** is between the chipset and the SSD, so the processor
  reaches its disc through it. The T2 also has the Secure Enclave, the
  sound for the speaker and headphone socket, and the control of the fan.

The number on a link is the most that it can carry in one direction. We
calculated the PCI Express figures from the width and speed that each link
reported, and the memory's from the speed of its modules. The figure for the
link to the chipset is from its specification. None of them is a
measurement.

---

## 2. Parts and drivers

[![A table of the parts of the 2018 Mac mini, where each is, and the Linux driver that ROSLIN uses for it](mac-mini-2018/parts-and-drivers.svg)](mac-mini-2018/parts-and-drivers.svg)

This was read from our Mac mini on 24 December 2026, running ROSLIN rr30.

- **Sound.** ROSLIN has no driver for the T2's sound on the mini, so the
  speaker and the headphone socket do not work.
- **Ethernet.** The port can run at 10 Gb/s. Ours is on a 1 Gb/s network.
- **Bluetooth.** Linux has a driver for it, but we do not count it as
  supported until we have used it with ROSLIN.

---

## 3. The files

We drew the diagrams with !Trammel, ROSLIN's diagram editor, and exported
them from it.

[![The diagram open in !Trammel, on the 16-inch MacBook Pro](mac-mini-2018/trammel.jpg)](mac-mini-2018/trammel.jpg)

| File | Contents |
| --- | --- |
| [architecture.svg](mac-mini-2018/architecture.svg) | the first diagram |
| [parts-and-drivers.svg](mac-mini-2018/parts-and-drivers.svg) | the table |
| [mac-mini-2018.pdf](mac-mini-2018/mac-mini-2018.pdf) | both, for printing |
| [MacMini,a93](mac-mini-2018/MacMini,a93) | the !Trammel document, which can be edited |
