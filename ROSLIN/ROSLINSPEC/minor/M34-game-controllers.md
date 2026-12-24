# M34 Game controllers

A game controller plugged in by USB, or connected by Bluetooth, works in every program: as keys where a program knows only keys, and as sticks and buttons where a program asks for them. wimpd reads the controllers, one library gives them to programs, and a service of ROSLIN's own connects the ones with no cable.

## 1. Purpose

The sources are:

| Path | Content |
|---|---|
| `wimpd/pad_map.h` | What a controller's events mean: the kinds, the table for generic ones, the dead zones |
| `wimpd/pad_models.h` | The controllers known by name (section 10) |
| `wimpd/pads.h`, `pads.cpp` | wimpd's part: up to four controllers, their state, who is using them, rumble |
| `wimpd/pad_battery.h` | Reads a controller's battery without waiting for the controller |
| `wimpd/display_gamepad.h` | A controller as keys, for a program that knows only keys |
| `proto/pads_proto.h` | What wimpd and a program say to each other |
| `libriscos/gamepad.c`, `riscos_gamepad.h` | The calls, the `Gamepad_` SWIs, `Joystick_Read` and ADVAL |
| `btd/` | roslin-btd, the Bluetooth service |
| `apps/controllers/` | !Controllers: what is connected, a test of it, setting one up, pairing |

- A **slot** is a controller's number, 0 to 3. The first controller has slot 0.
- **South, east, west and north** are the four buttons under the right thumb by their place, since their letters differ from one maker to another.
- A program **has the controllers** while it is reading them.

## 2. Context

No program but wimpd may open `/dev/input` (docs/PRIVILEGE.md, P12). wimpd therefore reads the controllers, as it reads the keyboards, and roslin-init's porter opens them for it.

```mermaid
flowchart LR
    U[a controller on USB] --> K[the kernel's driver]
    B[a controller on Bluetooth] --> T[roslin-btd]
    T -->|"hidp or uhid"| K
    K -->|evdev| W[wimpd]
    W -->|"keys"| P[a program that knows only keys]
    W -->|"state, in shared memory"| G[a program that asks]
    G -->|"rumble"| W
    C["!Controllers"] -->|"scan, pair, forget"| T
```

The state is not in the mirror, because a game in !GamePane, a program in a Task window and a BASIC program are not tasks. wimpd listens on a socket of its own, named in `ROSLIN_PADS`. A program that connects is sent a read-only descriptor of the state and reads it with no further request. A slot that wimpd is in the middle of writing is waited for, at most 20 ms, and then reads as not connected. A wimpd that is stuck costs a program half a second at its start, once.

## 3. Behaviour

1. A controller gets the first free slot when it comes. One that comes back gets the slot it had, if that is free.
2. When it goes, its slot at once reads as not connected, with nothing held. A key it held as a key is let go.
3. A stick reads -32767 to 32767 each way, right and up positive, and a trigger 0 to 32767. A stick's dead zone is round: within 15 per cent of the middle it reads 0, and from there to its edge it runs over the whole range, so that nothing jumps.
4. What the buttons are is found in this order: the user's own set-up of that controller, the kernel's gamepad rules for the drivers that keep them (with Xbox's west and north changed over, as that driver has them), the table in `pad_map.h`, then the common order of generic pads.
5. A program that has the controllers has them alone: the controllers type no keys meanwhile. It has them from its first read until three seconds after its last one, so a program that has stopped, or whose window is closed, leaves the desktop its keys.
6. While the screen is locked every slot reads as connected with nothing held, and no program can have the controllers.
7. A button pressed or a stick moved is input: the screen does not blank while a game is played with a controller.
8. Rumble has a strength for each motor and a time of at most five seconds. It is stopped when the program that asked for it leaves.
9. `Joystick_Read` answers from the slot of the joystick's number, and ADVAL 0 to 4 from slots 0 and 1, as RISC OS's Joystick module and the BBC's analogue port do (PRM 5a-637 to 5a-652). The two calibrating SWIs change nothing, for a controller calibrates itself, but between them reading gives an error, as on RISC OS. OS_Byte 16, 17 and 188 to 190 are answered too.
10. A 26-bit or 32-bit ARM program gets the same answers as a native one: runarm26 and runarm32 pass the SWIs to libriscos.
11. `gamepad_event()`, the SWI `Gamepad_Event`, tells a program once of each controller that has come or gone since it last asked. libriscos finds this from the `arrival` numbers in the shared state, so wimpd sends nothing.
12. A battery is read when a controller comes, two seconds later and each half minute, when an event of the controller's arrives. A driver that does not know it yet says `Unknown`, which is -1 to a program. A thread reads it (`wimpd/pad_battery.h`): for a controller with no maker's driver, reading makes the kernel ask the controller and wait for up to five seconds, and the desktop does not wait for a device.

The SWIs are chunk &C04C0. It was &C0440 while this was written, which is BOX's Keyring's, and no release had that.

## 4. Bluetooth

`docs/NETWORK.md` 10 judged that BlueZ should be used, since pairing would be months of work. That was wrong about where the work is: the kernel itself does the pairing, for the older kind of Bluetooth (Secure Simple Pairing, in the radio) and for Low Energy (the Security Manager, in the kernel), and a program directs it over the kernel's management socket. What is left is to find the devices, keep the keys, and carry the controller's reports. roslin-btd does that, with no BlueZ and no D-Bus:

- **Classic Bluetooth** (PlayStation, Nintendo Switch Pro, the first Xbox One S pads): it asks the controller for its report descriptor by SDP, opens the two HID channels and gives them to the kernel (`hidp`), whose own driver for that controller takes over.
- **Low Energy** (Xbox pads with today's firmware, many small makers'): it reads the descriptor by GATT, asks to be told of each report, and makes the device with `uhid`.
- A controller that was paired connects again by itself: a classic one calls the machine, and a Low Energy one is looked for while it is not connected.
- The kernel tells New Settings to every program but the one whose command changed them, so roslin-btd learns that the radio is on from the answer to its own command. When it starts it first takes away the devices that the kernel was told of by an earlier one, because the kernel refuses to add a classic one twice, and then gives no answer.
- The list of what is in range holds 64. When it is full, the least likely to be a controller goes, the longest unheard first; one that says it is a controller is always listed.
- **Nothing that is paired here can type or point.** Some controllers are a keyboard or a mouse too, and so may be a thing that only says it is a controller. roslin-btd marks every input that is no controller's, and every key of a keyboard, touch of a screen and relative axis wherever it is, as constant in the description that it gives the kernel, which then passes over it; the reports keep their lengths, which the makers' drivers need. No question is asked, because no controller in section 10 needs its keyboard for a game, and a yes would let the thing reach SysRq, which is below the desktop. A PlayStation pad's touch pad is still a pointer: the kernel's own driver makes it, not the description.
- A name from the air is at most 60 bytes of valid UTF-8, with nothing in it that turns the direction of writing or ends a line.
- A controller is kept only with the key that its pairing made. With no key the kernel would pair afresh, asking nobody, with whatever uses that address. If the kernel has a key that roslin-btd was never told of, it is taken away and the pairing done again; a controller kept by an earlier version with no key is dropped, and is to be paired again. A Low Energy link is used only when the kernel says it is encrypted with the pairing's key.
- A Low Energy controller that connects and then does not answer for 30 seconds has its link ended, and is looked for again.
- The kernel answers a cancelled pairing after the next has been asked for. An answer counts only for the address it names.
- The keys are in `/home/.roslin/bluetooth`, mode 0600, the service's own. They never leave it.

Its parts are `bt_parse.h` (what a device says: its advertisement, SDP, a HID descriptor), `bt_gatt.h` (the Low Energy client), `bt_core.h` (what it does, with every system call behind one interface), `bt_handles.h` (its numbers for channels and devices) and `btd.cpp` (the system calls). All but the last have nothing of Linux in them, so `tests/btdtest.cpp` runs them on any computer against a made-up kernel and made-up controllers.

It runs as a user of its own, `bt`, with the two capabilities the kernel asks for: `CAP_NET_ADMIN` for the management socket and `hidp`, and `CAP_NET_BIND_SERVICE` to listen on the HID channels. Only the desktop's user may give it requests.

## 5. Requirements

| ID | Requirement | From |
|---|---|---|
| M34-R01 | wimpd shall be the only program that opens a controller. | HLD-R22 |
| M34-R02 | No program shall see a controller's buttons while the screen is locked. | HLD-R33 |
| M34-R03 | A controller that goes in the middle of a game shall leave nothing held down. | HLD-R04 |
| M34-R04 | A program that knows only keys shall work with a controller unchanged. | HLD-R04 |
| M34-R05 | A program that reads the controllers shall get no keys made from them. | HLD-R04 |
| M34-R06 | A program shall be able to do no more to wimpd through the controllers' socket than rumble a controller. | HLD-R22 |
| M34-R07 | roslin-btd shall pair with a device only when the user asks for that device. | HLD-R33 |
| M34-R08 | roslin-btd shall accept a connection only from a device that has been paired. | HLD-R33 |
| M34-R09 | A device paired by Bluetooth whose own description does not say that it is a controller shall be unpaired again. | HLD-R33 |
| M34-R10 | !Controllers shall read the controllers only while its window is open. | HLD-R04 |
| M34-R11 | A set-up made in !Controllers shall be used at once, and at every later start, for every controller of that make. | HLD-R04 |

## 6. !Controllers

!Controllers (`apps/controllers/controllers.cpp`, task name `Controllers`) is a Declaritive program in Settings. It opens no device: the controllers are wimpd's, read by the calls any program uses, and the radio is roslin-btd's.

1. The left of its window has the controllers that are connected, with how each is connected and its battery, and a picture of the chosen one that follows its buttons and sticks 25 times a second. Below it are the names of the buttons held. A button pressed on another controller chooses that one, so that two players find out whose is whose.
2. Shake it runs the motors at 70 per cent for half a second.
3. Set up asks for the buttons one after another, twenty-one of them, with the one to press shown green in a picture. It takes what the kernel calls the thing that moved (`gamepad_raw`). A step ends when all has been still for a third of a second, because a trigger may be a button and an axis at once; the axis is kept. A thing that is used already is not taken again, and It has none goes on without one. Save writes a line in `Choices/Controllers` for the controller's maker and product, and wimpd reads the file again.
4. The right has Bluetooth, asked over roslin-btd's socket twice a second (`proto/btd_proto.h`): the radio's switch, the controllers that are known and those in range, Look, Pair and Forget. A device that does not say that it is a controller is listed only when every device is asked for.
5. The window is told why a pairing came to nothing in roslin-btd's words, which are written for the user.
6. When the window shuts, it stops reading the controllers and looking for them.

Its suite, `tests/controllerstest.cpp`, has wimpd's own hub and roslin-btd's own logic in it, with made-up controllers and a made-up radio.

## 7. The languages

Every language reaches the controllers through the calls of `riscos_gamepad.h` or the `Gamepad_` SWIs over them. BBC BASIC has `SYS` and ADVAL, through two modules in `apps/basic/swi_bridge.c`: Gamepad, and Joystick, which answers OS_Byte 16, 17 and 128 as the kernel passes them round. FasterBASIC has its own `JOYCOUNT`, `JOYAXIS` and `JOYBUTTON`, which `apps/langs/lh_gfx.c` answers for every run target. The others have a module each:

| Language | Module |
|---|---|
| Lua | `apps/lua/gamepad.lua` |
| Python | `apps/python3/gamepad.py`, over `decl_python.c` |
| Tcl | `apps/tcl/gamepad1.0` |
| BCPL, Modula-2 | `apps/langs/lib/bcpl/gamepad.bcl`, `apps/langs/lib/modula2/GamePad.def` |
| Forth | `apps/forth/lib/GamePad.fs` |
| Mojo | `apps/mojo/riscos/gamepad.mojo` |
| Lisp | the package `gamepad` in `apps/lisp/lisp/gamepane.lisp` |
| Dylan | `src/NewOpenDylan/lib/gamepad.dylan` |

Scheme, Smalltalk and Logo, which write their drawing on standard output and call no SWI, have none. Their programs get the keys a controller types. `tests/gamepadlangs.sh` runs the Lua, Python, Tcl and Lisp modules over made-up SWIs on the Mac.

## 8. Tests

| Suite | What it covers | Runs |
|---|---|---|
| `gamepadrules` | The rules that turn a kernel device's buttons and axes into a controller's, and a controller's into keys. | Anywhere |
| `padstest` | wimpd's hub, its socket, the library's calls and the SWIs, with made-up controllers given to the hub. | Anywhere |
| `btdtest` | roslin-btd's logic with a made-up kernel, and the made-up radio of `tests/vhcipad.h` on its own. | Anywhere |
| `controllerstest` | !Controllers, driven as a user drives it. | A desktop |
| `tests/gamepadlangs.sh` | The Lua, Python, Tcl and Lisp modules over made-up SWIs, and BBC BASIC with the real ones and wimpd's hub (`padstest --hold`). | The Mac |
| `gamepads` | The whole way, from the kernel's device to a program in each language. | A box |

The suite `gamepads` (`tests/gamepadstest.cpp`) has five parts. It makes no sound.

1. `usb` makes controllers of several makers with uinput and uhid. It reads every button and stick, shakes them, unplugs one with a button held, plugs it in again, and has twenty come and go at once. One controller has a battery and never answers when the kernel asks for it; wimpd must go on meanwhile.
2. `drivers` runs the makers' own drivers: hid-playstation with a PlayStation 5 and a 4, hid-nintendo with a Switch Pro, each by USB and by Bluetooth, and hid-microsoft with an Xbox Series by Bluetooth. uhid gives the driver what the controller would send, and answers what the driver asks: a PlayStation's calibration and address, with the check that they have in the air, and the Switch Pro's commands (`tests/realpads.h`, written from what the drivers read and write). Each button, both sticks, the triggers, the motors and the battery go the whole way. xpad is a USB driver and not a HID one, so uhid cannot reach it: `usb` has a controller with xpad's numbers.
3. `languages` holds a button and a stick, and runs a program in each language that says what it reads. Mojo is not among them, because its programs need the SDK.
4. `arm` runs a RISC OS program, `tests/arm32/pads.s`, under runarm32 and runarm26. It reads the joystick, half calibrates it, and calls OS_Byte 128 and `Gamepad_Read`. What it should print is reckoned from the PRM, for the farm's machines have no joystick.
5. `bluetooth` runs roslin-btd against the kernel's own Bluetooth, over a radio made with hci_vhci whose other end is the test. A classic controller and an LE one are found, paired, switched off with a button held, connected again by themselves, connected again after roslin-btd is started afresh, and forgotten.

The suite `ports-pad-games` (`tests/rosappstest_padgames.inc`) plays Hivebane, Reefhawk, Spindrift and Blightward with a controller plugged in by uinput, and no key.

The boxes' kernels need uinput, hidp, hci_vhci and the three makers' drivers for it (section 9).

A made-up controller shows that our own part is right, and that the maker's driver and our part agree. These need a real one:

1. That a controller sends what its driver expects, which its own firmware decides, and that xpad starts one: Xbox, PlayStation and Switch Pro, each by USB and by Bluetooth.
2. The strength of the shaking, and that it stops.
3. A real radio: its range, two controllers at once with a mouse, and the time to connect again after the machine has slept.
4. An Xbox controller by Bluetooth, whose LE pairing depends on the version of its own firmware.
5. The battery's figure against the controller's own light.

## 9. The kernel

The makers' drivers are built in, not modules, in the kernel of every machine (`rosgd/kernel/`, the fragments of macbookpro16, macmini2018, macpro, pc, m4 and rpi). A controller with no driver of its own is hid-generic's.

| Option | For |
|---|---|
| `JOYSTICK_XPAD`, with `_FF` and `_LEDS` | Xbox controllers, and those made like them, by USB |
| `HID_MICROSOFT` | Xbox controllers by Bluetooth |
| `HID_PLAYSTATION`, `HID_SONY` | PlayStation 5 and 4, and 3 |
| `HID_NINTENDO` | Switch Pro and Joy-Con |
| `HID_STEAM`, `HID_GOOGLE_STADIA_FF`, `HID_NVIDIA_SHIELD` | Those makers' own. Shield is not in the Raspberry Pi's kernel. |
| `HID_LOGITECH`, with `LOGITECH_FF` and `LOGIRUMBLEPAD2_FF` | Logitech's, on the machines whose fragment already asked for it |
| `HID_ACRUX`, `HID_BETOP_FF`, `HID_DRAGONRISE`, `HID_GREENASIA`, `HID_MEGAWORLD_FF`, `HID_PANTHERLORD`, `HID_SMARTJOYPLUS`, `HID_ZEROPLUS` | The motors of cheaper controllers |
| `LEDS_CLASS_MULTICOLOR` | The lights that `HID_PLAYSTATION` and `HID_LOGITECH` cannot be built without |
| `HID_BATTERY_STRENGTH` | The battery of a controller that is on Bluetooth. Not in the Raspberry Pi's kernel, which has no Bluetooth yet. |

`HID_LOGITECH` was asked for before release 22 and silently left out, for want of `LEDS_CLASS_MULTICOLOR`. `build-kernel.sh` now stops if one of the main drivers is left out.

A controller's battery appears in `/sys/class/power_supply` with the scope `Device`. Every program that reads the machine's own battery passes over it.

The boxes' kernels have, for the suite `gamepads`, `INPUT_UINPUT`, `BT`, `BT_BREDR`, `BT_LE`, `BT_HIDP`, `BT_HCIVHCI` and `HID_BATTERY_STRENGTH`, and the three drivers that it runs: `HID_PLAYSTATION` with `PLAYSTATION_FF`, `HID_NINTENDO` with `NINTENDO_FF`, and `HID_MICROSOFT`, with the LED classes that they need. For AArch64 these are in `aarch64/config-box.fragment`, apart from `config-aarch64.fragment`, which the Raspberry Pi's and the M4's kernels are made from too.

## 10. The known models

`wimpd/pad_models.h` has the controllers known by name: for each its maker's and product's numbers, how it is connected with those numbers, its driver, and whose letters are on its buttons. `pad_map.h` takes the kind from it, so that another maker's Xbox controller has A, B, X and Y on !Controllers' picture, and whether the driver names the buttons by place. A controller that is not in it works by section 3's rules.

| Driver | Controllers | Connected by | West and north | Shakes | Battery |
|---|---|---|---|---|---|
| xpad | Xbox 360, One, Elite, Series and Adaptive; Logitech F310, F510 and F710 with the switch at X; 8BitDo, PowerA, PDP, Hori, Razer, Nacon, GameSir, HyperX, Turtle Beach and others made like an Xbox one | USB, or a receiver of its own | By letter | Yes | Not told |
| hid-microsoft | Xbox One S, Elite 2 and Series; 8BitDo SN30 Pro+ | Bluetooth, the later firmware by Low Energy | By letter | Yes | If the controller itself reports it |
| hid-playstation | PlayStation 5, 5 Edge and 4 | USB, Bluetooth, the PlayStation 4's receiver | By place | Yes | Yes |
| hid-sony | PlayStation 3 | USB, Bluetooth | By place | Yes | Yes |
| hid-nintendo | Switch Pro, Joy-Con, and Switch Online's SNES, N64 and Mega Drive ones | Bluetooth, and USB but for a Joy-Con alone | By place | Switch Pro, Joy-Con and N64 | In five steps |
| hid-steam | Steam Controller, Steam Deck | USB, or its receiver | By letter | Yes | Yes |
| hid-google-stadiaff | Google Stadia | USB, Bluetooth | By letter | Yes | If the controller itself reports it |
| hid-nvidia-shield | Nvidia Shield of 2017 | USB, Bluetooth | By letter | Yes | Yes |
| hid-generic | Any other; Logitech's with the switch at D | USB, Bluetooth | The maker's order, a guess | By a few makers' drivers | If the controller itself reports it |

The numbers, and which driver takes which controller, were read in the drivers of Linux 6.18.54, and each file is named at the head of `pad_models.h`. They are facts, and the rows and names are ours. Whether a Bluetooth controller is a Low Energy one is not in those tables but for two, so nothing in ROSLIN goes by it: roslin-btd asks the controller. No other project's list of mappings is in our tree, and a row is added only with its source.
