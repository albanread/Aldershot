# 1. The board

This chapter describes the Raspberry Pi 5 Model B. Ours is revision 1.0, with 8 GB
of memory. A board with 4 GB should work, but we have not tried one.

## 1.1 How it is built

![The parts of a Raspberry Pi 5 and how they are joined: the BCM2712, its memory and sockets, and the RP1 chip](../pictures/architecture.png)

- **The processor** is Broadcom's BCM2712, with four Arm Cortex-A76 cores. They
  run at 1.5 GHz when there is little to do and at 2.4 GHz when there is work.
- **The graphics**, called VideoCore VII, are part of the processor. One part of
  them draws in 3D. Another combines several pictures into the one that the
  screen shows, and changes their size and colours as it does so. ROSLIN uses
  both.
- **The RP1** is a second chip, which Raspberry Pi make. It has the controllers for
  USB, Ethernet and the row of pins, and is joined to the processor by PCI
  Express.
- **The boot loader** is in a small memory on the board. It reads the card, and
  everything after that is on the card.

Compared with the Raspberry Pi 4 and the Raspberry Pi 400, the Raspberry Pi 5 has a
much faster processor, but it has no decoder for H.264 films. The processor decodes
them, and is fast enough for nearly all of them
([section 5.3](05-games-films-and-speed.md#53-films)).

## 1.2 The drivers

| Part | Where it is | Driver, and its state |
|---|---|---|
| 3D graphics | Processor | v3d, with Mesa |
| Screen, two micro-HDMI sockets | Processor | vc4, at up to 3840 x 2160 and 60 Hz |
| Sound | Through HDMI | vc4-hdmi |
| SD card | Processor | sdhci-brcmstb |
| USB, two USB 3 and two USB 2 sockets | RP1 | dwc3 and xhci-hcd |
| Ethernet, 1 Gbit/s | RP1 | macb |
| Wi-Fi | On the board | brcmfmac |
| Bluetooth, on the same chip | On the board | none |
| Clock | On the board | rpi-rtc |
| Fan socket | RP1 | pwm-fan |
| Temperature sensor | Processor | bcm2711_thermal |
| HEVC decoder | Processor | rpi-hevc-dec, not used |
| PCI Express socket, for a disc | Processor | nvme |
| Pins, and the camera and display sockets | RP1 | not used |

We build the kernel from Raspberry Pi's own source, version 6.18.66. We read the table
from our board on 29 December 2026, running ROSLIN rr37.

## 1.3 What works

In this table:

- **Yes** means that we have used it with ROSLIN on our own Raspberry Pi 5;
- **Untried** means that the driver is present, but we have not tried it;
- **No** means that it does not work, or that ROSLIN does not use it yet.

| Part | State |
|---|---|
| Starting from an SD card | Yes |
| Starting from a USB stick | Yes |
| Graphics | Yes: the desktop, 3D views and games |
| Screen | Yes: on the second HDMI socket |
| Two screens together | Untried |
| Sound through HDMI | Yes |
| Keyboard and mouse on USB | Yes |
| Ethernet | Yes |
| Wi-Fi | Yes, with an Ethernet cable and without one |
| Bluetooth | No |
| Fan and temperature control | Yes |
| Clock | Yes. Keeping time without power needs a battery, which we have not tried |
| Films in H.264 and VP9 | Yes: the processor decodes them |
| Films in HEVC | Untried |
| A disc on the PCI Express socket | No: ours never answered. We do not know whether the disc is at fault |
| Power button | Untried, while ROSLIN is running |
| Pins, camera and display sockets | No |

[Chapter 6](06-what-does-not-work.md) has more about these.

Next: [2. Making the card](02-making-the-card.md).
