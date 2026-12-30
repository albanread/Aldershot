# M29 ROSLIN in QEMU and on the Raspberry Pi

Besides its own discs for Macs, ROSLIN runs on two further kinds of machine. On a Mac, it runs in a QEMU virtual machine with the Mac's hypervisor and a Metal window: `qemu-arm` on Apple silicon and `qemu-x86` on an Intel Mac. There, !Browser shows pages drawn by the Mac's own WebKit, placed over ROSLIN's window through a host channel. On the Raspberry Pi 4 and Pi 5, one SD card runs ROSLIN's Arm build on the board itself.

## 1. Purpose

This document specifies the QEMU machines and the Raspberry Pi card: what each disc holds, how it is started, and the host channel by which ROSLIN in QEMU uses the Mac's browser. The image builder in general is [K20](../key/K20-build-test.md)'s, and the layers that make the kernels and images are [K22](../key/K22-layered-build.md)'s.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `tools/build-image.sh` (`qemu-arm`, `qemu-x86`, `rpi`) | | The discs, and for QEMU the kernel, initial RAM disc and command line beside each |
| `tools/run-qemu-arm.sh` | 83 | Starts the `qemu-arm` disc on Apple silicon |
| `tools/run-qemu-x86.sh` | 83 | Starts the `qemu-x86` disc on an Intel Mac |
| `tools/qemu-metal.sh` | 46 | What both scripts share: the choice of card, the screen's size, the ports and the window's title |
| `tools/rpi-disc.sh` | 248 | Lays out the Raspberry Pi card |
| `tools/rpi-mbr.py` | 103 | The card's partition table |
| `wimpd/hostchan.h`, `wimpd/hostchan.cpp` | 260 (the `.cpp`) | The host channel and its relay |
| `wimpd/display_drm.cpp`, `wimpd/compose.cpp` (`Composer::host_regions`) | | The list of pages below the screen's rows |
| `apps/browser/hop.c` (`host_engine`) | | !Browser's engine, when the host answers a browser |
| `tools/mac-app/build-qemu.sh`, with `sources.lock`, `qemu-patches` and `virgl-patches` | | Our QEMU, with the Mac's graphics and video hardware |
| `build/qemu-metal.sh`, `build/kernel-initramfs.sh` (repository root) | | The builder's QEMU, without them, and the kernel's initial RAM disc |

The following terms are used throughout.

- **Our QEMU** is a build of QEMU with a Metal window and the host channel, made on each Mac by `tools/mac-app/build-qemu.sh`. `build/qemu-metal.sh` makes the same fork without our patches, which has the plain card only. It is a program of its own: nothing of ROSLIN's links with it.
- The **host channel** is two rings of text lines in the last 64 KB of a region of guest memory that both the guest and QEMU map.
- The **GPU card** is `virtio-gpu-gl-pci`, whose 3D QEMU draws with the Mac's OpenGL. The **plain card** is `virtio-gpu-pci`, which has none.
- A **host page** is a web page that the Mac's WebKit draws over QEMU's window, at the place ROSLIN lists for it.

## 2. Context

```mermaid
flowchart LR
    subgraph Mac
        Q["Our QEMU: Metal window, HVF"]
        WK["The Mac's WebKit"]
    end
    subgraph Guest["ROSLIN in the virtual machine"]
        W["wimpd: DRM display, host channel relay"]
        E["!Browser's engine: host_engine"]
        Sh["!Browser's shell"]
    end
    W -- "screen block and block v2 below the screen's rows" --> Q
    W -- "rings in /dev/rosgd-shm" --> Q
    E -- "hostweb.sock" --> W
    E -- "hostpage N" --> Sh
    Sh -- "GPU layer WG_HOST" --> W
    Q --> WK
```

## 3. Behaviour

### 3.1 The QEMU machines

`tools/build-image.sh qemu-arm` writes `out/image/roslin-qemu-arm.img` with the usual system and Home partitions and no boot loader, and beside it the kernel (`.Image`), one initial RAM disc (`.initrd`) and the command line (`.cmdline`). The kernel is layer 6's `box-aarch64` kernel. The initial RAM disc is the kernel's own (busybox and OpenSSH for the control shell) with ROSLIN's laid over it, so that `/init` is roslin-init. `qemu-x86` is the same for an Intel Mac, with layer 6's `box` kernel as `.bzImage`. Both command lines carry `console=hvc0 roslin.hostweb=1`.

`tools/run-qemu-arm.sh` starts the disc on QEMU's `virt` machine with `-accel hvf`. `tools/run-qemu-x86.sh` starts it on `q35`, and only on an Intel Mac.

| Part | QEMU's device | ROSLIN's side |
|---|---|---|
| Screen, the GPU card | virtio-gpu-gl, shown by the Metal window: a desktop of 1280 by 800 at the first start, on a screen of 2560 by 1600, the Mac's own dots | the presenter on Mesa's virgl driver, as on a machine with a GPU |
| Screen, the plain card | virtio-gpu, shown by the Metal window, 1280 by 800 | wimpd's DRM display, one dumb buffer, XRGB8888 |
| Films | four virtio-serial ports, `roslin.media.0` to `.3` | `roslin-media serve`, as user 108 |
| Word to the host | a virtio-serial port, `roslin.host` | roslin-init says where the shared memory lies |
| Keyboard and pointer | virtio-keyboard, virtio-tablet | evdev |
| Disc | virtio-blk, a working copy of the image | the usual partitions |
| Network | user NAT; the control shell on the Mac's `127.0.0.1:2230` | DHCP and the firewall |
| Console | virtio-console | `hvc0` |
| Sound | virtio-sound to the Mac's output, output only | soundd |

The script runs a working copy of the image (`roslin-qemu-arm-run.img`), made as a clone when there is none or the image is newer, so a run's changes to Home never touch the image. `ROSLIN_QEMU_FRESH=1` starts again from the image. The script looks for our QEMU in the tree's `out/qemu-metal-app/<cpu>` (`tools/mac-app/build-qemu.sh`) and then in `out/qemu-metal/<cpu>`, and refuses a QEMU that has no Metal display.

**The choice of card.** The script asks QEMU whether the Mac can draw for a guest (`METAL_GL_PROBE=1`, `-M none -display metal,gl=on`; status 0 or 3). If it can, the script gives the GPU card, `gl=on` and `roslin.present=on`. If not, or with `ROSLIN_QEMU_GPU=0`, or with a QEMU that has none of this, it gives the plain card. ROSLIN.app's launcher does the same. The design is in `docs/QEMU-METAL.md`.

**The desktop's size.** `ROSLIN_QEMU_SIZE` is the desktop's size and `ROSLIN_QEMU_ZOOM` how many of the Mac's dots make one of its own. With the plain card, the screen is the desktop, and the window makes it larger. With the GPU card and a zoom of 2, 3 or 4, the screen has the Mac's own dots, and `roslin.scale=` on the kernel's command line has ROSLIN make its desktop larger, so that films and 3D have all of the dots.

**The window's size.** With the GPU card, the virtual monitor has the size of the Mac's window, from 640 by 480 to 5120 by 2880. The presenter hears of a new size by a uevent, makes its display again and writes the size in the layers table's `panel`. Where roslin-init has set `ROSLIN_FOLLOW_PANEL`, wimpd then offers the new panel's modes and takes its native one, unless the user chose another mode that is still offered.

**Films.** `roslin-media mac` gives its socket to `roslin-media serve`, which has the ports and the shared memory. VideoToolbox decodes H.264 and HEVC, and codes H.264. The service puts the pictures in the order they are shown.

### 3.2 The host channel

The host channel is set up by wimpd only where the kernel's command line has `roslin.hostweb=1`, or where `ROSLIN_HOSTCHAN=on`. `ROSLIN_HOSTCHAN=off` turns it off. A box's kernel has the same device, and there nothing reads the channel.

1. wimpd opens `/dev/rosgd-shm`, which gives the address and size of a region of physically contiguous memory. A region smaller than 128 MB plus the channel is not used.
2. wimpd maps the region and sets up the channel in its last 64 KB afresh, with a new generation, so that the host forgets every page it knew of.
3. With the plain card, wimpd's dumb buffer is made a few rows taller than the screen. Below the screen's rows lies block v2 (magic `RSV2`): the region's address and a surface of kind `PAGE` for each host page, with its box on the screen and the rectangles of it that are seen. The buffer's last 4 KB hold the screen block (magic `RSGD`), which gives the screen's size and points at block v2. QEMU reads both from the buffer. With the GPU card there is no such buffer: block v2 is in the shared region, 128 KB before its end, and QEMU is told of the region on `roslin.host`.
4. For each frame, the compositor works out where each page is seen (`Composer::host_regions`): the window's visible work area less every window and menu in front of it.
5. A thread of wimpd's relays lines between the channel's rings and the engines, over `hostweb.sock` in the run directory.

| Engine to wimpd | Meaning |
|---|---|
| `open [URL]` | A new page |
| `say LINE` | A line for the page |
| `focus` | The page takes the keyboard |

| wimpd to engine | Meaning |
|---|---|
| `id N` | The host's number for the page |
| `line LINE` | A line from the page |
| `gone` | The host closed the page |
| `nohost` | No host answers a browser here |

An engine that ends has its page closed.

### 3.3 !Browser on the host's WebKit

Before !Browser's engine looks for WPE WebKit, `host_engine()` asks the channel for a page. If the host answers, the engine gives the page's number to the shell as `hostpage N`. The shell gives wimpd a GPU layer with no buffers, `WG_HOST`, over the page, and that is the place wimpd lists. The engine then relays: the address bar, back, forward, reload, stop, home and zoom go to the page; the page's address, title, navigation state, progress and errors come back to the shell's address bar, title, buttons and status line. A click or a key over the page gives it the keyboard. If the host answers `nohost`, the engine goes on to WPE as on any other machine ([web and documents](M11-web-documents.md)).

### 3.4 The Raspberry Pi card

`tools/build-image.sh rpi` writes `out/image/roslin-rpi.img`. Its programs are ROSLIN's `aarch64` build, the same files as the `qemu-arm` disc. Its kernel is layer 6's `rpi` flavour, from the Raspberry Pi kernel tree, with the boards' device trees and overlays. `tools/rpi-disc.sh` lays the card out. It can also make a card from a `qemu-arm` image's partitions with `--from-qemu-arm`.

`ROSLIN_RPI_BOARDS=pi400` makes a card for the Raspberry Pi 400 with nothing that only a Pi 5 reads. `ROSLIN_PUBLIC=1` makes a card that may be handed on: `tools/check-public.py` reads its boot partition and its initial RAM disc, and the card is not made if a file in them may not go (`docs/PUBLIC-IMAGE.md`).

The card has an MBR partition table, because every Pi 4 boots from one:

| Partition | Type | Holds |
|---|---|---|
| 1, boot | FAT32, 256 MB | The Pi 4's firmware files and their licence, `config.txt`, `cmdline.txt`, the Pi 5's `cmdline5.txt`, the kernel `roslin.img`, the initial RAM disc `roslin.cpio.gz`, the device trees for the Pi 4, 400, CM4, Pi 5, 500 and CM5, `overlays/` and `NOTES.TXT` |
| 2, system | ext4 | `/roslin` |
| 3, home | ext4 | `/home` |

roslin-init finds the system and Home by PARTUUID, which on an MBR disc is the disc's signature and the partition's number. `cmdline.txt` names them as `roslin.sysuuid=DISKID-02` and `roslin.homeuuid=DISKID-03`. `config.txt` asks for a 64-bit kernel, KMS on HDMI with 256 MB of contiguous memory, the serial console and sound. On a Pi 4 it leaves 256 MB to the firmware, whose film decoder works there. The Pi 5's firmware is in its EEPROM. roslin-init keeps its log on the boot partition as `ROSLIN.LOG`.

The GPU presenter is in the image and is not started: programs' frames go to the display's own layers, with nothing copied. `roslin.present=on` on the command line starts it. The kernel has the driver of the boards' Wi-Fi, and the radio's firmware is in the initial RAM disc. After the first start `roslin-growhome` makes Home fill the card, while the desktop is in use. `docs/RASPBERRY-PI.md` describes the card's use, and `docs/PI5-FINDINGS.md` has what was measured on a Pi 5.

The firmware files are pinned inputs named in the manifest.

## 4. Requirements

- **M29-R01** wimpd shall set up the host channel only where the kernel's command line has `roslin.hostweb=1` or `ROSLIN_HOSTCHAN=on`.
- **M29-R02** wimpd's Wimp thread shall not wait for the host: the relay runs on a thread of its own ([HLD-R05](../01-high-level-design.md#32-the-window-server)).
- **M29-R03** A host page shall be shown only where its window's work area is seen, less every window and menu in front of it.
- **M29-R04** !Browser's engine shall fall back to WPE when no host answers.
- **M29-R05** A QEMU run shall use a working copy of the disc, never the image itself.
- **M29-R06** The `qemu-arm` disc and the Raspberry Pi card shall carry the same `aarch64` programs ([HLD-R27](../01-high-level-design.md#37-build-and-test)).
- **M29-R07** The Raspberry Pi card shall boot both the Pi 4 and the Pi 5 from one MBR disc.
- **M29-R08** With the plain card, with no port, or in an older QEMU, ROSLIN shall work as it does without the Mac's hardware.
- **M29-R09** The shared region and the film ports shall be open to root alone; wimpd and the film service (user 108) are given them open.
- **M29-R10** wimpd shall follow the panel's size only where `ROSLIN_FOLLOW_PANEL` is set, and shall keep a mode the user chose while it is offered.
- **M29-R11** QEMU shall check the size, range and life of everything the guest gives it, and no guest message shall run a command of the Mac's or reach a file outside the shared folder.

## 5. Interfaces

### 5.1 Provided

- `out/image/roslin-qemu-arm.{img,Image,initrd,cmdline}`, `roslin-qemu-x86.{img,bzImage,initrd,cmdline}` and `roslin-rpi.img`, with the Pi card's `.txt` and `.sha256`.
- `tools/run-qemu-arm.sh` and `tools/run-qemu-x86.sh`.
- The host channel's lines on `hostweb.sock` (section 3.2), and the screen block and block v2 that QEMU reads.

### 5.2 Used

| Component | What is used |
|---|---|
| [wimpd](../key/K01-wimpd.md) and [the presenter and the displays](../key/K11-presenter-display.md) | The DRM display and the compositor |
| [The Wimp protocol](../key/K02-wimp-protocol.md) | GPU layers, `WG_HOST` |
| [ROSAPPS](../key/K14-rosapps.md) | The shell's link to the engine |
| [roslin-init](../key/K12-init.md) | Finding the partitions, the control shell, the boot log |
| [The layered build](../key/K22-layered-build.md) | The kernels, the initial RAM discs and our QEMU |

## 6. Configuration and files

| Name | Use |
|---|---|
| `ROSLIN_QEMU` | The QEMU to run |
| `ROSLIN_QEMU_SIZE`, `ROSLIN_QEMU_ZOOM` | The desktop's size (1280x800) and how many of the Mac's dots make one of its own (2): section 3.1 |
| `ROSLIN_QEMU_TITLE` | The window's title, in place of "ROSLIN in macOS; preview; " and the release |
| `ROSLIN_QEMU_CPUS`, `ROSLIN_QEMU_MEMORY` | The machine's processors (4) and memory (4G) |
| `ROSLIN_QEMU_SSH` | The Mac's port for the control shell (2230) |
| `ROSLIN_QEMU_SOUND`, `ROSLIN_QEMU_WAV` | `none`, `wav` into a file, or the Mac's output |
| `ROSLIN_QEMU_FRESH` | Start again from the image |
| `ROSLIN_QEMU_QMP` | A QMP socket, for a test's input |
| `ROSLIN_QEMU_KERNEL`, `ROSLIN_QEMU_APPEND` | Another kernel, and more words for its command line |
| `ROSLIN_QEMU_GPU` | `0`: the plain card |
| `ROSLIN_FOLLOW_PANEL` | set by roslin-init for wimpd, in our QEMU |
| `ROSLIN_HOSTCHAN` | `on` or `off`, in place of the command line |
| `RPI_KERNEL`, `RPI_DTBS`, `RPI_FIRMWARE`, `RPI_INITRD`, `RPI_SYSTEM`, `RPI_HOME`, `RPI_OPTIONS`, `RPI_OPTIONS5`, `RPI_BOARDS`, `RPI_PUBLIC`, `RPI_WIFI_LICENCE`, `RPI_NOTES`, `RPI_BOOT_MIB`, `RPI_DISKID` | `rpi-disc.sh`'s inputs |

## 7. Errors and limits

`run-qemu-arm.sh` and `run-qemu-x86.sh` exit with status 2 when a file of the image is missing or no QEMU with a Metal window is found. `run-qemu-x86.sh` refuses to run on Apple silicon. The host channel is not used when the region is missing or too small. Block v2 holds at most 128 surfaces and 2048 rectangles.

The Pi card's Home is as large as the image made it, about 1 GB, until `roslin-growhome` has grown it.

## 8. Verification

`layertest` checks that the desktop follows a panel, and `mediadepthtest` the order of a film's pictures. `tests/mac-app-test.sh` checks the launcher's choice of card. `tests/qemu-media-fuzz.py`, `tests/qemu-region-fuzz.py` and `tests/qemu-virgl-fuzz.py` are run by hand in the guest.

No suite of `tests/suites.tab` runs the QEMU discs or the Pi card. They have been tried by hand: !Browser on the Mac's WebKit in `qemu-arm`, with the page following the address bar and covered by a window in front of it. The QMP socket lets a test drive the QEMU machines' input.

## 9. Known limitations

- The Mac's WebKit sees the Mac's files, not ROSLIN's.
- Find, print and save are not offered for a host page. Downloads go where QEMU puts them, on the Mac.
- QEMU's own screen dump does not include host pages.
- QEMU's sound on the Mac is output only.
- On a Raspberry Pi, Bluetooth does not work: its kernel is built without it.

## 10. Related documents

- [The high-level design](../01-high-level-design.md)
- [The glossary](../glossary.md)
- [wimpd](../key/K01-wimpd.md)
- [The presenter and the displays](../key/K11-presenter-display.md)
- [roslin-init and the machine](../key/K12-init.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [The layered build](../key/K22-layered-build.md)
- [Web and documents](M11-web-documents.md)
