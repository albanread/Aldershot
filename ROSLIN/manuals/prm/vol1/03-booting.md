# Booting

## Introduction and Overview

A ROSLIN machine boots a Linux kernel, which runs `roslin-init` as process 1 from an initrd. roslin-init mounts the basic file systems, starts the heat guard before anything else, mounts the discs, starts the machine's services and the desktop, reaps every process, and powers the machine off or restarts it cleanly.

There is no RISC OS boot sequence: no `!Boot` application for the machine, no module initialisation, no CMOS. Each application directory still has its own `!Boot` and `!Run` files, and ROSLIN obeys them as RISC OS does, under the rules given in *Booting an application* below.

This chapter describes the boot as a program sees it: the order in which things start, the environment they start with, how the desktop is started again, the kernel command line, and how applications are booted and run. The code is `init/roslin-init.cpp`, `init/machine.c`, `init/desktop.c` and `init/priv.c`, and the application rules are in `libriscos/os.cpp`.

## Technical details

### Two kinds of boot

The same roslin-init serves two kinds of boot:

| Kind | When | Where the system and the home are |
|---|---|---|
| Disc boot | The kernel command line has `roslin.sysuuid` | The system partition, read-only on `/roslin`, and the home partition on `/home` |
| Virtual-machine boot | Any other boot | A 9p share mounted on `/host`. ROSLIN's own directory and the home are one folder on it, by default `/host/RL` |

On a disc boot every program's output is collected into the tasks log, `/home/.roslin/log/tasks.log`, which only root can read. On a virtual-machine boot every program writes to the console, and there is no tasks log, no presenter and no control shell.

### The order of the boot

```mermaid
sequenceDiagram
    participant K as Kernel
    participant I as roslin-init
    participant S as Services
    participant W as wimpd
    participant D as Session
    K->>I: run /init
    I->>I: mounts and heat guard
    I->>S: network and firewall
    I->>S: soundd and keeper
    I->>W: start wimpd
    I->>D: start the session
    W-->>I: exit status
```

*The order in which roslin-init starts the machine*

1. roslin-init mounts `/dev` (devtmpfs), `/proc`, `/sys`, a tmpfs on `/tmp` with mode 1777, `/dev/pts`, a tmpfs on `/dev/shm`, and a tmpfs on `/run`. It creates `/run/roslin` with mode 0700 (0711 once the desktop's user is known), takes `/dev/console` as descriptors 0, 1 and 2, and sets the kernel's link-protection settings.
2. It sets the processor's frequency governor and starts the *heat guard*, which keeps the processor package at or below its temperature limit. On real hardware a watchdog restarts the machine if the guard takes no reading for 60 s.
3. It makes Ctrl-Alt-Delete a clean power-off and `SIGUSR2` a clean restart.
4. On a disc boot it finds the partitions by their GPT identifiers, mounts the system read-only on `/roslin`, keeps the kernel's log on the EFI partition, and, if the clock starts earlier than the last known time, advances it to that time. It mounts a plain home on `/home`. A home that will not mount is checked and repaired, and tried again. When no home mounts, `/home` is a tmpfs, and the desktop first asks what to do (see *When Home will not open* below). On a virtual-machine boot it mounts the host's share on `/host`.
5. On a disc boot, unless `roslin.nonet` is given, it loads the inbound firewall while only the loopback interface is up. It then starts the control shell (sshd on port 2222) if a key has been let in, DHCP and network time as unprivileged processes, the laptop's keys and lid, and the GPU driver.
6. A home protected by a hardware key is opened and mounted here, after the start-up prompt. Volume 4 describes the hardware key.
7. It starts the Wi-Fi driver and roslin-netd, the owner of the Bluetooth radio (`roslin-btd`) and the mount service for removable discs.
8. It sets the environment every program inherits (see *The environment* below) and prints `roslin-init: home H, theme T, display D`. On a disc boot it then starts the service manager (`roslin-services`).
9. It starts soundd and the keyring's keeper. It restarts each of them when it ends, immediately up to five times in 60 s and then once a minute.
10. It runs the desktop loop (see *One run of the desktop* below).

The control shell starts before the GPU driver is loaded, so that a driver that hangs still leaves a way into the machine. On a machine where no key has been let in it does not start, and its port is shut: the user turns it on in !Services' Remote shell pane.

### When Home will not open

When the kernel command line names a plain home partition and it is not found or will not mount, the first desktop shows only a box about Home, which !TaskManager draws (`--home-missing` or `--home-refused`). The box asks whether to go on with an empty Home in memory, whose contents are lost when the machine is turned off. The session starts when the user clicks *Carry on*. If the box ends with no answer, the desktop starts without it. A machine whose session is a `roslin.run` command does not ask.

### The environment

roslin-init sets this environment for every program it starts:

| Variable | Value |
|---|---|
| `PATH` | `$home/bin` |
| `HOME`, `ROSLIN_HOME` | `$home`. On a disc boot both are `/home` |
| `ROSLIN_RES` | `$home/res` |
| `ROSLIN_WIMPD` | `/run/roslin/wimp/sock`, in a folder that only the desktop's user can use (0700) |
| `ROSLIN_SOUNDD` | `/tmp/roslin-soundd.sock` |
| `ROSLIN_SOUND` | The value of `roslin.sound`, or `choice` |
| `ROSLIN_DISCS` | `Home=/home;System=/roslin`, on a disc boot with the system mounted |
| `ROSLIN_DRM_SCALE` | The display scale, on a disc boot with a display found |
| `ROSLIN_BLANK` | The screen blanker's delay in minutes |
| `TZ` | The zone named in `$ROSLIN_HOME/Choices/Time`, when that file names one |

Here `$home` is ROSLIN's own directory. This is `roslin.home` if it is given, otherwise `/roslin` on a disc boot or `/host/RL` on a virtual-machine boot.

### One run of the desktop

Each pass of roslin-init's main loop is one run of wimpd.

1. roslin-init removes `/run/roslin/wimp/sock`. On a disc boot with no screen connected, and no `roslin.display`, it then waits for a screen while the rest of the machine runs.
2. It starts `$home/bin/wimpd --theme T --display D --choices $ROSLIN_HOME/Choices/Appearance`. With the GPU presenter it adds `--size`, `--panel` and `--presenter /run/roslin/wimp/present.sock`. It adds `--control` only when `roslin.control` is on the command line or developer mode is on. It waits up to 5 s for wimpd's socket.
3. With the presenter, it starts `roslin-present` in the Mesa root `/roslin/gl`. If the presenter ends within 8 s of its first start, wimpd draws on the display card itself in the next desktop.
4. If the keyring exists and is still locked, it starts !Keyring to ask for the passphrase.
5. It starts the *session*, the desktop's first tasks (see *The session* below).
6. It reaps children until wimpd ends, and then for up to 2 s more.
7. It acts on wimpd's exit status.

### wimpd's exit status

wimpd ends with one of the `WD_EXIT_*` values of `proto/wimpd_proto.h`, and roslin-init acts on it:

| Status | Value | What roslin-init does |
|---|---|---|
| `WD_EXIT_QUIT` | 0 | Powers the machine off |
| `WD_EXIT_SHUTDOWN` | 10 | Starts wimpd again with only the restart box (`!TaskManager --restart-box`) when the Task Manager is installed, and otherwise powers off |
| `WD_EXIT_EXIT` | 11 | Starts the desktop and its session again |
| `WD_EXIT_RESTART` | 12 | Restarts the machine |
| `WD_EXIT_POWEROFF` | 13 | Powers the machine off |
| Any other status, or a signal | - | Treats wimpd as having died |

```mermaid
flowchart TD
    Code{wimpd exit status}
    Desktop[Start desktop again]
    Box[Restart box]
    Power[Power off or restart]
    Died{Fifth death in 60 s}
    Stop[Stop the desktop]
    Code -->|11| Desktop
    Code -->|10| Box
    Code -->|0, 12, 13| Power
    Code -->|other| Died
    Died -->|no| Desktop
    Died -->|yes| Stop
```

*What roslin-init does when wimpd ends*

When wimpd has died, roslin-init sends `SIGTERM` to every remaining process, reaps for up to 2 s, sends `SIGKILL` and reaps for up to 3 s more. It starts the control shell again, restarts soundd and the keeper, and starts the desktop and its session again. At the fifth death within 60 s it stops. On a disc boot it keeps the machine up with no desktop, so that the control shell can reach it, and on a virtual-machine boot it powers off.

Every task ends with wimpd, because each finds its socket closed and ends with exit status 71 (`WIMP_EXIT_DESKTOP_GONE`). A program that keeps state should save it when it receives Message_PreQuit and Message_Quit, as on RISC OS, because it cannot rely on running after wimpd has ended.

### The session

The session is the set of tasks started with each desktop. roslin-init takes the first of these that applies:

1. In restart-box mode, only `!TaskManager/!RunImage --restart-box`. While Home is in question, only the box about Home.
2. With `roslin.run=CMD,ARG,...` on the kernel command line, that command, its words split at commas. A first word that does not start with `/` is taken from `$home/bin/`. With `roslin.poweroff` as well, the machine powers off when the command ends.
3. Otherwise, each line of the file `$home/Session` that is not empty and does not start with `#`, split at spaces, with the same rule for the first word.
4. Otherwise, the default tasks: `!Pinboard`, `filer`, `!Display` and `!TaskManager` from `$home/bin`, and then `!Clock`, `!Battery` (on a machine with a battery), `!Lights` (on a machine with a light to set) and `!CPUMon` from `$home/Apps`, 200 ms apart. `Clock off`, `Lights off` and `CPUMon off` lines in `Choices/IconBar` omit those tasks. `!Keyboard` follows, and ends at once unless several keyboard layouts are chosen. Each is started only if its file exists.

In the third and fourth cases `!Clipboard` starts before the others, unless `Choices/Clipboard/Choices` has the line `manager off`. On a disc boot whose system is not on a USB disc, `!Network --first-zone` starts after them. It asks for the time zone if none has been chosen, and otherwise ends at once. On any disc boot `homemerge` starts last, and brings the release's own files in Home up to date after an update.

The icon bar's small tasks start last and 200 ms apart because the Wimp places each new icon to the left of the earlier ones, so the order on the bar stays fixed.

### The kernel command line

These words on the kernel command line change what roslin-init does. A word that takes a value is written `word=value`.

| Word | Meaning | Default |
|---|---|---|
| `roslin.home=DIR` | ROSLIN's own directory | `/roslin` on a disc boot, `/host/RL` otherwise |
| `roslin.theme=NAME` | The theme, used until one is chosen in `Choices/Appearance` | `Classic` |
| `roslin.display=SPEC` | wimpd's display | The display found on a disc boot, `drm` otherwise |
| `roslin.run=CMD,ARG,...` | The session command | None |
| `roslin.poweroff` | Power off when the session command ends | Off |
| `roslin.sound=OUT` | soundd's output: `choice`, `device`, `file:PATH` or `none` | `choice` |
| `roslin.control` | Pass `--control` to wimpd, which enables its control requests | Off |
| `roslin.sysuuid=UUID` | The system partition, which makes the boot a disc boot | None |
| `roslin.homeuuid=UUID` | The home partition | None |
| `roslin.present=on` | Use the GPU presenter | Off |
| `roslin.scale=N` | Display pixels per desktop pixel, 1 to 4 | 2 above 2560 pixels wide, else 1. It is 1 in ROSLIN's own QEMU on a Mac |
| `roslin.blank=MIN` | The blanker's delay, 0 to 600 | 10 on a real machine's disc boot, else 0 |
| `roslin.gpu=amd\|intel\|none` | The graphics processor to use on a Mac with two | `amd` |
| `roslin.dgpu=on` | Leave the unused Radeon powered | Off |
| `roslin.fallback=MIN` | Restart after MIN minutes unless told to stay | Off |
| `roslin.reset=sysrq` | End a restart with SysRq `b` | Off |
| `roslin.unlock=console` | Ask for a protected Home's PIN on the console | The drawn prompt |
| `roslin.nogrowhome` | Do not grow Home to fill its disc | Off |
| `roslin.machine=NAME` | The Mac that the boot entry is for | None |
| `roslin.maczone=ZONE`, `roslin.mackeys=LAYOUTS` | From ROSLIN.app: a new Home's first time zone and keyboard | None |
| `roslin.nonet`, `roslin.nossh` | No network; no control shell, whatever keys have been let in | Off |
| `roslin.nofw` | Do not load the inbound firewall | Off |
| `roslin.nowifi`, `roslin.nobluetooth` | Do not start the Wi-Fi driver; do not start the Bluetooth radio | Off |
| `roslin.wifimod=NAME` | The Wi-Fi driver's module | `brcmfmac` |
| `roslin.capture=off` | Name no program to wimpd for `--capture`, so that no program can take pictures of the screen | On |
| `roslin.net` | Start the network on a virtual-machine boot | Off |
| `roslin.priv=off` | Run the network programs, the desktop and soundd as root | Off |
| `roslin.desktop=root`, `roslin.soundd=root` | Run the desktop as root; run soundd as root | Off |
| `roslin.desktop=user` | Run the desktop as its user when the system is on a USB disc too. A system on USB is otherwise taken for the installer. A Raspberry Pi's stick has it | Off |

`roslin.home`, `roslin.theme`, `roslin.display`, `roslin.run` and `roslin.sound` use their first occurrence. Most other words that take a value use their last, so that a boot entry's options override the kernel's built-in line.

### Who runs as whom

| Program | Runs as |
|---|---|
| roslin-init, the heat guard, the control shell | root |
| The DHCP client (`roslin-init --dhcp`) | user 103, with `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_NET_BIND_SERVICE` only |
| The SNTP client (`roslin-init --sntp`) | user 104, with `CAP_SYS_TIME` only |
| roslin-netd | user 103, with `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_SYS_CHROOT` only |
| roslin-btd | user 107, with `CAP_NET_ADMIN` and `CAP_NET_BIND_SERVICE` only |
| roslin-present | chrooted in `/roslin/gl`, with `no_new_privs` |
| The keyring's keeper | root |
| soundd | user 102, with no capability and `no_new_privs` |
| beatdropd, an Apple Silicon Mac's speakers | user 106, with `CAP_SYS_RAWIO`, `CAP_SYS_NICE` and `CAP_IPC_LOCK` only |
| `roslin-media serve`, films by the Mac's video hardware in ROSLIN's own QEMU | user 108, with no capability |
| wimpd, the desktop's tasks, applications, engines | the desktop's user, 1000, with no capability and `no_new_privs` |

On a virtual machine whose system is on the host's share, the desktop's user is the owner of ROSLIN's folder there. The desktop runs as root with `roslin.desktop=root` or `roslin.priv=off`, and when the system is on a USB disc. soundd runs as root with `roslin.soundd=root` or `roslin.priv=off`, and when its output is a file. A command given by `roslin.run` runs as root.

roslin-init starts each network-facing program with `roslin_spawn_as()` (`init/drop.c`), which sets the Linux user and group and an exact capability set, sets `no_new_privs`, and gives the program no console descriptor. Chapter *Privilege and cells* describes the rest of the privilege model.

### Shutting down

A clean power-off or restart sends `SIGTERM` to every process, then `SIGKILL`, syncs the discs and unmounts `/home` and `/roslin` before it calls `reboot()`. Once a power-off or restart has begun, roslin-init does not restart any service. The desktop requests a power-off or restart through wimpd's exit status. The control shell's `ros poweroff` and `ros reboot` send process 1 `SIGINT` and `SIGUSR2`, with a fall-back that forces the machine down after 10 s.

## Booting an application

An *application* is a directory whose name starts with `!`. It may contain:

| File | Use |
|---|---|
| `!Boot` | An Obey file run when the application is first seen. It sets the application's variables and file types, and loads its sprites |
| `!Run` | An Obey file, or a program, run when the application is run |
| `!RunImage` | The program, usually started by `!Run` |
| `!Sprites`, `!Sprites22` | The application's icons, in a sprite file of type &FF9 |
| `!SpritesV` | Vector icons drawn in place of the sprites of the same names (type &A6F) |
| `AppConfig`, `Engine-<cpu>` | For a ROSAPPS application (Volume 5) |

*Booting* an application means running its `!Boot` file or, when it has none, loading its `!Sprites`. A process boots each application directory once. The filer boots an application when it first shows it, through `ro_boot()`. The calls are described in chapter *The program environment*.

### Trusted roots

On RISC OS a filer runs an application's `!Boot` when it first shows the application. On ROSLIN that is done only when the application lies under a *trusted root*. Elsewhere (a USB stick, a share, an unpacked archive, `/tmp`) only the application's `!Sprites` are loaded, so that its icon is shown. When the application is run, it is booted in full first, trusted or not, because running it was requested.

The trusted roots are given by the lines `trusted PATH` of the file `Choices/Boot`. The file is `$ROSLIN_HOME/Choices/Boot`, or `$HOME/.roslin/Choices/Boot` when `ROSLIN_HOME` is unset. Each line gives one Linux path. When the file has no such lines, the roots are the system's applications (`$ROSLIN_RES/../Apps`) and the home (`$ROSLIN_HOME`, else `$HOME`).

```
trusted /roslin/Apps
trusted /home
trusted /run/roslin-discs/Work
```

Each root is taken by its real path. A root that does not exist trusts nothing, and so does the root `/`. An application lies under a root when its real path starts with the root followed by `/`, and contains no `/.` after the root. Therefore nothing under a directory whose name starts with a dot is trusted. The filer keeps its scratch copies of archives' contents in such a directory.

`*Filer_Boot` boots in full whatever the root, because whoever gives the command is running already.

### Downloads

Nothing that runs code is run, booted or obeyed from inside the home's `Downloads` folder, including the contents of an archive in it. The folder is `Downloads` in `$ROSLIN_HOME`, else in `$HOME`, else in `/home`, judged by real path, so a link cannot evade the rule. An application inside Downloads has only its sprites loaded, and running it fails with:

```
This came from the network. Move it out of Downloads before you run it.
```

A data file in Downloads opens in its application as it does anywhere else. Chapter *The program environment* lists the types that count as running code.

### How an application is run

Running an application (a double-click in the filer, `*Run`, `*Filer_Run`) follows the Filer and FileSwitch:

1. If the application has not been booted by this process, it is booted in full.
2. Its `!Run` is obeyed if it is an Obey file, or started as a program if it is one.
3. Without `!Run`, its `!RunImage` is started, under `runarm32` if it is 32-bit ARM code.
4. Without either, the error is `Application '<name>' has no !Run file`.

A file counts as an Obey file when its type is &FEB, or when its type is not &FE6 or &FF8 and none of its first 64 bytes is below 9 or from 14 to 31. Therefore a `!Boot` or `!Run` file with no type suffix is obeyed if it is text.

### What a !Boot or !Run file may do

`!Boot` and `!Run` files are obeyed by libriscos's command line, which chapter *Commands* describes. These commands, which such files use, behave as on RISC OS: `*Set`, `*SetMacro`, `*SetEval`, `*Unset`, `*If`, `*IfThere`, `*Run`, `*Obey`, `*IconSprites`, `*Filer_OpenDir`, `*Filer_Run`, `*Filer_Boot`, `*Echo` and `*Error`. They run before any alias of the same name, because a boot obeys many such lines and each alias lookup is a request to wimpd.

These commands are accepted and do nothing, because ROSLIN has no modules and no application slot: `*WimpSlot`, `*WimpMode`, `*RMEnsure`, `*RMLoad`, `*RMRun`, `*RMKill`, `*RMReInit`, `*RMInsert`, `*RMFaster`, `*RMTidy`, `*RMClear`, `*AddApp`, `*ChangeDynamicArea` and `*Unplug`. `*RMEnsure` of a module that libriscos answers natively runs its command when the version asked for is newer than RISC OS 5.30's.

`Obey$Dir` is the Linux directory of the file being obeyed. Each process that obeys a file has its own, and a program it starts has the one it was started with. A path in a `!Run` file may be in RISC OS form (`<Obey$Dir>.!RunImage`) or Linux form.

A typical `!Run` file works unchanged:

```
| !Run for !Example
Set Example$Dir <Obey$Dir>
IconSprites <Example$Dir>.!Sprites
Set Alias$@RunType_123 Run <Example$Dir>.!Run %%*0
Set File$Type_123 Example
WimpSlot -min 256K -max 256K
Run <Example$Dir>.!RunImage %*0
```

The `WimpSlot` line does nothing. The `!RunImage` is started as a separate Wimp task.

### ARM code in an Obey file

When a line of an Obey file names a file of 32-bit ARM code (an Absolute, Utility or Module file that is not an ELF program), and the process has no CLI hook of its own, the rest of the Obey file is handed to `runarm32`, which obeys it in one process so that the modules the file loads and the image it runs are together. Volume 5 describes runarm32.

## Application notes

### Starting a program in a session

To start a program with every desktop on a machine, add a line to `$home/Session`. The file replaces the default tasks, so list them too:

```
# the session
!Pinboard
filer
!Display
!TaskManager
/home/projects/c/mytool/mytool --quiet
```

### Testing a boot under a virtual machine

On a virtual-machine boot, `roslin.run` names one program to run as the session. With `roslin.poweroff`, the machine powers off when it ends, which suits a test that runs one program and reports through its exit. Chapter *Building and testing* describes the test runners.
