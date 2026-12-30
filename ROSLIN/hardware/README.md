# Supported hardware

[Home](../../README.md) · [Download](../../README.md#download) · **Machines** · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

*30 December 2026*

ROSLIN runs on four Macs as the machine's own operating system: three with Intel
processors, and the M4 MacBook Air. There is also an early test image for the
Raspberry Pi. On other Macs it runs in a QEMU virtual machine.

This page covers:

- the four Macs, and the ones we have (section 1);
- what works on each (section 2);
- the Raspberry Pi 5 and Pi 400 (section 3);
- other machines (section 4);
- what ROSLIN needs in a kernel, for everything else (section 5).

---

## 1. The Macs

ROSLIN has a kernel for each of these Macs. The installer finds out which
Mac it is on, and stops if it is not the right one.

| Mac | Model identifier | The one we have |
| --- | --- | --- |
| [Mac mini (2018)](mac-mini-2018.md) | `Macmini8,1` | Core i7-8700B, 6 cores; 16 GB; 10 Gb Ethernet |
| [MacBook Pro, 16-inch (2019)](macbook-pro-2019.md) | `MacBookPro16,1` | Core i9-9980HK, 8 cores; Radeon Pro 5300M |
| Mac Pro (2013) | `MacPro6,1` | Xeon E5-2690 v2, 10 cores; two FirePro D500 |
| [MacBook Air, 15-inch (M4, 2025)](macbook-air-m4.md) | `Mac16,13` | M4, 10 cores, with ten-core graphics; 16 GB |

To find the model identifier in macOS, hold Option and choose **System
Information** from the Apple menu. It is shown under *Hardware Overview*.

The pages on the Mac mini, the MacBook Pro and the MacBook Air have diagrams of their
architecture, and list the driver for each part.

---

## 2. What works

In this table:

- **Yes** means that we have used it with ROSLIN on our own Mac;
- **Untried** means that the driver is present, but we have not tried it;
- **No** means that it does not work, or that ROSLIN does not use it yet.

| Part | Mac mini (2018) | MacBook Pro (2019) | Mac Pro (2013) | MacBook Air (M4) |
| --- | --- | --- | --- | --- |
| Graphics | Yes: Intel UHD 630 | Yes: Intel UHD 630, and Radeon Pro 5300M | Yes: one FirePro D500; the second is not used | Yes: the M4's ten cores |
| Screen | Yes: 4K on HDMI | Yes: the built-in screen | Yes: 4K on HDMI, at 30 Hz | Yes: the built-in screen |
| Screens on Thunderbolt | Untried | Untried | Untried | Untried |
| Ethernet | Yes: the 10 Gb option. The 1 Gb is untried | Yes: a USB-C adapter | Yes | Yes: a USB-C adapter |
| Wi-Fi | Lists the networks. Joining one is untried | Yes | Yes | Yes |
| Bluetooth | No | No | No | Untried |
| Internal disc | Yes | Yes | Yes | Yes |
| Sound on HDMI | Untried | | Yes | |
| Speaker | No | Yes | | Yes |
| Headphone socket | No | No | Untried | Untried |
| Keyboard and mouse | Yes: on USB | Yes: the keyboard, the trackpad and the Touch Bar's function keys | Yes: on USB | Yes: the keyboard and the trackpad |
| Fan and temperature control | Yes | Yes | Yes | Yes: temperature. It has no fan |
| Thunderbolt devices | Untried | Untried | Untried | Untried |
| Camera | | No | | No |
| Sleep | No | No | No | No |

The Wi-Fi of the Mac mini and the MacBook Pro needs four files of Apple's
firmware, which are taken from the Mac's own copy of macOS.

Each model was also sold with other processors and graphics:

- **Processors.** The other processors of each model should work, but we
  have not tried them.
- **MacBook Pro.** The Radeon Pro 5500M should work. The 5600M is not
  supported yet.
- **Mac Pro.** The FirePro D300 and D700 should work. The Xeon E5 v2 does not
  have the AVX2 instructions, so a program that needs them will not run.
- **MacBook Air.** The kernel also has the hardware description of the 13-inch
  model, `Mac16,12`. We have not tried ROSLIN on one.

---

## 3. Raspberry Pi

**ROSLIN for the Raspberry Pi is at an early stage, and its image is for testing.** The same
image is for both of these boards.

| Board | The one we have |
| --- | --- |
| [Raspberry Pi 5](raspberry-pi-5.md) | 8 GB |
| [Raspberry Pi 400](raspberry-pi-400.md) | 4 GB |

The image has the start-up files for the Raspberry Pi 4 as well, and you are free to try it
there. **3D graphics on the Pi 4 and Pi 400 are significantly reduced in quality and performance.**

The two pages have diagrams of the boards, the driver for each part, what works, and
how to make a card. The page on the Pi 5 also explains how its graphics differ.

| Part | Raspberry Pi 400 | Raspberry Pi 5 |
| --- | --- | --- |
| Graphics | V3D 4.2, with reduced 3D | V3D 7.1 |
| Screen | 1920 by 1080 on HDMI, at 60 Hz | 4K on HDMI, at 60 Hz |
| Network | Ethernet | Ethernet and Wi-Fi |
| Sound | through HDMI | through HDMI |
| H.264 films | by the decoder on the chip | by the processor |
| Keyboard and mouse | built in, and on USB | on USB |

---

## 4. Other machines

Other Intel Macs, and other Macs with Apple silicon, can run ROSLIN in a QEMU
virtual machine. ROSLIN is built for `x86_64` and for `aarch64`, so the
virtual machine uses the Mac's own processor.

No other Intel Mac is supported directly. That includes the 13-inch and
15-inch MacBook Pros, the iMacs and the 2019 Mac Pro.

---

## 5. Everything else

ROSLIN is a set of ordinary Linux programs, so it asks for a Linux kernel with
the right options, and drivers for the machine. This section lists both, for
anyone who wants to try it on another machine. The lists come from the
kernels that we build. We have run ROSLIN on the machines in sections 1 to 3,
and in QEMU.

Our kernels are 64-bit, for `x86_64` or `aarch64`:

| Kernel for | Linux | Memory pages |
| --- | --- | --- |
| the Intel Macs, and QEMU | 6.18.54 | 4 KB |
| the Raspberry Pi | 6.18.66, from Raspberry Pi's own source | 4 KB |
| the M4 MacBook Air | 7.3.0, from Gravity Linux | 16 KB |

### To start, and show the desktop

| ROSLIN needs | Kernel options |
| --- | --- |
| An initramfs, with ROSLIN's `roslin-init` in it as `/init` | `BLK_DEV_INITRD`, `BINFMT_ELF` |
| The kernel's own file systems | `DEVTMPFS`, `PROC_FS`, `SYSFS`, `TMPFS`, `UNIX98_PTYS` |
| ext4, for the system and for Home | `EXT4_FS` |
| A partition for each of those two, named on the kernel's command line by its partition UUID: `roslin.sysuuid=` and `roslin.homeuuid=`. The disc has a GPT, or an MBR as on the Raspberry Pi's card | `EFI_PARTITION`, `MSDOS_PARTITION` |
| The system calls that its programs are written for | `MEMFD_CREATE`, `FUTEX`, `EPOLL`, `SIGNALFD`, `TIMERFD`, `EVENTFD`, `INOTIFY_USER`, `POSIX_TIMERS`, `ADVISE_SYSCALLS`, `MEMBARRIER`, `RSEQ` |
| Local sockets, which programs use to reach the window manager | `NET`, `UNIX` |
| A screen, through a DRM driver that can set a mode. Where the firmware leaves a framebuffer, `simpledrm` is enough for the desktop | `DRM`, and the driver, or `SYSFB_SIMPLEFB` and `DRM_SIMPLEDRM` |
| A keyboard and a mouse | `INPUT_EVDEV`, `USB_HID`, `HID_GENERIC`, and the USB controller's driver |
| The machine's disc | its driver, such as `BLK_DEV_NVME` or `SATA_AHCI` |

### For each feature

| Feature | What it needs | Kernel options |
| --- | --- | --- |
| 3D games, and a desktop drawn by the GPU | a GPU with a DRM driver, OpenGL ES 3.0 in Mesa, and the GPU's firmware if it has any | the GPU's driver, such as `DRM_I915` or `DRM_AMDGPU` |
| Programs kept apart from each other, as the browser and the services are | namespaces and seccomp filters | `USER_NS`, `PID_NS`, `NET_NS`, `IPC_NS`, `UTS_NS`, `SYSVIPC`, `SECCOMP_FILTER` |
| Sound | ALSA, and the driver for the output. A loopback card carries the sound of Linux programs | `SND_PCM`, `SND_ALOOP` |
| Network | IPv4 and IPv6, packet sockets for DHCP, and the driver | `INET`, `IPV6`, `PACKET` |
| The firewall | nftables with connection tracking | `NF_TABLES_INET`, `NF_CONNTRACK`, `NFT_CT`, `NFT_REJECT`, `NFT_LIMIT`, `NFT_LOG` |
| Shared discs | the SMB client and server | `CIFS`, `SMB_SERVER` |
| An encrypted Home | the device mapper with dm-crypt, AES-XTS and SHA-256, and the kernel's cryptography for programs | `DM_CRYPT`, `CRYPTO_XTS`, `CRYPTO_SHA256`, `CRYPTO_USER_API_HASH`, `CRYPTO_USER_API_SKCIPHER` |
| Hardware keys | raw access to USB HID devices | `HIDRAW` |
| Game controllers | the driver for each make. Others use the general HID driver | such as `JOYSTICK_XPAD`, `HID_PLAYSTATION`, `HID_NINTENDO` |
| USB sticks | FAT and exFAT, with their character sets | `USB_STORAGE`, `VFAT_FS`, `EXFAT_FS`, `NLS_CODEPAGE_437`, `NLS_ISO8859_1` |
| Programs for 32-bit ARM RISC OS | memory from &8000 upwards must be free for a program to use | `DEFAULT_MMAP_MIN_ADDR=16384` |

### Heat

ROSLIN watches the processor's temperature, so the kernel needs the driver for
its sensor, such as `SENSORS_CORETEMP` on an Intel processor. On a real machine
where ROSLIN finds no temperature, it holds the processor to half its performance, and
says so on the screen. The fans need a driver too, if ROSLIN is to control them.

[The specification of roslin-init](../ROSLINSPEC/key/K12-init.md) describes the
start in full, with the words of the kernel's command line.
