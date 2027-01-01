# roslin-init: specification

roslin-init is ROSLIN's process 1: the program the Linux kernel runs as
`/init` when ROSLIN boots on a kernel of its own. This document states
what it shall do, in EARS (section 3.1), one behaviour to a requirement.

It sits under [K12, roslin-init and the machine](../../ROSLINSPEC/key/K12-init.md),
which is the design: K12 explains how roslin-init works and why, and
states its requirements at a higher level (K12-Rnn). Every requirement
here either refines one of K12's, and says which, or covers a behaviour
K12 describes without a requirement. Where the two disagree, the code is
checked and one of them is put right.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

The sources:

| source | what it holds |
|---|---|
| `init/roslin-init.cpp` | `main()`: the start, the environment, soundd, beatdropd and the keeper, the keyring and shares threads, the desktop loop |
| `init/machine.c`, `init/machine.h` | the machine: early setup, the discs, the logs, the control shell, the network's start, the GPU, the display, the presenter, the keys and lid, the power-off |
| `init/desktop.c` | the desktop's user and its places, the porter, and the start of soundd, of beatdropd and of our QEMU's film service |
| `init/priv.c`, `init/drop.c`, `init/drop.h` | the unprivileged clients, `roslin_spawn_as()`, `roslin_service_folder()`, the firewall's and the service manager's start |
| `init/heat.c` | the heat guard's start and its watchdog (the guard itself is BOX's `heat_linux.c`) |
| `init/wifi.c` | the radio's firmware and driver, and roslin-netd's supervision |
| `init/bluetooth.c` | roslin-btd's start and supervision |
| `init/bootnext.c`, `init/bootnext.h` | the boot entries for `!GPU` and `ros gpu`, and the entry of the next start |
| `init/lights.h`, `init/shell_keys.h`, `init/keyboard_lines.h` | the lights and their socket, who may log in to the control shell, the choice of keyboard kept outside Home |
| `init/luks_home.h`, `init/cmdline_word.h`, `init/box_shim.c` | Home's questions, the command line, BOX's helpers |

Out of scope, each to have a specification of its own: the `ros` command
(`init/ros`), the image builder (`tools/build-image.sh`), the installer
(`tools/roslin-install.cpp`), the updater (`tools/roslin-update`), the
initrd writer (`tools/mkinitramfs.py`), and the protected Home's start,
whose requirements are [M17's](../../ROSLINSPEC/minor/M17-hardkey.md). BOX's
platform files compiled into roslin-init (`heat_linux.c`,
`modload_linux.c`, `pci_quiet.c`, `dhcp_linux.c`, `ntp_linux.c`) are
specified by what roslin-init needs of them, not their insides.

## 2. Context

roslin-init runs in one of two kinds of boot:

- a **disc boot**, when `roslin.sysuuid` is on the kernel's command line:
  a real machine, or a disc image in QEMU;
- a **virtual-machine boot**, otherwise: QEMU with the tree shared by 9p
  as `/host`, as the tests run it.

On real hardware (no `hypervisor` flag on the processor) some
requirements apply only there; they say so with "Where roslin-init runs
on real hardware".

## 3. Conventions

### 3.1 EARS

Every requirement is one sentence in one of the EARS patterns, or a
combination:

| pattern | form |
|---|---|
| ubiquitous (U) | roslin-init shall \<response\>. |
| event-driven (E) | When \<trigger\>, roslin-init shall \<response\>. |
| state-driven (S) | While \<state\>, roslin-init shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then roslin-init shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, roslin-init shall \<response\>. |

"Where" is used for the kind of boot, real hardware, and a word on the
kernel's command line; "While" for a state roslin-init is in, such as
going down.

### 3.2 Numbers and traces

A requirement is numbered `INIT-Rnn`; a number is never reused for a
different requirement. The trace column names the K12 or HLD requirement
it refines; "K12 8.n" names a section of K12 that describes the behaviour
where K12 has no requirement for it.

### 3.3 Terms

| term | meaning |
|---|---|
| `$home` | ROSLIN's own directory: `roslin.home`, else `/roslin` on a disc boot, else `/host/RL` |
| a death of wimpd | wimpd ending by a signal, or with a status that is none of `WD_EXIT_QUIT` (0), `WD_EXIT_SHUTDOWN` (10), `WD_EXIT_EXIT` (11), `WD_EXIT_RESTART` (12) and `WD_EXIT_POWEROFF` (13) |
| a kept program | soundd, the keyring's keeper or beatdropd: started and restarted by a `Kept` record |
| going down | the state from the first call of the clean power-off or restart until the machine stops |
| a clean power-off | `roslin_machine_poweroff(0)`; a clean restart is `roslin_machine_poweroff(1)` (section 5.12) |
| a plain power-off | `power_off()`: sync, then `reboot(RB_POWER_OFF)`, with no unmounting |

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R12 | wimpd's control requests only with `roslin.control` or developer mode |
| HLD-R19 | the presenter falls back to wimpd drawing on the card |
| HLD-R20 | the heat guard first, and a watchdog on it |
| HLD-R21 | wimpd restarted when it dies, within a limit |
| HLD-R22 | network-facing programs unprivileged, with exact capabilities |
| HLD-R27 | one static musl program |
| HLD-R29, HLD-R30 | a protected Home never replaced by memory; the lock screen only with a protected Home |

## 5. Requirements

### 5.1 Its other names

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R01 | E | When the leaf of `argv[0]` is `modprobe`, roslin-init shall run BOX's module loader and exit with its status, and shall do nothing else. | K12 5.1 |
| INIT-R02 | E | When `argv[1]` is `--dhcp`, roslin-init shall run the DHCP loop and nothing else. | K12 5.1 |
| INIT-R03 | E | When `argv[1]` is `--sntp`, roslin-init shall run the SNTP client, writing its status every 5 s, and nothing else. | K12 5.1 |
| INIT-R04 | U | roslin-init shall be one static musl program for `aarch64` and `x86_64`. | K12-R36, HLD-R27 |

### 5.2 The start of process 1

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R10 | E | When it starts as process 1, roslin-init shall mount devtmpfs on `/dev`, proc on `/proc`, sysfs on `/sys`, a tmpfs of mode 1777 on `/tmp` and devpts on `/dev/pts` with `mode=0620,ptmxmode=0666`. | K12 8.1 |
| INIT-R174 | E | When it starts as process 1, roslin-init shall mount a tmpfs of mode 1777 on `/dev/shm`, without set-user-ID programs or devices, so that a program's POSIX shared memory and named semaphores (`shm_open`, `sem_open`) work. | K12 8.1 |
| INIT-R11 | E | When it starts as process 1, roslin-init shall open `/dev/console` as descriptors 0, 1 and 2, with standard output line-buffered. | K12 8.1 |
| INIT-R12 | U | roslin-init shall mount a tmpfs of mode 755 on `/run` and make `/run/roslin` with mode 0700 before it starts any other program. | K12 8.1 |
| INIT-R13 | U | roslin-init shall set `protected_hardlinks=1`, `protected_symlinks=1`, `protected_regular=2` and `protected_fifos=2` before it starts any other program. | K12 8.1, 12 |
| INIT-R14 | U | roslin-init shall set every processor's frequency governor from `rosgd.governor`, or, when that word is not given, to `powersave` if the driver is `intel_pstate` or `amd-pstate-epp` and otherwise leave the kernel's own choice, before it starts the heat guard. | K12 8.1 |
| INIT-R15 | U | roslin-init shall start the heat guard before it mounts a disc, loads a driver or starts any other program. | K12-R01, HLD-R20 |
| INIT-R16 | O | Where a virtual-machine boot has a 9p share tagged `host`, roslin-init shall mount it on `/host` with `trans=virtio,version=9p2000.L,msize=262144`. | K12 8.1 |
| INIT-R17 | O+X | Where it is a virtual-machine boot, if there is no share on `/host`, then roslin-init shall say "no share on /host" and carry on. | K12 10 |
| INIT-R18 | E | When it has set the environment, roslin-init shall print one line `roslin-init: home H, theme T, display D`. | K12 8.1 |

### 5.3 The heat guard

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R20 | O+X | Where roslin-init runs on real hardware, if the heat guard's thread does not start, then roslin-init shall hold the processor to half its performance with turbo off, and say so as an `ERROR`. | K12-R03, HLD-R20 |
| INIT-R21 | O | Where roslin-init runs on real hardware, roslin-init shall ask every 5 s whether the heat guard has taken a reading within the last 60 s. | K12-R02 |
| INIT-R22 | O+X | Where roslin-init runs on real hardware, if the heat guard has taken no reading for 60 s, then roslin-init shall say so, sync the discs by SysRq `s`, restart the machine by SysRq `b` 2 s later, and by `reboot(RB_AUTOBOOT)` 5 s after that. | K12-R02, HLD-R20 |
| INIT-R23 | O+X | Where roslin-init runs on real hardware, if the watchdog's thread cannot be started, then roslin-init shall hold the processor as INIT-R20 says. | see section 8 |
| INIT-R24 | E | When a GPU driver has been loaded and the guard found no cards at its start, roslin-init shall have the guard look for cards once more, so that their sensors are watched. | K12 8.2 |

### 5.4 Signals and the fall-back

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R30 | U | roslin-init shall call `reboot(RB_DISABLE_CAD)`, so that the kernel's Ctrl-Alt-Delete reaches it as `SIGINT`. | K12-R23 |
| INIT-R31 | E | When process 1 receives `SIGINT`, roslin-init shall make a clean power-off. | K12-R23 |
| INIT-R32 | E | When process 1 receives `SIGUSR2`, roslin-init shall make a clean restart. | K12-R23 |
| INIT-R33 | U | roslin-init's signal handler shall only write to a pipe; the power-off shall run in a thread that reads it. | K12 5.2 |
| INIT-R34 | O | Where `roslin.fallback=MIN` is given with MIN above 0, roslin-init shall look every 5 s for `/run/roslin-stay`, and make a clean restart MIN minutes after its start unless that file has appeared. | K12-R24 |

### 5.5 The discs (disc boot)

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R40 | O | Where it is a disc boot, roslin-init shall look for the partition whose GPT partition UUID is `roslin.sysuuid` five times a second for up to 30 s. | K12 8.2 |
| INIT-R202 | O | Where it is a disc boot and the kernel has an NVMe driver, roslin-init shall ask the kernel once, in a thread that nothing waits for, to try again each NVMe drive that has no driver. | PI5-FINDINGS 2 |
| INIT-R203 | O | Where the system has Mesa's root, /roslin/gl, and there is a GPU's render node, roslin-init shall bind /dev, /proc, /sys, /run and /tmp into that root, whether or not the presenter or wpa_supplicant is to run, so that a 3D view's program finds the GPU and Mesa can keep its shaders. | PI5-FINDINGS 6 |
| INIT-R204 | U | roslin-init shall not let a screen's text console write what is typed, except while the helper that asks there for Home's key is running. | K12-R37 |
| INIT-R41 | O+X | Where it is a disc boot, if no partition has the UUID `roslin.sysuuid`, then roslin-init shall say `ERROR: no partition U (roslin.sysuuid)` and carry on with the rest of the boot. | K12 10 |
| INIT-R42 | U | Before it mounts any disc, roslin-init shall remove the hibernation mark from page 0 of every partition of the system's disc and from the place `resume=` and `resume_offset=` name. | K12-R07 |
| INIT-R43 | E | When it finds a hibernation mark (`S1SUSPEND` and a NUL in the last 10 bytes of the swap header's page), roslin-init shall write back the swap signature, `SWAP-SPACE` when the kernel kept that in the 10 bytes before the mark and `SWAPSPACE2` otherwise, with `O_SYNC`. | K12 8.11 |
| INIT-R44 | X | If a hibernation mark cannot be removed, then roslin-init shall say so as an `ERROR` that tells the user not to boot with `resume=`. | K12 10 |
| INIT-R45 | E | When Home has mounted, roslin-init shall also remove the mark at the place `/home/.roslin/hibernate` records, waiting up to 3 s for a recorded `/dev/` device. | K12 8.11 |
| INIT-R46 | U | roslin-init shall mount the system partition on `/roslin` read-only, with `noatime`. | K12-R04 |
| INIT-R47 | E | When the system's ext4 superblock shows journal recovery needed, an orphan file in use or an orphan list, roslin-init shall mount it writable once, sync, unmount it, and then mount it read-only. | K12-R05 |
| INIT-R48 | X | If the system will not mount read-only, then roslin-init shall take the writable-first path of INIT-R47. | K12 8.2 |
| INIT-R49 | X | If the system will not go read-only after its writable mount, then roslin-init shall leave it writable and say so as a `WARNING`. | K12 10 |
| INIT-R50 | O | Where `roslin.sysdir=DIR` is given, roslin-init shall mount the partition on `/run/roslin-part`, bind `DIR` read-only on `/roslin`, and write `DIR` to `/run/roslin-sysdir`. | K12 8.2 |
| INIT-R51 | U | roslin-init shall take as the EFI partition the system's disc's partition 1 when that is FAT, and otherwise the disc's FAT partition with the lowest number. | K12 8.2, 15 |
| INIT-R52 | E | When the EFI partition has mounted within 3 s and the clock reads earlier than the time in `/esp/ROSLIN.TIM`, roslin-init shall move the clock up to that time, once, before anything of Home runs. | K12-R39 |
| INIT-R53 | E | When the network time client has trusted the clock, roslin-init shall write the time to `/esp/ROSLIN.TIM`, and not before. | K12-R39 |
| INIT-R54 | U | roslin-init shall wait for Home's partition for up to 20 s when the system was found, and 1 s otherwise. | K12 8.2 |
| INIT-R55 | E | When Home's partition is LUKS, is marked "to be made", or is the one `/esp/HARDKEY.ENC` names, roslin-init shall treat Home as protected and shall not mount it as a plain Home. | K12 8.2, M17 |
| INIT-R56 | X | If no plain Home mounts and Home is not protected, then roslin-init shall put a tmpfs on `/home`, say that home is in memory, and carry on. | K12-R06 |
| INIT-R200 | X | If a Home will not mount, then roslin-init shall run `roslin-e2fsck -f -p` on it once and try again. | K12 8.2 |
| INIT-R201 | X | If a Home was asked for and is in memory, then roslin-init shall start no desktop until the user has chosen Carry on in the Task Manager's box about Home, or that box has ended with no answer. | K12 8.2, M01 3.6 |
| INIT-R57 | U | roslin-init shall never put a tmpfs on `/home` in place of a protected Home. | K12-R37, HLD-R29 |
| INIT-R58 | X | If a protected Home opens but does not mount, then roslin-init shall start no desktop and keep the control shell. | K12 8.2 |
| INIT-R59 | O | Where `roslin.homedir=DIR` is given, roslin-init shall bind `DIR` on `/home` from the partition `roslin.homeuuid` names. | K12 8.2 |
| INIT-R204 | E | When a plain Home has mounted and `roslin.nogrowhome` is not given, roslin-init shall run `roslin-growhome`, which makes a Home at the image's size fill its disc. | K12 8.2 |
| INIT-R205 | E | When Home has mounted, roslin-init shall bind `/home/Downloads` onto itself with `noexec`, `nosuid` and `nodev`, so that the kernel runs nothing in it. | K12 8.2 |

### 5.6 The logs (disc boot)

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R60 | E | When the EFI partition has mounted, roslin-init shall remove `ROSLIN2.LOG`, rename `ROSLIN1.LOG` to `ROSLIN2.LOG` and `ROSLIN.LOG` to `ROSLIN1.LOG`. | K12-R27 |
| INIT-R61 | S | While the machine runs, roslin-init shall rewrite `/esp/ROSLIN.LOG` with the whole kernel log and sync it whenever the log's length has changed: every 2 s for the first 60 reads, every 5 s after. | K12-R27 |
| INIT-R62 | X | If the EFI partition will not mount, then roslin-init shall say "no log on DEV" and carry on without the ESP's logs. | K12 10 |
| INIT-R63 | E | When pstore holds `dmesg-*` records, roslin-init shall append each, with a header line `==== NAME, N bytes, saved YYYY-MM-DD HH:MM UTC`, to `/esp/ROSLINCR.LOG`, sync it, and only then remove the record. | K12-R28 |
| INIT-R64 | E | When `ROSLINCR.LOG` is larger than 512 KiB, roslin-init shall rename it `ROSLINCR.OLD` before it appends. | K12 8.10 |
| INIT-R65 | U | roslin-init shall leave pstore's records other than `dmesg-*` alone. | K12 8.10 |
| INIT-R66 | O | Where it is a disc boot, roslin-init shall send the standard output and error of every program it starts to the tasks log, as lines `HH:MM:SS name: text` in UTC. | K12 8.10 |
| INIT-R67 | U | The tasks log shall be mode 0600 in a folder of mode 0700. | K12-R29 |
| INIT-R68 | E | When the tasks log passes 2 MiB, roslin-init shall rename it `tasks.log.1` and begin a new one. | K12 8.10 |
| INIT-R69 | X | If the tasks log's table of 64 programs is full, then roslin-init shall let the next program write to the console. | K12 8.10 |

### 5.7 The control shell

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R70 | O | Where it is a disc boot, a key has been let in (R73, R74) and `roslin.nossh` is not given, roslin-init shall start the control shell (`sshd` on port 2222) before it loads a GPU driver. | K12 8.2 |
| INIT-R71 | X | If `/bin/sh` or `/usr/sbin/sshd` is missing, then roslin-init shall say "no control shell" and start none. | K12 8.8 |
| INIT-R72 | U | The control shell shall accept public-key logins only. | K12-R25 |
| INIT-R73 | U | roslin-init shall take the login keys from `/roslin/ssh/authorized_keys`, and refresh the spare copy on Home from it when it holds a key. | K12 8.8 |
| INIT-R74 | E | When `/roslin/ssh/authorized_keys` holds no key, roslin-init shall use the spare copy only if its `.ssh` folder is root's with no group or other permission bits. | K12 5.3 |
| INIT-R75 | X | If no key has been let in, then roslin-init shall start no `sshd`, load the firewall without the control shell's rule, and say that the shell is off. | K12 8.8 |
| INIT-R76 | U | roslin-init shall never empty the copy of the keys on Home, but when the user turns the control shell off (R180). | K12-R26 |
| INIT-R77 | U | roslin-init shall write the spare copy to a new file with `O_EXCL` and `O_NOFOLLOW`, sync it, and rename it over the old one. | K12 8.8 |
| INIT-R78 | E | When the host key is missing or shorter than 64 bytes, roslin-init shall make a new ed25519 host key. | K12 5.3 |
| INIT-R79 | E | When wimpd has died and every process has been ended, roslin-init shall start the control shell again, if a key is still let in. | K12 8.8 |
| INIT-R178 | U | roslin-init shall let nobody in with a key that is only on the EFI partition (`/esp/ROSLIN/authorized_keys`). | K12 5.3 |
| INIT-R179 | E | When `on` is asked in `/run/roslin/remote.ask` and no key has been let in, roslin-init shall copy the keys on the EFI partition into root's folder on Home, load the firewall with the control shell's rule, and start the control shell. | K12 8.8 |
| INIT-R180 | E | When `off` is asked and the keys are not built in, roslin-init shall remove the keys from Home, end `sshd` and every login, and load the firewall without the rule. | K12 8.8 |
| INIT-R181 | E | When a request has been done or refused, roslin-init shall write the state, the keys and any reason in `/run/roslin/remote`. | K12 5.3 |

### 5.8 The network and its programs

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R80 | O | Where it is a disc boot and `roslin.nonet` is not given, roslin-init shall load the inbound firewall while only loopback is up, with the control shell's rule only when it is to start the control shell. | K21, K12 8.2 |
| INIT-R81 | X | If the firewall does not load, then roslin-init shall carry on with the boot. | K21 8.15 |
| INIT-R82 | O | Where `roslin.nofw` is given, roslin-init shall not load the firewall. | K12 11.1 |
| INIT-R83 | O | Where `roslin.nonet` is not given (on a disc boot) or `roslin.net` is given (on a virtual-machine boot), roslin-init shall bring up `lo`, link `/etc/resolv.conf` to `/run/roslin/net/resolv.conf` and start the DHCP and SNTP clients. | K12 8.2, 8.3 |
| INIT-R84 | U | roslin-init shall run the DHCP client as user 103 with only `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_NET_BIND_SERVICE`. | K12-R08, HLD-R22 |
| INIT-R85 | U | roslin-init shall run the SNTP client as user 104 with only `CAP_SYS_TIME`. | K12-R09, HLD-R22 |
| INIT-R86 | U | roslin-init shall run roslin-netd as user 103 with only `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_SYS_CHROOT`. | K12-R10, HLD-R22 |
| INIT-R87 | O | Where `roslin.priv=off` is given, roslin-init shall run the DHCP and SNTP clients as threads of process 1, and roslin-netd as root. | K12 8.7 |
| INIT-R88 | U | A program started by `roslin_spawn_as()` shall have no capability outside its given set in its bounding set, shall have `no_new_privs` set, and shall have exactly its given set as its ambient set. | K12-R11 |
| INIT-R89 | U | No program started by `roslin_spawn_as()` shall have the console as a standard descriptor. | K12-R12 |
| INIT-R90 | X | If `roslin_spawn_as()`'s child fails before `execve()` succeeds, then the child shall exit with status 127 and the parent shall return -1 with the child's `errno`. | K12 8.7 |
| INIT-R91 | E | When a network client or roslin-netd has gone, roslin-init shall start it again 2 s later for each of the first five restarts, and 30 s later for each restart after. | K12 8.7 |
| INIT-R92 | U | The DHCP loop shall look at `/sys/class/net` every 2 s, bring each new interface up, and leave out `lo`, names starting with `.`, `sit` or `p2p`, internal interfaces, and every interface after the sixteenth. | K12 8.7 |
| INIT-R206 | U | roslin-init shall set `ignore_routes_with_linkdown` for IPv4 and IPv6, `arp_ignore` 1 and `arp_announce` 2, so that a cable that has been pulled out keeps no traffic from the radio. | K12 8.7 |
| INIT-R207 | O | Where Home has none of this Mac's Wi-Fi firmware, and none of `roslin.nowifi`, `roslin.wifimod` and `roslin.nofirmwaretake` is given, roslin-init shall run `roslin-firmware` to take it from the Mac's own macOS. | K12 8.7 |
| INIT-R93 | O | Where `/home/.roslin/Firmware` is a folder or `roslin.wifimod` names a driver, and `roslin.nowifi` is not given, roslin-init shall point the kernel's firmware path at the folder when it is there, and load `roslin.wifimod`, or `brcmfmac`, in its main thread. | K12 8.7 |
| INIT-R94 | X | If `/roslin/bin/roslin-netd` is not executable, then roslin-init shall say so and not keep it running. | K12 8.7 |
| INIT-R95 | U | roslin-init shall run the mount service, `roslin-shares serve`, as root with only `CAP_SYS_ADMIN` and `CAP_DAC_READ_SEARCH`, in its bounding set too, and with `no_new_privs`, and start it again when it ends. | K12-R40 |
| INIT-R96 | E | When `/roslin/bin/roslin-services` exists and `/home` is writable, roslin-init shall run `roslin-services serve` and start it again 2 s after it ends, or 30 s after from its sixth start. | K21 8.1 |
| INIT-R208 | O | Where the kernel has Bluetooth, `/roslin/bin/roslin-btd` is executable and `roslin.nobluetooth` is not given, roslin-init shall give `/dev/uhid` to group 107 and run roslin-btd as user 107 with only `CAP_NET_ADMIN` and `CAP_NET_BIND_SERVICE`, and start it again with the delays of R91. | M34 4 |
| INIT-R97 | U | `roslin_service_folder()` shall give a service only regular files with one link in its folder, opened with `O_PATH` and `O_NOFOLLOW` and changed through the descriptor. | K12 12 |

### 5.9 The GPU, the display and the presenter

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R100 | O | Where `roslin.gpu=none` is given, roslin-init shall load no GPU driver. | K12 8.2 |
| INIT-R101 | O | Where it is a virtual-machine boot or not on real hardware, roslin-init shall load no GPU driver. | K12 8.2 |
| INIT-R102 | O | Where the Intel GPU is chosen on a 2019 MacBook Pro and `roslin.dgpu=on` is not given, roslin-init shall cut power to the Radeon only when all of K12 8.12's conditions hold, and otherwise leave it as it is. | K12 8.12 |
| INIT-R103 | O | Where it is a disc boot, roslin-init shall look for up to 10 s for the first connected output of `card0` to `card7`, leaving out the Touch Bar's, and take its preferred size. | K12 8.12 |
| INIT-R104 | U | roslin-init shall take the scale from `roslin.scale`, else 1 in our QEMU on a Mac, else 2 for a width above 2560 and 1 otherwise, and shall use 1 for a value outside 1 to 4. | K12 8.12 |
| INIT-R105 | X | If no card has an output, then roslin-init shall say so and give wimpd the display `drm`. | K12 10 |
| INIT-R105a | X | If there are outputs and none is connected, then roslin-init shall start no desktop, keep the rest of the machine running, ask the outputs again every 2 s, and start the desktop when one is connected. It shall look before each start of the desktop. | K12 10 |
| INIT-R105b | X | While it waits with vc4's HDMI outputs (a Raspberry Pi), roslin-init shall, at once and at every fifth look, have the kernel take it for 4 s that they have a screen, and use the first that then gives an EDID. It shall set the others to detect again. | K12 10 |
| INIT-R105c | X | When roslin-init looks for a connected output it shall not take a writeback output for a screen. | K12 10 |
| INIT-R106 | U | roslin-init shall want the presenter only when it is a disc boot, `roslin.present=on` is given, the presenter has not failed this boot, `/roslin/gl/usr/bin/roslin-present` is executable and the display's size was found. | K12 8.6 |
| INIT-R107 | U | roslin-init shall run the presenter in the `/roslin/gl` chroot, in its own session, with `/dev/null` on its standard descriptors and `no_new_privs` set. | K12 8.6, 12 |
| INIT-R108 | E | When the presenter has ended within 8 s of its first start, after one start, roslin-init shall mark it failed for this boot and end wimpd with `SIGKILL`, so that the next desktop draws on the card itself. | K12-R20, HLD-R19 |
| INIT-R109 | E | When the presenter has ended later, roslin-init shall start it again if it has made fewer than 6 starts, the machine is not going down and wimpd's socket exists. | K12 8.6 |
| INIT-R110 | U | roslin-init shall measure the presenter's 8 s on the monotonic clock. | K12 7.2 |
| INIT-R111 | U | roslin-init shall treat a watched process that is a zombie as gone. | K12 8.6, 9 |

### 5.10 soundd and the keyring's keeper

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R120 | E | When `$home/bin/soundd` exists, roslin-init shall start soundd before wimpd, and shall not set `ROSLIN_SOUND_START_LEVEL`, so that the level kept in Choices/Sound holds across boots. | K12 8.4 |
| INIT-R120a | E | When roslin-init starts soundd, it shall start it as user 102 with no capability, handing it its socket, `Choices/Sound` and a porter for the sound devices; it shall start it as root only for `roslin.soundd=root`, `roslin.priv=off`, an output that is a file, or a soundd that does not ask the porter. | K12 8.4 |
| INIT-R210 | O | Where the sound card is an Apple Silicon Mac's speakers and their tuning file is in Home, roslin-init shall start beatdropd before soundd, as user 106 with only `CAP_SYS_RAWIO`, `CAP_SYS_NICE` and `CAP_IPC_LOCK`. | K12 8.4 |
| INIT-R121 | U | roslin-init shall start the keeper as `roslin-keyring serve $ROSLIN_HOME/.roslin/keyring --ctl 3`, with one end of a `SOCK_SEQPACKET` pair as descriptor 3. | K12 8.4 |
| INIT-R122 | X | If the keeper's socket pair cannot be made, then roslin-init shall start the keeper without `--ctl`. | K12 8.4 |
| INIT-R123 | E | When a kept program ends and has made fewer than 5 starts in the present 60 s, roslin-init shall start it again at once. | K12-R13 |
| INIT-R124 | E | When a kept program ends after 5 starts in 60 s, roslin-init shall say so and start it again 60 s later, unless it was started meanwhile. | K12-R13 |
| INIT-R209 | X | If a kept program that has run before cannot be started, then roslin-init shall say so in the kernel's log and try again every 60 s. | K12 7.1 |
| INIT-R125 | U | roslin-init shall measure a kept program's 60 s on the monotonic clock. | K12 7.1 |
| INIT-R126 | E | When the keeper asks for the manager (`START`), roslin-init shall start `!Keyring` with a new manager connection as descriptor 3 and `ROSLIN_KEYRING_FD=3`, and the hardware key's helper as descriptor 4 and `ROSLIN_HARDKEY_FD=4` when it could start one. | K12 8.4 |
| INIT-R175 | E | When the keeper passes `APP` and `hardkey` (a !HardKey asked it), roslin-init shall start `!HardKey`'s `!RunImage` as the desktop's user with a new `roslin-hardkey serve` of root's as descriptor 3 and `ROSLIN_HARDKEY_FD=3` (docs/HARDKEY.md 9.1: the key's node is root's alone). | K12 8.4 |
| INIT-R215 | E | When the keeper passes `APP` and `stowage` (a !Stowage asked it), roslin-init shall start `!Stowage`'s `!RunImage` as the desktop's user with a new `roslin-stow serve` of root's as descriptor 3 and `ROSLIN_STOW_FD`, `roslin-stow` having no capability but `CAP_SYS_ADMIN`, and shall run `roslin-stow finish` when it has ended. | docs/STOWAGE.md 6 |
| INIT-R216 | E | Before it starts the keyring's keeper, roslin-init shall run `roslin-stow finish` and wait for it, so that a change of the system that the last stop cut off is whole before the desktop starts. | docs/STOWAGE.md 6 |
| INIT-R127 | U | roslin-init shall hand the keyring manager's connection only as an inherited descriptor, never as a path. | K12-R30 |
| INIT-R128 | E | When the start's prompt has left a key answer, roslin-init shall send it to the first keeper and wipe its own copy. | K12 8.4, M17 |
| INIT-R129 | E | When the keeper says the keyring is unlocked and there is a default route, roslin-init shall run `roslin-shares mount-all` once for that unlock. | K12 8.4 |

### 5.11 The desktop

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R130 | E | When it starts wimpd, roslin-init shall first remove `/run/roslin/wimp/sock`, and then wait up to 5 s for wimpd's new socket. | K12 8.5 |
| INIT-R131 | U | roslin-init shall pass `--control` to wimpd only when `roslin.control` is on the command line or developer mode is on. | K12-R18, HLD-R12 |
| INIT-R132 | U | roslin-init shall treat developer mode as on only when the file `developer` is a root-owned regular file in a root-owned folder with no group or other permission bits. | K12-R19 |
| INIT-R182 | O | Where developer mode is on, roslin-init shall set `ROSLIN_DEVELOPER=1` for wimpd, and otherwise `ROSLIN_DEVELOPER=0`. | K11 5.1 |
| INIT-R133 | U | roslin-init shall give wimpd the lock screen's helper, as descriptor 3 with `ROSLIN_LOCK_FD=3`, only when Home is protected, and never for the restart box. | K12-R38, HLD-R30 |
| INIT-R134 | U | roslin-init shall pass the lock screen's helper to wimpd by descriptor and environment, never by an argument, so that a wimpd of an earlier build still starts. | K12 8.5 |
| INIT-R135 | O | Where `roslin.run=CMD,ARG,...` is given, roslin-init shall start that command as the session, taking a first word that does not begin with `/` from `$home/bin`. | K12 8.5 |
| INIT-R211 | O | Where `roslin.run` is not given, roslin-init shall start `!Clipboard` before the session's other tasks, unless `Choices/Clipboard/Choices` has the line `manager off`. | K12 8.5 |
| INIT-R136 | O | Where `roslin.run` is not given and `$home/Session` exists, roslin-init shall start each of its lines that is not empty and does not begin with `#`. | K12 8.5 |
| INIT-R137 | E | When there is neither `roslin.run` nor `$home/Session`, roslin-init shall start each of the default tasks whose file exists, the icon bar's last and 200 ms apart, leaving out `!Clock`, `!Lights` and `!CPUMon` when `Choices/IconBar` says `off` for them, `!Lights` when there is no light to set, and `!Battery` when there is no battery outside the `Device` scope. | K12 8.5 |
| INIT-R212 | E | When it has started the default tasks, roslin-init shall start `!Keyboard --if-several`, whose icon stays only when more than one layout is chosen. | K12 8.5 |
| INIT-R213 | O | Where it is a disc boot and `roslin.run` is not given, roslin-init shall start after the session's tasks `!Network --first-zone`, unless the system is on a USB disc; `maclink`, when `roslin.mac` is given; and `homemerge start`. | K12-R41, K12 8.5 |
| INIT-R138 | O | Where `roslin.poweroff` is given, roslin-init shall make a plain power-off when the session command ends before wimpd. | K12 8.9 |
| INIT-R139 | E | When wimpd ends, roslin-init shall reap for up to 2 s more before it acts on wimpd's status. | K12 8.5 |
| INIT-R140 | E | When wimpd ends with `WD_EXIT_EXIT`, roslin-init shall start wimpd and the session again. | K12 8.5 |
| INIT-R141 | E | When wimpd ends with `WD_EXIT_SHUTDOWN` and the Task Manager is installed, roslin-init shall start wimpd with only the restart box as its session. | K12-R16 |
| INIT-R142 | E | When wimpd ends with `WD_EXIT_RESTART`, roslin-init shall restart the machine: cleanly on a disc boot. | K12-R17 |
| INIT-R143 | E | When wimpd ends with `WD_EXIT_POWEROFF` or `WD_EXIT_QUIT`, or with `WD_EXIT_SHUTDOWN` and no Task Manager, roslin-init shall power the machine off: cleanly on a disc boot. | K12-R17 |
| INIT-R144 | E | When wimpd dies, roslin-init shall remove wimpd's socket, send `SIGTERM` to every process, reap for 2 s, send `SIGKILL`, reap for at most 3 s more, start the control shell and the kept programs again, and start the desktop with its session. | K12-R14, HLD-R21 |
| INIT-R145 | X | If wimpd dies for the fifth time within 60 s, then roslin-init shall start no desktop again: on a disc boot it shall keep reaping and leave the control shell, and on a virtual-machine boot it shall make a plain power-off. | K12-R15, HLD-R21 |
| INIT-R146 | U | roslin-init shall measure the 60 s of INIT-R145 on the monotonic clock, so that a step of the clock by network time cannot change the count. | see section 8 |
| INIT-R147 | X | If no child of process 1 is left, then roslin-init shall make a plain power-off. | K12 8.9 |

### 5.12 Going down

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R150 | S | While going down, roslin-init shall start no program again. | K12-R21 |
| INIT-R151 | E | When a power-off or restart is asked for while one is already going, roslin-init shall let only the first go on, and the later caller shall wait for ever. | K12 8.14 |
| INIT-R152 | E | When a clean power-off or restart begins, roslin-init shall ignore `SIGTERM`, send `SIGTERM` to every process, wait 0.7 s, send `SIGKILL`, and reap for up to 3 s until no process is left. | K12-R22 |
| INIT-R153 | E | When the processes have gone, roslin-init shall sync and unmount `/home` (or detach it), unmount everything inside `/roslin/` last mounted first, and unmount `/roslin`. | K12-R22 |
| INIT-R154 | X | If `/roslin` is busy, then roslin-init shall kill again and retry up to 30 times 100 ms apart, then remount it read-only and detach it, and record in `/esp/ROSLINDN.LOG` whether it unmounted, after how many tries, and what was still running. | K12 8.14 |
| INIT-R155 | E | When the discs are unmounted, roslin-init shall unmount `/run/roslin-part` and `/esp`, sync, send SysRq `u`, wait 0.5 s, and call `reboot()` with `RB_AUTOBOOT` or `RB_POWER_OFF`. | K12-R22 |
| INIT-R214 | E | When `!GPU` or `ros gpu` has asked for the next start's entry, roslin-init shall write it as a clean restart goes down, and only when it names one of this Mac's entries. | K12 8.14 |
| INIT-R156 | E | When a power-off or restart begun by another thread ends wimpd, the main loop shall leave the work to that thread. | K12 8.5 |

### 5.13 Keys and lid (disc boot)

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R160 | O | Where it is a disc boot, roslin-init shall watch up to 24 input devices that have brightness, keyboard-light, volume or media keys or a lid switch, and look for new ones every 5 s. | K12 8.13 |
| INIT-R161 | E | When a brightness or keyboard-light key is pressed, roslin-init shall step that light by a sixteenth of its range, never below one step for the panel and never below 0 for the keyboard. | K12 8.13 |
| INIT-R162 | E | When a volume key is pressed or repeats, roslin-init shall send `louder` or `quieter` to soundd; when mute is pressed, `mute toggle`. | K12 8.13 |
| INIT-R163 | E | When a play-pause, next, previous or stop key is pressed, roslin-init shall send `toggle`, `next`, `previous` or `stop` to the music service. | K12 8.13 |
| INIT-R164 | E | When the lid is shut, roslin-init shall remember the panel's and keyboard's lights, set them to 0 and blank wimpd; when it is opened, restore them and unblank wimpd. | K12 8.13 |
| INIT-R165 | U | roslin-init shall send wimpd a signal only when wimpd's `SigCgt` mask shows it catches that signal. | K12 8.13 |
| INIT-R166 | U | roslin-init shall listen on `/run/roslin/lights.sock` (mode 0666) on every boot, and answer `get` with a line `light ID LEVEL MAX LEAST NOW NAME` for the panel's backlight and the keyboard's light where the machine has them, then `end`. | K12 8.13 |
| INIT-R167 | X | If the peer of a connection to the lights' socket is neither root nor the desktop's user, then roslin-init shall answer one line of error and close it. | K12 8.13 |
| INIT-R168 | E | When `set panel N` is asked, roslin-init shall set the panel's backlight to N held to one step (a sixteenth of its range, at least 1) and its top, and answer `ok LEVEL`. | K12 8.13 |
| INIT-R169 | E | When `set keyboard N` is asked, roslin-init shall make N (held to 0 and the top) the level a key lights the keyboard to and, unless `quiet` follows or the lid is shut, light it to N now and put it out 10 s after the last key. | K12 8.13 |
| INIT-R176 | U | The brightness keys, the keyboard-light keys, the lid and the lights' socket shall change the lights under one lock and one state, so a key steps from a level the socket set. | K12 8.13 |
| INIT-R177 | E | When the panel's level has been set by a key or the socket, roslin-init shall stop keeping a dark panel half lit for the start's 45 s. | K12 8.13 |

### 5.14 The environment

| id | pat. | requirement | trace |
|---|---|---|---|
| INIT-R170 | U | roslin-init shall start every program with the environment of K12 5.6. | K12 5.6 |
| INIT-R171 | E | When `$ROSLIN_HOME/Choices/Time` names a zone, roslin-init shall set `TZ` to it. | K12 5.6 |
| INIT-R172 | U | Only roslin-init's main thread shall change its environment. | K12 9 |
| INIT-R173 | U | roslin-init shall take a word that has a value from its last occurrence on the command line, so that a boot entry's options override the kernel's own line; but `roslin.home`, `roslin.theme`, `roslin.display`, `roslin.run` and `roslin.sound` from their first. | K12 11.1 |

## 6. Interfaces

K12 holds them, and this specification does not repeat them:

| interface | in K12 |
|---|---|
| the other names, the signals | 5.1, 5.2 |
| the control shell's files | 5.3 |
| status and log files | 5.5 |
| the environment of the programs it starts | 5.6 |
| the C interfaces (`machine.h`, `drop.h`) | 5.7 |
| what it needs of the kernel, BOX and the other components | 6 |
| the command-line words | 11.1, 11.2 |

## 7. Verification

The tests are those of K12 14. Mapped to these requirements:

| test | requirements |
|---|---|
| `tests/vmtest.py` (default) | INIT-R04, R16, R131, R135, R138 |
| `tests/vmtest.py --desktop` | INIT-R137, R140, R141, R142 |
| `tests/vmtest.py --restart` | INIT-R144 |
| `tests/vmtest.py --time` | INIT-R83, R84, R85, R171 |
| `tests/vmtest.py --shares`, `--keyring` | INIT-R126, R127, R129 |
| `stowtest` | the `roslin-stow` that INIT-R215 and R216 start |
| `tests/vmtest.py --hardkey` | INIT-R55, R57, R128, R133 |
| `tests/run-image.sh live` | INIT-R15, R30, R31, R46, R60, R61, R70, R72, R144, R152 to R155 |
| `tests/run-image.sh pad` | INIT-R32, R104 |
| `tests/run-image.sh fallback` | INIT-R34 |
| `tests/run-image.sh update` | INIT-R108 |
| `tests/run-image.sh orphan` | INIT-R47, R74, R76 |
| `tests/run-image.sh crash` | INIT-R63 |
| `tests/run-image.sh blank` | INIT-R42, R43 |
| `hardkey-nokey` | INIT-R56 |
| `tests/vmtest.py --badhome` | INIT-R56, R200, R201 |
| `discs` | INIT-R95 |
| `privtest` | INIT-R84, R85, R88, R89, R97 |
| `remotetest` | INIT-R74, R75, R178 |
| `lightstest` | INIT-R166 to R169, R176 |
| `gputest` | INIT-R214 |
| `growhometest` | the program INIT-R204 runs |
| `homemergetest` | the `homemerge` INIT-R213 starts |

No automated test covers these, and each needs one: the heat guard that
does not start, the watchdog (INIT-R20 to R23); the five-deaths rule
(R145, R146); a kept program's back-off (R123 to R125); developer mode's
checks (R132); going down's refusal to restart anything (R150, R151); a
busy `/roslin` at power-off (R154); roslin-netd's user and capabilities
(R86); the tasks log's mode and rotation (R67, R68); the presenter's
later restarts (R109); and the keys and lid (R160 to R165), which need
real hardware or a made-up input device.

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| INIT-R23 | `roslin_heat_start()` ignores a failure of `pthread_create()` for the watchdog: the machine then runs on real hardware with no watchdog, at full power. |
| INIT-R146 | The main loop records wimpd's deaths with `time(nullptr)`, the wall clock. A death before network time steps the clock forward (from 2001, as the tests' clock starts) and four after it within 60 s are not counted as five. The kept programs and the presenter already use the monotonic clock (INIT-R110, R125). |

## 9. Known limitations

K12 15 lists them. Those that bear on these requirements:

- A plain power-off (INIT-R138, R145, R147, and every power-off on a
  virtual-machine boot) syncs but does not unmount the discs.
- With `roslin.run` and without `roslin.poweroff`, the end of the command
  changes nothing.
- The EFI partition is looked for on the system's disc alone (INIT-R51).

## 10. Related documents

- [K12, roslin-init and the machine](../../ROSLINSPEC/key/K12-init.md): the design.
- [The high-level design](../../ROSLINSPEC/01-high-level-design.md): HLD-R12 to HLD-R30.
- [M17, the hardware key](../../ROSLINSPEC/minor/M17-hardkey.md): the protected Home's start.
- [K21, services and the firewall](../../ROSLINSPEC/key/K21-services.md): the firewall at boot and the service manager.
- docs/MACHINE-BOOT.md, docs/PRIVILEGE.md, docs/POWER.md.
