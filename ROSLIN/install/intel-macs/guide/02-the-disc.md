# 2. The disc

Apple's programs call a disc a *disk*. This book spells it *disc*, but the names
on Apple's screens are given as they appear.

## 2.1 What you need

- **A USB SSD of 32 GB or more.** The image is 12.4 GB when written, and
  1.6 GB to download. All of
  the rest of the SSD becomes your Home, where your own files and choices are
  kept. 128 GB or more is comfortable if you will run ROSLIN from the SSD. The
  least that holds the image is 16 GB, which leaves about 4 GB for Home: enough
  to try ROSLIN, or to install it.
- **A fast one.** Use an SSD on USB 3.1 Gen 2 (10 Gb/s) or Thunderbolt, which
  reads and writes at 400 MB/s or more. A USB memory stick works, but every
  program is slow to start from one.
- **Everything on the SSD is erased** when the image is written. Copy off
  anything you want to keep first.
- **Another computer**, with macOS, Windows or Linux, to write the image. This
  can be the Mac itself, under macOS.
- **About 15 GB of free space** on that computer, if you unpack the image there,
  as you do on macOS in Terminal. Otherwise 2 GB, for the download.

## 2.2 The files of the release

The files are those of the release
[ROSLIN for the Intel Macs, rr38-test2](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-intel-macs-rr38-test2).

| File | What it is |
|---|---|
| `roslin-rr38-test2-intel-macs.img.xz` | the disc image, compressed. A large release is split into parts, `roslin-rr38-test2-intel-macs.img.xz.001`, `.002` and so on, each under 2 GB |
| `SHA256SUMS` | the checksum of each file, of the parts joined, and of the image itself |

The source code: see [Licences and source code](https://github.com/albanread/Aldershot#licences-and-source-code)
on the front page.

The disc holds no firmware from Apple: ROSLIN takes that from your own Mac. It
also leaves out some things that you will see in our pictures or read about
elsewhere, because we may use them ourselves but may not pass them on:
Impression Style, Ovation Pro, !Maestro, RISC OS's own StrongHelp manuals,
and some sample drawings and pictures by other people. You can download
Ovation Pro from its author for your own use, and its guide in !Books says how.

If the image is in parts, join them first, in order, in the folder you
downloaded them to:

- macOS or Linux:
  `cat roslin-rr38-test2-intel-macs.img.xz.0* > roslin-rr38-test2-intel-macs.img.xz`
- Windows, in a Command Prompt:
  `copy /b roslin-rr38-test2-intel-macs.img.xz.001+roslin-rr38-test2-intel-macs.img.xz.002 roslin-rr38-test2-intel-macs.img.xz`
  (name every part, in order, joined by `+`).

## 2.3 Checking the files

Compare the checksum of the `.img.xz` file (joined, if it came in parts) with
its line in `SHA256SUMS`:

- macOS: `shasum -a 256 roslin-rr38-test2-intel-macs.img.xz`
- Linux: `sha256sum roslin-rr38-test2-intel-macs.img.xz`
- Windows, in PowerShell: `Get-FileHash roslin-rr38-test2-intel-macs.img.xz`. It
  prints the checksum in capitals; capitals and small letters count the same.

If they differ, the file is damaged: download it again. Do not write a damaged
image.

---

## 2.4 Writing the image

> **Choose the right disc.** Writing an image erases the disc you choose, and it
> cannot be undone. If you choose your computer's own disc, you lose it. Unplug
> every external disc but the SSD before you start, and check the disc's name
> and size twice.

### With balenaEtcher (macOS, Windows or Linux)

balenaEtcher, from [etcher.balena.io](https://etcher.balena.io), is a free
program for writing disc images, and it reads the `.xz` file as it is.

1. Start it and choose **Flash from file**: the `.img.xz` file.
2. Choose **Select target**: the SSD, by its name and size. Etcher may warn
   that the disc is large. That is expected for an SSD: check that it is the
   right one, and go on.
3. Choose **Flash**. Your computer asks for an administrator's password.
4. Etcher writes the image and reads it back. It takes a few minutes.

Afterwards the computer cannot read most of the SSD, and may say so:

- **Windows** offers to format it: choose **Cancel**.
- **macOS** says *The disk you inserted was not readable by this computer*:
  choose **Ignore** or **Eject**, never **Initialize**.

Formatting or initialising would erase what was just written.

### On macOS, in Terminal

1. Unpack the image: double-click the `.xz` file in the Finder. Archive Utility
   makes `roslin-rr38-test2-intel-macs.img` beside it.
2. In Terminal, go to that folder: `cd ~/Downloads`
3. Find the SSD: `diskutil list external physical`. Note its number, as in
   `/dev/disk4`, by its name and size.
4. Unmount it: `diskutil unmountDisk /dev/disk4`
5. Write it:
   `sudo dd if=roslin-rr38-test2-intel-macs.img of=/dev/rdisk4 bs=4m`.
   Use your number in place of 4, and keep the `r` before `disk`. It prints
   nothing for some minutes: press **Ctrl-T** to see how far it has gone.
6. When it ends: `diskutil eject /dev/disk4`

### On Linux

1. Find the SSD: `lsblk -o NAME,SIZE,MODEL,TRAN`. Note its name, as in
   `/dev/sdb`, by its model, its size, and `usb` beside it.
2. Write it:
   `xz -dc roslin-rr38-test2-intel-macs.img.xz | sudo dd of=/dev/sdb bs=4M conv=fsync status=progress`
3. When it ends: `sync`

---

## 2.5 What is on the SSD then

| Partition | What it holds |
|---|---|
| EFI system partition | the loader, each Mac's kernel and its entries, and the logs of the last three starts. It is FAT, which macOS, Windows and Linux can all read and write, though none shows it without being asked ([chapter 7](07-control-shell.md) says how) |
| ROSLIN system | the system and every application, read-only while ROSLIN runs |
| ROSLIN home | your Home. It is small in the image, and fills the rest of the SSD the first time ROSLIN starts from it |

Next: [3. Starting from the SSD](03-starting.md).
