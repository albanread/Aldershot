# M29 ROSLIN in QEMU and on the Raspberry Pi

Besides its own discs for Macs, ROSLIN runs on two further kinds of machine. On a Mac, it runs in a QEMU virtual machine with the Mac's hypervisor and a Metal window: `qemu-arm` on Apple silicon and `qemu-x86` on an Intel Mac. There, !Browser shows pages drawn by the Mac's own WebKit, placed over ROSLIN's window through a host channel. On the Raspberry Pi 4 and Pi 5, one SD card runs ROSLIN's Arm build on the board itself.

## 1. Purpose

This document specifies the QEMU machines and the Raspberry Pi card: what each disc holds, how it is started, and the host channel by which ROSLIN in QEMU uses the Mac's browser. The image builder in general is [K20](../key/K20-build-test.md)'s, and the layers that make the kernels and images are [K22](../key/K22-layered-build.md)'s.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `tools/build-image.sh` (`qemu-arm`, `qemu-x86`, `rpi`) | | The discs, and for QEMU the kernel, initial RAM disc and command line beside each |
| `tools/run-qemu-arm.sh` | 77 | Starts the `qemu-arm` disc on Apple silicon |
| `tools/run-qemu-x86.sh` | 78 | Starts the `qemu-x86` disc on an Intel Mac |
| `tools/rpi-disc.sh` | 169 | Lays out the Raspberry Pi card |
| `tools/rpi-mbr.py` | 103 | The card's partition table |
| `wimpd/hostchan.h`, `wimpd/hostchan.cpp` | 238 (the `.cpp`) | The host channel and its relay |
| `wimpd/display_drm.cpp`, `wimpd/compose.cpp` (`Composer::host_regions`) | | The list of pages below the screen's rows |
| `apps/browser/hop.c` (`host_engine`) | | !Browser's engine, when the host answers a browser |
| `build/qemu-metal.sh`, `build/kernel-initramfs.sh` (repository root) | | The QEMU, and the kernel's initial RAM disc |

The following terms are used throughout.

- **Our QEMU** is a build of QEMU with a Metal window and the host channel, made on each Mac by `build/qemu-metal.sh`. It is a program of its own: nothing of ROSLIN's links with it.
- The **host channel** is two rings of text lines in the last 64 KB of a region of guest memory that both the guest and QEMU map.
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
| Screen | virtio-gpu, shown by the Metal window, 1280 by 800 by default | wimpd's DRM display, one dumb buffer, XRGB8888 |
| Keyboard and pointer | virtio-keyboard, virtio-tablet | evdev |
| Disc | virtio-blk, a working copy of the image | the usual partitions |
| Network | user NAT; the control shell on the Mac's `127.0.0.1:2230` | DHCP and the firewall |
| Console | virtio-console | `hvc0` |
| Sound | virtio-sound to the Mac's output, output only | soundd |

The script runs a working copy of the image (`roslin-qemu-arm-run.img`), made as a clone when there is none or the image is newer, so a run's changes to Home never touch the image. `ROSLIN_QEMU_FRESH=1` starts again from the image. The script looks for our QEMU in the tree's `out/qemu-metal/<cpu>` first, and refuses a QEMU that has no Metal display.

### 3.2 The host channel

The host channel is set up by wimpd only where the kernel's command line has `roslin.hostweb=1`, or where `ROSLIN_HOSTCHAN=on`. `ROSLIN_HOSTCHAN=off` turns it off. A box's kernel has the same device, and there nothing reads the channel.

1. wimpd opens `/dev/rosgd-shm`, which gives the address and size of a region of physically contiguous memory. A region smaller than 128 MB plus the channel is not used.
2. wimpd maps the region and sets up the channel in its last 64 KB afresh, with a new generation, so that the host forgets every page it knew of.
3. wimpd's dumb buffer is made a few rows taller than the screen. Below the screen's rows lies block v2 (magic `RSV2`): the region's address and a surface of kind `PAGE` for each host page, with its box on the screen and the rectangles of it that are seen. The buffer's last 4 KB hold the screen block (magic `RSGD`), which gives the screen's size and points at block v2. QEMU reads both from the buffer.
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

The card has an MBR partition table, because every Pi 4 boots from one:

| Partition | Type | Holds |
|---|---|---|
| 1, boot | FAT32, 256 MB | The Pi 4's firmware files and their licence, `config.txt`, `cmdline.txt`, the kernel `roslin.img`, the initial RAM disc `roslin.cpio.gz`, the device trees for the Pi 4, 400, CM4, Pi 5, 500 and CM5, `overlays/` and `NOTES.TXT` |
| 2, system | ext4 | `/roslin` |
| 3, home | ext4 | `/home` |

roslin-init finds the system and Home by PARTUUID, which on an MBR disc is the disc's signature and the partition's number. `cmdline.txt` names them as `roslin.sysuuid=DISKID-02` and `roslin.homeuuid=DISKID-03`. `config.txt` asks for a 64-bit kernel, KMS on HDMI with 256 MB of contiguous memory, the serial console and sound. The Pi 5's firmware is in its EEPROM. roslin-init keeps its log on the boot partition as `ROSLIN.LOG`.

The firmware files are pinned inputs named in the manifest.

## 4. Requirements

- **M29-R01** wimpd shall set up the host channel only where the kernel's command line has `roslin.hostweb=1` or `ROSLIN_HOSTCHAN=on`.
- **M29-R02** wimpd's Wimp thread shall not wait for the host: the relay runs on a thread of its own ([HLD-R05](../01-high-level-design.md#32-the-window-server)).
- **M29-R03** A host page shall be shown only where its window's work area is seen, less every window and menu in front of it.
- **M29-R04** !Browser's engine shall fall back to WPE when no host answers.
- **M29-R05** A QEMU run shall use a working copy of the disc, never the image itself.
- **M29-R06** The `qemu-arm` disc and the Raspberry Pi card shall carry the same `aarch64` programs ([HLD-R27](../01-high-level-design.md#37-build-and-test)).
- **M29-R07** The Raspberry Pi card shall boot both the Pi 4 and the Pi 5 from one MBR disc.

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
| `ROSLIN_QEMU_SIZE`, `ROSLIN_QEMU_ZOOM` | The screen's size (1280x800) and the window's zoom (2) |
| `ROSLIN_QEMU_CPUS`, `ROSLIN_QEMU_MEMORY` | The machine's processors (4) and memory (4G) |
| `ROSLIN_QEMU_SSH` | The Mac's port for the control shell (2230) |
| `ROSLIN_QEMU_SOUND`, `ROSLIN_QEMU_WAV` | `none`, `wav` into a file, or the Mac's output |
| `ROSLIN_QEMU_FRESH` | Start again from the image |
| `ROSLIN_QEMU_QMP` | A QMP socket, for a test's input |
| `ROSLIN_QEMU_KERNEL`, `ROSLIN_QEMU_APPEND` | Another kernel, and more words for its command line |
| `ROSLIN_HOSTCHAN` | `on` or `off`, in place of the command line |
| `RPI_KERNEL`, `RPI_DTBS`, `RPI_FIRMWARE`, `RPI_INITRD`, `RPI_SYSTEM`, `RPI_HOME`, `RPI_OPTIONS`, `RPI_NOTES`, `RPI_BOOT_MIB`, `RPI_DISKID` | `rpi-disc.sh`'s inputs |

## 7. Errors and limits

`run-qemu-arm.sh` and `run-qemu-x86.sh` exit with status 2 when a file of the image is missing or no QEMU with a Metal window is found. `run-qemu-x86.sh` refuses to run on Apple silicon. The host channel is not used when the region is missing or too small. Block v2 holds at most 128 surfaces and 2048 rectangles.

The Pi card's Home is only as large as the image made it, about 1 GB, until partition 3 is grown and its file system resized.

## 8. Verification

No suite of `tests/suites.tab` runs the QEMU discs or the Pi card. They have been tried by hand: !Browser on the Mac's WebKit in `qemu-arm`, with the page following the address bar and covered by a window in front of it. The QMP socket lets a test drive the QEMU machines' input.

## 9. Known limitations

- The Mac's WebKit sees the Mac's files, not ROSLIN's.
- A page that opens a window of its own is closed again.
- Find, print and save are not offered for a host page. Downloads go where QEMU puts them, on the Mac.
- QEMU's own screen dump does not include host pages.
- QEMU's sound on the Mac is output only.
- The Pi card is for measuring ROSLIN on the small boards that RISC OS normally runs on.

## 10. Related documents

- [The high-level design](../01-high-level-design.md)
- [The glossary](../glossary.md)
- [wimpd](../key/K01-wimpd.md)
- [The presenter and the displays](../key/K11-presenter-display.md)
- [roslin-init and the machine](../key/K12-init.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [The layered build](../key/K22-layered-build.md)
- [Web and documents](M11-web-documents.md)
