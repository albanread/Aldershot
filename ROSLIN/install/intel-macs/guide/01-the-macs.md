# 1. The Macs

ROSLIN supports three Macs, and only these three. Each has a kernel of its own
on the disc, built for its parts, and its own entries in the menu at the start.
The installer checks which Mac it is on, by the name the Mac gives itself
(Apple's *model identifier*), and refuses any other.

| Mac | Model identifier | Years | Apple's names for it |
|---|---|---|---|
| 16-inch MacBook Pro | `MacBookPro16,1` | late 2019 to 2021 | MacBook Pro (16-inch, 2019) |
| Mac mini | `Macmini8,1` | late 2018 to 2023 | Mac mini (2018) |
| Mac Pro | `MacPro6,1` | late 2013 to 2019 | Mac Pro (Late 2013) |

To find your Mac's model identifier in macOS, hold **Option** and choose
**System Information** from the Apple menu. It is under *Hardware Overview*.

In the tables below:

- **Tried** means we have used it with ROSLIN on our own Mac of that model;
- **Should work** means the drivers are there and the part is the same kind,
  but we have not tried it;
- **Not yet** means it does not work, or ROSLIN does not use it yet.

Our three Macs:

- a MacBook Pro with the 8-core Core i9-9980HK and the Radeon Pro 5300M;
- a Mac mini with the 6-core Core i7-8700B and the 10 Gb Ethernet;
- a Mac Pro with the 10-core Xeon E5-2690 v2 and two FirePro D500s.

---

## 1.1 The 16-inch MacBook Pro (2019), MacBookPro16,1

| Part | What it is, and ROSLIN's driver | State |
|---|---|---|
| Processor | Intel Core i7 or i9, 6 or 8 cores (Coffee Lake) | Tried: the i9-9980HK. The other processors should work |
| Graphics | Intel UHD Graphics 630, and an AMD Radeon Pro: amdgpu with the GPU presenter, or i915 for the Intel GPU. !GPU chooses which one ROSLIN starts on | Tried: the 5300M and the Intel GPU. Should work: the 5500M. Not yet: the 5600M, whose firmware is not on the disc |
| Built-in screen | 3072 x 1920, drawn at twice the size | Tried |
| External screens | through the Thunderbolt ports | Not tried |
| Wired network | none built in: a USB-C Ethernet adapter (ASIX AX88179, Realtek RTL8152, or one that follows the CDC standard) | Tried: an AX88179A adapter |
| Wi-Fi | Broadcom BCM4364 (brcmfmac), with four files of Apple's firmware ([chapter 5](05-wifi-firmware.md)) | Tried |
| Bluetooth | Broadcom BCM4364 | Not yet. ROSLIN can use some game controllers over Bluetooth, but not yet tried on this Mac |
| Storage | the T2's NVMe SSD | Tried |
| Sound | the speakers and the headphone socket, through the T2 | Tried. It is off until you turn it on in !Appearance's Sound section. The headphone socket is not chosen by itself when something is plugged in |
| Keyboard and trackpad | through the T2 (apple-bce). The Touch Bar shows the keys F1 to F12 | Tried. The keyboard is read as a UK one until you choose another layout |
| Camera | the FaceTime HD camera | Not yet: it is found, but no program uses it |
| Battery and lights | !Battery shows the charge. Fn-F1 and Fn-F2 set the screen's brightness, Fn-F5 and Fn-F6 the keyboard's light | Tried |
| Lid | shutting it turns the screen and keyboard lights off | Tried. The Mac does not sleep: it keeps running |
| Sleep and hibernation | | Not yet |
| Temperature | the fans driven by ROSLIN, the processor held to 78 °C | Tried |
| Thunderbolt and USB | four Thunderbolt 3 ports | USB discs and keyboards tried. Thunderbolt devices not tried |

---

## 1.2 The Mac mini (2018), Macmini8,1

| Part | What it is, and ROSLIN's driver | State |
|---|---|---|
| Processor | Intel Core i3, i5 or i7 (Coffee Lake), 4 or 6 cores | Tried: the i7-8700B. The others should work |
| Graphics | Intel UHD Graphics 630 (i915), with the GPU presenter | Tried |
| Screens | HDMI 2.0, and the four Thunderbolt 3 ports | Tried: a 4K screen on HDMI. Not tried: screens on Thunderbolt |
| Wired network | 1 Gb: Broadcom BCM57766 (tg3). 10 Gb, an option: Aquantia AQC107 (atlantic) | Tried: the 10 Gb. Should work: the 1 Gb |
| Wi-Fi | Broadcom BCM4364 (brcmfmac), with four files of Apple's firmware ([chapter 5](05-wifi-firmware.md)) | The radio starts and lists the networks. Joining one is not yet tried on the mini |
| Bluetooth | Broadcom | Not yet |
| Storage | the T2's NVMe SSD | Tried |
| Sound | HDMI | Should work, but not tried. Not yet: the speaker and the headphone socket, which are behind the T2 |
| Keyboard and mouse | any USB or Apple keyboard and mouse plugged in | Tried |
| Sleep | | Not yet |
| Temperature | the fan driven by ROSLIN, the processor held to 78 °C | Tried |
| USB | two USB-A ports and the Thunderbolt ports | USB discs and keyboards tried. Thunderbolt devices not tried |

---

## 1.3 The Mac Pro (2013), MacPro6,1

| Part | What it is, and ROSLIN's driver | State |
|---|---|---|
| Processor | Intel Xeon E5 v2 (Ivy Bridge), 4 to 12 cores | Tried: the 10-core E5-2690 v2. The others should work |
| Graphics | two AMD FirePro cards: D300, D500 or D700 (amdgpu). ROSLIN draws with one of them, and the other sleeps. !GPU chooses between the GPU presenter and wimpd drawing the screen itself | Tried: two D500s. Should work: the D300 and the D700, whose firmware is on the disc |
| Screens | HDMI 1.4, and the six Thunderbolt 2 ports | Tried: a 4K screen on HDMI, at 30 Hz, the most HDMI 1.4 gives. Not tried: screens on Thunderbolt |
| Wired network | two Broadcom BCM57762 ports, 1 Gb (tg3) | Tried |
| Wi-Fi | Broadcom BCM4360, through Broadcom's wl, which is not free software. Needs no firmware from macOS | Tried |
| Bluetooth | Apple's, on USB | Not yet |
| Storage | the Apple SSD, SATA (AHCI) | Tried |
| Sound | HDMI, and the headphone socket | Tried: HDMI. Should work: the headphone socket. HDMI is chosen when the screen takes sound, else the socket |
| Keyboard and mouse | any USB or Apple keyboard and mouse | Tried |
| Sleep | | Not yet |
| Temperature | the fan, and the cards' clocks, controlled by ROSLIN | Tried |
| USB | four USB 3 ports | Tried |

Programs that need AVX2, an instruction set the Xeon E5 v2 has not got, do not
run on the Mac Pro. Every program on the disc runs. Some compilers that you
add later may not.

---

## 1.4 Every Mac

- **Not supported:** any Mac not listed above. That includes the other
  MacBook Pros of 2019 (the 13-inch and the 15-inch), the 2019 Mac Pro, the
  iMacs, and every Mac with Apple's own processor. ROSLIN for the M4 MacBook
  Air is a different release, with [its own book](../../m4-macbook-air/README.md).
- **A firmware password**, if one is set, must be typed when you hold Option at
  the start.
- **FileVault** on macOS does not stop ROSLIN starting from the SSD. It can stop
  ROSLIN reading the Wi-Fi firmware from macOS ([chapter 5](05-wifi-firmware.md)).

Next: [2. The disc](02-the-disc.md).
