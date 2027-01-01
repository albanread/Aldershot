# ROSLIN security

This document describes what ROSLIN protects, from whom, and how. It states the threat model, the answers to three kinds of attack (from the network, by a hostile document or program, and by theft or loss of the machine), the state of each answer, and what is left open. It draws together the security parts of the [high-level design](01-high-level-design.md#10-security-and-privilege) and the component specifications, and adds no requirement of its own. Terms are defined in the [glossary](glossary.md).

Each answer is given one of four states:

| State | Meaning |
|---|---|
| Implemented | Built, and on by default on a machine booted from its own disc |
| Available | Built, and off until the user or the image's maker turns it on |
| Designed | Written down as a design, and not built |
| Not provided | Neither built nor planned |

## 1. Purpose and scope

ROSLIN is a personal computer's operating system for one person, who owns the machine. It is not a shared system and not a server. There is no second local user to keep out, no login, and no account. The machines it runs on are ordinary ones: the 2019 MacBook Pro 16, the 2018 Mac mini, the 2013 Mac Pro, an M4 MacBook Air, a mini PC, the Raspberry Pi 4 and 5, and QEMU.

The goal is reasonable safety without getting in the user's way. The desktop asks no permission questions and shows no Linux users, paths or error numbers. Where a choice had to be made between a guard that the user would see every day and a quieter one that covers most of the same ground, ROSLIN takes the quieter one and says what it does not cover.

This document covers:

- the threat model: the assets, the adversaries, the trust boundaries and what is out of scope;
- attack from the network, inbound;
- attack by a hostile document, web page or program;
- theft or loss of the machine;
- the mitigations, each with its state and where it is specified;
- the risks that remain.

It does not cover the safety of the build machine, the security of the sites and services the user visits, or BOX.

## 2. The stance

ROSLIN's promises are few, and each is meant to hold:

1. **Apart from the control shell, nothing that reads bytes from the network as part of the system runs as root.** The DHCP client, the network time client, the Wi-Fi service, the URL fetcher, the TLS helper, the two web browsers' engines and every background service run as other Linux users, with only the capabilities they need, and the fetcher, the TLS helper, the printer finder, the engines and the services run in [cells](glossary.md#c).
2. **Other machines reach nothing that the user has not opened.** The inbound firewall refuses every connection that no rule lets in. No port is open by default on a public image. On our own machines' images the control shell's is, and only from the local network.
3. **Code does not run where it lands.** Nothing is run or booted from the user's Downloads folder, and an application's `!Boot` file runs only from a trusted place.
4. **Secrets are sealed at rest.** The keyring's store is encrypted under the user's passphrase or hardware key, and its keeper is not dumpable.
5. **With a hardware key enrolled, a lost machine gives away nothing of Home.** Home is an encrypted LUKS2 volume, and the screen locks.

ROSLIN does not promise the following, and the rest of this document shows why:

- that a program the user runs cannot harm the user's files. Every application has the same rights over Home, as on RISC OS;
- that a program the user runs cannot take over the machine. The desktop and its programs run as an ordinary user, not root (section 4), but they talk to services that are still root, the keyring's keeper among them, and to the kernel; a fault in one of those is not answered;
- that a machine without a hardware key keeps its data from a thief. That is the default;
- that a machine left with someone for a while comes back unchanged. The boot chain is not checked;
- protection from a hostile local network for the control shell's daemon itself, beyond what OpenSSH gives;
- protection for banking or other high-value accounts. The intended practice is to use a phone or another device for those, and a second factor on the phone for accounts that offer one.

## 3. The threat model

### 3.1 Assets

| Asset | Where it is | Why it matters |
|---|---|---|
| The user's documents and settings | Home, `/home`, and the discs and shares the filer shows | They are the user's work |
| Secrets | The keyring's store, `/home/.roslin/keyring`; Wi-Fi keys not yet in the keyring, in `/home/.roslin/wifi/networks`; browser cookies, in `Home.Choices.Browser` | They open the user's networks, shares and web accounts |
| The system | `/roslin` (programs, applications, resources), the EFI partition (kernel, initrd, loader) | A changed system acts against the user at every start |
| Control of the machine | Root, process 1, the control shell's login keys in `/roslin/ssh` | Whoever holds it holds every other asset |
| The machine itself | The hardware | Its loss is a loss in itself, and puts the disc in a stranger's hands |

### 3.2 Adversaries

| Adversary | What they can do | Ranked |
|---|---|---|
| A remote attacker on the internet | Send packets to the machine's public addresses, if it has any; serve hostile web pages, feeds and files that the user fetches | First. ROSLIN's design is ranked by reach from outside |
| An attacker on the same local network | Everything above, and reach ports that are open to the local network: the control shell, and any service the user has started with `network` scope; answer DHCP, mDNS and SMB | First, with the above. Cafés and hotels are local networks |
| The author of a hostile document or program | Make a file that a parser on the machine reads, or a program the user runs | Second. Partly answered: see section 6 |
| A thief or finder | Have the machine, its disc and anything plugged in | Answered only with a hardware key enrolled (section 7) |
| Someone with the machine for a while, who gives it back | Change the boot files, add hardware | Not answered |
| A hostile program already running on the desktop | Anything the desktop's user can do: read and change all of Home, use the services' sockets, end the desktop. Not the system, the boot files, the keyring's store, other users' processes, the raw discs or the kernel's settings (section 4) | Partly answered |
| Whoever controls the build machine | Build the images and updates, and log in to the control shell | Trusted. Out of scope |

### 3.3 Trust boundaries

```mermaid
flowchart LR
    Net["The network: internet and local network"]
    FW["Inbound firewall, roslin-fw"]
    SSH["Control shell, sshd, root"]
    NetProcs["DHCP, SNTP, roslin-netd: users 103 and 104"]
    Cells["Cells, user 200: roslin-fetch, roslin-tls, roslin-printers, roslin-archive, browser engines, media helper"]
    Svc["Services, users 20000 and up, in cells"]
    Desk["wimpd, the desktop and its applications: user 1000"]
    Keeper["The keyring's keeper"]
    Home["Home and the system"]
    Key["Hardware key helper: root"]
    Disc["Home on disc: plain, or LUKS2"]
    Net --> FW
    FW -- "local network only, keys only" --> SSH
    FW -- "replies, DHCP" --> NetProcs
    FW -- "ports the user opened" --> Svc
    Net -- "outbound fetches, replies" --> Cells
    Cells -- "descriptors and lines" --> Desk
    NetProcs -- "sockets with peer checks" --> Desk
    Svc -- "named Home folders only" --> Home
    Desk --> Home
    Desk -- "socket, client named by path" --> Keeper
    Key --> Disc
    Disc --> Home
```

The boundaries that hold are these:

- **The firewall**, between other machines and every port on this one.
- **Linux users and capabilities**, between the network-facing programs (users 103 and 104), the services (users from 20000) and the rest of the machine.
- **Cells**, between a process that reads outside data and everything else: Home, the system, other processes, the services' sockets.
- **Sockets with peer checks**, between the desktop and the services: wimpd, the keyring's keeper, netd and the service manager each check who connects with `SO_PEERCRED`. wimpd's socket, `/run/roslin/wimp/sock`, has mode 0600 from the moment it is made, in a folder of the desktop's user's alone (root's, when the desktop is root), so a program of another user, such as the DHCP client, cannot be a task.
- **Encryption**, between the disc and anyone who reads it without the key, when Home is protected.

- **The desktop's user**, between the desktop's programs and the system: a program on the desktop cannot write the system or the boot files, read the keyring's store or the keeper's memory, read a raw disc, mount, load a module or trace another user's process (section 4).

The desktop is not a boundary between one application and another. Every application has the same rights, as the user chose.

### 3.4 Out of scope

ROSLIN does not try to defend against:

- a hostile program that the user has run, or a hostile document that takes over a program that does not run in a cell;
- a second person using the machine as another user;
- a person who changes the machine's boot files or hardware and returns it ("evil maid");
- attacks on the firmware, the processor, the T2 chip, Thunderbolt or USB devices that pretend to be keyboards;
- side channels, and attacks needing the machine's memory while it runs (cold boot, DMA);
- a compromised build machine or source tree.

## 4. Who runs as whom

The [high-level design](01-high-level-design.md#102-who-runs-as-whom) gives the table. In short:

| Linux user | Number | Who runs as it |
|---|---|---|
| root | 0 | roslin-init, the heat guard, the control shell, the service manager and the mount service (each with only some capabilities), the hardware key's helper, the keyring's keeper and the presenter |
| sound | 102 | soundd, with no capability |
| net | 103 | The DHCP client and roslin-netd, with only the network capabilities they need |
| time | 104 | The network time client, with only `CAP_SYS_TIME` |
| speakers | 106 | beatdropd, which keeps an Apple silicon Mac's speakers within safe limits, with only `CAP_SYS_RAWIO`, `CAP_SYS_NICE` and `CAP_IPC_LOCK` |
| bt | 107 | roslin-btd, which owns the Bluetooth radio, with only the two network capabilities the kernel asks for |
| media | 108 | roslin-media, which gives programs the Mac's video hardware, only in our QEMU on a Mac |
| The cell user | 200 | Every cell made by a root starter. On a machine the starters are the desktop's programs, which are not root, so their cells (roslin-fetch, roslin-tls, roslin-printers, roslin-archive, the engines of `!NetSurf` and `!Browser`, the media helper of `!Movies`) are made in a user namespace that maps only the desktop's user |
| The desktop's user | 1000 | **wimpd, the session, `!Keyring`, and every desktop program, application and engine**, with the groups render (112, the GPU's render nodes) and desk (113, the services' sockets), no capabilities and `no_new_privs`; and system services whose description says `user desktop`, such as `!Backup`, each in a cell |
| A service's user | 20000 to 29999 | Each other background service, one user each, in a cell |

These Linux users are not accounts. They have no passwords, nobody logs in as them, and the user never sees them. They exist to take rights away from programs.

**The desktop runs as user 1000** (from rr5; `docs/ROOT-REVIEW.md` is the review that led to it). roslin-init starts wimpd, the session and `!Keyring` as that user, and every program wimpd starts is that user too. What the desktop needed root for is given to it and nothing more:

- wimpd's input devices and the display's card are opened by roslin-init and handed to wimpd as descriptors (the porter). The nodes stay root's, mode 0600, so no other program of the desktop can open the keyboard or the card. wimpd is not dumpable, so the desktop's other programs cannot trace it or read its memory; they can still end it, which ends the desktop and nothing more.
- The GPU's render nodes are the group render's.
- Home's files are the desktop's user's. Home's top folder is root's, the desktop's group may write it, and it has the sticky bit: a program may make and remove its own files there, but cannot rename or replace the machine's folders in it (`.roslin`, the control shell's `.ssh`, the updater's), which root reads and writes. roslin-init moves aside anything else it finds under those names. In `.roslin` only `Python`, where pip installs the user's packages, is the user's. The control shell, which is root, has `/root` as its `HOME`, so it runs no `.profile` and no Python package that a program left in Home.
- soundd, the keyring's keeper, roslin-netd, the service manager and the mount service let the desktop's user in by its number, checked with `SO_PEERCRED`. soundd is a user of its own (102). roslin-init makes its socket, for the desktop's user alone, and opens its Choices file in Home as the desktop's user, so a link put there leads nowhere that user could not go. A porter like wimpd's opens the sound devices for it, playback and controls only.
- The GL children of the GamePane and of the ROSAPPS shells enter the Mesa root by `chroot` in a user namespace of their own.

What this does not do: a program the user runs still reads and changes all of Home and can start any program. The keyring's keeper, the presenter and the hardware key's helper are still root, and the desktop talks to each; a fault in one of them is root. The system partition is root's, mounted read-only, and the desktop cannot remount it; it is not owned by a user that no program runs as, which `docs/PRIVILEGE.md` designs for root helpers that drop their capabilities. The machine's state is still in Home's `.roslin`, guarded by its owner and Home's sticky top, not on a partition of its own.

Where the desktop stays root:

- with `roslin.priv=off` or `roslin.desktop=root` on the kernel's command line, for finding faults;
- when the system is on a USB disc, as the master installer is: `!Install` runs `roslin-install`, which writes the internal disc, as its own child, until `roslin-install` is a helper of roslin-init's;
- when `/roslin/bin/wimpd` is from before this change, as after `roslin-update back`, which leaves the initrd: that wimpd cannot ask roslin-init for its devices;
- in the test boxes, where each suite starts its own wimpd as root. In a virtual machine with ROSLIN on the host's share, the desktop's user is the owner of ROSLIN's folder there.

`roslin.priv=off` on the kernel's command line runs the network programs as root as well. It is meant for finding faults, and is off by default.

## 5. Attack from the network

### 5.1 What listens

On a machine booted from its own disc, with nothing started by the user:

| Port | Program | Runs as | Reachable from | State |
|---|---|---|---|---|
| TCP 2222 | The control shell, OpenSSH's `sshd` | root | The local network only, by the firewall | Off, and the port shut, until a key has been let in (5.3). On in an image made with keys. Always off with `roslin.nossh` |
| UDP 68 | DHCP replies, read on the DHCP client's packet socket | user 103 | DHCP servers | On |
| An ephemeral UDP port | mDNS answers to the printer finder, which binds no fixed port; no mDNS responder runs | `roslin-printers`, in a cell | The local network | Only while a program searches |

Nothing else listens on the network. The kernel's SMB server is built into the kernel and idle: nothing gives it shares, and ROSLIN offers no file sharing from the machine. wimpd, soundd, the keeper, netd, the mount service and the service manager listen only on Unix sockets.

The services shipped in `System.Services` all start only when asked:

| Service | Port | Scope |
|---|---|---|
| `!Hello` | TCP 8080 | Local network |
| `!DropBox` | TCP 8081 | Local network. Anyone there may send files into `Home.Inbox`, unless a code is set |
| `!HelpView` | TCP 8084 | Local network, read-only |
| `!Viewdata` | TCP 8023, 8024 | Local network. Anyone there may post, and may change pages unless a code is set |
| `!Feeds` | TCP 8090 | This machine only |
| `!Chat` | TCP 8087, 8088 | This machine only, as shipped |
| `!Livebook` | TCP 8091, 8092 | This machine only, bound by the service on loopback, with a login token |
| `!Backup` | none | - |
| `!Postbag` | none | A Unix socket for the desktop's programs only |

A port of `machine` scope is never opened in the firewall. Livebook runs code that the user writes in a notebook, so its token matters: any program on the machine can reach its port, and only the token keeps them out.

### 5.2 The inbound firewall

`roslin-fw` (`netd/fw.c`) is specified in [services and the firewall](key/K21-services.md#815-the-firewall-at-boot). It is **implemented**.

- roslin-init loads it before any interface but loopback is up, with `nft`, from one ruleset. The input policy is drop.
- It lets in: loopback; replies to connections the machine made; DHCP replies; the ICMP and ICMPv6 that a network needs, and pings from the local network; mDNS from the local network; the control shell, while it is on, from the local network; and the ports of running services, each from the scope its description gives: `network` from the local network, `anywhere` from every source.
- "The local network" is the subnets of the machine's own interfaces, which roslin-netd keeps current as addresses change.
- A port a service asks for is open only while the service manager holds its socket. A program that binds a port of its own is not reachable from another machine unless the user opens the port by hand, in `!Services` or with `*FirewallOpen`.
- Refused packets are logged at most once a second, and `!Services` shows them.
- Nothing is forwarded.

The firewall **fails open**. If `nft` is missing, the ruleset does not load, or the read-back lacks a rule, the table is taken off and the network comes up all the same. The console says so in capitals, and `ros firewall`, `*Firewall` and `!Services` show it off with the reason. This was chosen so that a fault in the firewall can never cut a machine off from its control shell. The price is a machine that may be open without the user looking at the console.

The firewall can also be turned off on purpose: `roslin.nofw` on the kernel's command line, or `ros firewall disable` in the control shell. With a protected Home the mark that `ros firewall disable` leaves is in Home and is not seen at boot, so the firewall is loaded.

The firewall does not filter outbound traffic or traffic between programs on the machine, and does not stop a program binding a port.

### 5.3 The control shell and developer mode

The control shell is a root shell over SSH, for managing and testing a machine from the build machine. It is specified in [roslin-init](key/K12-init.md#53-the-control-shell). It is **implemented, and off until a key has been let in**. While it is off, `sshd` does not run and the firewall has no rule for its port.

A key is let in in one of two ways:

- **Built in**: `/roslin/ssh/authorized_keys` on the read-only system partition. `tools/build-image.sh` puts our own keys there for our own machines, and refuses a private key. Such an image must not be published. A public image has none, and the build stops if one is staged. `roslin-m4-install --ssh-key` also puts the key here.
- **In Home**: `authorized_keys` in `/home/.ssh`, a folder that is root's alone. It comes from the user's yes in !Services, or from `roslin-install`: the keys of `--ssh-key FILE`, or without that option the keys in the Home of the system it runs from. So a disc installed from a system that has let keys in has the same keys let in, and its control shell on.

A key in `ROSLIN/authorized_keys` on the disc's EFI partition is only an **offer**. !Services' Remote shell pane lists the offered keys by name and fingerprint, says what their holders will be able to do, and asks. On a yes roslin-init copies them into Home, opens the port and starts the shell. Turn off removes the copy, ends `sshd` and every login, and shuts the port. Keys that are built in are part of the system, and !Services cannot turn them off.

The yes is not proof against the desktop user's own programs: any of them may send the service manager the same request. It does not need to be. Such a program cannot write the EFI partition or root's folder in Home, so it can let in only a key that somebody with the disc in their hands has put there. And whoever can write the disc, but is not at the machine, cannot give the yes. Two limits follow: whoever can write the whole disc can write the system partition too, which only a protected start could prevent; and a machine that has ROSLIN alone cannot put a key on its own EFI partition from the desktop.

- It accepts only public keys. Passwords and keyboard-interactive login are off.
- The firewall lets it in from the local network only.
- A protected Home's machine uses a host key on the system partition, made once for each image, so that the control shell can start before Home is open.
- It can be left out with `roslin.nossh` on the kernel's command line.

The control shell is the machine's widest door. Anyone who holds a login key is root on every machine that trusts it and is on the same local network. A design runs it, on an end user's machine, as a user that is not root with a short list of commands; it is **designed, not built**.

**Developer mode** makes wimpd obey control requests: moving the pointer, typing keys, taking pictures of the screen. It is on only when the file `/roslin/ssh/developer` exists, root's, in a root-owned folder with no group or other permission bits, which only `ros developer on` in the control shell makes; or when `roslin.control` is on the kernel's command line. The control requests travel only over wimpd's own Unix socket, so a remote party needs the control shell first. While the file has developer mode on, a red glow at the screen's edges says so, and brightens at each remote request ([the presenter](key/K11-presenter-display.md)); it lies over every window, so no program can hide it. The presenter draws it: where wimpd draws the screen itself, as in a box, there is no glow. The desktop's programs are not root (section 4), so they cannot make the file or the folder.

### 5.4 Programs that read the network

| Reader | What it reads | Runs as | Confined by |
|---|---|---|---|
| The DHCP client, `roslin-init --dhcp` | DHCP replies | user 103 | `CAP_NET_ADMIN`, `CAP_NET_RAW`, `CAP_NET_BIND_SERVICE` only; `no_new_privs`; no console |
| The network time client, `roslin-init --sntp` | SNTP replies | user 104 | `CAP_SYS_TIME` only |
| roslin-netd and wpa_supplicant | Wi-Fi scan results and the radio's events | user 103 | Network capabilities; wpa_supplicant chrooted in the glibc root |
| roslin-btd | What Bluetooth devices in range say: advertisements, SDP, GATT and HID descriptors | user 107 | `CAP_NET_ADMIN` and `CAP_NET_BIND_SERVICE` only. It pairs only with a device the user asked for, and keeps only one that says it is a controller ([M34](minor/M34-game-controllers.md)) |
| roslin-fetch | HTTP and HTTPS responses | user 200, in a cell with the network | Sees only the certificates and the name servers |
| roslin-getdata | An archive that roslin-fetch brought it for an application | the application's user | Its SHA-256 must be the recipe's before anything is unpacked; only plain files the recipe names are taken |
| `!Postbag`'s engine | Mail servers' answers and the mail itself | the desktop's user, in a cell with the network; as the service `!Postbag`, a user of its own in a cell | Two folders of Home alone: the accounts and what waits to be sent, and the cache (docs/MAIL.md) |
| roslin-tls | TLS records | user 200, in a cell with no network | Gets the connected socket as a descriptor |
| `!NetSurf`'s engine | Web pages, with JavaScript | user 200, in a cell with the network | No Home; files only as descriptors the shell opened |
| `!Browser`'s engine, WPE WebKit | Web pages, with JavaScript, media | user 200, in a cell whose root is the Mesa root, read-only, with the network, drawing on the GPU through a render node of the cell's own | No Home; the machine's `/run` hidden; cookies in a folder bound in. WebKit's own inner sandbox is off |
| The printer finder, `roslin-printers` (`libriscos/mdns.c`) | mDNS answers | user 200, in a cell with the network | No files at all. The program that prints takes only its list, and checks each printer in it ([K17](key/K17-netd.md#814-finding-printers-by-mdns)) |
| The kernel's SMB client | An SMB server's answers, once the user connects a share | the kernel | Mounted by the mount service, which takes no options from outside; SMB 2.1 and 3.0 only |
| The kernel's network stack and Wi-Fi drivers | Every packet and frame | the kernel | Nothing |

What a rogue DHCP or time server may set is bounded. A lease's address must not be zero, loopback, multicast, reserved or the broadcast. The clock is never stepped back before the last time known right, so that an old time cannot make expired certificates good again; a step of more than a day needs two servers at different addresses to agree; and such a step is not written to the hardware clock until an answer an hour or more later confirms it. Nothing on the network is authenticated: there is no NTS.

A fault in the first three gives the attacker a process with one or two capabilities and no access to Home or to the keyring's store. A fault in a celled engine gives a process that sees no Home, no system but a read-only root, no other process, and only the network. It does not give root, unless it is combined with a fault in the kernel; a cell gives the kernel's interfaces as a surface, and the cells' seccomp filter narrows it.

### 5.5 Background services

A background service runs under the service manager, `roslin-services`, as a user of its own in a cell, with no capabilities ([services and the firewall](key/K21-services.md#12-security)). Its cell hides Home, the machine's state, `/run`, `/sys`, the control shell's keys and the installer, and shows the system read-only. It sees only the Home folders its description names, and its writable folders are never executable. The manager binds its ports and hands them over, so the service needs no capability and the manager reads nothing from the network. Erlang distribution is off unless a description asks for it, and then only on loopback with a random cookie. A service with no port open to other machines, no port of its own and no `network on` line gets a network namespace with only loopback. A service in `Home.Services` does not start by its own rule until the user has started it once, because any program can put a folder there; a description changed since then waits for the user again. This is **implemented**.

A service of `network` scope is a server on the local network. The shipped ones are small and written in Gleam on the BEAM, and each limits what it accepts, but `!DropBox` and `!Viewdata` are open to anyone on the local network unless the user sets a code.

### 5.6 Updates

An installed machine is updated from the build machine over the control shell: `tools/push-update.sh` checks the machine's pinned host key, sends the changed files with a manifest, and `roslin-update apply` checks each file against its SHA-256 before it changes anything, replaces each file whole, and keeps the old files so that `roslin-update back` can undo it ([roslin-init](key/K12-init.md#817-updating-in-place)). This is **implemented**.

The release's files in Home, the manuals and the samples, are not changed by the updater. At the desktop's next start `homemerge` brings them up to date as the desktop's user, not as root. It looks only at the paths of the release's own Home and refuses `Choices`, `Apps`, `Downloads`, `Inbox`, `Services` and every dotted name at Home's top, so it never reads or writes mail, keys, the keyring or a browser's profile. It opens each folder on the way to a file without following links ([roslin-init](key/K12-init.md#818-bringing-home-up-to-date)). This is **implemented**.

There is no update channel from the internet. The checksums protect an update from damage on the way, not from a forger: the manifest is not signed. A signed manifest is **designed**, for when a machine leaves its maker's hands, and not built.

## 6. Attack by a hostile document or program

### 6.1 What reads untrusted files

A document from outside (a download, an e-mail attachment saved to disc, a memory stick, a share) is read by whichever program opens it.

| Reader | Formats | In a cell? | Language |
|---|---|---|---|
| `!NetSurf` and `!Browser` engines | HTML, CSS, JavaScript, images, media | Yes | C, C++ |
| `!Movies`' media helper | Films: GStreamer's demuxers and the GPU's decoders | Yes, no network | C |
| The archive reader, `roslin-archive`: SparkFS (`libriscos/sparkbox.c`) | Zip, Tar, Spark, LHA, ARJ and others, opened as directories by the filer and any program | Yes, no network and no files: the archive comes as a descriptor ([M16](minor/M16-shared-libraries.md#332-the-archive-reader)) | C |
| `!PageTurner`'s engine | EPUB: a zip of XHTML, CSS, SVG and pictures. The zip is read by the engine's own code (`src/pageturner/src/zip.rs`), not by `roslin-archive` | Yes, no network and no Home, one for each book | Rust, drawn with Skia (C++) |
| `!Postbag`'s view of a message | HTML mail, drawn by `!NetSurf`'s engine | Yes, no network | C |
| The 3D view's reader, `roslin-model`: `!Diorama`, `!Trammel` and any program with a 3D view | glTF, OBJ and STL models, and pictures | Yes, no network and no files | Rust |
| `!PDF` | PDF | No: one process, as the desktop's user | Rust (hayro) with a C viewer |
| ROSAPPS engines | Their own formats and the foreign formats they import | Only if the application's `AppConfig` asks; today only `!NetSurf` and `!Browser` do | Rust |
| RISC OS's own programs: `!Draw`, `!Paint`, `!Edit`, `!ChangeFSI`, StrongED, PipeDream and the rest | Draw files, sprites, text, images | No, as the desktop's user | C |
| runarm32 and runarm26 | ARM programs and modules for RISC OS | No, as the desktop's user: the process is the only wall | C |
| `!BASIC` and the other language interpreters | Programs | No, as the desktop's user | C |

The engines written in Rust are memory-safe in their own code, which removes a large class of parser faults, though not faults in logic or in the C libraries they call. The C readers outside cells are the weakest point: a crafted Draw file, text or sprite that finds a fault in one of them runs code as the desktop's user, with all of Home, but not as root. The two readers of icons, `gfx/sprite_skia.cpp` and `gfx/hvif/hvif_skia.cpp`, are among them, because the desktop draws them all the time; `tests/iconfuzz.cpp` gives them damaged files under the address sanitizer. The archive reader and the printer finder are tested in the same way (`tests/arcfuzz`, `tests/mdnstest.c`).

### 6.2 Cells

A [cell](glossary.md#c) is ROSLIN's sandbox for one process, made by `libriscos/cell.c` and specified in [shared libraries](minor/M16-shared-libraries.md#31-cells). It is **implemented**, and is used by the programs marked "Yes" above and by every background service.

- New mount, process, IPC and host-name namespaces, and a new network namespace unless its starter asks for the network.
- A root built in a tmpfs from what the starter binds in, read-only; its own `/dev` with five harmless nodes, its own `/proc` and `/tmp`.
- Made by root, it runs as user 200; made by another user, in a user namespace that maps only that user.
- No capabilities, an empty bounding set, `no_new_privs`, and a seccomp filter that ends the cell on mounting, leaving its root, making namespaces, loading modules, setting the clock or restarting, and refuses tracing, other processes' memory, the kernel's key calls and `TIOCSTI`.
- Only the descriptors its starter hands it. A file the user chose reaches it as a descriptor that the application's shell opened, or as a folder granted read-only.

A cell is not a virtual machine. It shares the kernel with everything else, so a kernel fault reachable from inside it escapes it. The kernel has no Landlock or other security module to add a second wall.

### 6.3 What may run, and from where

These rules are **implemented**, in libriscos and roslin-init, and apply to every program:

- **The Downloads rule.** Nothing that runs code is run, booted or obeyed from inside Home's `Downloads` folder, archives included; the filer says "This came from the network. Move it out of Downloads before you run it." roslin-init also binds `Downloads` onto itself with `noexec`, `nosuid` and `nodev`. A file a celled engine saves is made by its shell with no execute bit.
- **Trusted roots.** The filer runs an application's `!Boot` file only when the application lies in the system's `Apps`, in Home, or in a root that `Choices/Boot` lists. On a stick or a share it loads only the application's sprites; the application runs when the user double-clicks it.
- **Removable discs and shares** are mounted `nosuid` and `nodev` by the mount service.
- **Links.** roslin-init sets the kernel's `protected_hardlinks`, `protected_symlinks`, `protected_regular` and `protected_fifos`.

These rules stop code running by accident: a file that arrives does not run because it arrived. They do not stop the user running it. A program the user moves out of Downloads and double-clicks runs with the desktop's rights: all of Home, not the system.

### 6.4 What a program the user runs can do

Every application has the same rights, whether it is ROSLIN's own or one the user added, as on RISC OS: it reads and writes all of Home and every disc the filer shows, it sends Wimp messages to every other task, and it starts other programs. One application is not protected from another. This is a deliberate choice: a guard between applications needs every file in every Wimp message to become a descriptor, and permission questions the user would see. It is **not provided**.

The desktop runs as user 1000 (section 4): a hostile program can read and change all of Home, but not the system, the boot files, the keyring's store or the keeper's memory. It cannot take pictures of the screen either: wimpd gives those to [!Capture](minor/M30-capture.md) alone, and to nobody while the screen is locked or a password is asked for. A program may ask for a part of the screen to be enlarged in its window, as [!CloseUp](minor/M39-closeup.md) does, but it is not given the pixels. Nor can it hear what other programs play: soundd writes its mix for a recording alone, on a connection that roslin-init makes for wimpd. Where the desktop stays root (section 4), it can do what root can.

The system's applications can be changed from the desktop, by !Stowage (`docs/STOWAGE.md`). The window runs as user 1000. The changes are made by `roslin-stow`, a small program of root's that only that window is connected to, that takes only a few exact requests and checks each itself, and that makes `/roslin` writable for as long as one change takes. The window ignores automation scripts, so each change needs the pointer or a key. An application that the user adds is as trusted as the system's own, and the window says so before it is added.

## 7. Theft or loss of the machine

### 7.1 A machine without a hardware key

This is the default. An image is made with a plain ext4 Home.

- Home is not encrypted. Whoever has the disc reads every document, Choices file, cookie and log.
- The keyring's store is encrypted: its key is wrapped under the user's passphrase by Argon2id (3 passes, 64 MiB) and AES-256-GCM. A thief must guess the passphrase, at Argon2id's cost for each guess. The passphrase must have at least 8 characters.
- A Wi-Fi key or a share's password moves into the keyring once one exists and is unlocked. Before that, Wi-Fi keys are in `/home/.roslin/wifi/networks`, mode 0600, in plain text.
- There is no lock screen. The screen blanks and wakes, and a running machine that is taken is open.

### 7.2 A machine with a hardware key

The [hardware key](minor/M17-hardkey.md) is **available**: built, tested, and used to protect a real machine's Home. It is off until the user turns it on. When installing, `!Install` offers it, and it is the default choice when a key that will do is plugged in; `roslin-install --hardkey` and `--protected-home` do the same for a scripted install. On a machine in use, the user turns it on with `!HardKey`'s Enrol a hardware key or `ros hardkey encrypt-home` in the control shell.

- Home is a LUKS2 volume. It opens with an enrolled FIDO2 key, its PIN and a touch, using the key's `hmac-secret`, or with a 32-character recovery code of 160 bits. Up to two keys can be enrolled; `!HardKey`'s windows offer one.
- At install, `!Install` enrols the key (its PIN, two touches, an optional second key) and shows the recovery code before the disc is erased. `roslin-install` then makes Home a new LUKS2 volume and writes Home's first files inside it, so no file of Home is ever written to the internal disc in clear. The keys' secrets and the code stay in the helper's memory until the volume is made. If the volume cannot be made, its header is wiped, Home is made plain, and the install says so and why. The install does not overwrite the rest of the disc, so what the disc held before may still be read from its flash: the discard it passes down is not a secure erase.
- An existing plain Home can be encrypted in place at the next start, after the desktop has checked the key, shown the recovery code until the user says it is copied, and optionally made and checked a copy of Home on another disc. A start cut off before the header is written leaves Home plain.
- The screen locks 30 s after it blanks, when the lid shuts, when `ros lock` asks, and when the key is taken out. While it is locked wimpd shows no task's window, gives no task any input, and tells a control client nothing of the windows; an automation script is told nothing of the open documents and can send them nothing. The lock screen allows one try every 2 s, and stops asking a key that has 3 tries or fewer left.
- The keyring opens with the same touch that opens Home, and locks with the screen.
- The hardware key's helper, `roslin-hardkey`, is the only program that talks to the key. It is root, and the key's device node is root's, so a desktop program reaches the key only through it.

The key's design follows the threat it was made for: a machine lost or stolen while off, or while locked. A copy of the disc gives a LUKS2 volume and a sealed recovery key, which open nothing without the key or the code.

### 7.3 What stays plain, and the boot chain

- The system partition and the EFI partition are not encrypted. The EFI partition holds the kernel, the initrd, the loader and the kernel's log.
- The boot chain is not signed or measured. ROSLIN uses no Secure Boot and no TPM. None of the three Intel Macs has a TPM; the 2013 Mac Pro has no Secure Boot, and the T2 Macs' firmware checks only Apple's or Microsoft's signatures, so ROSLIN starts there with that check off.
- So someone who has the machine for a while can replace the kernel or the initrd with ones that also keep the PIN and the key's answer, and return it. Encryption does not answer that, and ROSLIN does not.
- A running, unlocked machine holds Home's key in the kernel and the keyring's key in the keeper's memory.
- The kernel does not suspend, so the machine is either running or off; there is no sleeping state with keys in memory and the screen dark but unlocked.

### 7.4 What the user can do

- Enrol a hardware key, and keep the recovery code somewhere other than the machine.
- Make a keyring, so that Wi-Fi keys and share passwords are sealed.
- Back up Home with `!Backup` to a disc kept elsewhere: theft is also loss.

## 8. Mitigations

| Mitigation | Against | State | Where |
|---|---|---|---|
| Inbound firewall, default drop, loaded before the network | Network | Implemented; fails open | [K21](key/K21-services.md#42-the-firewall), `netd/fw.c` |
| A service's port open only while it runs, only to its scope | Network | Implemented | [K21](key/K21-services.md#87-ports-and-the-firewall) |
| Shipped services off until started | Network | Implemented | Each `!Service` says `start asked`, or `start kept` for `!Backup` and `!Daybook` |
| Control shell: keys only, local network only | Network | Implemented | [K12](key/K12-init.md#53-the-control-shell) |
| Control shell off on a public image until the user turns it on | Network | Implemented | [K12](key/K12-init.md#53-the-control-shell) |
| Control shell not root on an end user's machine | Network | Designed | `docs/PRIVILEGE.md` |
| A glow at the screen's edges in developer mode | Network | Implemented, where a presenter shows the screen | [K11](key/K11-presenter-display.md#51-the-layer-list) |
| DHCP, SNTP and Wi-Fi as users 103 and 104 with exact capabilities | Network | Implemented | [HLD](01-high-level-design.md#102-who-runs-as-whom), `init/drop.c`, `init/priv.c` |
| The printer finder in a cell | Network | Implemented (rr22) | [K17](key/K17-netd.md#814-finding-printers-by-mdns) |
| URL fetches and TLS in cells | Network | Implemented | [M16](minor/M16-shared-libraries.md#317-the-network-helpers) |
| `!PageTurner`'s engine in a cell | Documents | Implemented; box run owed | [M37](minor/M37-pageturner.md) |
| `!NetSurf`'s and `!Browser`'s engines in cells | Network, documents | Implemented | [M11](minor/M11-web-documents.md#312-netsurf-in-a-cell), `apps/browser/hop.c` |
| WebKit's own sandbox inside the cell | Network | Designed | `apps/browser/engine/wpe-engine.c` turns it off |
| `!Movies`' media helper in a cell | Documents | Implemented | [K14](key/K14-rosapps.md) |
| Background services as their own users, in cells | Network | Implemented | [K21](key/K21-services.md#12-security) |
| ROSAPPS engines in cells when `AppConfig` asks | Documents | Available to applications; used by two | [K14](key/K14-rosapps.md) |
| The archive reader in a cell | Documents | Implemented (rr22) | [M16](minor/M16-shared-libraries.md#332-the-archive-reader) |
| Importing engines and `!PDF` in cells | Documents | Designed for importing engines; not provided for `!PDF` | `docs/PRIVILEGE.md` |
| The desktop as a user other than root | Documents, programs | Implemented (rr5) | section 4, `docs/ROOT-REVIEW.md` |
| The system owned by a user no program runs as; the keeper and the presenter as users of their own | Documents, programs | Designed | `docs/PRIVILEGE.md` |
| Separation of one application from another | Programs | Not provided | Section 6.4 |
| Nothing run from Downloads; Downloads `noexec` | Documents | Implemented | [K04](key/K04-libriscos-os.md#54-running-and-booting), `init/machine.c` |
| `!Boot` only from trusted roots | Documents | Implemented | [K18](key/K18-filer.md), [HLD](01-high-level-design.md#104-what-a-program-may-run) |
| Discs and shares `nosuid`, `nodev` | Documents | Implemented | [K17](key/K17-netd.md) |
| The kernel's protected links and files | Programs | Implemented | [K12](key/K12-init.md#12-security) |
| wimpd's control requests only with `--control`; developer mode guarded | Network, programs | Implemented | [K12](key/K12-init.md#12-security) |
| System partition mounted read-only | Programs | Implemented; root can remount it, the desktop cannot | [HLD](01-high-level-design.md#111-the-layout-of-a-machine) |
| Keyring store sealed (Argon2id, AES-256-GCM); keeper not dumpable, memory locked; clients named by path; interpreters refused | Theft, programs | Implemented; readable by any root program while unlocked, which the desktop's programs are not | [M03](minor/M03-network-keyring.md) |
| Wi-Fi keys and share passwords in the keyring | Theft | Implemented once a keyring exists | [K17](key/K17-netd.md#12-security) |
| Home encrypted with LUKS2 and a FIDO2 key, recovery code | Theft | Available | [M17](minor/M17-hardkey.md) |
| Lock screen | Theft | Available, with a hardware key only | [M17](minor/M17-hardkey.md#35-the-lock-screen) |
| Lock screen without a hardware key | Theft | Not provided | - |
| Updates checked by SHA-256, applied whole, undoable; host key pinned | Network | Implemented | [K12](key/K12-init.md#817-updating-in-place) |
| Signed updates | Network | Designed | `docs/PRIVILEGE.md` |
| Secure Boot, a measured boot, a TPM | Theft, evil maid | Not provided | [M17](minor/M17-hardkey.md#9-known-limitations) |
| Outbound filtering | Network | Not provided | [K21](key/K21-services.md#15-known-limitations) |
| A kernel security module (Landlock, AppArmor, SELinux), module signing | Programs | Not provided | - |

In numbers: of the 37 rows, 24 are implemented (some with a stated limit), 3 are available, 4 are designed, 5 are not provided, and one is split between designed and not provided.

## 9. Residual risks and known gaps

In order of weight:

1. **The desktop's programs have all of Home.** A fault in any program outside a cell that reads a hostile file, and any hostile program the user runs, can read and change every file in Home and use the services' sockets as the desktop does. It is not root: it needs a second fault, in a root service it can reach (the keyring's keeper, the presenter, the service manager, the mount service) or in the kernel, to become root. Where the desktop stays root (section 4) it is root.
2. **The firewall fails open.** A machine whose firewall did not load is reachable on every port anything listens on, and says so only on the console and in `!Services`.
3. **The control shell is root's, and is on in our own machines' images.** On a public image it is off until the user turns it on. Once on, its safety rests on OpenSSH, on the login keys staying with the build machine, and on the firewall's local-network rule.
4. **No encryption by default.** A lost machine without a hardware key gives its Home to whoever finds it, apart from the keyring's store.
5. **No checked boot.** A protected Home is not safe from a person who changes the boot files and returns the machine.
6. **Cells share the kernel.** A kernel fault reachable from a cell escapes it, and the kernel has no security module to add a second wall. WebKit's own sandbox is off inside `!Browser`'s cell.
7. **Services on the local network.** `!DropBox` and `!Viewdata`, once started, take input from anyone on the local network unless a code is set.
8. **No outbound filtering.** A program that has been taken over can send what it reads anywhere.
9. **Updates are not signed.** Their integrity rests on the control shell's keys.
10. **The keyring is only as strong as the desktop.** The keeper serves the desktop's user, so any desktop program can ask it for what the rule for its path allows, and a renamed interpreter is served under its own name. Any root program can read the keeper's memory while the keyring is unlocked; the desktop's programs are not root.

## 10. Verification

| Suite | What it checks |
|---|---|
| `privtest` | A cell tried from inside, made by root and by an ordinary user: what it cannot open, see, signal or call; a service's user that cannot read root's store, mount, load a module or become root |
| `fw-kernel`, `fw-rules`, `fw-boot`, `fw-local` | The kernel's netfilter; the ruleset; the firewall failing open and saying so; the local-network sets |
| `svc-core`, `svc-cell` and the other `svc-` suites | The service manager, services in cells as their own users, and each shipped service |
| `urltest`, `ssltest` | The fetch and TLS helpers in their cells |
| `nettest` | roslin-netd as user net, and its use of the keyring |
| `krtest` | The keyring's keeper |
| `pageturner-cell`, `epub-engine` | What the engine of an open book can reach; books made to deceive it, and books with bytes changed at random |
| `filertest` | The Downloads rule and the trusted roots |
| `hktest`, `stage0-hardkey`, `hardkey-nokey`, `locktest` | The hardware key, the protected Home, a machine with no key, the lock screen |
| `installtest`, `tests/run-image.sh hardkey` | A key enrolled at install and Home made encrypted from the start; an install with no key unchanged |
| `wirefuzz` | Malformed packets sent to wimpd under the sanitizers |

`tests/suites.tab` names each suite. Most of the security suites run in the QEMU boxes. The browser's cell has been run in the Arm box and on a real machine with a GPU. The hardware key's whole cycle has been run in the boxes and on the image rig with a software key, and a real machine's Home has been encrypted with a real key.

## 11. Related documents

- [The high-level design](01-high-level-design.md), [security and privilege](01-high-level-design.md#10-security-and-privilege)
- [roslin-init and the machine](key/K12-init.md)
- [netd and networking](key/K17-netd.md)
- [Services, the firewall and the BEAM runtimes](key/K21-services.md)
- [ROSAPPS](key/K14-rosapps.md)
- [Network settings and the Keyring](minor/M03-network-keyring.md)
- [Web and documents](minor/M11-web-documents.md)
- [runarm32](minor/M14-runarm32.md) and [runarm26](minor/M19-runarm26.md)
- [Shared libraries](minor/M16-shared-libraries.md)
- [The hardware key, the protected Home and the lock screen](minor/M17-hardkey.md)
- [The glossary](glossary.md)
