# 4. Installing on the Mac's disc

**Installing erases the Mac's own disc, the whole of it:** macOS, its Recovery,
and every file on it. ROSLIN then has the disc to itself. There is no way to
install ROSLIN beside macOS on the same disc.

## 4.1 Before you install

- **If you want to keep macOS, do not install.** Run ROSLIN from the SSD
  instead ([chapter 3](03-starting.md)): the Mac's disc is then not touched,
  and the Mac starts macOS whenever the SSD is not plugged in.
- **Make a backup.** Time Machine to another disc is simplest. Check that you
  can see your files in it before you go on. You can put macOS back from the
  internet later ([chapter 6](06-updating-and-going-back.md)), but nobody can
  put back files that were in no backup.
- **Start ROSLIN from the SSD once first**, on this Mac. That start takes the
  Wi-Fi firmware from macOS. The installer carries it to the new disc, and will
  not erase the only macOS that has it until it has a copy
  ([chapter 5](05-wifi-firmware.md)).
- **Turn the control shell on first**, with your ssh key, if you want it on the
  new disc: the installer carries the key, and the shell is on there too. If it is
  off when you install, it is off on the new disc
  ([chapter 7](07-control-shell.md)).
- **Leave Startup Security as it is**, on the MacBook Pro and the mini: *No
  Security*, with booting from external media allowed. Once macOS is erased
  there is no macOS administrator to change the settings with, and the SSD is
  your way in if the Mac's disc ever fails to start.
- **Charge the MacBook Pro, and keep it plugged in** while it installs.

## 4.2 The installer, step by step

Open **Apps** in System, then **!Install**. It takes eight steps. Each of the
first six has **Back**, **Cancel** and **Next**, or at step 6 **Install**.
Nothing is written to the Mac's disc until you have typed `ERASE` at step 6.

The pictures are from our tests, with a made-up disc of 1 TB and a few
applications. Your Mac's names and sizes will be its own.

**1. This Mac.** The installer names your Mac, and checks that you chose its own
entry at the start. If you chose another Mac's entry, it says which to choose,
and offers no Next. Choose your keyboard's layout here too: the new disc asks
for nothing in its first start, so this is where it learns it.

![Step 1, This Mac](../pictures/install-1-this-mac.jpg)

**2. Firmware.** The four files of Apple's firmware that the Wi-Fi needs, on
the MacBook Pro and the mini. If one is missing, it says which, and offers
**Take them from macOS**, which also looks on a `ROSLIN-Firmware` stick:

![Step 2, with one file missing](../pictures/install-2-firmware-missing.jpg)

Once all four are there, the new disc has Wi-Fi from its first start:

![Step 2, the files taken from macOS](../pictures/install-2-firmware-taken.jpg)

The Mac Pro needs no files: its driver carries its own.

**3. Software.** Everything on the disc, in groups, each to tick. When you tick
an item, what it needs is ticked too. When you untick one, what needs it is
unticked too. The first group is your own Mac's: !GPU, which chooses the
graphics processor, and on the MacBook Pro !Battery. What you leave out is not
put on the Mac. You can add it only by installing again, which erases Home.

![Step 3, Software](../pictures/install-3-software.jpg)

**4. The disc.** A dry run. The installer finds the Mac's own disc, says what it
holds now (all of which will be lost), and makes every check without writing
anything. Its log ends with the command it would run. You need not type it:
the next steps do it.

![Step 4, the dry run](../pictures/install-4-disc.jpg)

**5. Your Home.** If you have a hardware key (a FIDO2 security key), you can
protect Home with it: Home is then encrypted, and every start asks for the key's
PIN and a touch. Or choose a plain Home, which you can protect later with
!HardKey.

![Step 5, Home](../pictures/install-5-home.jpg)

**6. Erase.** The disc is shown again. Type `ERASE`, in capitals, and **Install**
is offered.

![Step 6, Erase](../pictures/install-6-erase.jpg)

**7. Installing.** The Mac's disc is erased and written:

- the partition table;
- the EFI partition;
- the system;
- Home.

Then everything is read back. It takes a few minutes. There are no buttons: an
install cannot be stopped safely once it has begun. Do not unplug the SSD.

![Step 7, Installing](../pictures/install-7-installing.jpg)

**8. Done.** It says whether everything read back as it was written. Choose
**Power off**, unplug the SSD, and switch the Mac on: it starts ROSLIN from its
own disc. **Show the log** and **Later** are there too.

![Step 8, Done](../pictures/install-8-done.jpg)

If the installer refuses at any step, it says why in its own words, and nothing
has been written:

![A refusal](../pictures/install-refused.jpg)

## 4.3 After installing

- **Keep the SSD** as it is, to start the Mac from if its own disc ever does
  not start. On it, you can also still reach the files you made while you ran
  ROSLIN from it.
- **Your Home** on the Mac's disc is new. Nothing from the SSD's Home comes with
  it, but for the Wi-Fi firmware and the control shell's key, if you had
  turned the shell on. To bring your own
  files across, start the Mac from its own disc and plug the SSD in: its Home
  should appear among the discs, to copy from in the Filer (we have not yet tried
  this). Or copy them first, while you run from the SSD, to a USB stick.
- **There is no macOS Recovery** on the Mac's disc any more. Recovery from the
  internet is still there: hold **Option, Command and R** at the start.

Next: [5. Wi-Fi firmware](05-wifi-firmware.md).
