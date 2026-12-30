# The 15-inch M4 MacBook Air

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

*30 December 2026*

**Back up your own files before you install ROSLIN.** The installation changes the
partitions of the Mac's disc. ROSLIN comes with no warranty, in the words of the
[MIT licence](../install/m4-macbook-air/README.md#no-warranty-back-up-your-data-first).

This page shows how the 15-inch M4 MacBook Air (`Mac16,13`) is built, which
driver ROSLIN uses for each part of it, and what works. It also says how to
install ROSLIN on it and how to use it there. [Supported hardware](README.md)
compares it with the other machines that ROSLIN runs on.

The diagrams describe the machine that we have, which has the ten-core
graphics, 16 GB of memory and a 251 GB SSD. The kernel also has the hardware
description of the 13-inch model (`Mac16,12`).

---

## 1. Architecture

[![The 15-inch M4 MacBook Air: the M4 with its processor cores, graphics and controllers, the memory, the SSD and the sockets, and the links between them](macbook-air-m4/architecture.svg)](macbook-air-m4/architecture.svg)

- **The M4** is one chip with nearly everything in it. It has four fast
  processor cores, six slower ones that use less power, the graphics, and the
  controllers for the screen, the sound, the keyboard and the SSD.
- **Memory** is 16 GB, shared by the processor and the graphics.
- **There is no T2.** The Secure Enclave and the SSD's controller, which are in
  the T2 on our Intel Macs, are part of the M4.
- **PCI Express** is used only for the radio chip, which has the Wi-Fi and the
  Bluetooth.
- **There are two USB-C sockets,** which are also Thunderbolt 4. The Mac has no
  Ethernet socket, and ours uses a USB adapter.
- **There is no fan.** ROSLIN slows the processor if the Mac becomes too hot.

Apple does not publish how the parts of the M4 are joined, so the diagram shows
one network for all of it. The number on a link is the most that it can carry.
The figures are from Apple's specification, and none of them is a measurement.

---

## 2. Parts and drivers

| Part | Where it is | Driver |
| --- | --- | --- |
| Graphics, ten cores | In the M4 | gravity, drawing the desktop and 3D |
| Built-in screen | Display controller | apple-drm, at 2880 x 1800, below the camera |
| Screens on USB-C | Display controllers 2 and 3 | apple-drm |
| Internal disc | Storage controller | nvme-apple |
| Keyboard and trackpad | Input controller | dockchannel-hid, hid-apple and hid-magicmouse |
| Keyboard's light | PWM | pwm-leds |
| Speakers | Six amplifiers | macaudio, through beatdropd, which protects them |
| Headphone socket | Always-on processor | AOP sound driver |
| Microphones | Always-on processor | not used |
| Wi-Fi, Broadcom BCM4388 | 01:00.0 | brcmfmac |
| Bluetooth, on the same chip | 01:00.1 | hci_bcm4377 |
| USB-C sockets | Two | dwc3 and xhci-hcd |
| Thunderbolt | Both sockets | thunderbolt |
| Ethernet adapter, ASIX AX88179A | USB | cdc_ncm |
| Battery, charger and sensors | System controller | macsmc |
| Power button and lid | System controller | macsmc-input |
| Video decoder | In the M4 | apple-avd, used by !Browser |
| Camera | In the M4 | none |
| Touch ID and Secure Enclave | In the M4 | none |
| Neural Engine | In the M4 | none |

Most of this was read from our MacBook Air on 25 December 2026, running ROSLIN
rr32. The kernel and the drivers are the same in rr38.

- **The kernel** is that of [Gravity Linux](https://gravitylinux.org), which
  has the drivers for Apple's M4.
- **Screen.** The panel is 2880 by 1864. ROSLIN uses the 2880 by 1800 below the
  camera, and shows a desktop of 1440 by 900 at double size.
- **Speakers.** ROSLIN plays them through a program that keeps them within safe
  limits.

---

## 3. What works

We use all of these with ROSLIN on our own MacBook Air:

| Part | What we use |
| --- | --- |
| Graphics | the desktop, 3D views and the 3D games |
| Screen | the built-in screen, and its brightness |
| Keyboard and trackpad | with the keyboard's light |
| Lid | closing it darkens the screen |
| Internal disc | shared with macOS and Gravity Linux |
| Wi-Fi | set up in !Network |
| Ethernet | a USB-C adapter |
| Speakers | kept within safe limits |
| Battery and charger | shown on the icon bar |
| Temperature control | the processor is slowed when the Mac is hot |
| Video decoder | films in !Browser |
| USB devices | an Ethernet adapter and a security key |

ROSLIN does not use the microphones, the camera or the fingerprint reader. The
Touch ID button works as the power button. The Mac does not sleep, so shut it
down when you have finished with it.

---

## 4. Installing ROSLIN

[ROSLIN on the M4 MacBook Air](../install/m4-macbook-air/README.md) is the full
guide, with every command and the packages to download. This is an outline of
it, so that you can see what is involved.

ROSLIN is installed beside macOS and Gravity Linux, and you choose which to
start. You need macOS 26.5 or later, system firmware 26.6.2 or later, about
120 GB of the disc, and a second computer from which to type the commands.
Allow about two hours.

1. **Make a backup of the Mac,** and check that you can read it. The
   installation changes the partitions of its disc.
2. **[Log in to macOS over ssh](../install/m4-macbook-air/install-linux.md#1-logging-in-to-macos-over-ssh)**
   from the second computer.
3. **[Run Gravity's installer](../install/m4-macbook-air/install-linux.md#4-running-the-installer)**
   on the Mac, and choose Gravity Linux with Sway.
4. **[Finish in Recovery](../install/m4-macbook-air/install-linux.md#5-finishing-in-recovery),**
   start Linux, and
   [turn on ssh](../install/m4-macbook-air/install-linux.md#6-turning-on-ssh-in-linux)
   in it.
5. **[Fetch ROSLIN's packages and check them](../install/m4-macbook-air/install-roslin.md#1-fetching-the-packages).**
6. **[Back up the Mac's firmware](../install/m4-macbook-air/install-roslin.md#2-backing-up-the-macs-firmware).**
7. **[Install ROSLIN](../install/m4-macbook-air/install-roslin.md#3-installing).**
   With no options the installer only shows its plan, so look at that first.
8. **[Start it](../install/m4-macbook-air/install-roslin.md#4-starting-roslin).**

The packages to download are those of rr38-test2.

---

## 5. Using it on the MacBook Air

- **Starting.** Gravity Linux starts unless you choose ROSLIN from the menu, with
  the arrow keys and Return.
  [Starting ROSLIN](../install/m4-macbook-air/install-roslin.md#4-starting-roslin)
  has the command that makes ROSLIN start every time.
- **The trackpad.** Press with one finger for SELECT, with two for MENU and with
  three for ADJUST.
- **The top row of keys** is F1 to F12. Hold **fn** for the brightness and the
  volume.
- **The keyboard's light** comes on when you press a key, and goes out after ten
  seconds without one. !Lights sets how bright it is.
- **Wi-Fi.** Open !Network, which is in the launcher's Settings tab. Click on the
  gear beside *Wi-Fi*, choose your network and type its passphrase.
- **Programs and help.** Click on **Launch** on the icon bar for the programs,
  and open !Books for the manuals.
- **Finishing.** Closing the lid only darkens the screen, and the Mac goes on
  using its battery. Shut it down when you have finished.
- **Updating.** A new release is installed
  [from Gravity Linux](../install/m4-macbook-air/install-roslin.md#5-updating-and-removing),
  with one command. It keeps your Home.
- **Going back to macOS.** Shut the Mac down, hold the power button until the
  startup options appear, and choose macOS.

---

## 6. The diagram

We drew the [diagram](macbook-air-m4/architecture.svg) with !Trammel, ROSLIN's
diagram editor.
