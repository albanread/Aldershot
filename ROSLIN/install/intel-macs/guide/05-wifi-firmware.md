# 5. Wi-Fi firmware

The Wi-Fi of the MacBook Pro and the mini is Broadcom's BCM4364. Before it
starts, its driver gives the radio four files of firmware:

- the radio's own program;
- the board's settings;
- the rules of each country;
- the transmit powers.

Apple makes these files for each model, and they come with the Mac and its
macOS. They are not ours to pass on, so they are not on the disc. Because you
have the Mac, you have them. Recent versions of macOS (we found them in macOS 26
and 27, on several Macs) keep every model's files in
`/usr/share/firmware/wifi`, and ROSLIN copies them from there into your Home's
hidden `.roslin.Firmware.brcm`.

The Mac Pro (2013) needs none of this. Its driver, Broadcom's wl, carries its
own firmware. That driver is for the Mac Pro alone, and is not free software:
Broadcom's agreement for it is on the disc, beside it.

## 5.1 How ROSLIN finds them

Each time ROSLIN starts and Home lacks this Mac's four files, it looks
for them in this order:

1. **The Mac's own macOS.** Each macOS volume on the Mac's internal disc is
   opened read-only, read, and closed again. This is what happens on the first
   start from the SSD of a Mac that still has macOS.
2. **ROSLIN's own Home on the Mac's disc**, if ROSLIN is installed there and has
   the files already, read the same way. So a new release installed over an old
   one keeps its Wi-Fi.
3. **A folder named `ROSLIN-Firmware`** at the top of a USB stick or disc that
   is plugged in, formatted FAT or exFAT.

The installer's step 2 does the same when you choose **Take them from macOS**,
and the installer carries the files to the new disc. It will not erase the
only macOS that has them while Home lacks them.

From ROSLIN's control shell the same is `roslin-firmware status` and
`roslin-firmware take`.

## 5.2 When macOS cannot be read

ROSLIN may not be able to read macOS's disc if it is encrypted with
**FileVault**, and cannot if macOS is no longer on the Mac. Then copy the files
with macOS, on this Mac or another: the files of every model are in each.

1. Plug in a USB stick. In Disk Utility, erase it as **MS-DOS (FAT)** or
   **ExFAT**, named `STICK`. This erases the stick.
2. In Terminal: `cp -R /usr/share/firmware/wifi /Volumes/STICK/ROSLIN-Firmware`
   (only once: a second time puts a copy inside the first, which ROSLIN also
   finds).
3. Eject the stick, plug it into the Mac running ROSLIN, and restart ROSLIN. Or,
   during an install, choose **Take them from macOS** again: it looks on the
   stick too.

Until the files are there, use a cable:

- the mini has its Ethernet port;
- the MacBook Pro needs a USB-C Ethernet adapter ([chapter 1](01-the-macs.md)).

Everything else works without them.

## 5.3 Is that all of Apple's?

Yes. Nothing else of Apple's is needed or used. The graphics firmware (AMD's
and Intel's), the mini's 1 Gb Ethernet firmware (Broadcom's) and the radio
rules (the wireless regulatory database) are built into each Mac's kernel. They
are all from the public linux-firmware and wireless-regdb collections, which
may be passed on, and their licences are in the book *Licences*.

Next: [6. Updating and going back](06-updating-and-going-back.md).
