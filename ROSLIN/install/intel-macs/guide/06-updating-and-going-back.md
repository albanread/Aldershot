# 6. Updating and going back

## 6.1 A later release

A later release comes as a new disc image. For now, moving to it means starting
again with the new image:

- **From the SSD:** copy your files out of Home first, to another disc or over
  the network. Then write the new image to the SSD, which erases its Home too
  ([chapter 2](02-the-disc.md)).
- **On the Mac's own disc:** installing again erases the Mac's Home, so copy
  your files out of it first, to a USB stick or another disc. Write the new image
  to the SSD, start from it, and install again ([chapter 4](04-installing.md)).
  The first start from the new SSD takes the Wi-Fi firmware from the Mac's
  ROSLIN Home, as from macOS, and the installer carries it on. If you
  use the control shell, turn it on again on the new SSD before you install ([chapter 7](07-control-shell.md)).

An update that keeps your Home, made on the Mac itself, is not yet part of the
public release.

## 6.2 Going back to macOS

**If you ran ROSLIN from the SSD**, the Mac's own disc is as it was. Unplug the
SSD and the Mac starts macOS. You may then put Startup Security back
(section 6.3).

**If you installed ROSLIN on the Mac's disc**, macOS was erased. Put it back
from the internet with macOS Recovery:

1. Plug the Mac into a network with a cable, or be ready to choose a Wi-Fi
   network. Plug in the MacBook Pro's charger.
2. Switch the Mac on and at once hold **Option, Command and R** until a
   spinning globe appears. Every one of the three Macs can do this. It installs
   the newest macOS the Mac takes: on the Mac Pro (2013), that is macOS 12.
3. Choose **Disk Utility**. Choose **View**, **Show All Devices**, then the Mac's
   own disc (its name begins *APPLE SSD*), and **Erase**. Erase it as *APFS*,
   with the *GUID Partition Map*. This removes ROSLIN.
4. Quit Disk Utility, choose **Reinstall macOS**, and follow it.
5. When macOS has started, put back your files from your backup, with Migration
   Assistant.

## 6.3 Putting Startup Security back

On the MacBook Pro and the mini, once macOS is the Mac's system again:

1. Hold **Command (⌘) and R** at the start, for Recovery.
2. **Utilities**, then **Startup Security Utility**.
3. Choose **Full Security**, and **Disallow booting from external or removable
   media**.

The Mac then starts only macOS, signed by Apple, from its own disc, as it did
when it was new.

Next: [7. The control shell](07-control-shell.md).
