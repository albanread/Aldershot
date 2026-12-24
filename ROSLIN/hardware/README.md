# Supported hardware

*24 December 2026*

ROSLIN runs on three Intel Macs as the machine's own operating system. It also
runs on the M4 MacBook Air, which has
[a page of its own](../install/m4-macbook-air/README.md). On other Macs it runs in
a QEMU virtual machine.

This page covers:

- the three Macs, and the ones we have (section 1);
- what works on each (section 2);
- machines that are not supported (section 3).

---

## 1. The Macs

ROSLIN has a kernel for each of these Macs. The installer reads the Mac's
model identifier to find out which it is on, and refuses any other.

| Mac | Model identifier | The one we have |
| --- | --- | --- |
| [Mac mini (2018)](mac-mini-2018.md) | `Macmini8,1` | Core i7-8700B, 6 cores; 16 GB; 10 Gb Ethernet |
| [MacBook Pro, 16-inch (2019)](macbook-pro-2019.md) | `MacBookPro16,1` | Core i9-9980HK, 8 cores; Radeon Pro 5300M |
| Mac Pro (2013) | `MacPro6,1` | Xeon E5-2690 v2, 10 cores; two FirePro D500 |

To find the model identifier in macOS, hold Option and choose **System
Information** from the Apple menu. It is shown under *Hardware Overview*.

The pages on the Mac mini and the MacBook Pro have diagrams of their
architecture, and list the driver for each part.

---

## 2. What works

In this table:

- **Yes** means that we have used it with ROSLIN on our own Mac;
- **Untried** means that the driver is present, but we have not tried it;
- **No** means that it does not work, or that ROSLIN does not use it yet.

| Part | Mac mini (2018) | MacBook Pro (2019) | Mac Pro (2013) |
| --- | --- | --- | --- |
| Graphics | Yes: Intel UHD 630 | Yes: Intel UHD 630, and Radeon Pro 5300M | Yes: one FirePro D500; the second is not used |
| Screen | Yes: 4K on HDMI | Yes: the built-in screen | Yes: 4K on HDMI, at 30 Hz |
| Screens on Thunderbolt | Untried | Untried | Untried |
| Ethernet | Yes: the 10 Gb option. The 1 Gb is untried | Yes: a USB-C adapter | Yes |
| Wi-Fi | Lists the networks. Joining one is untried | Yes | Yes |
| Bluetooth | No | No | No |
| Internal disc | Yes | Yes | Yes |
| Sound on HDMI | Untried | | Untried |
| Speaker | No | Yes | |
| Headphone socket | No | No | Untried |
| Keyboard and mouse | Yes: on USB | Yes: the keyboard, the trackpad and the Touch Bar's function keys | Yes: on USB |
| Fan and temperature control | Yes | Yes | Yes |
| Thunderbolt devices | Untried | Untried | Untried |
| Camera | | No | |
| Sleep | No | No | No |

The Wi-Fi of the Mac mini and the MacBook Pro needs four files of Apple's
firmware, which are taken from the Mac's own copy of macOS.

Each model was also sold with other processors and graphics:

- **Processors.** The other processors of each model should work, but we
  have not tried them.
- **MacBook Pro.** The Radeon Pro 5500M should work. The 5600M is not
  supported yet.
- **Mac Pro.** The FirePro D300 and D700 should work. The Xeon E5 v2 does not
  have the AVX2 instructions, so a program that needs them will not run.

---

## 3. Other machines

Other Intel Macs, and other Macs with Apple silicon, can run ROSLIN in a QEMU
virtual machine. ROSLIN is built for `x86_64` and for `aarch64`, so the
virtual machine uses the Mac's own processor.

No other Intel Mac is supported directly. That includes the 13-inch and
15-inch MacBook Pros, the iMacs and the 2019 Mac Pro.
