# 3. Starting from the SSD

## 3.1 The keys at the start

Several steps below hold a key while the Mac starts. On Apple's keyboard they are
**Option (⌥)** and **Command (⌘)**. On a PC keyboard, Option is **Alt** and
Command is the **Windows** key. Hold the key from the moment you press the power
button. If holding it does nothing, use a keyboard on a cable: some wireless
keyboards are not ready in time.

## 3.2 The MacBook Pro and the mini: Startup Security

The 2019 MacBook Pro and the 2018 mini have Apple's T2 chip, which decides what
the Mac may start. As they leave the factory they start only macOS, and only
from their own disc. You change that once, from macOS Recovery, with **Startup
Security Utility**. The Mac Pro (2013) has no T2: skip to section 3.4.

Do this while macOS is still on the Mac: the utility asks for a macOS
administrator's name and password.

1. Switch the Mac off. Switch it on and at once hold **Command and R** until the
   Apple logo or a spinning globe appears.
2. Choose your user, and type its password if Recovery asks.
3. From the **Utilities** menu choose **Startup Security Utility**, and type an
   administrator's name and password when it asks.
4. Under **Secure Boot**, choose **No Security**.
5. Under **Allowed Boot Media**, choose **Allow booting from external or
   removable media**.
6. Quit the utility, and choose **Restart** from the Apple menu.

**Why No Security.** At *Full Security* and *Medium Security* the Mac starts
only what Apple or Microsoft has signed. ROSLIN's loader is signed by neither, so
the Mac refuses it at either of them.

**What it means for safety.** With No Security, the Mac starts any operating
system on any disc, not only macOS. Someone with your Mac in their hands could
start something of their own on it. Nothing else changes:

- macOS still asks for your password;
- FileVault still keeps macOS's files encrypted;
- Find My and Activation Lock still work.

If you run ROSLIN from the SSD, keep the SSD as safe as you keep the Mac: your
Home is on it, and it is not encrypted unless you protect it with a hardware
key (!HardKey).

**Putting it back** is in [chapter 6](06-updating-and-going-back.md), for when
the Mac is to run only macOS again.

## 3.3 Before the first start: FileVault

On the MacBook Pro and the mini, the first start takes the Wi-Fi firmware from
macOS. If **FileVault** is on, ROSLIN may not be able to read it. Then the Mac has
no Wi-Fi in ROSLIN until you give it the files, and the MacBook Pro has no
Ethernet port of its own. So, if FileVault is on (System Settings, Privacy &
Security, FileVault), do one of these first:

- make the `ROSLIN-Firmware` stick, from this Mac's own macOS, as
  [chapter 5](05-wifi-firmware.md) section 5.2 says, and have it plugged in at
  the first start; or
- have a cable to your network ready: on the MacBook Pro, a USB-C Ethernet
  adapter.

## 3.4 Starting

1. Plug the SSD in. On the MacBook Pro, plug in the charger too.
2. Switch the Mac on and at once hold **Option**. On a PC keyboard this is **Alt**, not the Windows key.
3. The Mac shows its discs. Choose **EFI Boot**, the yellow disc, and press
   Return. If a firmware password is set, type it first.
4. ROSLIN's menu lists the entries of all three Macs, each named after its Mac.
   Choose **your own Mac's** first entry and press Return. The menu waits until
   you choose. The other entries are for when the first does not show a picture:

| Mac | Its entries |
|---|---|
| MacBook Pro 16 (2019) | ROSLIN (the Radeon); ROSLIN on the Intel GPU; no GPU driver |
| Mac mini (2018) | ROSLIN; no GPU driver |
| Mac Pro (2013) | ROSLIN (the GPU presenter); without the presenter; no GPU driver |

The desktop appears after about half a minute: a backdrop, and the icon bar
with Home and System on the left.

## 3.5 The first start

The first time ROSLIN starts from the SSD, it does two things by itself:

- **It makes Home fill the SSD.** In the image Home is about 1 GB. ROSLIN
  grows it to the rest of the disc. This takes a few seconds, longer on a large
  SSD.
- **It takes the Wi-Fi firmware from macOS**, on the MacBook Pro and the mini.
  macOS keeps the four files the radio needs. ROSLIN reads the Mac's own disc,
  without changing it, and copies them into Home. Without them the Wi-Fi does
  not start ([chapter 5](05-wifi-firmware.md)).

The control shell, a way in over the network, stays off, even if you put a key
on the SSD for it, until you turn it on ([chapter 7](07-control-shell.md)).

Nothing on the Mac's own disc is changed while you run ROSLIN from the SSD.

## 3.6 Joining a network

- **A cable:** plug it in. ROSLIN asks the network for an address by itself.
- **Wi-Fi:** click !Network on the icon bar, then its gear, and choose the
  network. Type its passphrase. If you tick *Remember the password*, ROSLIN
  asks for a passphrase for your keyring the first time, and keeps the
  network's passphrase there. On the mini, joining a Wi-Fi network is not yet
  proved: keep a cable to hand.

## 3.7 Switching off

Choose **Shut down and power off** in the menu of the Task Manager (the icon at
the right of the icon bar). Pressing Ctrl-Alt-Delete (on Apple's keyboard,
Control-Option-Delete) does the same at once. Unplug the SSD only when the Mac is
off. With the SSD unplugged, the Mac starts macOS as it always did.

Next: [4. Installing on the Mac's disc](04-installing.md), or just use ROSLIN
from the SSD.
