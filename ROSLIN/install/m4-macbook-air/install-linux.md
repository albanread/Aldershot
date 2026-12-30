# Installing Linux on the M4 MacBook Air over ssh

[Home](../../../README.md) · [Download](../../../README.md#download) · [Machines](../../hardware/README.md) · [Applications](../../applications/README.md) · [Books](../../ROSLINLANG/README.md) · [Documents](../../README.md) · [What is new](../../whats-new.md) · [Licences](../../../LICENSES/README.md)

*Part 1 of 2. [Contents](README.md). Next: [Installing ROSLIN](install-roslin.md).*

**Back up your own files first.** These steps change the partitions of the Mac's
disc, and a mistake could lose everything on it.

## Introduction

This page installs Gravity Linux on the Air. We use its smallest desktop,
**Sway**, because Linux is needed here only to start the Mac, to install ROSLIN
and to update it.

At the end of this page you will be able to log in to Linux on the Air from
your installation computer. Everything on the next page depends on that.

Four things have to be done at the Air itself. They are turning on Remote Login,
the installer's own window, the last step in Recovery, and five short commands
to turn on ssh in Linux. The rest is done from the installation computer.

In the commands below, replace `NAME` with your user name on the Air and
`ADDRESS` with its address. Commands marked **(installation computer)** are
typed there. Commands marked **(Air, over ssh)** are typed in the ssh session.

---

## 1. Logging in to macOS over ssh

### 1.1 Turning on Remote Login

On the Air, open System Settings, choose General, then Sharing, and turn on
**Remote Login**. The panel shows the command to use, for example
`ssh NAME@192.0.2.20`. The last part is the Air's address.

### 1.2 Making a key

An ssh key saves typing a password each time, and ROSLIN will accept nothing
else. If you do not have one, make it now **(installation computer)**:

```sh
ssh-keygen -t ed25519
```

Press Return to accept the file name. This makes two files in `~/.ssh`. The
file `id_ed25519` is private and must never be copied to anyone. The file
`id_ed25519.pub` is the public key, which you give to other machines.

### 1.3 Copying the key and logging in

**(installation computer)**

```sh
ssh-copy-id NAME@ADDRESS
ssh NAME@ADDRESS
```

The first command asks for your password on the Air. The second should then log
you in without it. If it still asks, check that your home directory and `.ssh`
on the Air cannot be written to by other users:

```sh
chmod go-w ~ && chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys
```

### 1.4 Checking the Mac

These commands only read. **(Air, over ssh)**

```sh
sw_vers
sysctl -n hw.model
plutil -p /System/Volumes/iSCPreboot/SFR/current/SystemVersion.plist
diskutil list internal
fdesetup status
```

| Command | What you want to see |
| --- | --- |
| `sw_vers` | ProductVersion 26.5 or later |
| `sysctl` | `Mac16,13` for the 15-inch model, `Mac16,12` for the 13-inch |
| `plutil` | ProductVersion 26.6.2 or later, which is the system firmware |
| `diskutil` | one APFS container of macOS's, and no Linux partitions |
| `fdesetup` | FileVault was off on our Mac when we installed |

If either version is too old, update macOS first.

---

## 2. Deciding how much disc to give

Gravity's installer makes macOS smaller and gives the space to Linux. The next
page then takes ROSLIN's space from Linux.

| Part | Size |
| --- | --- |
| Gravity Linux with Sway, with room to work | 30 GB |
| ROSLIN's system | 12 GB |
| ROSLIN's Home | 64 GB, or as you choose |

We suggest giving Linux 120 GB. If your disc is small, 65 GB is enough with a
Home of 16 GB. Two points are worth knowing before you choose:

- macOS cannot take the space back later without removing Linux.
- Keep macOS. It supplies firmware updates and Apple's recovery system. Leave
  it at least 50 GB in total, and check that it has some space free after that.

To see how much space is free **(Air, over ssh)**:

```sh
df -h /
```

---

## 3. Fetching the installer

Gravity gives one command that fetches its installer and starts it. We prefer
to fetch the script, read it, and then run it. **(Air, over ssh)**

```sh
curl -fsSL https://install.gravitylinux.org -o gravity-install.sh
less gravity-install.sh
sh gravity-install.sh --update
```

With `--update` the script installs **Gravity Installer** in Applications but
does not start it. It checks the checksum of what it downloads. The version we
used was 0.1.8.

Now open it on the Air's own screen. You can do that from the ssh session, if
you are logged in at the Air with the same name:

```sh
open -a "Gravity Installer"
```

---

## 4. Running the installer

The installer has a window, so this part is done **at the Air**. Connect the
power supply first.

1. Choose **Gravity Linux 44 Sway**. The list also has KDE and GNOME, which are
   larger. ROSLIN does not use them.
2. Set the size that you decided on in section 2.
3. If the installer says that your Mac is not yet supported, look for *Allow
   unsupported Macs* in its developer options. Both sizes of M4 MacBook Air
   were described as untested in its list when we wrote this.
4. Choose a user name and password for Linux, and make a note of them.
5. Read the review page. It must show macOS being made smaller, and not erased.
   Then go on, and give your macOS password when it asks.

The installer downloads Apple's restore image and Linux, and then changes the
partitions. On our Mac making macOS smaller took about four minutes and writing
Linux about ten, after the downloads.

---

## 5. Finishing in Recovery

An Apple silicon Mac starts another system only when its owner has allowed it
at the Mac itself, in Recovery. This cannot be done over ssh. The Air is not on
the network from now until Linux starts, so your ssh session will end.

The installer shows what to do. Follow its words if they differ from these:

1. Shut the Air down completely, and wait until the screen has been dark for
   some seconds.
2. Press the power button and **keep it pressed**, until the screen says that it
   is loading the startup options. The power button is the Touch ID button.
3. Choose **Gravity Linux**.
4. Give the name and password of the Mac's administrator when asked, and
   confirm.

The Air then restarts, shows a menu of systems for a few seconds and starts
Gravity Linux.

To start macOS instead, at any time, hold the power button in the same way and
choose it.

---

## 6. Turning on ssh in Linux

Log in at the Air with the name and password you chose for Linux. Sway shows an
almost empty screen, which is normal. It is a desktop worked from the keyboard,
and you need only a few keys:

| Keys | What they do |
| --- | --- |
| Command-Return | opens a terminal |
| Command-Shift-Q | closes the window |
| fn with F1 or F2 | makes the screen darker or brighter |

The screen may be very dim at first, so try **fn-F2**.

**Take care with the Touch ID button.** It is the power button, beside F12, and
in Gravity Linux one short press turns the Mac off without asking. Section 8.1
changes this.

If the Air is not on your network yet, connect it to your Wi-Fi with this
command, which asks for the network's password:

```sh
nmcli --ask device wifi connect "NETWORK"
```

There is no way to paste text from another computer yet, so type these five
commands in the terminal. **(at the Air)**

```sh
sudo systemctl enable --now sshd
systemctl is-active sshd
ip -4 a
whoami
hostname
```

- The first starts the ssh server, now and at each start. Gravity Linux does not
  do so by itself. If it says that there is no such unit, type
  `sudo dnf install openssh-server` and try again.
- The second should say `active`.
- The third shows the Air's addresses. Yours is the one after `inet` for
  `wlan0`, for example `192.0.2.34`. Ignore `127.0.0.1`.
- The fourth shows your user name in Linux.

**Write down the address.** It is usually different from the one the Air had
under macOS, although it is the same computer. We lost some time by logging in
to the wrong one.

---

## 7. Logging in from the installation computer

From now on you can work at the installation computer again.

**(installation computer)**

```sh
ssh-copy-id NAME@ADDRESS
ssh NAME@ADDRESS
```

Use the name and address from section 6. Answer `yes` when ssh asks whether to
trust the machine.

It is worth giving the Air a short name. Add this to the file `~/.ssh/config`
on the installation computer:

```
Host m4air
    HostName ADDRESS
    User NAME
```

After that `ssh m4air` is enough, and the next page uses that name.

### If it does not work

| What you see | What to do |
| --- | --- |
| `Connection refused` | the ssh server is not running. Repeat the first command of section 6 |
| `No route to host`, or nothing at all | the address is wrong, or the two computers are on different networks. Look at `ip -4 a` on the Air again |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | the Air has the address it had under macOS, and Linux has another host key. Type `ssh-keygen -R ADDRESS`, and log in again |
| The password is refused | set it again at the Air with `passwd` |
| The password is right but is never asked for | allow passwords, as shown below, copy the key, and then remove the file again |
| The key is copied but a password is still asked for | at the Air, type `restorecon -R ~/.ssh` |

To allow passwords **(at the Air)**:

```sh
echo "PasswordAuthentication yes" | sudo tee /etc/ssh/sshd_config.d/00-pw.conf
sudo systemctl restart sshd
```

---

## 8. Two changes worth making

### 8.1 The power button

This stops a short press of the Touch ID button from turning the Mac off. A
long press still does. **(Air, over ssh)**

```sh
sudo mkdir -p /etc/systemd/logind.conf.d
printf '[Login]\nHandlePowerKey=ignore\nHandlePowerKeyLongPress=poweroff\n' |
    sudo tee /etc/systemd/logind.conf.d/50-power-key.conf
sudo systemctl kill -s HUP systemd-logind
```

### 8.2 The keyboard light

It is off at first, and the Air has no key for it. This sets it to half:

```sh
sudo brightnessctl -d kbd_backlight set 50%
```

---

You now have Linux on the Air, and you can log in to it from your installation
computer. Go on to [Installing ROSLIN](install-roslin.md).
