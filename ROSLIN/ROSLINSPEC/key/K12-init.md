# K12 roslin-init and the machine

roslin-init is the program that the Linux kernel runs as `/init`, [process 1](../glossary.md#p), when ROSLIN is booted on a kernel of its own. It mounts the basic file systems, starts the [heat guard](../glossary.md#h) before anything else, mounts the discs, starts the machine's services and the desktop, reaps every process, and powers the machine off or restarts it cleanly. This document also specifies the tools that make a bootable ROSLIN disc, install it on a machine's internal disc and update it in place.

## 1. Purpose

This document specifies roslin-init and the tools that build, install and update a ROSLIN machine. It states what roslin-init does at boot, how it supervises the services and wimpd, how it reacts to wimpd's exit status, and how it shuts the machine down. It is written for a reader who knows Linux and C well and has never used RISC OS.

The boot is introduced in [the boot sequence](../01-high-level-design.md#9-the-boot-sequence) of the high-level design. This document gives the detail.

## 2. Scope and context

The component covers these sources:

| Source | What it holds |
|---|---|
| `init/roslin-init.cpp` | `main()`: the start of process 1, the environment, the supervision of soundd, beatdropd and the keyring's keeper, the keyring and shares threads, the desktop loop and the handling of wimpd's exit status |
| `init/machine.c`, `init/machine.h` | Everything about the machine: the governor, the clean power-off, the signals, the fall-back, the partitions, the hibernation marks, the crash records, the logs on the EFI partition, the DHCP loop, the control shell, the discrete GPU, the display, the presenter, the keys and lid, and the tasks log |
| `init/priv.c` | The unprivileged DHCP and SNTP services, the start of roslin-netd as an unprivileged user, the loading of the inbound firewall and the start of the service manager and the mount service |
| `init/desktop.c` | The desktop's user and its places, the porter, the start of soundd, of beatdropd and of our QEMU's film service |
| `init/drop.c`, `init/drop.h` | `roslin_spawn_as()` and `roslin_service_folder()` |
| `init/luks_home.h` | The questions about Home before it is mounted: LUKS or not, to be made, marked for encryption; the helper's runs; the control shell's host key |
| `init/cmdline_word.h` | `roslin_cmdline_word()`, which finds a bare word on the kernel's command line, the last one included |
| `init/heat.c` | The heat guard, which is BOX's `heat_linux.c` included without change, and its watchdog |
| `init/wifi.c` | The radio's firmware, its driver and the supervision of roslin-netd |
| `init/bluetooth.c` | The supervision of roslin-btd, the Bluetooth radio's owner |
| `init/bootnext.c`, `init/bootnext.h` | The boot entries for !GPU and `ros gpu`, and the entry of the next start |
| `init/lights.h` | The panel's and the keyboard's lights and their socket |
| `init/shell_keys.h` | Which keys may log in to the control shell |
| `init/keyboard_lines.h` | The choice of keyboard kept on the EFI partition |
| `init/box_shim.c` | The functions that BOX's platform files need: the command line, the console and time helpers |
| `init/ros` | The `ros` command of the control shell |
| `tools/mkinitramfs.py` | The initrd writer |
| `tools/build-image.sh` | The bootable disc image builder |
| `tools/rpi-disc.sh` | The layout of the Raspberry Pi's card, which `build-image.sh rpi` calls |
| `tools/build-m4-installer.sh`, `tools/m4-install.sh` | The bundle that installs ROSLIN on an Apple Silicon Mac, and its installer |
| `tools/roslin-growhome.c` | Grows Home to fill the disc that an image was written to |
| `tools/roslin-firmware.c` | Takes an Intel Mac's Wi-Fi firmware from its own macOS |
| `tools/roslin-install.cpp` | The installer for a machine's internal disc |
| `tools/roslin-update` | The in-place updater |

[BOX](../glossary.md#b) is the sister project whose kernel, initramfs and platform files ROSLIN reuses. Five of BOX's platform files are compiled into roslin-init without change: `heat_linux.c`, `modload_linux.c`, `pci_quiet.c`, `dhcp_linux.c` and `ntp_linux.c`. Their functions begin with `ros_` and their kernel command-line words begin with `rosgd.`. This document specifies how roslin-init uses them, not their internals.

The window server is specified in [wimpd](K01-wimpd.md). The presenter is specified in [the presenter and the displays](K11-presenter-display.md). soundd is specified in [sound](K16-sound.md), roslin-netd in [netd and networking](K17-netd.md), and the keyring in [network settings and the Keyring](../minor/M03-network-keyring.md). The build rules are in [build, packaging and test](K20-build-test.md).

```mermaid
flowchart TD
    K["Linux kernel"] -->|"runs /init"| I["roslin-init, process 1"]
    I --> H["Heat guard thread"]
    I --> D["Discs: /roslin, /home, /esp"]
    I --> C["Control shell, sshd port 2222"]
    I --> N["roslin-init --dhcp and --sntp"]
    I --> R["roslin-netd"]
    I --> S["soundd and the keyring keeper"]
    I --> W["wimpd"]
    I --> P["roslin-present in /roslin/gl"]
    I --> T["Session tasks"]
    W -->|"exit status"| I
    B["build-image.sh"] -->|"disc image"| D
    U["roslin-update and roslin-install"] -->|"change"| D
```

## 3. Responsibilities

roslin-init has these responsibilities:

- It is process 1. It mounts `/dev`, `/proc`, `/sys`, `/tmp`, `/dev/pts` and `/run`, takes the console as its standard descriptors, and reaps every orphan.
- It runs under other names: as `/sbin/modprobe` (the kernel's module helper), and as `roslin-init --dhcp` and `roslin-init --sntp` (the unprivileged network clients).
- It starts the heat guard before any other service, with a watchdog on real hardware.
- It sets the processor's frequency governor and hardens the kernel's link-protection settings.
- It turns Ctrl-Alt-Delete into a clean power-off and `SIGUSR2` into a clean restart, and offers a timed fall-back restart.
- On a [disc boot](../glossary.md#d) it finds the partitions, forgets stale hibernation images, mounts the system read-only and the home read-write, keeps the kernel's log and the last time known right on the EFI partition, and saves crash records.
- When Home is protected by a hardware key, it draws the start-up prompt and mounts Home only once the key or the recovery code has opened it, and it starts the key's helper for each wimpd and each `!Keyring`, as [the hardware key](../minor/M17-hardkey.md) specifies.
- It starts and restarts the mount service for removable discs, `roslin-shares serve`.
- It starts and restarts the [control shell](../glossary.md#c).
- It starts networking: the loopback, DHCP on every interface, network time, the Wi-Fi driver and roslin-netd.
- It starts the network-facing programs as unprivileged users with exact capability sets.
- It loads the inbound firewall before the network comes up, and starts and restarts the service manager once Home is mounted, as [services and the firewall](K21-services.md) specifies.
- It loads the GPU driver, can cut power to an unused discrete GPU, and quiets unused PCI cards.
- It finds the display and its scale, decides whether to use the [presenter](../glossary.md#p), starts it, and falls back to wimpd's own display output when the presenter fails early.
- It handles a laptop's brightness, keyboard-light, volume and media keys, and its lid.
- It sets the environment of every program it starts.
- It starts soundd and the keyring's [keeper](../glossary.md#k), restarts them when they end, and brokers the keyring manager's connection.
- It starts wimpd and the [session](../glossary.md#s), and acts on wimpd's exit status, which can ask for the desktop again, the [restart box](../glossary.md#r), a restart or a power-off.
- On a disc boot it collects the output of every program it starts into one log.
- It powers the machine off or restarts it cleanly.

The tools have these responsibilities:

- `tools/mkinitramfs.py` writes the initrd.
- `tools/build-image.sh` writes a bootable three-partition disc image.
- `tools/roslin-install.cpp` copies a booted external disc onto a Mac's internal disc.
- `tools/roslin-update` replaces system files in place, with a way back.
- `init/ros` gives the control shell its management commands.

## 4. Requirements

- **K12-R01** roslin-init shall start the heat guard before it mounts a disc, loads a driver or starts any other service (HLD-R20).
- **K12-R02** On real hardware, roslin-init shall restart the machine when the heat guard has taken no reading for 60 s (HLD-R20).
- **K12-R03** On real hardware, if the heat guard's thread does not start, roslin-init shall hold the processor to half its performance with turbo off (HLD-R20).
- **K12-R04** roslin-init shall mount the system partition on `/roslin` read-only.
- **K12-R05** roslin-init shall mount a system partition that has journal or orphan work left writable once, and then mount it read-only.
- **K12-R06** When no plain home partition mounts, roslin-init shall put a tmpfs on `/home` and carry on.
- **K12-R07** Before it mounts any disc, roslin-init shall remove the mark of every hibernation image it finds on the system's disc and at the place `resume=` names.
- **K12-R08** roslin-init shall run the DHCP client as user 103 with only `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_NET_BIND_SERVICE` (HLD-R22).
- **K12-R09** roslin-init shall run the SNTP client as user 104 with only `CAP_SYS_TIME` (HLD-R22).
- **K12-R10** roslin-init shall run roslin-netd as user 103 with only `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_SYS_CHROOT` (HLD-R22).
- **K12-R11** A program started by `roslin_spawn_as()` shall have no capability outside its given set in its bounding set, and shall have `no_new_privs` set (HLD-R22).
- **K12-R12** No program started by `roslin_spawn_as()` shall have the console as a standard descriptor (HLD-R22).
- **K12-R13** roslin-init shall restart soundd and the keeper at once up to five times in 60 s, and then once a minute.
- **K12-R14** roslin-init shall start wimpd again with the desktop and its session when wimpd ends with a status other than the `WD_EXIT_*` values or by a signal (HLD-R21).
- **K12-R15** At the fifth death of wimpd within 60 s, roslin-init shall stop restarting it (HLD-R21).
- **K12-R16** roslin-init shall start only the restart box when wimpd ends with `WD_EXIT_SHUTDOWN` and the Task Manager is installed.
- **K12-R17** roslin-init shall restart the machine when wimpd ends with `WD_EXIT_RESTART`, and power it off when wimpd ends with `WD_EXIT_POWEROFF` or `WD_EXIT_QUIT`.
- **K12-R18** roslin-init shall pass `--control` to wimpd only when `roslin.control` is on the command line or developer mode is on (HLD-R12).
- **K12-R19** roslin-init shall treat developer mode as on only when the file `developer` is a root-owned regular file in a root-owned directory with no group or other permission bits.
- **K12-R20** When the presenter ends within 8 s of its first start, roslin-init shall start the next desktop with wimpd drawing on the DRM card itself (HLD-R19).
- **K12-R21** Once a power-off or restart has begun, roslin-init shall start no service again.
- **K12-R22** A clean power-off shall send `SIGTERM` to every process, then `SIGKILL`, sync the discs and unmount `/home` and `/roslin` before it calls `reboot()`.
- **K12-R23** The kernel's Ctrl-Alt-Delete shall power the machine off cleanly, and `SIGUSR2` to process 1 shall restart it cleanly.
- **K12-R24** With `roslin.fallback=MIN`, roslin-init shall restart the machine after MIN minutes unless `/run/roslin-stay` exists.
- **K12-R25** The control shell shall accept public-key logins only.
- **K12-R26** roslin-init shall never empty the spare copy of the control shell's keys on home.
- **K12-R27** On a disc boot, roslin-init shall keep the kernel's log in `ROSLIN.LOG` on the EFI partition, with the logs of the two boots before as `ROSLIN1.LOG` and `ROSLIN2.LOG`.
- **K12-R28** roslin-init shall remove a pstore crash record only after it has been written and synced to `ROSLINCR.LOG`.
- **K12-R29** The tasks log shall be readable only by root.
- **K12-R30** roslin-init shall hand the keyring manager's connection to !Keyring only as an inherited descriptor, never as a path.
- **K12-R31** `build-image.sh` shall refuse to build an image without a file of public keys unless it is a public image, which holds no key, and shall refuse a file that holds a private key.
- **K12-R32** `roslin-install` shall write a disc only when exactly one disc passes every test, and shall say "nothing was written" when it refuses.
- **K12-R33** `roslin-update apply` shall check every staged file against its checksum before it changes anything.
- **K12-R34** `roslin-update apply` shall replace each file so that the file is always wholly old or wholly new.
- **K12-R35** `roslin-update` shall keep the replaced files and the previous initrd so that the update can be undone.
- **K12-R36** roslin-init shall be built as one static musl program (HLD-R27).
- **K12-R37** roslin-init shall never put a tmpfs on `/home` in place of a protected Home (HLD-R29).
- **K12-R38** roslin-init shall give wimpd the lock screen's helper only when Home is protected, and never for the restart box (HLD-R30).
- **K12-R39** roslin-init shall move a clock that starts earlier than the time kept on the EFI partition up to that time before anything of Home runs, and shall write that time only once the network time client has trusted the clock.
- **K12-R40** roslin-init shall run the mount service as root with only `CAP_SYS_ADMIN` and `CAP_DAC_READ_SEARCH`, in its bounding set too, and with `no_new_privs`.
- **K12-R41** roslin-init shall start `homemerge start` with each desktop of a disc boot, as the desktop's user, after wimpd is up.
- **K12-R42** `homemerge` shall never change, move or remove a file in Home whose content is neither the one it recorded nor one an earlier release had, except a page of the manuals at a first merge, which it shall move to `Documents/KeptPages`.
- **K12-R43** `homemerge` shall refuse every path that is not a plain path inside Home, and every path under `Choices`, `Apps`, `Downloads`, `Inbox`, `Services` or a name at Home's top that begins with a dot.
- **K12-R44** After a power cut at any step of `homemerge`, every file shall be wholly old or wholly new, and the next run shall finish the merge.

## 5. Interfaces provided

### 5.1 The process and its other names

| Name | How it is reached | What it does |
|---|---|---|
| `/init` | The kernel starts it as process 1 | The whole of this component |
| `/sbin/modprobe` | A link to `/init`, made by `ros_modprobe_link()` | When `argv[0]`'s leaf is `modprobe`, runs `ros_modprobe_main()` (BOX's module loader, using `finit_module`) and exits |
| `roslin-init --dhcp` | Started by roslin-init as `/proc/self/exe --dhcp` | Runs the DHCP loop and never returns |
| `roslin-init --sntp` | Started by roslin-init as `/proc/self/exe --sntp` | Runs the SNTP client and writes its status every 5 s |

`roslin_machine_argv()` chooses among these at the start of `main()`.

### 5.2 Signals to process 1

| Signal | Sent by | Effect |
|---|---|---|
| `SIGINT` | The kernel on Ctrl-Alt-Delete, after `reboot(RB_DISABLE_CAD)`, or `ros poweroff` | A clean power-off |
| `SIGUSR2` | `ros reboot` | A clean restart |

The handler `on_signal()` writes one letter to a pipe. `signal_thread()` reads it and calls `roslin_machine_poweroff()`, so that the shutdown runs in a thread and not in the handler.

### 5.3 The control shell

The control shell is OpenSSH's `sshd` from the kernel's initramfs, started as `/usr/sbin/sshd -D -f /etc/ssh/sshd_config.2222 -E /run/sshd.2222.log`. roslin-init writes these files for it:

| File | Content |
|---|---|
| `/etc/passwd` | `root` and `box`, both uid 0 with shell `/bin/sh` and home `/home` (or `/root` when home is not on a disc), `sshd` (uid 74), and `roslin`, the desktop's user, with shell `/bin/false` |
| `/etc/group` | `root`, `sshd` and `nogroup` |
| `/etc/ssh/sshd_config.2222` | `Port 2222`, the host key, `AuthorizedKeysFile`, `PermitRootLogin prohibit-password`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `StrictModes no`, `PidFile none`, `PrintMotd no`, `LogLevel VERBOSE`, `Subsystem sftp internal-sftp`, `SetEnv PATH=/roslin/bin:/usr/bin:/bin:/usr/sbin:/sbin HOME=/root` |
| `HOME/.ssh/ssh_host_ed25519_key` | The host key, made by `ssh-keygen -q -t ed25519 -N "" -C roslin` when it is missing or shorter than 64 bytes |
| `HOME/.ssh/authorized_keys` | The keys let in by the user, or the spare copy of the built-in ones, mode 0600 |

The shell runs only when a key has been let in (`roslin_shell_keys()`, `init/shell_keys.h`): the keys built in, `/roslin/ssh/authorized_keys`, which `build-image.sh` puts on the system partition of our own machines' images; or, when that file holds no key, `HOME/.ssh/authorized_keys`, if the `.ssh` directory is root's with no group or other bits. With neither, `sshd` is not started and the firewall has no rule for it. A key in `/esp/ROSLIN/authorized_keys` is an offer, and lets nobody in ([ROSLIN security](../02-security.md#53-the-control-shell-and-developer-mode)).

Two files in `/run/roslin`, root's folder, join it to the service manager:

| File | Written by | Content |
|---|---|---|
| `remote` | roslin-init | `state on\|off`; `keys built\|home\|none`; `why TEXT` when the last request was not done; `key TEXT` for each key that may log in, or that is offered while there is none, as `ssh-keygen -l` prints it |
| `remote.ask` | `roslin-services` | `on` or `off`, one line. roslin-init looks for it once a second and removes it |

### 5.4 The `ros` command

`init/ros` is a busybox `sh` script installed in the image's initrd as `/usr/bin/ros`.

| Command | What it does |
|---|---|
| `ros status` | Shows the kernel, the system's build, the uptime and load, the heat guard's last reading, the package temperature, the crash note and the desktop's main processes |
| `ros version` | Shows the build in `/roslin/VERSION`, the image's `NOTES` and the kernel |
| `ros heat` | Shows the heat guard's lines from the kernel log and `/run/rosgd-heat` |
| `ros log [N]` | Shows the last N lines (40 by default) of the kernel log that come from roslin-init and the heat guard |
| `ros log tasks [N]` | Shows the last N lines (60 by default) of the tasks log |
| `ros crash [N]` | Shows the last N lines (80 by default) of `/esp/ROSLINCR.LOG` |
| `ros poweroff` | Sends `SIGINT` to process 1, with a fall-back |
| `ros reboot` | Sends `SIGUSR2` to process 1, with a fall-back |
| `ros gpu` | Shows this Mac's boot entries, the one started from and the default |
| `ros gpu ENTRY once\|always` | Asks for the entry of the next restart, for that time only or from then on. roslin-init writes it as the machine goes down |
| `ros desktop`, `ros restart` | Kills wimpd with `SIGKILL`, so that roslin-init treats it as a death and starts the desktop again |
| `ros stay` | Makes `/run/roslin-stay` |
| `ros wifi` | Asks roslin-netd for its status and counts the networks it lists |
| `ros time` | Shows `/run/roslin-time` |
| `ros firewall` | Shows whether the inbound firewall is loaded and what is open |
| `ros firewall off\|on` | Takes the firewall off until the next start, or loads it again |
| `ros firewall try [MIN]`, `ros firewall keep` | Loads it and takes it off again after MIN minutes (5 by default), unless `keep` is given |
| `ros firewall disable\|enable` | Takes it off at every start with the mark `/home/.roslin/firewall-off`, or removes the mark and loads it |
| `ros developer [on\|off]` | Makes or removes the developer file and kills wimpd, or reports the mode |
| `ros blank`, `ros unblank` | Sends wimpd `SIGUSR1` or `SIGUSR2`, only if wimpd catches that signal |
| `ros blank status` | Shows `/run/roslin/blank` and the presenter's last blank line |
| `ros hibernate [check\|forget]` | Lists why the machine cannot hibernate, or removes a stale hibernation mark through `roslin-update forget-image` |
| `ros lock` | Sends wimpd `SIGURG` when `/run/roslin/lock` says a key is enrolled, so that the screen locks. Otherwise it says that no hardware key is enrolled |
| `ros lock status` | Shows `/run/roslin/lock` |
| `ros hardkey encrypt-home [DIR [--make-backup]]` | Runs `roslin-hardkey protect` on the device mounted on `/home`, through musl's loader in `/roslin/lib` ([protecting a Home in use](../minor/M17-hardkey.md#34-protecting-a-home-in-use)) |

The fall-back of `ros poweroff` and `ros reboot` is a detached shell in its own session, which ignores `SIGTERM`, `SIGHUP` and `SIGINT`. It sleeps 10 s. If the machine is still running then, it syncs, sends SysRq `u`, waits 2 s and sends SysRq `o` (power off) or `b` (restart). A power-off or restart therefore does not depend on process 1 acting on the signal.

`ros blank`, `ros unblank` and `ros lock` read wimpd's `SigCgt` mask in `/proc/PID/status` and test the bit of the signal (512 for `SIGUSR1`, 2048 for `SIGUSR2`, 4194304 for `SIGURG`). A wimpd without a handler is not signalled, because the signal would end it.

### 5.5 Status and log files

| File | Written by | Content |
|---|---|---|
| `/run/roslin-stay` | `ros stay` | Its existence cancels the fall-back restart |
| `/run/roslin-time` | A link to `/run/roslin/time/status`. With `roslin.priv=off` it is a file that `time_status_thread()` writes | The SNTP client's status text from `ros_ntp_status()`, rewritten every 5 s |
| `/run/roslin-crash` | `crash_records()` | One line: how many crash records were found and saved |
| `/run/roslin-sysdir` | `roslin_machine_setup()` | The `roslin.sysdir` directory, for `roslin-update` |
| `/esp/ROSLIN.LOG` | `esplog_thread()` | The whole kernel log |
| `/esp/ROSLIN1.LOG`, `/esp/ROSLIN2.LOG` | `esplog_thread()` | The logs of the two boots before |
| `/esp/ROSLINCR.LOG`, `/esp/ROSLINCR.OLD` | `crash_records()` | Saved pstore records |
| `/esp/ROSLINDN.LOG` | `roslin_machine_poweroff()` | Whether `/roslin` unmounted, after how many tries, and which processes were still running |
| `/home/.roslin/log/tasks.log` | `log_thread()` | The output of every program roslin-init started, on a disc boot |
| `/esp/INSTALL.LOG` | `roslin-install` | Everything the installer says |
| `/esp/ROSLIN.TIM` | `esp_time_keep()` | The last time known right, in seconds since 1970 |
| `/esp/ROSLIN.KBD` | roslin-init, and `roslin-install` on a new disc | The choice of keyboard, for the prompt that opens Home |
| `/run/roslin/boot/entries` | `esplog_thread()` | This Mac's boot entries |
| `/esp/HARDKEY.ENC` | `roslin-hardkey protect` | The mark that asks the next start to encrypt Home in place |
| `/run/roslin/lock` | wimpd | The lock screen's state |
| `/run/roslin/hardkey-why` | `roslin-hardkey` | Why the last encryption of Home did not go ahead |

Each record in `ROSLINCR.LOG` begins with a line `==== NAME, N bytes, saved YYYY-MM-DD HH:MM UTC`. Each line of the tasks log has the form `HH:MM:SS name: text`, with the time in UTC.

### 5.6 The environment of the programs it starts

| Variable | Value |
|---|---|
| `PATH` | `$home/bin` |
| `HOME`, `ROSLIN_HOME` | `$home`. On a disc boot both are `/home` |
| `ROSLIN_RES` | `$home/res` |
| `ROSLIN_WIMPD` | `/run/roslin/wimp/sock`, in a folder of the desktop's user's alone (0700) |
| `ROSLIN_SOUNDD` | `/tmp/roslin-soundd.sock` |
| `ROSLIN_SOUND` | `roslin.sound`, or `choice` |
| `ROSLIN_DISCS` | `Home=/home;System=/roslin`, on a disc boot with the system mounted |
| `ROSLIN_DRM_SCALE` | The display scale, on a disc boot with a connected display found |
| `ROSLIN_BLANK` | The blanker's delay in minutes |
| `ROSLIN_BLANK_STATE` | `/run/roslin/blank` |
| `ROSLIN_DEVELOPER` | `1` in developer mode, otherwise `0`, for wimpd |
| `ROSLIN_CAPTURE_BIN` | `$home/Apps/!Capture/!RunImage`, when wimpd may give pictures of the screen to !Capture |
| `ROSLIN_KEYBOARD` | The choice of keyboard kept outside Home, or empty, for wimpd |
| `ROSLIN_DESKTOP_UID` | The desktop's user |
| `ROSLIN_PORTER_FD` | `4`, for wimpd only, when the desktop is not root |
| `ROSLIN_FOLLOW_PANEL` | `1` in our QEMU on a Mac, whose window may change size |
| `TZ` | The zone from `$ROSLIN_HOME/Choices/Time`, when that file names one |
| `ROSLIN_KEYRING_FD` | `3`, for !Keyring only |
| `ROSLIN_HARDKEY_FD` | `4`, for !Keyring only, when the hardware key's helper could be started |
| `ROSLIN_LOCK_FD` | `3`, for wimpd only, when Home is protected |
| `ROSLIN_LOCK_STATE` | `/run/roslin/lock`, for wimpd |

Here `$home` is ROSLIN's own directory: `roslin.home`, or `/roslin` on a disc boot, or `/host/RL` on a virtual-machine boot.

### 5.7 The C interfaces

`init/machine.h` declares the functions that `init/roslin-init.cpp` calls:

| Function | What it does |
|---|---|
| `roslin_machine_argv()` | Runs as modprobe, `--dhcp` or `--sntp` and returns the exit status, or returns -1 |
| `roslin_machine_early()` | Mounts `/run`, sets the governor, starts the heat guard, takes the signals, starts the fall-back |
| `roslin_machine_setup()` | The discs, the logs, the control shell, the network, the keys, the GPU, Wi-Fi |
| `roslin_machine_env()` | Sets `HOME`, `ROSLIN_HOME` and `ROSLIN_DISCS` on a disc boot |
| `roslin_machine_disc_boot()` | Returns 1 on a disc boot |
| `roslin_machine_system_on_usb()` | Returns 1 when the system's disc is on USB |
| `roslin_machine_home_trouble()` | Says why `/home` is in memory in Home's place, or 0 |
| `roslin_machine_display()` | Finds the display and returns wimpd's `--display` value |
| `roslin_machine_display_again()` | The same before each start of the desktop. `NULL` while no screen is connected |
| `roslin_machine_keyboard()` | Returns the choice of keyboard kept outside Home, or an empty string |
| `roslin_machine_display_now()` | Returns `layers:evdev` when this desktop uses the presenter, otherwise the DRM display |
| `roslin_machine_size_now()`, `roslin_machine_panel_now()` | Return wimpd's `--size` and `--panel` when the presenter is used, otherwise `NULL` |
| `roslin_machine_blank_minutes()` | Returns the blanker's delay |
| `roslin_machine_wimpd()` | Records wimpd's process number, or -1 when it has been reaped |
| `roslin_machine_present()` | Starts the presenter and its watcher |
| `roslin_machine_no_desktop()` | Reaps children for ever with no desktop |
| `roslin_machine_shell_again()` | Starts the control shell again |
| `roslin_machine_poweroff()` | The clean power-off or restart. It never returns |
| `roslin_machine_developer()` | Returns 1 in developer mode |
| `roslin_machine_going_down()` | Returns 1 once a power-off or restart has begun |
| `roslin_machine_log_fd()` | Returns a descriptor for a program's output in the tasks log, or -1 |
| `roslin_machine_home_device()` | Returns Home's partition, protected or not, or `NULL` |
| `roslin_machine_home_protected()` | Returns 1 when Home is LUKS and was opened by its key |
| `roslin_machine_keyring_handoff()` | Copies out the start's key answer for the keeper and wipes roslin-init's copy |
| `roslin_machine_test_key_again()` | Starts the tests' software key again after a death of wimpd |
| `roslin_run_logged()` | Runs a helper with its output in the kernel's log, and returns its exit status |
| `roslin_machine_host_ready()` | Returns 1 when the tests' virtual-disc Home has already mounted the share |

`init/drop.h` declares three functions:

- `roslin_spawn_as(argv, env, uid, gid, caps, io)` starts a program as a given user and group with an exact capability set. It returns the process number, or -1 with `errno` set.
- `roslin_spawn_drop(argv, env, drop)` does the same from a `struct roslin_drop`, which also gives further groups and up to six descriptors.
- `roslin_service_folder(state, leaf, uid, mode)` makes a service's state folder safely.

### 5.8 The tools

| Tool | Use |
|---|---|
| `roslin-update apply [SUM]` | Applies the staged update in `/home/.roslin-update`. SUM is the SHA-256 of its `MANIFEST` |
| `roslin-update back` | Puts back the files the last update replaced |
| `roslin-update status` | Says what the last update changed, and whether it was cut off |
| `roslin-update forget-image` | Removes a stale hibernation mark |
| `roslin-update room SENT NEW BIG INITRD ...` | Says whether an update fits |
| `roslin-install` | With no argument, reports the discs and what it would do |
| `roslin-install --dry-run` | Makes every check and read, and writes nothing |
| `roslin-install --wipe-internal` | Installs on the internal disc |
| `roslin-install --wipe-internal --hardkey` | Installs with a protected Home, for a hardware key enrolled before anything is written |
| `roslin-install --wipe-internal --protected-home` | Installs with a Home left to be made, which the first start protects with a hardware key |
| `roslin-install --disc NAME` | Considers only that disc, under the same rules |
| `roslin-install --ssh-key FILE`, `--keyboard FILE`, `--choices FILE` | Gives the new disc login keys, a choice of keyboard, or a list of what to install |
| `build-image.sh [MACHINE]` | Builds `out/image/roslin-<machine>.img` on the Mac host. The machines are `macbookpro16` (the default), `macpro`, `macs` (one disc for the three Intel Macs), `qemu-arm`, `qemu-x86`, `rpi`, and `macmini2018`, which is staged only |
| `mkinitramfs.py INIT OUT.cpio [PATH=FILE ...]` | Writes an initrd |

`roslin-install` exits with these statuses:

| Status | Meaning |
|---|---|
| 0 | Installed and read back, or a report or dry run that passed |
| 1 | No random numbers for the new partition identifiers |
| 2 | An argument that is unknown or cannot be obeyed, or a Mac whose Wi-Fi firmware would be lost |
| 3 | The machine was not started from a whole ROSLIN disc, or not from its own entry |
| 4 | No single disc may be written, or the disc is too small |
| 5 | A source cannot be read, or the new table does not check |
| 6 | The target cannot be opened for exclusive writing |
| 7 | A write failed |
| 8 | Something read back wrong |
| 9 | A hardware key was asked for and none was enrolled |

## 6. Interfaces required

| From | What roslin-init needs |
|---|---|
| The Linux kernel | devtmpfs, proc, sysfs, tmpfs, devpts, 9p over virtio, ext4, vfat, pstore, evdev, the DRM sysfs files, `finit_module`, capabilities with ambient sets, `PR_SET_NO_NEW_PRIVS`, `klogctl`, SysRq, and `reboot()` with `RB_POWER_OFF`, `RB_AUTOBOOT` and `RB_DISABLE_CAD` |
| BOX's kernel initramfs | busybox `sh`, `/usr/sbin/sshd`, `/usr/bin/ssh-keygen` and the kernel modules |
| BOX's platform files | `ros_heat_start()`, `ros_heat_alive()`, `bare_metal()`, `find_cards()` and `cpu_limit()` from `heat_linux.c`. `ros_module_load()`, `ros_modprobe_main()` and `ros_modprobe_link()` from `modload_linux.c`. `ros_gpu_module_load()` and `ros_pci_quiet_unused()` from `pci_quiet.c`. `ros_dhcp_start()` and `ros_net_internal()` from `dhcp_linux.c`. `ros_ntp_start()`, `ros_ntp_status()` and `ros_ntp_kick()` from `ntp_linux.c`. The Makefile compiles `dhcp_linux.c` with its call of `ros_ntp_kick()` renamed to `roslin_ntp_kick()` (`init/priv.c`) |
| [wimpd](K01-wimpd.md) | `$home/bin/wimpd` with `--theme`, `--display`, `--choices`, and optionally `--size`, `--panel`, `--presenter` and `--control`. It listens on `/run/roslin/wimp/sock`, ends with a `WD_EXIT_*` status, takes `SIGUSR1` (dark) and `SIGUSR2` (lit), and writes `/run/roslin/blank` |
| [The Wimp protocol](K02-wimp-protocol.md) | The `WD_EXIT_*` values in `proto/wimpd_proto.h` |
| [The Wimp client](K03-libriscos-wimp.md) | Each task ends when wimpd's socket closes (HLD-R16) |
| [The presenter](K11-presenter-display.md) | `/roslin/gl/usr/bin/roslin-present` and wimpd's `layers:evdev` display |
| [Sound](K16-sound.md) | `$home/bin/soundd` on `/tmp/roslin-soundd.sock`, which accepts the lines `louder`, `quieter` and `mute toggle`. The music service's socket, found by `rl_music_path()`, which accepts `toggle`, `next`, `previous` and `stop` |
| [netd](K17-netd.md) | `/roslin/bin/roslin-netd --machine`, and `roslin-netd --ask` for `ros wifi` |
| [The Keyring](../minor/M03-network-keyring.md) | `roslin-keyring serve DIR --ctl 3`. `kr_ctl_manager()`, `kr_call()` and `kr_field()` from `apps/keyring/kproto.h`. `!Keyring/!RunImage` with `--create` or `--unlock`. `roslin-shares mount-all`. The `Choices/Time` file |
| [The desktop's tasks](../minor/M01-desktop-tasks.md) | `!TaskManager/!RunImage`, with `--restart-box` for the restart box, and `!Pinboard/!RunImage` |
| [The Filer](K18-filer.md) | `$home/bin/filer`, which reads `ROSLIN_DISCS` |
| [Appearance and Display](../minor/M02-appearance-display.md) | `!Display/!RunImage`, and the `Choices/Appearance` file |
| [Desktop gadgets](../minor/M13-gadgets.md) | `Apps/!Clock`, `Apps/!Battery` and `Apps/!CPUMon`, and the `Clock off` and `CPUMon off` lines of `Choices/IconBar` |
| [Build and test](K20-build-test.md) | The Makefile rule that builds `out/<target>/roslin-init`, `out/<target>/roslin.cpio` and `out/<target>/roslin-install` |
| systemd-boot | The boot loader, which reads `loader/loader.conf` and `loader/entries/*.conf` |
| Debian dosfstools and e2fsprogs | `mkfs.fat` and `mke2fs`, with their loader and libraries, in `/roslin/install/tools`, for `roslin-install` |
| The Mac host | e2fsprogs (`mke2fs`, `debugfs`), mtools (`mformat`, `mcopy`), gptfdisk (`sgdisk`), `python3`, `gzip`, `git`, `shasum`, `uuidgen`, for `build-image.sh` |

## 7. Data structures

### 7.1 Supervision records

`struct Kept` (`init/roslin-init.cpp`) supervises soundd and the keeper.

| Field | Meaning |
|---|---|
| `name` | The name in messages |
| `start` | A function that starts the program and returns its process number, or -1 if it is not installed |
| `pid` | The running process number, or -1 (atomic) |
| `mu` | Guards `starts`, `gen` and `since` |
| `starts` | Starts in the present 60 s window |
| `gen` | A counter that cancels a waiting retry when it changes |
| `since` | The time of the window's first start, in seconds of `CLOCK_MONOTONIC` |

The main loop keeps `mode`, either `DESKTOP`, `RESTART_BOX` or `HOME_BOX`, for the next start of wimpd. It keeps `deaths[4]`, the wall-clock times of wimpd's last four deaths, newest first.

`struct service` (`init/priv.c`) describes an unprivileged client:

| Service | `mode` | User | Capabilities |
|---|---|---|---|
| The DHCP client | `--dhcp` | 103 | `CAP_NET_ADMIN`, `CAP_NET_RAW`, `CAP_NET_BIND_SERVICE` |
| The SNTP client | `--sntp` | 104 | `CAP_SYS_TIME` |

roslin-btd is not one of these: `init/bluetooth.c` starts it as user 107 where the kernel has Bluetooth, and starts it again when it ends ([M34](../minor/M34-game-controllers.md)).

### 7.2 Machine state

`init/machine.c` keeps these statics:

| Name | Meaning |
|---|---|
| `disc_boot` | 1 when `roslin.sysuuid` is given |
| `size_arg`, `panel_arg` | The desktop and panel sizes as `WxH`, for the presenter |
| `esp_dev` | The EFI partition's device, or empty |
| `have_system`, `have_home` | 1 when the system and a disc home are mounted |
| `part_dev` | The partition mounted on `/run/roslin-part` for `roslin.sysdir` and `roslin.homedir` |
| `going_down` | Atomic. 1 once a power-off or restart has begun |
| `sig_pipe` | The pipe from the signal handler to `signal_thread()` |
| `drm_spec`, `drm_card` | The DRM display and its card number |
| `wimpd_pid` | Atomic. wimpd's process number, or -1 |

The presenter's state is `present_pid`, `present_failed`, `present_binds`, `present_starts` and `present_first`, all guarded by `present_lock`. `present_first` is in seconds of `CLOCK_MONOTONIC`, so that a step of the wall clock by network time cannot affect it.

`struct part` describes one partition, read from `/sys/class/block/*/uevent`: its device, its disc, its GPT partition UUID, its GPT name and its number. At most 64 are listed.

### 7.3 The tasks log table

`logp[64]` holds one entry for each program whose output is logged: the pipe's reading end, a name of up to 23 characters, and a 1024-byte buffer for the line so far. The name is the program's leaf name, or the application directory's name when the program is `!RunImage`. `log_wake` is a pipe that wakes `log_thread()` when an entry is added. `log_lock` guards the table.

### 7.4 The time kick record

The DHCP client tells the SNTP client about a route out and the lease's time servers through the file `/run/roslin/net/ntp-kick`. It holds five `uint32_t` words: a count from 0 to 4, then up to four IPv4 server addresses. The DHCP process writes `ntp-kick.new` and renames it.

### 7.5 The command-line buffers

`ros_cmdline_value()` (`init/box_shim.c`) returns a value in one of four 256-byte buffers per thread, used in turn. A value stays valid for the calling thread's next three calls. The buffers are thread-local because the heat guard asks for values twice a second.

### 7.6 The initrd

`tools/mkinitramfs.py` writes a newc cpio. Each header is `070701` followed by 13 eight-digit hexadecimal fields. Inode numbers start at 1001. Owner and group are 0 and the time is 0. Names and data are padded to 4 bytes. The entries are:

1. The directories `dev`, `proc`, `sys`, `tmp` and `host`, mode 0755.
2. `dev/console`, a character device 5,1 with mode 0600.
3. `init`, the roslin-init binary, mode 0755.
4. For each `PATH=FILE` argument, the parent directories and the file, mode 0755.
5. `TRAILER!!!`.

The image's initrd adds `usr/bin/ros` and `usr/bin/roslin-update`, and is compressed with `gzip -9 -n` as `roslin.cpio.gz`. The kernel lays it over its own built-in initramfs.

### 7.7 The disc image

`build-image.sh` writes a GPT disc, whose EFI partition for one Mac holds these files:

| Partition | GPT type | Name | Content |
|---|---|---|---|
| 1 | `ef00` | EFI system partition | FAT32, `ROSLIN_ESP_MIB` (512 MiB by default): `EFI/BOOT/BOOTX64.EFI` (systemd-boot), `roslin.efi` (the kernel), `roslin.cpio.gz`, `loader/loader.conf`, `loader/entries/*.conf`, `NOTES.TXT` |
| 2 | `8300` | ROSLIN system | ext4 without `orphan_file`, label `roslin-sys`: `bin`, `res`, `Apps`, `sdk`, `gl`, `ssh/authorized_keys`, `NOTES`, `VERSION`, `install/` |
| 3 | `8300` | ROSLIN home | ext4, label `roslin-home`, `ROSLIN_HOME_MIB` (1024 MiB by default): the starting home |

On the disc for all the Intel Macs (`macs`), each Mac's kernel is `roslin-<machine>.efi`, and its entries are named for it and carry `roslin.machine=<machine>`. `loader.conf` then waits for one to be chosen (`timeout menu-force`). The discs for our QEMU have no loader: the kernel, the initrd and the command line are files beside the disc, which QEMU loads itself. The Raspberry Pi's card has an MBR and a FAT32 boot partition with the board's firmware, `config.txt`, `cmdline.txt`, the kernel, the initrd and the device trees (`tools/rpi-disc.sh`); its partitions are found by the disc's signature and the partition's number.

The system partition's size is the staged tree's size times 1.15, plus 200 MiB, rounded up to a multiple of 256 MiB, unless `ROSLIN_SYS_MIB` is larger. Every file on both ext4 partitions is owned by 0:0.

`loader.conf` holds `default 00-roslin*`, `timeout 5`, `console-mode keep` and `editor no`. Each entry has the form:

```
title T
linux /roslin.efi
initrd /roslin.cpio.gz
options roslin.sysuuid=U roslin.homeuuid=U OPTIONS EXTRA
```

The MacBook Pro's entries are:

| Entry | Title | Extra words |
|---|---|---|
| `00-roslin` | ROSLIN | `roslin.gpu=amd`, and `roslin.present=on` when a Mesa root is staged |
| `10-roslin-intel` | ROSLIN on the Intel GPU | `roslin.gpu=intel`, and `roslin.present=on` when a Mesa root is staged |
| `20-roslin-safe` | ROSLIN, no GPU driver (the firmware's framebuffer) | `roslin.gpu=none` |

The Mac mini has `00-roslin` with `roslin.gpu=intel` and `20-roslin-safe`. The Mac Pro has `00-roslin`, `20-roslin-safe`, and `10-roslin-own`, which starts without the GPU presenter.

`build-image.sh` also copies `loader.conf` to `install/loader.conf` and the shared options to `install/options` on the system partition, for `roslin-install`.

### 7.8 The update's files

| File | Form |
|---|---|
| `/home/.roslin-update/MANIFEST` | Lines of a 64-digit SHA-256, two spaces and a path, with the path at column 67. Special paths are `esp:roslin.cpio.gz`, `list:SYSTEM`, `gone:Apps/!X` and `gone:bin/!X` |
| `/home/.roslin-update/SYSTEM` | Every file of the new system, in the same form |
| `/home/.roslin-update/files/` | The new files, laid out as `/roslin` is |
| `/roslin/.manifest` | The kept list: every system file the last whole update installed |
| `/roslin/.old/` | Second names for replaced or removed files that a program had open, and the directories of removed applications, with `BOOT` holding the boot identifier. The first update after a restart empties it |
| `/home/.roslin-previous/LIST` | Lines `old PATH`, `new PATH`, `gone PATH` or `removed PATH` |
| `/home/.roslin-previous/files/`, `gone/` | Copies of the replaced and removed files, and copies of the removed applications |
| `/home/.roslin-previous/SYSTEM.last` or `SYSTEM.none` | The kept list from before the update, or a mark that there was none |
| `/home/.roslin-previous/UNFINISHED` | Exists while an apply runs |
| `/home/.roslin-previous/DONE`, `SAVED` | The files written so far, by sum, and the sum of each copy kept |
| `/roslin/.deselected` | What was not chosen when the system was installed, one path a line. An update leaves it out |
| `/esp/roslin-prev.boot` | The boot identifier of the start at which the previous initrd was kept, and its sum |

## 8. Behaviour

### 8.1 The start of process 1

1. `roslin_machine_argv()` runs the module helper when `argv[0]`'s leaf is `modprobe`. It runs a network client when `argv[1]` is `--dhcp` or `--sntp`. In either case roslin-init does nothing else.
2. roslin-init makes `/dev`, `/proc`, `/sys`, `/tmp` (mode 01777) and `/host`. It mounts devtmpfs on `/dev`, proc, sysfs, a tmpfs on `/tmp` with mode 1777, and devpts on `/dev/pts` with `mode=0620,ptmxmode=0666`.
3. It opens `/dev/console` as descriptors 0, 1 and 2, and makes standard output line-buffered.
4. `roslin_machine_early()` mounts a tmpfs on `/run` with mode 755 and makes `/run/roslin` with mode 0700. It writes `protected_hardlinks=1`, `protected_symlinks=1`, `protected_regular=2` and `protected_fifos=2` under `/proc/sys/fs`.
5. It sets the governor of every processor, `powersave` by default (section 11).
6. It starts the heat guard with `roslin_heat_start()`.
7. It installs the `SIGINT` and `SIGUSR2` handlers, calls `reboot(RB_DISABLE_CAD)` and starts `signal_thread()`. With `roslin.fallback` above 0 it starts `fallback_thread()`.
8. `roslin_machine_setup()` sets up the machine (sections 8.2 and 8.3).
9. On a virtual-machine boot roslin-init mounts the 9p share with tag `host` on `/host`, with `trans=virtio,version=9p2000.L,msize=262144`.
10. It reads `/proc/cmdline` and chooses the home, the theme, the display and the session command.
11. It sets the environment (section 5.6) and prints `roslin-init: home H, theme T, display D`.
12. It starts the services before the desktop (section 8.4), and then runs the desktop loop (section 8.5).

```mermaid
sequenceDiagram
    participant K as Kernel
    participant I as roslin-init
    participant H as Heat guard
    participant M as machine.c setup
    participant S as soundd and keeper
    participant W as wimpd
    K->>I: exec /init as PID 1
    I->>I: mount /dev, /proc, /sys, /tmp, /dev/pts, /run
    I->>H: roslin_heat_start()
    I->>I: signals, RB_DISABLE_CAD, fall-back
    I->>M: roslin_machine_setup()
    M-->>I: discs, shell, network, GPU, Wi-Fi
    I->>I: environment and TZ
    I->>S: start, supervised by Kept
    I->>W: start, then the session
    W-->>I: exit status
```

### 8.2 The disc boot

A boot is a disc boot when `roslin.sysuuid` is on the command line. `roslin_machine_setup()` then does these steps. Each failure is reported and the next step runs.

1. It looks for the partition whose GPT partition UUID is `roslin.sysuuid`, polling `/sys/class/block` five times a second for up to 30 s.
2. It forgets stale hibernation images (section 8.11) on every partition of the system's disc and at the place `resume=` and `resume_offset=` name.
3. It takes the EFI partition: partition 1 of the system's disc when that is FAT, and otherwise the disc's FAT partition with the lowest number. It starts `esplog_thread()` (section 8.10).
4. It mounts the system on `/roslin`:
   - With `roslin.sysdir=DIR`, it mounts the partition on `/run/roslin-part`, binds `DIR` on `/roslin` read-only, and writes `DIR` to `/run/roslin-sysdir`.
   - Otherwise, when the ext4 superblock shows journal recovery needed (incompat bit 0x4), an orphan file in use (ro_compat bit 0x10000) or an orphan list (`s_last_orphan`), it mounts the partition writable, syncs, unmounts it and mounts it read-only.
   - Otherwise it mounts the partition read-only with `noatime`. If that fails, it uses the writable-first path.
5. When the EFI partition is mounted within 3 s, it moves a clock that reads earlier than `/esp/ROSLIN.TIM` up to that time, once (`esp_time_floor()`).
6. It mounts home on `/home` from `roslin.homeuuid`, with `roslin.homedir=DIR` as a bind of a directory. It waits up to 20 s for the partition when the system was found, and 1 s otherwise. A Home that will not mount is checked once with `roslin-e2fsck -f -p` and tried again. A partition that is LUKS, that is to be made, or that `/esp/HARDKEY.ENC` names is protected and is not mounted here. When no plain home mounts, `/home` is a tmpfs. When a home mounts, `roslin-growhome` makes it fill its disc if the image was written to a USB disc or a Raspberry Pi's card, and roslin-init forgets the image that `/home/.roslin/hibernate` records.
7. Unless `roslin.nonet` is given, it loads the inbound firewall with `roslin_firewall_start()`, while only loopback is up, with the control shell's rule only when the control shell is to run. The firewall fails open: the boot goes on whether it loads or not ([the firewall at boot](K21-services.md#815-the-firewall-at-boot)).
8. It writes `/etc/passwd` and `/etc/group`, and starts the control shell if a key has been let in and `roslin.nossh` is not given (section 8.8).
9. Unless `roslin.nonet` is given, it starts `net_thread()`. That thread brings up `lo`, writes `/etc/hosts` if missing, makes `/run/roslin/net` owned by user 103, links `/etc/resolv.conf` to `/run/roslin/net/resolv.conf`, and starts the DHCP client (section 8.7).
10. It starts the keys and lid thread (section 8.13).
11. Unless `roslin.nonet` is given, it starts the SNTP client (section 8.7).
12. With `rosgd.gpuswitch` or `rosgd.gpumod`, it makes the modprobe link and writes the GPU choice to `/disc/.box/gpu`, where `pci_quiet.c` reads it. The word is `intel` when `roslin.gpu=intel` and `amd` otherwise. With `roslin.gpu=none` it loads nothing. On real hardware it calls `ros_gpu_module_load()`, then `roslin_heat_cards()` so that the guard watches the card's sensor, then `dgpu_off()` when the Intel GPU is chosen, then `ros_pci_quiet_unused()`. In a virtual machine it loads no driver.
13. With a protected Home, it starts the tests' software key when `roslin.control` and `roslin.testkey` are given, and then opens and mounts Home with the start-up prompt ([the start of a protected Home](../minor/M17-hardkey.md#31-the-start-of-a-protected-home)). A Home that opens but does not mount leaves the machine with no desktop.
14. It binds `/home/Downloads` onto itself with `noexec`, `nosuid` and `nodev`, so that the kernel runs nothing in it.
15. It starts Wi-Fi with `roslin_wifi_start()` (section 8.7), and roslin-btd with `roslin_bluetooth_start()` where the kernel has Bluetooth.
16. It starts the mount service with `roslin_mount_start()` when `roslin-shares` exists: `roslin-shares serve` as root with `CAP_SYS_ADMIN` and `CAP_DAC_READ_SEARCH` alone, started again when it ends ([removable discs](K17-netd.md#816-removable-discs)).
17. With `roslin.mac` it mounts the folder that ROSLIN.app shares as the disc Mac, `/run/roslin-shares/Mac`.

The service manager starts later, once Home has been given to the desktop's user (section 8.4). A thread also asks once more for each NVMe drive that has no driver, because the Raspberry Pi's kernel waits only five seconds for one.

The control shell starts before the GPU driver is loaded, so that a driver that hangs still leaves a way in.

### 8.3 The virtual-machine boot

Without `roslin.sysuuid`, `roslin_machine_setup()` does nothing unless `roslin.net` is given. With `roslin.net` it starts `net_thread()` and the SNTP client. Home is the 9p share's `/host/RL`. Every program writes to the console. There is no tasks log, no keys thread, no presenter and no control shell.

### 8.4 The services before the desktop

1. roslin-init sets `ROSLIN_SOUNDD` and `ROSLIN_SOUND`. It does not set `ROSLIN_SOUND_START_LEVEL`: the level the user keeps in Choices/Sound holds across boots.
2. It makes the desktop's places (`roslin_desktop_places()`), so that Home is the desktop's user's before `Choices/Sound` is opened as that user. On a disc boot it then starts the service manager with `roslin_services_start()` when `/roslin/bin/roslin-services` exists and `/home` is writable. A thread runs `roslin-services serve` as root with the manager's capability set, and starts it again 2 s after it ends, or 30 s after the sixth start ([starting the manager](K21-services.md#81-starting-the-manager)). It lends a service no folder of root's, so it must not see Home before. It starts soundd through its `Kept` record when `$home/bin/soundd` exists, as user 102 with no capability (`roslin_soundd_start()`). It keeps one end of a socket pair with it (`ROSLIN_SOUNDD_CONTROL_FD`, descriptor 5 in soundd). When wimpd asks its porter for `soundd-monitor`, roslin-init makes a connection, sends soundd one end over that pair and gives wimpd the other. It makes `/tmp/roslin-soundd.sock`, mode 0600 and the desktop's user's, listens on it and keeps it from one soundd to the next. It hands soundd that socket (descriptor 3), `Choices/Sound` opened as the desktop's user (descriptor 0), and a porter that opens `/dev/snd/pcmCNDNp` and `/dev/snd/controlCN` and nothing else (descriptor 4). soundd is root, and does all of this itself, with `roslin.soundd=root` or `roslin.priv=off`, when its output is a file, and when the system's soundd is a release that cannot take those descriptors. Before soundd, on an Apple Silicon Mac, it starts beatdropd, the speakers' safety program, through a `Kept` record of its own as user 106 (`roslin_speakers_start()`).
3. It starts the keeper through its `Kept` record. The start function makes `$ROSLIN_HOME/.roslin`, makes a `SOCK_SEQPACKET` socket pair, and starts `$home/bin/roslin-keyring serve $ROSLIN_HOME/.roslin/keyring --ctl 3` with one end as descriptor 3. It passes the other end to the keyring thread through the atomic `kr_ctl_new`, and closes an earlier end that the thread never took. When the socket pair cannot be made, the keeper is started without `--ctl`. When the start's prompt left a key answer, the keyring thread sends it to the first keeper over the control socket with `kr_ctl_give()` and wipes it. It sends the link to the lock screen's helper, `HARDKEY` with a descriptor, to each keeper, and keeps a copy to send again to a keeper started again.
4. The keyring thread polls its end of the control socket every 300 ms. When it reads `START`, a tab and a mode, or when the main loop sets `kr_want_unlock`, it calls `kr_ctl_manager()` for a new connection. It starts `!Keyring/!RunImage` from `$home/Apps`, or else from `$home/bin`, with `--create` or `--unlock`, with that connection as descriptor 3 and `ROSLIN_KEYRING_FD=3`, and with a `roslin-hardkey serve` on a socket pair as descriptor 4 and `ROSLIN_HARDKEY_FD=4`.
5. The shares thread asks the keeper for `STATUS` every 3 s, with a 2000 ms limit. When the keyring is unlocked and `/proc/net/route` has a default route, it runs `$home/bin/roslin-shares mount-all` once for that unlock.

```mermaid
sequenceDiagram
    participant I as roslin-init main
    participant T as Keyring thread
    participant K as Keeper
    participant M as Keyring manager
    I->>K: start with control end as fd 3
    I->>T: other end through kr_ctl_new
    K->>T: START and a mode
    T->>K: kr_ctl_manager for a new pair
    T->>M: start with its end as fd 3
    M->>K: requests over the pair
```

### 8.5 One run of the desktop

Each turn of the main loop is one life of wimpd.

1. roslin-init removes `/run/roslin/wimp/sock`.
2. On a disc boot without `roslin.display`, it asks `roslin_machine_display_again()` for the screen every 2 s until one is connected, and reaps children meanwhile (section 8.12). With a `drm` display it then calls `roslin_machine_display_now()`, which gives `layers:evdev` when the presenter is wanted.
3. It builds wimpd's arguments: `$home/bin/wimpd --theme T --display D --choices $ROSLIN_HOME/Choices/Appearance`. With the presenter it adds `--size`, `--panel` and `--presenter /run/roslin/wimp/present.sock`. It adds `--control` with `roslin.control` or in developer mode. In developer mode it also sets `ROSLIN_DEVELOPER=1` in wimpd's environment, for the glow at the screen's edges ([the layer list](K11-presenter-display.md#51-the-layer-list)).
4. It sets `ROSLIN_BLANK`, `ROSLIN_BLANK_STATE`, `ROSLIN_LOCK_STATE`, `ROSLIN_KEYBOARD` and, for !Capture, `ROSLIN_CAPTURE_BIN` in the environment. Unless the mode is `RESTART_BOX` or `HOME_BOX`, when Home is protected it makes a socket pair for the keyring's link, starts `roslin-hardkey lock --home DEV --link 3` on a second socket pair, gives wimpd the helper's end as descriptor 3 with `ROSLIN_LOCK_FD=3`, and hands the link's other end to the keyring thread. They are not arguments, because a wimpd of an earlier build, which `roslin-update back` can put back, refuses arguments it does not know.
5. It starts wimpd and records its process number with `roslin_machine_wimpd()`. It waits up to 5 s (200 times 25 ms) for wimpd's socket.
6. With the presenter, it calls `roslin_machine_present()` (section 8.6).
7. Unless the mode is `RESTART_BOX` or `HOME_BOX`, when the keyring's `vault` and !Keyring both exist, it sets `kr_want_unlock`. A `!Keyring --unlock` that finds the keyring open, as the start's key answer leaves it, ends at once.
8. It starts the session:
   - In `RESTART_BOX` mode, only `!TaskManager/!RunImage --restart-box`.
   - In `HOME_BOX` mode, which is the first mode when `roslin_machine_home_trouble()` is not 0, only `!TaskManager/!RunImage --home-missing` or `--home-refused`. Status 11 (Carry on) then gives `DESKTOP`. If the box ends and wimpd is still there 5 s later, the box failed: wimpd is ended and the mode is `DESKTOP`.
   - With `roslin.run`, the command's words split at commas. A first word that does not start with `/` is taken from `$home/bin/`. This process is the runner.
   - Otherwise, first `$home/bin/!Clipboard/!RunImage` (!Clipboard, `docs/CLIPBOARD.md` 5) if it exists, unless `Choices/Clipboard/Choices` has the line `manager off`; then each line of `$home/Session` that is not empty and does not start with `#`, split at spaces, with the same rule for the first word.
   - Otherwise, the default tasks: `!Pinboard`, `filer`, `!Display` and `!TaskManager` from `$home/bin`, then `!Clock` (unless `Clock off`), `!Battery` (when a battery whose scope is not `Device` exists), `!Lights` (when the machine has a light to set, unless `Lights off`) and `!CPUMon` (unless `CPUMon off`) from `$home/Apps`, 200 ms apart, and last `!Keyboard --if-several`, which stays only when more than one layout is chosen. Each is started only if its file exists.
   - After the session's tasks, but not with `roslin.run`, on a disc boot: `!Network --first-zone`, which asks for the time zone when none has been chosen, unless the system is on a USB disc; `maclink` with `roslin.mac`; and `homemerge start`.
9. It reaps children with `wait()` until wimpd ends (section 8.9).
10. It reaps for up to 2 s more (40 times 50 ms).
11. It acts on wimpd's status, as the state diagram shows.

The bar tasks start last and 200 ms apart because the Wimp places each new icon to the left of the earlier ones. The order then stays fixed.

```mermaid
stateDiagram-v2
    [*] --> Desktop
    Desktop --> Desktop : WD_EXIT_EXIT 11
    Desktop --> RestartBox : WD_EXIT_SHUTDOWN 10 with Task Manager
    RestartBox --> Desktop : WD_EXIT_EXIT 11
    Desktop --> Restarted : WD_EXIT_RESTART 12
    RestartBox --> Restarted : WD_EXIT_RESTART 12
    RestartBox --> RestartBox : WD_EXIT_SHUTDOWN 10 with Task Manager
    Desktop --> PoweredOff : WD_EXIT_POWEROFF 13 or QUIT 0
    RestartBox --> PoweredOff : WD_EXIT_POWEROFF 13 or QUIT 0
    Desktop --> PoweredOff : WD_EXIT_SHUTDOWN 10, no Task Manager
    Desktop --> Died : other status or signal
    RestartBox --> Died : other status or signal
    Died --> Desktop : fewer than five deaths in 60 s
    Died --> NoDesktop : fifth death, disc boot
    Died --> PoweredOff : fifth death, virtual machine
    Restarted --> [*]
    PoweredOff --> [*]
```

When wimpd has died:

1. If the fourth death before this one was less than 60 s ago, roslin-init stops. On a disc boot it calls `roslin_machine_no_desktop()`, which reaps for ever and leaves the control shell. Otherwise it powers off.
2. It records the death's time.
3. It removes wimpd's socket, so that the presenter's watcher does not start a presenter for a desktop that has gone.
4. It sends `SIGTERM` to every process and reaps for up to 2 s. It sends `SIGKILL` and reaps for up to 3 s more.
5. It starts the control shell again, and calls `again()` on soundd's and the keeper's records.
6. It sets the mode to `DESKTOP` and starts the next turn.

roslin-init waits at most 3 s after the `SIGKILL`, not until no child is left, because the network services are started again by other threads and never end.

On a disc boot, `WD_EXIT_RESTART` calls `roslin_machine_poweroff(1)`. On a virtual-machine boot it syncs and calls `reboot(RB_AUTOBOOT)`. On a disc boot the power-off cases call `roslin_machine_poweroff(0)`. On a virtual-machine boot they call `power_off()`, which syncs and calls `reboot(RB_POWER_OFF)`.

If another thread has begun a power-off or restart, the main loop pauses for ever and that thread finishes the work.

### 8.6 The presenter

The presenter is wanted when all of these hold: it is a disc boot, `roslin.present=on` is given, the presenter has not failed, `/roslin/gl/usr/bin/roslin-present` is executable, and `roslin_machine_display()` found the display's size. `present_wanted()` makes the test, and reads `present_failed` under `present_lock`.

1. `roslin_machine_present()` waits up to 2 s (80 times 25 ms) for `/run/roslin/wimp/present.sock`.
2. `present_spawn_locked()` binds `/dev` (recursive), `/proc`, `/sys` (recursive), `/tmp` and `/run` into `/roslin/gl`, once per boot.
3. It forks. The child calls `setsid()`, puts `/dev/null` on descriptors 0 to 2, calls `chroot("/roslin/gl")`, sets `PR_SET_NO_NEW_PRIVS`, and executes `/usr/bin/roslin-present /run/roslin/wimp/present.sock --card N --log /run/roslin/present.log --pid /run/roslin/present.pid`. Its environment is `PATH=/usr/bin:/bin`, `HOME=/root` and `XDG_RUNTIME_DIR=/tmp`.
4. `present_watch()` starts once and looks each second.
   - When the presenter has gone within 8 s of its first start, after only one start, it sets `present_failed` and kills wimpd with `SIGKILL`. The main loop treats that as a death, and the next desktop uses `drm:/dev/dri/cardN`.
   - When it has gone later, fewer than 6 starts have been made, the machine is not going down and wimpd's socket exists, it starts the presenter again.

```mermaid
stateDiagram-v2
    [*] --> NotWanted : conditions not met
    [*] --> Running : started
    Running --> Failed : gone within 8 s of first start
    Running --> Running : gone later, starts below 6
    Running --> Stopped : gone, 6 starts, going down or no wimpd socket
    Failed --> NotWanted : next desktop uses drm
```

A dead presenter is a zombie until the main loop reaps it, and `kill(p, 0)` succeeds on a zombie. The watcher therefore also reads the state letter after the last `)` in `/proc/PID/stat`, and treats `Z` as gone.

### 8.7 The network services

**Unprivileged start.** `roslin_spawn_as()` does these steps:

1. It makes a close-on-exec pipe for an exec error, and forks.
2. In the child it puts `/dev/null` on descriptors 0 to 2 (`ROSLIN_IO_NULL`), `/dev/kmsg` on descriptor 2 (`ROSLIN_IO_LOG`), and the caller's pipe on descriptor 1 (`ROSLIN_IO_OUT`), as asked.
3. It drops from the bounding set every capability from 0 to 63 that is not in the given set.
4. It sets `PR_SET_KEEPCAPS`, sets the groups to the one group, and calls `setresgid()` and `setresuid()`.
5. It sets the effective, permitted and inheritable sets to the given set with `capset`, raises each given capability in the ambient set, and sets `PR_SET_NO_NEW_PRIVS`.
6. It calls `execve()`. On any failure it writes `errno` to the pipe and exits with status 127.
7. The parent returns -1 with that `errno` if one arrived, and otherwise the process number.

The child uses only system calls before `execve()`, because the parent has other threads. `/dev/kmsg` is opened while the child is still root, because user 103 or 104 cannot open it.

**Keeping a client running.** `keep()` in `init/priv.c` looks every 2 s. When the client is gone, it waits 2 s before each of the first five restarts and 30 s before each later one, and then starts `/proc/self/exe --dhcp` or `--sntp` with the environment `PATH=/roslin/bin:/bin`. The client's standard output is a pipe that `say_on()` copies to the console. Its standard input is `/dev/null` and its standard error is the kernel log.

**DHCP.** `roslin_net_loop()` looks at `/sys/class/net` every 2 s. It skips names starting with `.`, `lo`, names starting with `sit` or `p2p`, names of `IFNAMSIZ` or more, and interfaces that `ros_net_internal()` calls internal. It handles at most 16 interfaces. It brings each new interface up with `SIOCSIFFLAGS`, and `ros_dhcp_start()` then owns it, renewals included. The Wi-Fi interface is not skipped. roslin-netd joins the radio to a network and this client gets the address, so that one program writes `resolv.conf`.

A machine may have a cable and a radio on one network. `roslin_machine_early()` sets `ignore_routes_with_linkdown`, so that the kernel passes over the routes of a cable that has been pulled out, and `arp_ignore` 1 and `arp_announce` 2, so that each interface answers for its own address only.

**SNTP.** `roslin_sntp_start()` makes `/run/roslin/net` (owner 103) and `/run/roslin/time` (owner 104), links `/run/roslin-time` to `/run/roslin/time/status`, makes `/home/.roslin/time` for user 104 with `roslin_service_folder()` when `/home` is writable, and gives `/dev/rtc0` and `/dev/rtc` to group 104 with mode 0660. The client calls `ros_ntp_start()`, watches the kick file each second, and writes its status every 5 s.

```mermaid
sequenceDiagram
    participant D as roslin-init --dhcp
    participant F as ntp-kick file
    participant S as roslin-init --sntp
    D->>D: lease with a route and time servers
    D->>F: write ntp-kick.new, rename
    S->>F: stat each second
    S->>S: inode or mtime changed, ros_ntp_kick()
    S->>S: status.new, rename every 5 s
```

**Wi-Fi.** Unless `roslin.nowifi` is given, `roslin_wifi_start()` does these steps:

1. Without `roslin.wifimod` and `roslin.nofirmwaretake`, it runs `roslin-firmware`, which takes an Intel Mac's Wi-Fi firmware from the Mac's own macOS into Home when Home has none.
2. When `/home/.roslin/Firmware` is a directory, it writes that path to `/sys/module/firmware_class/parameters/path`. When it is, or when `roslin.wifimod` names a driver, it makes the modprobe link and loads `roslin.wifimod` or `brcmfmac`. When the kernel has no `wl`, it loads `/roslin/lib/modules-apart/wl.ko`. The module is loaded in the calling thread, because the module loader must not be used by two threads at once.
3. It starts `wifi_thread()`, which keeps `/roslin/bin/roslin-netd --machine` running with the same delays as `keep()`. The thread ends at once, with a message, when that program is not executable. It reports only the first three starts and any failure. roslin-netd's environment is `PATH=/roslin/bin:/usr/bin:/bin:/usr/sbin:/sbin` and `ROSLIN_HOME=/home`.
4. `roslin_netd_spawn()` makes `/run/roslin/wifi` and `/run/roslin/wifi/ctrl` (owner 103, mode 0700), makes `/home/.roslin/wifi` for user 103, gives `/dev/rfkill` to group 103 with mode 0660, and binds `/dev`, `/proc`, `/sys` and `/run` into `/roslin/gl` when `wpa_supplicant` is there. It then starts roslin-netd with `roslin_spawn_as()`.

With `roslin.priv=off`, the DHCP and SNTP clients run as threads of process 1, and roslin-netd runs as root.

### 8.8 The control shell

`shell_start()` asks `shell_allowed()` for the keys let in. With none it loads the firewall without the shell's rule, starts nothing, and says `control shell: off: no key has been let in`. With some it calls `control_shell()`, which does nothing and says so when `/bin/sh` or `/usr/sbin/sshd` is missing. Otherwise it does these steps:

1. It mounts devpts if it is not mounted, and makes `/root`, `/etc`, `/var/empty` and `/etc/ssh`.
2. It writes `/etc/passwd` and `/etc/group` (section 5.3).
3. It makes the host key when it is missing or shorter than 64 bytes.
4. When the keys are the built-in ones, it refreshes the spare copy in Home from them.
5. It writes `/etc/ssh/sshd_config.2222` and starts `sshd` with `/dev/null` on its standard descriptors.

`copy_keys()` writes the copy to `NAME.new` with `O_EXCL` and `O_NOFOLLOW`, syncs it, and renames it over the old copy. A full disc or a power cut therefore leaves the old copy whole.

`shell_thread()` does what !Services asks. On `on` it copies the offered keys into Home, loads the firewall again with the shell's rule, has the service manager open its ports in it again, and starts `sshd`. On `off` it removes the keys from Home, kills `sshd` and everything that descends from it, and loads the firewall without the rule; it refuses when the keys are built in. A protected Home's keys are looked for once it has been opened (`shell_home_open()`).

The main loop kills `sshd` with everything else when wimpd dies, so `roslin_machine_shell_again()` starts it again, if a key is still let in.

### 8.9 Reaping and supervision

Process 1 inherits every orphan, so the main loop's `wait()` reaps the whole machine's processes, including the presenter and `roslin-shares`. The loop acts on these ends:

| Process that ended | Action |
|---|---|
| None left (`ECHILD`) | `power_off()` |
| soundd | `soundd.ended()` |
| beatdropd | `speakers.ended()` |
| The keeper | `keeper.ended()` |
| The runner | If wimpd has also ended, handle wimpd. Otherwise power off with `roslin.poweroff` |
| wimpd | Record the status, and leave the reaping loop |

`Kept::ended(p)` does these steps:

1. It ignores a process number that is not the record's present one, and does nothing when the machine is going down.
2. When 60 s have passed since the window's first start, it resets the count.
3. With fewer than 5 starts in the window, it starts the program again at once.
4. At 5 starts, it prints that the program ended five times in a minute, and starts a detached thread. The thread sleeps 60 s and then starts the program, unless `gen` changed or the program was started meanwhile.
5. When a start other than the first fails, it writes `roslin-init: NAME could not be started: tried again in a minute` to the kernel's log and starts a detached thread. The thread sleeps 60 s and starts the program, unless `gen` changed or the program was started meanwhile, and does the same again while the start fails. A failed first start is a program that is not installed, and is left alone.

`Kept::again()` resets the record and starts the program afresh. The main loop calls it after it has killed every process.

```mermaid
stateDiagram-v2
    [*] --> Running : first start
    Running --> Running : ended, under 5 starts in 60 s
    Running --> Waiting : ended, 5 starts in 60 s
    Waiting --> Running : after 60 s
    Waiting --> Running : again()
    Running --> Stopped : going down
    Waiting --> Stopped : going down
```

### 8.10 The logs

**The kernel log.** `esplog_thread()` mounts the EFI partition on `/esp` as vfat. It removes `ROSLIN2.LOG`, renames `ROSLIN1.LOG` to `ROSLIN2.LOG` and `ROSLIN.LOG` to `ROSLIN1.LOG`. It saves the crash records. It then reads the whole kernel log with `klogctl(3, ...)` into a 4 MiB buffer, and rewrites `ROSLIN.LOG` and syncs it whenever the log's length has changed. It reads every 2 s for the first 60 reads, and every 5 s after that. A machine that stops loses at most the last 5 s of its log.

**Crash records.** `crash_records()` mounts pstore on `/sys/fs/pstore`. It renames `ROSLINCR.LOG` to `ROSLINCR.OLD` when it is larger than 512 KiB. It appends each `dmesg-*` record, with its header line, to `ROSLINCR.LOG`, syncs, and only then removes the record. Removing the record frees its space in the firmware's or reserved memory's store. Other pstore files, such as the console of the last boot, are left alone.

**Messages.** `ros_console_printf()` writes each message to `/dev/kmsg` at level 6, to standard output, and to `/dev/tty0` when the console is not the screen. A message is cut at 1023 characters. The `printf()` lines of `init/roslin-init.cpp` go only to standard output.

**The tasks log.** On a disc boot, `spawn()` asks `roslin_machine_log_fd()` for a pipe and puts it on the program's descriptors 1 and 2. The programs that the program starts inherit the pipe. `log_thread()` reads every pipe and writes whole lines to `/home/.roslin/log/tasks.log`, or to `/run/roslin/tasks.log` when home is not on a disc. A line longer than 1023 bytes is written in pieces. When the log passes 2 MiB, it is renamed `tasks.log.1` and a new one is begun. When the table is full, the program writes to the console.

### 8.11 Stale hibernation images

A kernel that hibernates marks its swap header. The last 10 bytes of the header's 4096-byte page become `S1SUSPEND` and a NUL. An image found at a fresh start was not resumed. Resuming it later, over discs that have changed, would corrupt them. `hibernate_forget_at()` therefore reads 20 bytes at `page * 4096 + 4076`, and when bytes 10 to 19 are `S1SUSPEND` and a NUL, writes back `SWAP-SPACE` or `SWAPSPACE2` with `O_SYNC`.

roslin-init looks at page 0 of every partition of the system's disc, at the place `resume=` and `resume_offset=` name, and, once home is mounted, at the place that `/home/.roslin/hibernate` records as `UUID PAGE`. A recorded `/dev/` device is waited for up to 3 s. `roslin-update` looks in the same places before `apply` and `back`.

### 8.12 The display

`roslin_machine_display()` runs on every disc boot. For up to 10 s (50 times 200 ms), it looks at `card0` to `card7` in `/sys/class/drm`. It skips a card whose driver link contains `appletb`, the Touch Bar, and every writeback output, which puts the picture in memory and not on a screen. It takes the first connector `cardN-*` whose status is `connected`. The first line of its `modes` file gives the preferred width and height.

`roslin_machine_display_again()` looks once more before each start of the desktop. While the machine has outputs and none has a screen, no desktop is started: the machine says so, runs on and looks every 2 s. On a Raspberry Pi every fifth look wakes a monitor that sleeps: the HDMI outputs are taken as connected for 4 s, and one that then gives its description is used (`display_wake()`).

The scale is `roslin.scale`, or 2 when the width is above 2560 and 1 otherwise. In our QEMU on a Mac it is 1 without `roslin.scale`, and wimpd follows the size of the Mac's window. A value outside 1 to 4 becomes 1. roslin-init sets `ROSLIN_DRM_SCALE`, sets `size_arg` to the width and height divided by the scale, and sets `panel_arg` to the width and height. It returns `drm:/dev/dri/cardN`, or `drm` when no output was found.

`dgpu_off()` cuts power to the Radeon on a 2019 MacBook Pro when the Intel GPU is chosen. It acts only when all of these hold: a PCI display device of vendor 0x1002 has no driver, an Intel device of vendor 0x8086 has one, a `cardN-eDP-*` connector is connected within 5 s, the gmux (Apple's chip that switches the panel between the two GPUs) reports major version 5, and the gmux's discrete power port 0x50 reads 3. It removes the Radeon's PCI functions 7 to 0 through `/sys/bus/pci/devices/ADDR/remove`, and then writes 1 and 0 to port 0x50 through the `apple_gmux` debugfs files. `roslin.dgpu=on` leaves the card powered.

### 8.13 The keys and the lid

On a disc boot, `lights_thread()` opens each `/dev/input/event*` device that has `KEY_BRIGHTNESSUP`, `KEY_KBDILLUMUP`, `KEY_VOLUMEUP`, `KEY_PLAYPAUSE` or `KEY_A` (a keyboard), or the switch `SW_LID`, up to 24 devices. It polls for 5 s, or until the keyboard light is due to go out if sooner, and then looks for new devices. It closes a device that has gone.

| Event | Action |
|---|---|
| Brightness up or down | Steps the first `/sys/class/backlight` entry not named `appletb` by a sixteenth of its range, never below one step |
| Any other key, press or repeat | Lights the `*kbd_backlight*` LED to the keyboard's level (half its range, or the level last stepped to) if it is out, and starts its 10 s again; nothing when the level is 0 or the lid is shut |
| No key for 10 s | Puts the keyboard light out |
| Keyboard light up or down | Steps the `/sys/class/leds/*kbd_backlight*` LED by a sixteenth of its range, down to 0. The new level becomes the keyboard's level; 0 leaves the light out until it is stepped up |
| Volume up or down, press or repeat | Sends `louder` or `quieter` to soundd |
| Mute, press only | Sends `mute toggle` to soundd |
| Play-pause, next, previous, stop, press only | Sends `toggle`, `next`, `previous` or `stop` to the music service |
| Lid shut | Remembers and zeroes the panel and keyboard lights, and sends wimpd `SIGUSR1` |
| Lid open | Restores the panel's light (the keyboard's comes on with the next key), and sends wimpd `SIGUSR2` |

`wimpd_blank()` sends a signal only when wimpd's `SigCgt` mask has that signal's bit. The kernel cannot suspend, so the machine keeps running with the lid shut.

The lights themselves, their state and their lock are in `init/lights.h`, which the keys above and the desktop's socket share. On every boot, disc or not, `roslin_machine_lights()` also listens on `/run/roslin/lights.sock` (root's, mode 0666) and answers one connection at a time on a thread of its own, up to 16 request lines each:

| Request | Answer |
|---|---|
| `get` | `light ID LEVEL MAX LEAST NOW NAME` for each light the machine has (`panel`, `keyboard`), then `end`. The keyboard's LEVEL is the level a key lights it to; NOW is what the LED shows this moment |
| `set panel N` | Sets the backlight to N, held to one step and the top; `ok LEVEL` |
| `set keyboard N [quiet]` | Makes N the keyboard's level and, unless `quiet` or the lid is shut, lights it to N now for 10 s; `ok LEVEL` |
| anything else, or no such light | `error WORDS` |

The peer must be root or the desktop's user (`SO_PEERCRED`); any other gets one line of error. A level set there, as a key's, ends the start's 45 s of keeping the panel half lit. The client is !Lights (`apps/lights`, `docs/LIGHTS.md`).

### 8.14 The clean power-off

`roslin_machine_poweroff(restart)` does these steps:

1. An atomic flag lets only the first caller continue. Every later caller pauses for ever.
2. It sets `going_down`, so that nothing is started again, and ignores `SIGTERM`.
3. It sends `SIGTERM` to every process and waits 0.7 s.
4. It sends `SIGKILL` and reaps for up to 3 s (30 times 100 ms), until no process is left.
5. It syncs. For a restart it writes the boot entry that !GPU or `ros gpu` asked for (`roslin_boot_apply()`). It unmounts `/home`, or detaches it.
6. It unmounts everything inside `/roslin/`, last mounted first. It unmounts `/roslin`, and on `EBUSY` retries up to 30 times 100 ms apart, killing again each time. It records the processes still running.
7. It writes `/esp/ROSLINDN.LOG`. If `/roslin` is still mounted, it remounts it read-only and detaches it.
8. It unmounts `/run/roslin-part` and `/esp`, syncs, sends SysRq `u`, waits 0.5 s and calls `reboot()` with `RB_AUTOBOOT` or `RB_POWER_OFF`. With `roslin.reset=sysrq` a restart is made by SysRq `b`, without the devices' own shutdown.

```mermaid
sequenceDiagram
    participant C as Caller
    participant P as roslin_machine_poweroff
    participant A as All processes
    participant F as File systems
    C->>P: power off or restart
    P->>P: first caller only, going_down
    P->>A: SIGTERM, wait 0.7 s
    P->>A: SIGKILL, reap up to 3 s
    P->>F: sync, unmount /home
    P->>F: unmount /roslin, retry up to 30 times
    P->>F: write ROSLINDN.LOG, unmount /esp
    P->>F: SysRq u
    P->>P: reboot()
```

The caller is `signal_thread()`, `fallback_thread()` or the main loop. `fallback_thread()` checks `/run/roslin-stay` every 5 s and restarts the machine at the deadline when the file has not appeared.

### 8.15 Building the image

`build-image.sh` runs on the Mac host.

1. It requires `ROSLIN_SSH_KEYS`, unless `ROSLIN_STAGE_ONLY` or `ROSLIN_PUBLIC=1` is set. A public image holds no key, and `tools/check-public.py` reads every file staged and stops the build when one may not be handed on (`docs/PUBLIC-IMAGE.md`). The file must exist, must not contain `PRIVATE KEY`, and must have a key line. `macmini2018` is accepted only with `ROSLIN_STAGE_ONLY`.
2. It checks the kernel, the loader, `mke2fs`, roslin-init and wimpd, and requires the Linux build to be up to date.
3. It stages the system tree: the programs in `bin`, the resources in `res`, the desktop's own tasks (`!Pinboard`, `!TaskManager`, `!Help`, `!Display`, `!Unlock` and `!Clipboard`) in `bin`, other applications, `!Keyring` and `!HardKey` among them, in `Apps`, the hardware key's shared libraries and musl's loader in `lib`, the new-project templates in `share/templates`, the SDK in `sdk` (unless `ROSLIN_SDK=none`), `ssh/authorized_keys`, `NOTES`, `VERSION` and `install/`. When `roslin-present` is built it goes in `gl/usr/bin`. The Mesa root is unpacked into `gl` unless `ROSLIN_GL_ROOT=none` or `ROSLIN_STAGE_ONLY` is set.
4. It copies the installer's disc tools into `install/tools`, and stages home from `res/Home` and the samples. Unless `ROSLIN_STAGE_ONLY` is set, it makes the home file system.
5. It writes the EFI files: the loader, the kernel, the initrd, `loader.conf` and the entries. For our QEMU and the Raspberry Pi, section 7.7 says what is written instead.
6. With `ROSLIN_STAGE_ONLY` it writes the checksums of the staged tree and stops.
7. It makes the system ext4 without `orphan_file`, and sets every owner to 0:0 with `debugfs`.
8. It makes the FAT32 partition and copies the kernel first, so that the kernel is in one piece.
9. It writes the three partitions into the image at 1 MiB and sets the table with `sgdisk`.
10. It writes the image's SHA-256 and a text file of notes, and keeps the debugging data.

The system partition has no orphan file because a partition with one that went down writable with a deleted file open is refused read-only at the next boot.

### 8.16 Installing on the internal disc

`roslin-install --wipe-internal` runs on a machine booted from the external disc.

1. It requires `roslin.sysuuid`, the disc it started from, the machine's kernel in `/esp`, `/esp/roslin.cpio.gz`, `/esp/EFI/BOOT/BOOTX64.EFI` and the install tools. When the entry it was started from names a Mac (`roslin.machine=`), it refuses a machine that calls itself something else, and takes that Mac's kernel, entries and options alone.
2. It lists the discs and refuses each one that is the boot disc, is neither NVMe nor SATA, is on USB, is removable, is not an `APPLE SSD` (or `QEMU NVMe` under a hypervisor), has sectors other than 512 or 4096 bytes, is smaller than 8 GiB, or has a mounted partition. Exactly one disc must pass, or the one named by `--disc`.
3. It plans a GPT in the disc's sector size: a start at 1 MiB, a 1 GiB EFI partition, a system partition of the source's size rounded up to 256 MiB (at least 32 GiB on a disc of 100 GiB or more, 16 GiB on one of 64 GiB or more), and the rest as home, which must be at least 1 GiB.
4. It hashes every file it will copy, makes the new boot entries, reads the target's first sector, and builds the table twice to check that both builds agree. A `--dry-run` also reads and hashes the whole system partition. Without `--wipe-internal` it stops here.
5. It opens the disc with `O_EXCL`. It zeroes the first and last 4 MiB of the disc and the first 1 MiB of each new partition. It writes the protective MBR, the first table and the backup table, and asks the kernel to read the table with `BLKRRPART`. It waits up to 10 s for the three partition devices.
6. It makes a FAT32 labelled `ROSLIN` with the disc's sector size. It copies the kernel first, then the initrd, the loader and `loader.conf`, checking each copy's SHA-256. It writes the entries with the new partition UUIDs and a `NOTES.TXT`.
7. It copies the system partition raw in 4 MiB blocks and grows its file system to fill the new partition. It makes a new ext4 home labelled `roslin-home`, and fails when that file system is smaller than nine tenths of its partition. With `--protected-home` it instead zeroes the first 16 MiB of the home partition and writes the line `ROSLIN HOME TO BE MADE`, which it reads back, so that the first start makes a protected Home.
8. It reads everything back: both tables' checksums and the three partitions, the kernel's view of their names and UUIDs, the FAT32 boot sector's sector size, each file's SHA-256, the entries, the system's SHA-256 (read with `O_DIRECT`) and its `bin/wimpd`, and the mount of home. It prints `INSTALLED` or `FAILED`.

The options add to these steps:

- With `--hardkey`, `roslin-hardkey install-enrol` enrols the key and shows the recovery code before anything is written. No key enrolled is status 9. Home is then a LUKS2 volume with the ext4 inside it. If that cannot be done, the volume's header is wiped, Home is a plain ext4, and the installer says why.
- With `--choices FILE`, the items that FILE leaves out are removed from the copied system after it was read back whole, and are named in its `.deselected`. The items for other Macs are always left out.
- Unless `--protected-home` is given, the new Home starts as `/roslin/install/home`, without the items not chosen, and each file is read back by its SHA-256.
- The Mac's Wi-Fi firmware is carried over from the running Home when the new one lacks it. When neither has it and the disc has a macOS, the installer refuses with status 2, unless `--no-firmware` or `--protected-home` is given.
- The public keys of `--ssh-key FILE`, or else those of the running Home, go in the new Home's `.ssh/authorized_keys`. The choice in `--keyboard FILE` goes in `ROSLIN.KBD` on the new EFI partition.

The machine's firmware settings are not changed. A Mac starts `\EFI\BOOT\BOOTX64.EFI` on its internal disc when no other disc is chosen.

### 8.17 Updating in place

`roslin-update apply [SUM]` runs in the control shell.

1. It requires `MANIFEST` and an ext4 `/roslin`. With SUM it requires `MANIFEST`'s SHA-256 to match. It forgets stale hibernation images, or refuses.
2. It checks every `MANIFEST` line: no path starting with `/` or holding a `..` component, only the known special paths, and every checksum. A staged initrd or `SYSTEM` that `MANIFEST` does not list is refused. With `list:SYSTEM`, every sent file must be in `SYSTEM`.
3. It checks for room on the staging place, `/home/.roslin-previous`, `/roslin` and `/esp`.
4. It ignores `SIGPIPE` and `SIGHUP` and remounts `/roslin` writable, or refuses with the last update's copies left as they were. It then removes those copies and makes `UNFINISHED`. When the last update was cut off, it keeps that one's copies and `LIST` and adds to them, so that `back` undoes both. With `/run/roslin-sysdir` it remounts only the bind mount.
5. It empties `/roslin/.old` when the boot identifier in its `BOOT` file is not the present one. It records the inodes in use by every process's maps, executable and descriptors.
6. For each file it copies the old version to `/home/.roslin-previous/files` and records `old PATH` or `new PATH` in `LIST`. It writes `PATH.new`, as a hard link when a file with the same checksum was already put in, or as a copy whose checksum it then checks. It gives an in-use old file a second name in `/roslin/.old`, and renames the new file over the old.
7. It copies each `gone:` application to `/home/.roslin-previous/gone` and moves its directory from its place into `/roslin/.old`.
8. With a whole-system list, it removes the files that the kept list names and the new list does not. It removes nothing when more than a quarter of the kept list would go, and never removes guarded paths: `ssh/`, `gl/` (except `gl/usr/bin/roslin-present`), `.old/`, `lost+found/`, `NOTES`, `.manifest` and `.deselected`. Each removed file is first copied to `/home/.roslin-previous/files`, and a directory it leaves empty is removed. It then writes the new kept list. When the removal was refused, the new kept list holds the old names too.
9. Without a whole-system list, it removes nothing, and the names of the sent files join the kept list when one exists.
10. It remounts `/roslin` read-only. On any failure it puts back what was replaced.
11. When the staged initrd differs from `/esp/roslin.cpio.gz`, it writes the boot identifier and the present initrd's sum in `roslin-prev.boot`, and copies the present one to `roslin-prev.cpio.gz` through `roslin-prev.new`. It makes `90-roslin-previous.conf` from the default entry, or from `roslin.conf` where that exists. The new entry's title is "ROSLIN, the previous initrd", its `initrd` line names `/roslin-prev.cpio.gz`, and `roslin.initrd=previous` is added to its options. It skips these two steps when `roslin-prev.cpio.gz` exists and the kernel command line holds `roslin.initrd=previous` or an `initrd=` that names `roslin-prev`, and when `roslin-prev.boot` shows that the present initrd was put in since the machine started, and so has started nothing. It then writes `roslin.new`, checks it and renames it to `roslin.cpio.gz`.
12. It removes the staging files and `UNFINISHED`.

On a machine with no kept list, a whole-system update removes only the known leftovers that `known_leftovers()` names, each only when the file that replaces it is in the new list.

```mermaid
stateDiagram-v2
    [*] --> Checked : every sum and path checked
    Checked --> Refused : any problem
    Checked --> Applying : UNFINISHED made, /roslin rw
    Applying --> PutBack : a step failed
    Applying --> Done : all files replaced, /roslin ro
    PutBack --> [*]
    Done --> [*] : UNFINISHED removed
    Refused --> [*]
```

`roslin-update back` forgets stale images, or refuses, and then puts back every file in `LIST`, with the kept list from before the update.

### 8.18 Bringing Home up to date

The release's Home is on the system partition as `/roslin/install/home`, with `home.list` (each file's SHA-256) and `home.history` (the contents that earlier releases had, by path). `homemerge start` runs with each desktop of a disc boot, as the desktop's user. It waits 20 s at the lowest priority and ends at once when its record names this release.

1. It takes its lock in `/home/.roslin/HomeMerge`. If a journal is there, it finds which of its files were done and finishes that merge first.
2. It compares each path's recorded sum, the sum of Home's file and the release's. A file as recorded is replaced, or taken out when the release has dropped it. A file the user changed is left, and a new version goes beside it as `Name-rrNN`. A file the user deleted stays deleted. With no record, a file whose sum is in `home.history` counts as the release's, and any other as the user's.
3. It checks for room, with 256 MiB to spare. Without the room for copies of what it replaces it keeps none, and takes nothing out. Without the room for the new files it changes nothing.
4. In batches of 64 files it writes the new files in its own folder, checks each sum, writes the journal and syncs. It then links each old file into `kept` and renames the new one over it, after reading the old one once more to see that the user has not just saved it.
5. It writes the record last, then the report, and becomes `homemerge-window`, which shows the report's first lines.

`homemerge undo` puts back the files that the last merge changed and the user has not changed since. `homemerge start` then leaves Home so until the next release, and `homemerge merge` merges the same release again. `homemerge bring NAME` puts back a file or folder of the release's that was deleted. The rules, the first merge and the tests are in `docs/HOME-MERGE.md`.

## 9. Concurrency and resources

roslin-init has many threads in one process:

| Thread | Work |
|---|---|
| Main | Spawns programs and runs the reaping loop |
| `signal_thread()` | Reads the signal pipe and calls the power-off |
| `fallback_thread()` | The timed restart |
| The heat guard and `guard_watch()` | Readings twice a second, and the 5 s watchdog |
| `esplog_thread()` | The kernel log on the EFI partition |
| `net_thread()` and the DHCP `keep()` thread | The DHCP client |
| The SNTP `keep()` thread and the `say_on()` threads | The SNTP client and the copying of the clients' output |
| `time_status_thread()` | The time status, only with `roslin.priv=off` |
| `wifi_thread()` | roslin-netd |
| `lights_thread()` | The keys and the lid |
| `lights_socket_thread()` | The lights' socket |
| The `keep()` threads for roslin-btd, the service manager and the mount service | Each program's restarts |
| `shell_thread()` | What !Services asks of the control shell |
| `porter()` | Opens the devices that wimpd asks for |
| `nvme_again()` | One more look for an NVMe drive that was slow to start |
| `present_watch()` | The presenter |
| `log_thread()` | The tasks log |
| The keyring and shares threads | !Keyring and the shares |
| `Kept` retry threads | One delayed start each |

These guards apply:

- `Kept::mu` guards each record's counters, because the main loop and a retry thread both start the program.
- `present_lock` guards the presenter's state. No other lock is taken while it is held (HLD-R03).
- `log_lock` guards the tasks log table. Only `log_thread()` removes or changes an entry in use.
- `going_down`, `wimpd_pid`, `kr_ctl_new` and `kr_want_unlock` are atomics.
- An atomic flag makes the power-off run once.
- `ros_cmdline_value()` uses thread-local buffers, because the heat guard calls it twice a second.
- Only the main thread changes the environment, with `setenv()` and `unsetenv()`. The threads that `init/machine.c` started are already running at that point, and the keys thread reads `ROSLIN_SOUNDD` with `getenv()`. The main loop also sets `ROSLIN_BLANK` and `ROSLIN_BLANK_STATE` at each start of wimpd while those threads run.

Every child of roslin-init is reaped by the main loop. A thread that watches a process (`keep()`, `wifi_thread()`, `present_watch()`) therefore tests for a zombie in `/proc/PID/stat`. `present_watch()` kills wimpd with `kill()` and does not call `system()`, which would wait for a child that the main loop might reap first.

## 10. Errors and failure

roslin-init reports almost every failure on the console and in the kernel log, and carries on.

| Failure | Behaviour |
|---|---|
| No system partition | `ERROR: no partition U (roslin.sysuuid)`. The rest of the boot runs |
| The system will not mount read-only | One writable mount to finish the last shutdown's work. If it then will not go read-only, it stays writable with a `WARNING` |
| Home will not mount | `roslin-e2fsck -f -p` is run on it once and the mount is tried again. That makes only the repairs that need no answer |
| Home still will not mount, or its partition is not found in 20 s | `/home` is a tmpfs, reported as "home is in memory". Before any desktop, `!TaskManager --home-refused` or `--home-missing` says so and asks: Restart, Power off, or Carry on with the empty Home. A protected Home gets no desktop instead |
| No Home was asked for (`roslin.homeuuid`) | `/home` is a tmpfs, and nothing is asked |
| The EFI partition will not mount | "no log on DEV", and no ESP logs |
| No `sshd` or `sh` | "no control shell" |
| No built-in login keys | The keys in Home are used, or the shell stays off |
| A program cannot be started | `roslin-init: cannot start X: REASON`, and `spawn()` returns -1 |
| No screen is connected | "display: no screen is connected: the desktop starts when there is one". The machine runs on and looks again |
| No card has an output | "display: no connected output found: wimpd tries card0" |
| The heat guard does not start on real hardware | The processor is held to its base clock and half its performance |
| The heat guard stops reading | After 60 s: SysRq `s`, 2 s, SysRq `b`, 5 s, then `reboot(RB_AUTOBOOT)` |
| The presenter ends early | wimpd is killed and the next desktop draws on the card itself |
| The presenter ends later | Started again, up to 6 starts in all |
| wimpd keeps dying | The five-deaths rule (section 8.5) |
| `/roslin` will not unmount at power-off | Recorded in `ROSLINDN.LOG`, then remount read-only, detach and SysRq `u` |
| A hibernation mark cannot be removed | An `ERROR` that tells the user not to boot with `resume=` |
| No share on `/host` | "no share on /host", on a virtual-machine boot |

`roslin-install` refuses with a numbered status and "nothing was written" before it writes anything. After it has begun writing, a failure returns 7, and a read-back mismatch prints `WRONG` for each fault and returns 8.

`roslin-update` refuses on any checksum, path or room problem before it changes anything. A failure during `apply` puts back what was replaced. `UNFINISHED` remains when an apply is cut off, and `status` and the next `apply` report it. `apply` and `back` refuse while a stale hibernation mark cannot be removed.

## 11. Configuration

### 11.1 Kernel command-line words read by roslin-init

| Word | Meaning | Default |
|---|---|---|
| `roslin.home=DIR` | ROSLIN's own directory | `/roslin` on a disc boot, `/host/RL` otherwise |
| `roslin.theme=NAME` | The theme, used until the user chooses one in `Choices/Appearance` | `Classic` |
| `roslin.display=SPEC` | wimpd's display | The found display on a disc boot, `drm` otherwise |
| `roslin.run=CMD,ARG,...` | The session command | None |
| `roslin.poweroff` | Power off when the session command ends | Off |
| `roslin.soundd=root` | soundd runs as root | user 102 |
| `roslin.desktop=root\|user` | The desktop runs as root; or as its own user although the system is on a USB disc | user 1000 |
| `roslin.capture=off` | Nothing can take pictures of the screen | !Capture may |
| `roslin.sound=OUT` | soundd's output: `choice`, `device`, `file:PATH` or `none` | `choice` |
| `roslin.control` | Pass `--control` to wimpd | Off |
| `roslin.sysuuid=UUID` | The system partition. It makes the boot a disc boot | None |
| `roslin.homeuuid=UUID` | The home partition | None |
| `roslin.sysdir=DIR`, `roslin.homedir=DIR` | System or home as a directory on a partition | None |
| `roslin.gpu=amd\|intel\|none` | The GPU, with `rosgd.gpuswitch` | `amd` |
| `roslin.dgpu=on` | Leave the unused Radeon powered | Off |
| `roslin.scale=N` | Display pixels per desktop pixel, 1 to 4 | 2 above 2560 pixels wide, else 1 |
| `roslin.present=on` | Use the GPU presenter | Off |
| `roslin.blank=MIN` | The blanker's delay, clamped to 0 to 600 | 10 on a real machine's disc boot, else 0 |
| `roslin.fallback=MIN` | The timed restart | Off |
| `roslin.nonet`, `roslin.nossh` | No network, no control shell whatever keys have been let in | Off |
| `roslin.nofw` | Do not load the inbound firewall | Off |
| `roslin.net` | The network on a virtual-machine boot | Off |
| `roslin.priv=off` | Run the network programs as root | Off |
| `roslin.nowifi`, `roslin.wifimod=NAME` | No Wi-Fi, or another driver | `brcmfmac` |
| `roslin.nofirmwaretake` | Do not take the Wi-Fi firmware from the Mac's macOS | Off |
| `roslin.nobluetooth` | Do not start roslin-btd | Off |
| `roslin.nogrowhome` | Do not grow Home to fill its disc | Off |
| `roslin.reset=sysrq` | End a restart with SysRq `b` | Off |
| `roslin.machine=NAME` | The Mac that the boot entry is for, for `roslin-install` and the boot entries | None |
| `roslin.mac`, `roslin.maczone=ZONE`, `roslin.mackeys=LAYOUTS` | ROSLIN.app's: the shared folder, the clipboard and Quit; and a new Home's first time zone and keyboard | Off |
| `roslin.initrd=previous` | Marks a boot from the previous initrd, for `roslin-update` | None |
| `roslin.unlock=console` | Ask for a protected Home's PIN on the console in place of the drawn prompt | The drawn prompt |
| `roslin.testkey=PROGRAM,ARG...`, `roslin.testcode=PATH`, `roslin.vmhome=DEVICE` | The tests' software key, a first start's code written to PATH, and a virtual disc as Home. Each is obeyed only with `roslin.control` | None |
| `resume=`, `resume_offset=` | Places examined for stale hibernation images | None |

`roslin.home`, `roslin.theme`, `roslin.display`, `roslin.run` and `roslin.sound` are read by `arg()` in `init/roslin-init.cpp`, which takes the first occurrence. `roslin.poweroff` and `roslin.control` are read by `flag()` through `roslin_cmdline_word()` and must stand as bare words. A word is ended by a space, a tab, a line end or the end of the line, so the last word of `/proc/cmdline` is found too. The words that take a value elsewhere are read by `ros_cmdline_value()`, which takes the last occurrence, so that a boot entry's options override the kernel's built-in line. The words that are only tested for presence, such as `roslin.nonet`, `roslin.nossh`, `roslin.net`, `roslin.nowifi` and `rosgd.gpuswitch`, are read by `ros_cmdline_has()`, which accepts the word alone or with a value.

### 11.2 Words for BOX's code

| Word | Meaning | Default |
|---|---|---|
| `rosgd.governor=NAME[,PREF]` | The frequency governor and energy preference | `powersave` with the `intel_pstate` and `amd-pstate-epp` drivers; with any other, the kernel's own choice |
| `rosgd.turbo=off` | Turn off turbo (`intel_pstate/no_turbo`) | On |
| `rosgd.cpumax=N` | `intel_pstate/max_perf_pct`, 20 to 100 | Not set |
| `rosgd.tempmax=C` | The package's limit | 80 C |
| `rosgd.heat=FIRST,SECOND` or `blind` | The GPU marks, or blind mode | 85 C and 95 C |
| `rosgd.fancurve=LOW,HIGH` | The fan curve on T2 Macs | Set by the guard |
| `rosgd.gpuswitch`, `rosgd.gpumod` | Load a GPU driver | Off |
| `rosgd.modules=A,B,...` | More kernel modules to load with the GPU's | None |
| `rosgd.thunderbolt=off` | Leave Thunderbolt devices waiting, not let in | They are let in |
| `rosgd.ntp` | Network time: `off`, `on` or a server list | From `/home/Choices/Time` |

The `macbookpro16` image's entries add `rosgd.tempmax=78 rosgd.ntp roslin.sound=choice` and the ramoops words that reserve memory for crash records. The `macmini2018` tree uses `rosgd.ntp roslin.sound=choice`. `options_for()` in `build-image.sh` has each Mac's words.

### 11.3 Files

| File | Read for |
|---|---|
| `$home/Session` | The session |
| `$ROSLIN_HOME/Choices/Appearance` | wimpd's `--choices` |
| `$ROSLIN_HOME/Choices/IconBar` | `Clock off`, `Lights off` and `CPUMon off` |
| `$ROSLIN_HOME/Choices/Time` | `TZ` |
| `/home/Choices/Time` | `rosgd.ntp` when it is not on the command line |
| `/home/.roslin/hibernate` | A recorded hibernation image |
| `/roslin/ssh/developer`, on the read-only system partition (`ros developer on` makes the partition writable only while it writes it; a `developer` file in `/home/.ssh` is ignored, and roslin-init says so: [ROSLIN security](../02-security.md#53-the-control-shell-and-developer-mode)) | Developer mode |
| `/roslin/ssh/authorized_keys` | The control shell's built-in login keys: none in a public image |
| `/home/.ssh/authorized_keys` | The login keys the user has let in, or the spare copy of the built-in ones |
| `/esp/ROSLIN/authorized_keys` | Login keys offered, for the user to let in |
| `/home/.roslin/Firmware` | The radio's firmware |

### 11.4 Image build settings

`build-image.sh` reads `ROSLIN_SSH_KEYS` (required but for a public image), `ROSLIN_PUBLIC`, `ROSLIN_KERNEL`, `ROSLIN_LOADER`, `ROSLIN_E2FSPROGS`, `ROSLIN_ESP_MIB` (512), `ROSLIN_HOME_MIB` (1024), `ROSLIN_SYS_MIB`, `ROSLIN_IMAGE_NAME`, `ROSLIN_STAGE_ONLY`, `ROSLIN_RESTAGE`, `ROSLIN_SDK`, `ROSLIN_GL_ROOT`, `ROSLIN_SOUNDFONT`, `ROSLIN_SOUNDFONT_STORE`, `ROSLIN_SAMPLES_GALLERY`, `ROSLIN_OPTIONS`, `ROSLIN_SYS_UUID` and `ROSLIN_HOME_UUID`. With `ROSLIN_STAGE_ONLY` it also reads `ROSLIN_CACHES`, `ROSLIN_STICK_DOCUMENTS`, `ROSLIN_FILMS` and `ROSLIN_PRIVATE` for the stamp that decides whether a staged tree can be used again. [The build and test system](K20-build-test.md#114-image-and-update-variables) lists the rest, with the Raspberry Pi's, the public image's and those of a build that ROSLINSRC made.

## 12. Security

The privilege model of the system is in [who runs as whom](../01-high-level-design.md#102-who-runs-as-whom).

- The DHCP client (user 103), the SNTP client (user 104) and roslin-netd (user 103) run as users other than root. Each has exact ambient capabilities, a trimmed bounding set, `no_new_privs`, a null standard input and its standard error on the kernel log (HLD-R22).
- wimpd, the session's programs, the restart box and `!Keyring` run as the desktop's user (`init/desktop.c`): 1000 on a disc boot, the owner of ROSLIN's folder in a virtual machine on a share, root with `roslin.priv=off`, `roslin.desktop=root`, a system on a USB disc (without `roslin.desktop=user`), or a `/roslin/bin/wimpd` from before the porter (put back by `roslin-update back`). They have groups render and desk, no capabilities and `no_new_privs`. wimpd's input devices, card and the box's shared memory are opened by a porter thread of roslin-init and passed on descriptor 4 (`ROSLIN_PORTER_FD`); it opens only `/dev/input/eventN`, `/dev/dri/cardN` and `/dev/rosgd-shm`, checked by device number. Before each start of wimpd, roslin-init makes `/run/roslin/user` (`ROSLIN_RUN`) and `/run/roslin/wimp` the desktop's, with `/run/roslin/blank` and `/run/roslin/lock`; gives the render nodes and a video decoder's nodes group 112, mode 0660, and the processors' energy preference files (where there are none, their `scaling_min_freq`; never `scaling_max_freq`, by which the heat guard holds them) to the desktop's user; and on a disc boot gives Home's files to it (all of Home the first time, marked in `/home/.roslin/desktop-owner`; the top two levels after), with Home's top root's, group the desktop's, mode 1775. `.roslin`, `.ssh`, `.roslin-update` and `.roslin-previous` at Home's top must be root's folders or are moved aside (`roslin_home_keep`). `.roslin` is made 0755, and `.roslin/Python`, pip's user base, is made if it is not there and given to the desktop's user with what it holds (`state_folders`). The desktop's user is chosen once, and a thread that asks meanwhile waits (`roslin_desktop_uid`). Ctrl-S does not stop the text console, and roslin-init's writes to a screen never wait (`roslin_console_never_stops`). The control shell's `HOME` is `/root`, not Home, so that its root login runs no file of the user's.
- A client never holds the console, so a compromised packet parser cannot read what is typed there.
- The keeper, the presenter and the control shell run as root. soundd is user 102 with no capability (`roslin_soundd_start()`, `init/desktop.c`), beatdropd is user 106, roslin-btd is user 107, and `roslin-media serve`, which alone may open our QEMU's film ports, is user 108. The presenter runs in the `/roslin/gl` chroot with `no_new_privs`; its socket is `/run/roslin/wimp/present.sock`, in wimpd's folder.
- The `protected_*` settings forbid a hard link to a file the user cannot write, and forbid following or writing through another user's link, file or FIFO in a sticky directory.
- `roslin_service_folder()` makes `/home/.roslin` root's with mode 0755. It gives a service only the regular files in its folder that have one link, opened with `O_PATH | O_NOFOLLOW` and changed through the descriptor. A hostile service cannot get another file by making a hard link to it.
- The tasks log is mode 0600 in a 0700 folder, and the presenter's log is in `/run/roslin`. No log has a fixed name in `/tmp`.
- `/run/roslin` is mode 0700 at early boot and 0711 once a service starts.
- The control shell accepts only keys. Its keys come only from the image's `ssh/authorized_keys` or root's own folder in Home, and without one it is off. `build-image.sh` refuses a private key. Our own machines' images carry login keys, so they are not for publishing; a public image has none, and `build-image.sh` checks it.
- Developer mode needs a root-owned regular file in a root-owned directory that has no group or other permission bits (HLD-R12). The boot word `roslin.control` also enables wimpd's control requests.
- The keyring manager's connection is a socket pair passed only by roslin-init.
- The kick file and the status files are written whole and renamed into place.

## 13. Limits and performance

| Limit | Value |
|---|---|
| Command line read | 4096 bytes |
| A `ros_cmdline_value()` value | 255 characters |
| A console message | 1023 characters |
| Wait for wimpd's socket | 5 s (200 times 25 ms) |
| Wait for the presenter's socket | 2 s (80 times 25 ms) |
| Reap after wimpd ends | 2 s (40 times 50 ms) |
| After a death: `SIGTERM` then `SIGKILL` | 2 s, then up to 3 s (60 times 50 ms) |
| wimpd deaths before the desktop stops | 5 in 60 s |
| `Kept` restarts | 5 in 60 s, then 1 a minute |
| Client and roslin-netd restarts | Checked every 2 s. 2 s before starts 2 to 6, and 30 s before later ones |
| Power-off | 0.7 s after `SIGTERM`, 3 s after `SIGKILL`, 30 retries of 100 ms for `/roslin`, 0.5 s after SysRq `u` |
| Partition search | 30 s at 5 a second for the system, 20 s (or 1 s) for home |
| Recorded hibernation device | 3 s |
| Partitions listed, mounts unmounted inside `/roslin/` | 64 each |
| Display search | 10 s (50 times 200 ms) over `card0` to `card7` |
| Scale | 1 to 4 |
| Panel wait in `dgpu_off()` | 5 s |
| Kernel log buffer | 4 MiB, read every 2 s for 60 reads and then every 5 s |
| Crash log | Rotated above 512 KiB, with a 1 MiB record buffer |
| Tasks log | 64 pipes, 1024-byte line buffers, rotated above 2 MiB |
| Time status, kick watch | 5 s, 1 s |
| Heat watchdog | Polls every 5 s, acts after 60 s without a reading |
| DHCP | 16 interfaces, scanned every 2 s |
| Input devices | 24, rescanned every 5 s |
| Light step | A sixteenth of the range |
| Keyring thread, shares thread | 300 ms poll, 3 s check with a 2000 ms limit |
| Blank delay | 0 to 600 minutes |
| Presenter | Early-failure window 8 s, up to 6 starts |
| Bar tasks | 200 ms apart |
| Fall-back | Checked every 5 s |
| Image | EFI 512 MiB, home 1024 MiB by default |
| Installer | EFI 1 GiB. System rounded up to 256 MiB, and at least 32 GiB on a disc of 100 GiB or more, 16 GiB on one of 64 GiB or more. Home at least 1 GiB. Disc at least 8 GiB, with 512 or 4096-byte sectors. 4 MiB copy blocks. 10 s wait for the new partitions |
| Update | No removal when more than a quarter of the kept list would go |

## 14. Verification

The suites `privtest`, `updatetest` and `nettest` are named in `tests/suites.tab` (HLD-R28). The boot tests run under QEMU. `tests/run-vm.sh` starts `tests/vmtest.py`, which boots roslin-init with a 9p share. `tests/run-image.sh` boots the disc image that `tools/build-image.sh` builds, one named phase at a time.

| Test | What it covers | Requirements |
|---|---|---|
| `tests/vmtest.py` (default) | Boots roslin-init with a 9p share and runs `disptest` with `roslin.control`, `roslin.run` and `roslin.poweroff` | K12-R18, K12-R36 |
| `tests/vmtest.py --desktop` | The default session, the shutdown to the restart box, and Restart | K12-R16, K12-R17 |
| `tests/vmtest.py --restart` | wimpd killed: roslin-init restarts wimpd and the session | K12-R14 |
| `tests/vmtest.py --time` | DHCP and SNTP set a clock that starts in 2001, and `TZ` from `Choices/Time` | K12-R08, K12-R09 |
| `tests/vmtest.py --shares`, `--keyring` | The keyring unlock and the mounting of shares | K12-R30 |
| `tests/run-image.sh live` | A disc boot with the heat guard blind, the discs, the network, SSH, the desktop, the ESP log and Ctrl-Alt-Delete, then wimpd killed and `ros poweroff` | K12-R01, K12-R04, K12-R14, K12-R22, K12-R23, K12-R25, K12-R27 |
| `tests/run-image.sh refuse` | The installer's refusals | K12-R32 |
| `tests/run-image.sh install512`, `install4096` | Dry run and install on 512 and 4096-byte discs, and a boot from the internal disc alone | K12-R32 |
| `tests/run-image.sh pad` | `roslin.scale=2`, a late touchpad and `ros reboot` | K12-R23 |
| `tests/run-image.sh fallback` | The fall-back restart, and `ros stay` | K12-R24 |
| `tests/run-image.sh update` | `roslin-update` apply, status and back, and the presenter's fall-back | K12-R20, K12-R33, K12-R34, K12-R35 |
| `tests/run-image.sh orphan` | A system partition left with deleted open files, and the spare keys | K12-R05, K12-R26 |
| `tests/run-image.sh crash` | A pstore record saved to `ROSLINCR.LOG` | K12-R28 |
| `tests/run-image.sh blank` | The blanker, `ros hibernate`, and a made-up hibernation mark removed | K12-R07 |
| `tests/vmtest.py --hardkey` | Twelve boots over one virtual disc as Home: no key, a protected Home opened by the key and by the code, a first start, an encryption in place, the lock screen and the keyring opened by the key | K12-R37, K12-R38 |
| `hardkey-nokey` | A machine with no key enrolled starts as before; the control shell's host key | K12-R06 |
| `tests/vmtest.py --badhome` | A Home that cannot be mounted: Home in memory, and the question before the desktop starts | K12-R06 |
| `discs` | The mount service as roslin-init starts it, with its two capabilities | K12-R40 |
| `privtest` (`tests/privtest.c`) | `roslin_spawn_as()` as user 103 with the DHCP client's capabilities and as user 104 with `CAP_SYS_TIME`, their standard descriptors, and `roslin_service_folder()` against a hostile folder | K12-R08, K12-R09, K12-R11, K12-R12 |
| `updatetest` (`tests/updatetest.c`) | `roslin-update room` on sparse trees | None directly |
| `nettest` (`tests/nettest.cpp`) | roslin-netd against a made-up `wpa_supplicant`, started by `roslin_spawn_as()` with no capabilities | None directly |

The heat guard in `tests/run-image.sh live` runs blind, which is a different case from a guard thread that does not start. No automated test covers K12-R02, K12-R03, K12-R10, K12-R13, K12-R15, K12-R19, K12-R21, K12-R29 or K12-R31 directly.

## 15. Known limitations

- The keeper and the presenter still run as root. The machine's state is in `/home/.roslin`, guarded by its owner and Home's sticky top, not on a partition of its own.
- `/etc/passwd` gives both `root` and `box` uid 0, and `sshd` runs with `StrictModes no`.
- Hibernation is not implemented. `ros hibernate` reports the reasons it cannot be done. Only the forgetting of stale images exists.
- The kernel cannot suspend. With the lid shut the machine keeps running with its lights off and wimpd blanked.
- The `printf()` lines of `init/roslin-init.cpp`, such as "started X" and "wimpd ended", go only to the console. They are not in the kernel log, so `ros log` does not show them.
- `power_off()` in `init/roslin-init.cpp` only syncs and calls `reboot()`. It is used for `roslin.poweroff`, for `ECHILD`, for the fifth wimpd death on a virtual machine, and for the virtual machine's power-off cases. It does not unmount the discs.
- With `roslin.run` and without `roslin.poweroff`, the end of the command changes nothing and the desktop keeps running.
- Only one partition can hold `roslin.sysdir` and `roslin.homedir`. A second gives `EBUSY`.
- The EFI partition must be on the system's disc.
- On a virtual-machine boot without `roslin.net`, `/run/roslin` stays at mode 0700.
- `build-image.sh` makes no image for `macmini2018` alone: it stages its tree only, and the image for that Mac is `macs`.
- `roslin-install` accepts only Apple's own SSDs, or QEMU's NVMe under a hypervisor.
- `roslin-update` does not protect a program started between its scan of open files and the replacement. Updates are not signed and never carry a kernel.
- `dgpu_off()` depends on the `apple_gmux` debugfs files and gmux version 5.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), especially [the boot sequence](../01-high-level-design.md#9-the-boot-sequence), [security and privilege](../01-high-level-design.md#10-security-and-privilege) and [the layout of a machine](../01-high-level-design.md#111-the-layout-of-a-machine)
- [The glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md)
- [The Wimp protocol](K02-wimp-protocol.md)
- [The Wimp client library](K03-libriscos-wimp.md)
- [The look](K10-gfx-look.md)
- [The presenter and the displays](K11-presenter-display.md)
- [Sound](K16-sound.md)
- [netd and networking](K17-netd.md)
- [Services, the firewall and the BEAM runtimes](K21-services.md)
- [The Filer](K18-filer.md)
- [Build, packaging and test](K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md)
- [Appearance and Display](../minor/M02-appearance-display.md)
- [Network settings and the Keyring](../minor/M03-network-keyring.md)
- [The hardware key, the protected Home and the lock screen](../minor/M17-hardkey.md)
- [Desktop gadgets](../minor/M13-gadgets.md)
