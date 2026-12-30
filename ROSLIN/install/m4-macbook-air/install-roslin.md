# Installing ROSLIN on the M4 MacBook Air

[Home](../../../README.md) · [Download](../../../README.md#download) · [Machines](../../hardware/README.md) · [Applications](../../applications/README.md) · [Books](../../ROSLINLANG/README.md) · [Documents](../../README.md) · [What is new](../../whats-new.md) · [Licences](../../../LICENSES/README.md)

*Part 2 of 2. [Contents](README.md). Before this: [Installing Linux over ssh](install-linux.md).*

## Introduction

**Back up your own files first.** This page changes the partitions of the Mac's
disc. ROSLIN comes with no warranty, as the
[first page](README.md#no-warranty-back-up-your-data-first) says.

This page installs ROSLIN beside Gravity Linux. You need to be able to log in
to Linux on the Air from your installation computer, as `ssh m4air`.

ROSLIN's installer, `roslin-m4-install`, runs in Gravity Linux. It does the
following:

- makes Gravity's partition smaller, if you allow it;
- makes two partitions, one for ROSLIN's system and one for Home;
- writes them, and reads them back to check them;
- takes the firmware that the hardware needs from your own Mac;
- adds ROSLIN to the menu that appears when the Mac starts.

It does not change macOS, Apple's recovery system or the way the Mac starts
Gravity Linux.

All the commands here are typed in a session on the Air, unless we say that they
are for the installation computer. Start one now **(installation computer)**:

```sh
ssh m4air
```

---

## 1. Fetching the packages

Install the few tools that the installer uses. Some are there already.

```sh
sudo dnf install gdisk e2fsprogs cpio btrfs-progs curl
```

Make a directory, and fetch the files into it. They come to about 3.1 GB.

```sh
mkdir -p ~/roslin && cd ~/roslin
base=https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2
for f in SHA256SUMS release.txt roslin-m4-install Image config \
         roslin.initrd home.img.gz system-overlay.tar system.img.gz
do curl -fL --retry 3 -C - -O "$base/$f"; done
```

If the connection is lost, give the last command again. It carries on from where
it stopped.

Check what has arrived:

```sh
sha256sum -c SHA256SUMS
chmod +x roslin-m4-install
```

Every line must end with `OK`. If one does not, remove that file and fetch it
again.

You can instead fetch the files into a directory named `roslin` on the
installation computer, and copy it over **(installation computer)**:

```sh
scp -r roslin m4air:
```

---

## 2. Backing up the Mac's firmware

The Wi-Fi, the trackpad, the speakers and the USB-C ports each need firmware, a
small program or a set of measurements that Apple supplies with the Mac. Linux
and ROSLIN cannot use the hardware without it. Gravity's installer copied it
from your Mac's own macOS to a small partition, which Linux shows as
`/boot/efi`.

As the owner of the Mac you may use this firmware on it, and it is sensible to
keep a copy. You would need one if that partition were damaged or erased, or if
a later version of macOS changed the files. The firmware is Apple's, so **keep
the copy for yourself and do not publish it or give it to anyone**. That is also
why it is not in our packages.

### 2.1 Making the copy

```sh
cd ~/roslin
sudo ./roslin-m4-install --backup-firmware ~/firmware
ls -l ~/firmware
```

This makes a file named for your model and the date, for example
`mac-firmware-j715-20261223.tar`, and a list of checksums beside it. The
installer reads the file back and compares it before it reports success. If you
have the 13-inch model, add `--any-board` to this and to each command below.

Then copy both to the installation computer **(installation computer)**:

```sh
mkdir -p ~/m4air-firmware
scp 'm4air:firmware/*' ~/m4air-firmware/
```

Keep them with your other backups.

### 2.2 What is in it

| Part | Used for |
| --- | --- |
| `vendorfw/firmware.cpio` | Wi-Fi, Bluetooth, the trackpad and the USB-C controller, ready for Linux |
| `vendorfw/manifest.txt` | the checksum of each of those files |
| `gravity/all_firmware.tar.gz` | the archive from macOS that they were made from. The measurements that protect the speakers come from it too |
| `gravity/*.plist` | the versions of macOS and of the firmware |

The directory `/boot/efi/gravity` also has a file named
`AdminUserRecoveryInfo.plist`. The installer leaves it out of the copy, because
it concerns your account on the Mac. Do not send that file to anyone.

### 2.3 Putting it back

You need this only if the files have been lost. Copy the `.tar` file to the Air,
and then:

```sh
sudo tar -C /boot/efi --no-same-owner -xf mac-firmware-j715-20261223.tar
sudo ./roslin-m4-install --dry-run
```

The second command checks the firmware against its list and writes nothing.

---

## 3. Installing

### 3.1 Looking first

With no options the installer looks at the Mac and changes nothing:

```sh
sudo ./roslin-m4-install
```

It shows the model, the partitions and its plan. The next command does the same,
and also checks the packages and the firmware, and shows how it would make room:

```sh
sudo ./roslin-m4-install --dry-run --shrink-gravity --home-gib 64
```

Read the plan. The line that begins `room:` says how large Gravity's partition
is now and how large it will be. The installer always leaves Gravity at least 20
GB free, and stops if it cannot.

### 3.2 Giving ROSLIN your ssh key

ROSLIN has a control shell, which you can log in to over ssh. It accepts keys
and never a password. It is off, and its port is shut, until you allow it. You
can do that now, with the key that you use for Linux, or later in ROSLIN, in
!Services under **Remote shell**. We recommend doing it now, because it lets you
reach the Air if the screen shows nothing.

Your key is already on the Air, because `ssh-copy-id` put it there. The option
`--ssh-key` in the next command passes it on to ROSLIN.

### 3.3 Installing

```sh
sudo ./roslin-m4-install --install --shrink-gravity --home-gib 64 \
     --ssh-key ~/.ssh/authorized_keys
```

Type `main` when the installer asks you to confirm. It takes a few minutes. It
says what it is doing at each step, and stops at the first thing that is wrong.
Do not turn the Mac off while it runs.

These options are the useful ones:

| Option | Meaning |
| --- | --- |
| `--home-gib N` | the size of Home. The default is 64 |
| `--system-gib N` | the size of the system. The default is 12, which is enough |
| `--shrink-gravity` | take the room from Gravity's partition |
| `--ssh-key FILE` | the public key or keys that may log in to ROSLIN |
| `--default` | start ROSLIN, and not Gravity, when nothing is chosen |
| `--any-board` | go on with another model, such as the 13-inch |

Near the end it shows the *host key* of the new system, a line beginning
`SHA256:`. Keep a note of it. ssh shows the same line when you first log in to
ROSLIN, which proves that you have reached the right machine.

---

## 4. Starting ROSLIN

Gravity Linux is still what starts by default. To start ROSLIN once:

```sh
sudo grub2-reboot roslin-main
sudo systemctl reboot
```

You can also restart the Mac and choose ROSLIN from the menu, with the arrow keys
and Return. If you would like ROSLIN to start every time:

```sh
sudo grub2-set-default roslin-main
```

The desktop appears within about a minute. The icon bar is along the bottom,
with **Home**, **System** and **Launch** at the left.

### 4.1 First things to do

- **The trackpad.** Press with one finger for SELECT, with two for MENU and with
  three for ADJUST.
- **Your time zone.** ROSLIN asks for it once.
- **Wi-Fi.** Open !Network, choose your network and type its password. ROSLIN
  does not take this from Linux.
- **Applications.** Click on **Launch**, which shows them all under tabs.
- **Help.** Open !Books, and begin with *ROSLIN Applications*.
- **Settings.** The launcher's Settings tab has !Keyboard for the keyboard's
  layout, !Lights for the keyboard's light, and !Appearance for the theme.

### 4.2 Logging in from the installation computer

The control shell is on port 2222, and the user name is always `box`. !Network
shows the Air's address. **(installation computer)**

```sh
ssh -p 2222 box@ADDRESS
```

`ros version` shows which release is running. `ros reboot` restarts the Mac.

### 4.3 Going back to Linux or macOS

Restart, and choose Gravity Linux from the menu. For macOS, shut the Mac down,
hold the power button until the startup options appear, and choose it there.

---

## 5. Updating and removing

To install a later release, start Gravity Linux, fetch the new packages into a
new directory as in section 1, and type:

```sh
sudo ./roslin-m4-install --update
```

This replaces the system and the kernel. It keeps your Home, your ssh key and
the host key. The manuals and samples in Home that you have not changed are
brought up to date the next time ROSLIN starts.

To remove ROSLIN:

```sh
sudo ./roslin-m4-install --remove
```

**This erases ROSLIN's Home**, so copy anything you want to keep first. Gravity
Linux stays. The space is left free, for you to use again with `--install`.

---

## 6. If something goes wrong

| What happens | What to do |
| --- | --- |
| The installer says that the model has not been proved | you have another model than the 15-inch one. `--any-board` goes on with it. Tell us how you get on |
| `no free extent` | add `--shrink-gravity` |
| `would have under 20 GiB free` | choose a smaller Home with `--home-gib` |
| The packages' sums do not match | fetch the files again |
| The screen goes dark and the Mac restarts, in place of ROSLIN | the options of ROSLIN's menu entry have been changed. **Do not run `grub2-mkconfig` in Gravity Linux after installing ROSLIN**, because it writes Gravity's options into ROSLIN's entry. `sudo ./roslin-m4-install --update` writes the entry again |
| The desktop does not appear | wait two minutes and try the control shell (section 4.2). Otherwise hold the power button for ten seconds, start again, and choose Gravity Linux |
| There is no sound from the speakers | the installer found no measurements for them. Look at its line that begins `speakers:`. |
| Nothing starts at all | hold the power button for the startup options, and choose macOS |

The installer keeps a record of what it did in `/boot/roslin/main/INSTALL.LOG`,
and a copy of the partition table from before it began is in the same directory.
