# The image builder, the updater and the installer: specification

These tools make a ROSLIN machine and keep it current. The image builder,
`tools/build-image.sh`, stages the system's files and writes a bootable
disc image, or stages the tree alone for an update. The updater is two
halves: `tools/push-update.sh` on the Mac works out what differs and sends
it over the machine's control shell, and `tools/roslin-update` on the
machine checks it and puts it in, keeping what it replaces so that the
update can be undone. `tools/push-beside.sh` does the same for ROSLIN
installed beside BOX. The installer, `roslin-install`, copies the system
a machine was started from onto its internal disc. This document states
what each shall do, in EARS (section 3.1), one behaviour to a
requirement.

It sits under [K20, build, packaging and test](../../ROSLINSPEC/key/K20-build-test.md)
sections 7.4 to 7.8 and 8.10 to 8.13, and under
[K12, roslin-init and the machine](../../ROSLINSPEC/key/K12-init.md) where
K12 covers the tools, the update's files and the disc. Those are the
design and state the requirements at a higher level (K20-Rnn, K12-Rnn).
docs/MACHINE-BOOT.md is the longer account.
Every requirement here refines one of K20's or K12's, and says which, or
covers a behaviour they describe without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the image builder | `tools/build-image.sh` |
| the planner: sums, the stamp, what an update sends and removes | `tools/updateplan.py` |
| the sender of an update to a machine running ROSLIN | `tools/push-update.sh` |
| the applier on the machine | `tools/roslin-update` |
| the sender and applier for ROSLIN beside BOX | `tools/push-beside.sh` |
| the pinned host keys and the SSH options | `tools/machine-ssh.sh` |
| the installer onto the internal disc | `tools/roslin-install.cpp` |
| the initrd writer | `tools/mkinitramfs.py` |
| the system file system's growth to its partition | `tools/grow_system.h` (the installer), `tools/roslin-update` `grow`, `tools/roslin-grow.c` (`push-gl.sh`) |
| the image written to the external disc | `tools/write-disc.sh` |
| the Raspberry Pi's card | `tools/rpi-disc.sh` |
| a public image checked and packed | `tools/check-public.py`, `tools/package-public.sh` |
| the lists and checks the builder calls | `tools/applist.sh`, `tools/liblist.sh`, `tools/mkfolders.py`, `tools/mkcatalogue.py`, `tools/antiq-pair.sh`, `tools/dyn-check.py` |

Out of scope, each specified elsewhere or to have a specification of its
own: the test system and its runners, `tests/run-image.sh` and
`tests/besidetest.sh` among them (K20 8.4 to 8.9); the debug split and
store, `tools/debug-split.sh`, which these tools call with `tree` and
`keep` (K20 8.3); the SDK's assembly, `tools/build-sdk.sh`; the samples,
`tools/mksamples.py`; `tools/push-gl.sh`, `push-debug.sh` and
`push-firmware.sh`; the installer for an Apple silicon Mac,
`tools/m4-install.sh` (docs/M4-INSTALLER.md);
ROSLIN.app, `tools/mac-app/` (docs/MAC-APP.md);
!Install, `roslin-firmware` and `roslin-growhome`
(docs/INSTALLER.md); `homemerge`
(docs/HOME-MERGE.md); roslin-init itself, which mounts what these tools
write and forgets hibernation marks at boot ([init/spec.md](../init/spec.md));
the `ros` command; and the protected Home's first start
([M17](../../ROSLINSPEC/minor/M17-hardkey.md)).

## 2. Terms

| term | meaning |
|---|---|
| the machine | the computer being updated or installed, reached over its control shell (port 2222, user `box`) |
| the processor, `<cpu>` | `aarch64` for the machines `qemu-arm` and `rpi`, `x86_64` for the others |
| a public image | one made with `ROSLIN_PUBLIC=1`, which may be handed on (docs/PUBLIC-IMAGE.md) |
| a staged tree | `out/image/stage-<machine>`: `sys` (the system partition's files), `home`, `esp` |
| staging only | a run of the builder with `ROSLIN_STAGE_ONLY` set: the tree, its sums and its stamp, and no image |
| the sums | `stage-<machine>.sums`: one line a file of `sys`, `<sha256>  <path>` (K20 7.4) |
| the stamp | `stage-<machine>.stamp`: one line that changes when anything the tree is made from changes |
| HERE, THERE, LAST | the staged tree's list, the machine's list, and the list the machine kept from its last update |
| MANIFEST | the list of what one update sends, with its special lines `esp:`, `list:` and `gone:` (K20 7.4) |
| SYSTEM | the list of every file the system holds after a whole update |
| the kept list | `/roslin/.manifest`: the SYSTEM of the last whole update (`ROSLIN/sys/.manifest` beside BOX) |
| a whole update | one that carries SYSTEM; an update of a few files carries none |
| a gone application | an `Apps/!Name` or `bin/!Name` directory the machine has and the build makes no file of |
| a guarded path | one no list may have removed: `ssh/`, `gl/` but not `gl/usr/bin/roslin-present`, `.old/`, `lost+found/`, `NOTES`, `.manifest`, `.manifest.new`, `.deselected`, `.added`, `.wanted`, and any path that is absolute or has an empty, `.` or `..` part |
| a known leftover | a file `known_leftovers()` in `roslin-update` names, with the file that must be in SYSTEM for it to go |
| UP | the staging place on the machine, `/home/.roslin-update` |
| PREV | `/home/.roslin-previous`: the copies of one update, for `roslin-update back` |
| SAVED | `PREV/SAVED`: the SHA-256 of each copy in `PREV/files`, by which a copy cut short is known (IMG-R238) |
| a second name | a hard link in `/roslin/.old/N` that keeps a replaced or removed file alive for a program that has it open |
| the previous initrd | `/esp/roslin-prev.cpio.gz`, with the entry `90-roslin-previous.conf` |
| the ROSLIN path, the BOX path | `push-beside.sh` on a machine running ROSLIN (it runs `push-update.sh`), or running BOX (it does the work itself) |
| the external disc, the internal disc | the disc the machine was started from, and the Apple SSD, NVMe or SATA, that the installer writes |
| the catalogue | `/roslin/install/catalogue`: the items an install may leave out, one a line, with what each needs and the paths it has |
| not chosen | left out when the system was installed, and named in `/roslin/.deselected`, one path a line |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the builder (`build-image.sh`), the planner
(`updateplan.py`), the sender (`push-update.sh`), the updater
(`roslin-update`), `push-beside.sh`, `machine-ssh.sh`, the installer
(`roslin-install`), `mkinitramfs.py`, `roslin-grow`,
`write-disc.sh`, `rpi-disc.sh` or `package-public.sh`.

### 3.2 Numbers and traces

A requirement is numbered `IMG-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K20, K12 or HLD requirement it refines, or "K20 n.n" or
"K12 n.n" for the section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R27 | every program builds as a static musl program; the installer and roslin-grow are two of them |
| HLD-R28 | every suite is named in `tests/suites.tab` (section 7 says which checks are not yet) |
| HLD-R29 | a protected Home is opened only by its key or code; the installer can leave Home to be made so |

## 5. Requirements

### 5.1 The builder: the machine and its inputs

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R01 | U | The builder shall take one machine name, `macbookpro16` by default, `macpro`, `macmini2018`, `macs` (one disc for all three), `qemu-arm`, `qemu-x86` or `rpi`, and shall stop with status 2 for any other. | K20 8.10 |
| IMG-R02 | E | When the machine is `macbookpro16`, the builder shall put `rosgd.tempmax=78 rosgd.ntp roslin.sound=choice reserve_mem=4M:4096:oops ramoops.mem_name=oops ramoops.ecc=1 ramoops.record_size=0x40000` in every entry's options. | K20 8.10 |
| IMG-R03 | E | When the machine is `macpro`, the builder shall put the 2013 Mac Pro's words in every entry's options: the amdgpu words, `rosgd.modules=wl`, the panic and watchdog words, `rosgd.tempmax=78 rosgd.ntp roslin.sound=choice:hdmi roslin.reset=sysrq roslin.wifimod=wl`. | K20 8.10 |
| IMG-R04 | X | If the machine is `macmini2018` and `ROSLIN_STAGE_ONLY` is not set, then the builder shall stop with status 2 and say that the machine is staged only. | K20 8.10, K12 8.15 |
| IMG-R05 | E | When the machine is `macmini2018`, the builder shall use `rosgd.ntp roslin.sound=choice` as the options and stage no kernel. On the `macs` disc the mini's entries shall have `rosgd.tempmax=78` as well, since the kernel there is ROSLIN's. | K20 8.10 |
| IMG-R06 | X | If neither `ROSLIN_STAGE_ONLY` nor `ROSLIN_PUBLIC=1` is set and `ROSLIN_SSH_KEYS` is unset, names no file, holds the words `PRIVATE KEY`, or has no line that is neither blank nor a comment, then the builder shall stop with status 1 before it stages anything. | K20-R22, K12-R31 |
| IMG-R07 | U | The builder shall take the keys that may log in from the file `ROSLIN_SSH_KEYS` names and from no other file on the Mac. | K20-R22, K20 12 |
| IMG-R08 | X | If a kernel (`ROSLIN_KERNEL`, or in `out/image/in` `kernel-<machine>.efi`, `Image-aarch64`, `bzImage-x86_64` or `Image-rpi`; for `macs` each Mac's `ROSLIN_KERNEL_<machine>` or `kernel-<machine>.efi`), the loader where the machine has one, `mke2fs`, `out/<cpu>/roslin-init` or `out/<cpu>/wimpd` is missing, or `mformat` or `sgdisk` is not on the path, then the builder shall stop with status 1 and name what is missing. | K20 8.10, K12 8.15 |
| IMG-R09 | X | If `make -q linux`, with `ROSLIN_MAKEVARS`, says the programs are not up to date, then the builder shall stop with status 1. | K20 8.10 |
| IMG-R10 | E | When it starts, the builder shall print each kernel's build number from its `rosgd-build` string and, for `macbookpro16`, warn when the kernel's text has no `intel_iommu=on iommu=pt`. | K20 8.10 |
| IMG-R11 | U | The builder shall run under `set -eu`, so that a step that fails stops it. | K20 10 |

### 5.2 The builder: a staged tree used again

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R20 | S | While `ROSLIN_STAGE_ONLY` is set, the builder shall make a stamp of the checkout's commit, its `git status` and its diff from HEAD (or of `ROSLIN_SOURCE_COMMIT` and `ROSLIN_SOURCE_CHANGES` when the first is given), followed by the planner's stamp of the inputs. | K20 8.10 |
| IMG-R21 | U | The inputs stamped shall be `out/<cpu>` without `sdkobj` and `debug`, `out/gen`, `res`, `tools`, `init`, `out/image/in`, the kernel, the loader, the keys file, the SoundFont and its licence, BOX's caches the SDK is made from, Skia's build, Declaritive's headers, the stick documents, the films and the private Impression corpus. | K20 8.10 |
| IMG-R22 | E | When the stamp equals `stage-<machine>.stamp`, `stage-<machine>/sys` exists, `stage-<machine>.sums` is not empty and `ROSLIN_RESTAGE` is not set, the builder shall stage nothing, say that the tree is used again, and exit with 0. | K20 8.10 |
| IMG-R23 | E | When it is to stage while staging only, the builder shall remove the stamp and the sums before it begins. | K20 8.10 |
| IMG-R24 | U | The builder shall write the stamp only after the sums, so that a staging cut short is never used again. | K20 8.10 |
| IMG-R25 | U | The builder shall remove a kept stamp and sums whenever it stages `stage-<machine>`, staging only or not, so that a tree staged for an image is never taken for one staged for an update. | K20 8.10 |
| IMG-R26 | U | The planner's stamp shall count each file by its name, size, modification time in nanoseconds and mode, following links, count a missing one as missing, and leave out each directory given with `-x`. | K20 8.10 |
| IMG-R27 | U | The planner's stamp shall also count every `ROSLIN_*` word of the environment, except those that begin `ROSLIN_BESIDE_`, `ROSLIN_UPDATE_`, `ROSLIN_KNOWN_HOSTS`, `ROSLIN_MACHINE` or `ROSLIN_RESTAGE`, which say where an update goes. | K20 8.10 |

### 5.3 The builder: the system's files

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R30 | E | When it stages, the builder shall delete `stage-<machine>` whole and make it again. | K20 8.10 |
| IMG-R31 | U | The builder shall put in `sys/bin` wimpd, wimpctl, soundd, soundctl, filer, filer_action, taskwindow, runarm32, runarm26, roslin-ipp, roslin-btd, roslin-netd, roslin-shares, roslin-keyring, roslin-services, roslin-fw, nft, roslin-fetch, roslin-getdata, roslin-tls, roslin-archive, roslin-printers, roslin-hardkey, roslin-mke2fs, roslin-e2fsck, roslin-resize2fs, homemerge, homemerge-window, maclink, roslin-model, roslin-synth, roslin-media, project, roslin-dap and apidoc; `beatdropd`, with its licence in `sys/res/Licences`, for `aarch64`; and roslin-install, roslin-firmware and roslin-growhome when they are built. | K20 8.10 |
| IMG-R32 | U | The builder shall put in `sys/lib` each file `tools/liblist.sh <cpu>` names (`libroslin.so.N`, the spelling library it loads, the hardware key's shared libraries and musl's loader) and the 3D view's engine `roslin-3d`, and say so and go on when `roslin-3d` is not built. | K20 8.10 |
| IMG-R33 | U | The builder shall copy each directory of `out/services` that holds a `!Service` into `sys/Services`. | K21 8.1 |
| IMG-R34 | U | The builder shall copy the themes, Wimp sprites, fonts, wallpapers, dictionaries, sounds, and the icons of `SparkFS` and `FileTypes`, from `res` into `sys/res`, following links. | K20 8.10 |
| IMG-R35 | E | When the SoundFont is found, the builder shall copy it as `sys/res/Synth/GeneralUser.sf2`, with its licence beside it as `GeneralUser-Licence.txt` when there is one; when it is not found, the builder shall say so and go on. | K20 8.10 |
| IMG-R36 | O | Where `ROSLIN_IMPRESSION=1` and `out/<cpu>/System` exists, the builder shall copy it into `sys/res/System` without its `.staged` files, and NOTES shall say that the image must never be released. | K20 12 |
| IMG-R37 | U | The builder shall take only the applications `tools/applist.sh <cpu>` names, without those `tools/mkfolders.py --test-only` says are built for a suite alone, and shall name the `!` directories of `out/<cpu>` that are not in the list. | K20 8.10 |
| IMG-R38 | X | If the applications cannot be listed, or a listed application's directory is missing, then the builder shall stop with status 1. | K20 8.10 |
| IMG-R39 | X | If `tools/antiq-pair.sh` finds `!Antiquity`'s engine and its Mojo programs a mismatched pair, then the builder shall stop with status 1. | K20 8.10 |
| IMG-R40 | U | The builder shall put `!Pinboard`, `!TaskManager`, `!Help`, `!Display`, `!Unlock` and `!Clipboard` in `sys/bin`, and every other application in `sys/Apps`. | K20 8.10, K12 8.15 |
| IMG-R41 | E | When a GPU program is built and its application is staged, the builder shall copy it in: `Engine-<cpu>-gl` and `Child-<cpu>-gl` into `!GamePane` and `!Galaxigans`; `Tower-gl`, `Scene-gl`, `Tiles-gl` and `Glass-gl` into `!Tower`, `!Antiquity`, `!Metropole` and `!Terminal`; `Film-gl` and `Media-<cpu>` into `!Movies` and `!Reel`; and each 3D game's `<Name>-gl` into its application. | K20 8.10 |
| IMG-R42 | U | The builder shall copy the new-project templates, the debug adapter's drivers and the language samples into `sys/share/templates`, `sys/share/dap` and `sys/share/samples`, without their `.staged` files. | K20 8.10 |
| IMG-R43 | O | Where `ROSLIN_SDK` is not `none`, the builder shall build the SDK into `sys/sdk` with `tools/build-sdk.sh`, logging to `out/image/sdk.log`, and on a failure show the log's last three lines and stop. | K20 8.10 |
| IMG-R44 | O | Where the SDK is staged, the builder shall hard-link `sys/bin/make` to the SDK's `make`, and `!Code`'s `clangd-<cpu>` and `mojo-lsp-server-<cpu>` to the SDK's when they are the same bytes. | K20 8.10 |
| IMG-R45 | U | The builder shall hard-link every `Apps/!*/!RunImage` that is the same bytes as `out/<cpu>/rosapp` to the first such file. | K20 8.10 |
| IMG-R46 | E | When `roslin-present` is built, the builder shall copy it to `sys/gl/usr/bin/roslin-present`. | K20 8.10 |
| IMG-R47 | E | When `roslin-present` is built, staging only is off and `ROSLIN_GL_ROOT` is not `none` (its default for `qemu-arm`, `qemu-x86` and `rpi`), the builder shall unpack the Mesa root into `sys/gl`, build its MIME database, make its `dev`, `proc`, `sys`, `tmp` and `run`, write `gl/.whole`, and, but for `rpi`, add `roslin.present=on` to the presenter's entries. | K20 8.10 |
| IMG-R48 | X | If the Mesa root is wanted and its file is missing, `update-mime-database` is not on the path, or no `mime.cache` is made, then the builder shall stop with status 1. | K20 8.10 |
| IMG-R49 | S | While staging only, the builder shall never stage the Mesa root. | K20 8.10, K12 8.15 |
| IMG-R50 | U | The builder shall run `debug-split.sh tree <cpu>` over `sys`, take its status 3 as success, and stop on any other failure. | K20 8.10 |
| IMG-R51 | U | For every machine but `rpi`, the builder shall copy the installer's disc tools (`mkfs.fat`, `mke2fs`, the glibc loader and the six libraries they use) from `out/image/in/glibc` into `sys/install/tools` with mode 0755, and stop with status 1 when one is missing. | K20 8.10, K12 8.15 |

### 5.4 The builder: the keys, NOTES and VERSION

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R60 | U | The builder shall copy the file `ROSLIN_SSH_KEYS` names to `sys/ssh/authorized_keys`, or make that file empty when no file is named. | K20 8.10 |
| IMG-R61 | S | While staging only is off and the image is not public, the builder shall make a new ed25519 host key without a passphrase in `sys/ssh`, give `ssh` mode 0700 and the private key mode 0600, and stop with status 1 when the key cannot be made. | K20 12 |
| IMG-R62 | U | The builder shall print how many keys may log in, and each key's kind and comment. | K20 8.10 |
| IMG-R63 | E | When the machine is `macmini2018`, the builder shall write a `sys/NOTES` that says the system is ROSLIN beside BOX from no image and names no build. | K20 8.11 |
| IMG-R64 | E | When the machine is not `macmini2018`, the builder shall write a `sys/NOTES` that names the release when there is one, the machine or machines, the time of building in UTC, the commit's first nine digits and the kernel, and says that the image is for our own machines and is not for publishing or, with `ROSLIN_PUBLIC=1`, that it may be handed on. | K20 12 |
| IMG-R65 | U | The builder shall write `sys/VERSION` as `ROSLIN <release>, <8 hex> of <date>`, `release <release>`, `commit <sha>` and `date <date>`, where the date is the commit's in UTC and the release is `ROSLIN_RELEASE` or the first line of ROSLINSRC's `RELEASE`, both left out when there is neither, and add an `uncommitted` line when the build had changes not committed. | K20 7.5 |
| IMG-R66 | U | VERSION shall name no time of staging, so that two stagings of one build make the same file and a second update finds nothing to send. | K20 7.5 |
| IMG-R67 | O | Where ROSLINSRC gives `ROSLIN_SOURCE_COMMIT`, `ROSLIN_SOURCE_DATE` and `ROSLIN_SOURCE_DIRTY`, the builder shall take the commit, the date and the `uncommitted` line from them rather than from git. | K20 7.5 |

### 5.5 The builder: Home and the EFI partition's files

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R70 | U | The builder shall stage Home from `res/Home`, with the language samples (`mksamples.py --languages`) in `Documents/Samples/Languages`, `!Maestro`'s tunes in `Documents/Music/Maestro`, and the manuals' sites in `Documents/ROSLINLANG` (the shelf, each book's site and the API database's) and `Documents/ROSLINSPEC`. | K20 8.10 |
| IMG-R71 | O | Where `ROSLIN_SAMPLES_GALLERY` is not `none`, the builder shall add the samples' gallery with `mksamples.py --gallery`, and stop with status 1 when that fails. | K20 8.10 |
| IMG-R72 | S | While staging only is off, the builder shall make Home's file system as ext4 with 4096-byte blocks, the label `roslin-home`, `-m 0`, `root_owner=0:0`, the staged Home as its contents and `ROSLIN_HOME_MIB` MiB (1024 by default) or, when it is more, twice what Home holds plus 512 MiB, rounded up to a multiple of 256 MiB, and give every file in it user and group 0 with `debugfs`. | K20 8.10, K12 7.7 |
| IMG-R73 | U | The builder shall copy the loader to `esp/EFI/BOOT/BOOTX64.EFI`, but not for QEMU or `rpi`, and the kernel to `esp/roslin.efi`. | K20 7.8 |
| IMG-R74 | U | The builder shall write the initrd with `mkinitramfs.py`, with `roslin-init` as `init`, `init/ros` as `usr/bin/ros` and `tools/roslin-update` as `usr/bin/roslin-update`, and for `rpi` the radio's firmware and rules under `lib/firmware`, and compress it with `gzip -9 -n` as `esp/roslin.cpio.gz`. | K20 8.10, K12 7.6 |
| IMG-R75 | U | The builder shall run every Python program it calls with `python3 -I`. | K20 6 |
| IMG-R76 | U | For a disc for one machine, the builder shall write `loader.conf` as `default 00-roslin*`, `timeout 5`, `console-mode keep` and `editor no`. | K20 8.10, K12 7.7 |
| IMG-R77 | U | The builder shall write each entry as `title T`, `linux /roslin.efi`, `initrd /roslin.cpio.gz` and `options roslin.sysuuid=U roslin.homeuuid=V`, followed by the machine's words, `ROSLIN_OPTIONS` and the entry's own words. | K20 7.8 |
| IMG-R78 | E | When the machine is neither `macpro` nor `macmini2018`, the builder shall write `00-roslin` ("ROSLIN", `roslin.gpu=amd` and the presenter's word), `10-roslin-intel` (`roslin.gpu=intel` and the presenter's word) and `20-roslin-safe` (`roslin.gpu=none`). | K20 8.10, K12 7.7 |
| IMG-R79 | E | When the machine is `macpro`, the builder shall write `00-roslin` (`roslin.gpu=amd` and the presenter's word), `10-roslin-own` (`roslin.gpu=amd`, wimpd's own display) and `20-roslin-safe` (`roslin.gpu=none`). | K20 8.10 |
| IMG-R80 | U | The builder shall take the system's and Home's partition UUIDs from `ROSLIN_SYS_UUID` and `ROSLIN_HOME_UUID`, or make new ones in small letters, and make a new UUID for the EFI partition every time. | K20 8.10 |
| IMG-R81 | U | The builder shall write `esp/NOTES.TXT` as NOTES followed by VERSION. | K20 7.8 |
| IMG-R82 | U | The builder shall copy `loader.conf` to `sys/install/loader.conf` and the machine's options to `sys/install/options`, or on the `macs` disc each Mac's to `sys/install/<machine>/options`, for the installer. | K20 8.10, K12 7.7 |
| IMG-R83 | S | While staging only, the builder shall write the sums of `sys` with the planner, then the stamp, say how many files were summed, and exit with 0 without making a file system. | K20 8.10 |

### 5.6 The builder: the file systems and the disc

IMG-R93 to IMG-R97 are for every machine but `rpi`, whose card is
IMG-R460's.

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R90 | U | The builder shall size the system partition as the staged system's KiB × 115 / 100 / 1024 + 200 MiB, rounded up to a multiple of 256 MiB, or as `ROSLIN_SYS_MIB` when that is not smaller. | K20 8.10, K12 7.7 |
| IMG-R91 | U | The builder shall make the system's file system as ext4 without `orphan_file`, with 4096-byte blocks, the label `roslin-sys`, `-m 0`, `root_owner=0:0` and the staged system as its contents. | K20 8.10, K12 7.7 |
| IMG-R92 | U | The builder shall give every file of the system's file system user and group 0 with `debugfs`, and stop showing the log's end when that fails. | K20 8.10, K12 7.7 |
| IMG-R93 | U | The builder shall make the EFI partition as FAT32 of `ROSLIN_ESP_MIB` MiB (512 by default), or one and a half times its files plus 64 MiB, rounded up to a multiple of 64 MiB, when that is more, with the label `ROSLIN`, and copy the kernel, or the `macs` disc's three, into it first, then the initrd, `EFI`, `loader` and `NOTES.TXT`. | K20 8.10, K12 8.15 |
| IMG-R94 | U | The builder shall make the image `1 + ESP + SYS + HOME + 1` MiB long, with the three partitions laid one after another from 1 MiB, and replace an image of the same name. | K20 7.8 |
| IMG-R95 | U | The builder shall write the table with `sgdisk`: partition 1 of type `ef00` named "EFI system partition" from sector 2048, partition 2 of type `8300` named "ROSLIN system", and partition 3 of type `8300` named "ROSLIN home", each with its UUID. | K20 7.8 |
| IMG-R96 | X | If `sgdisk` fails, then the builder shall show its log and stop. | K20 8.10 |
| IMG-R97 | E | When the image is written, the builder shall remove the partitions' images and the uncompressed initrd, and write `<image>.sha256` and `<image>.txt` (NOTES, VERSION, the image's name, size and SHA-256, the UUIDs and the entries). | K20 8.10 |
| IMG-R98 | U | The builder shall name the image `out/image/roslin-<machine>.img`, or `ROSLIN_IMAGE_NAME.img` for a trial beside the one handed over. | K20 8.10 |
| IMG-R99 | E | When the image is done, the builder shall keep the debugging data of `sys` with `debug-split.sh keep` under the machine's name, or `trial` when `ROSLIN_IMAGE_NAME` is set, and say so but still succeed when that fails. | K20 8.10 |

### 5.7 The planner's lists

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R110 | U | `updateplan.py sums DIR OUT` shall write one line for each regular file under DIR, following a link to a file, as `<sha256>  <path>` sorted by path, to `OUT.new` renamed to OUT. | K20 7.4 |
| IMG-R111 | U | The planner shall read a list's path from column 67 and its sum from the first 64 columns, and skip a line of 66 characters or fewer. | K20 7.4 |
| IMG-R112 | U | `plan` shall write in MANIFEST each file of HERE whose sum THERE lacks or differs from, those under `lib/` first and then the others, each sorted by path, so that a shared library is there before a program that needs it. | K20 8.11 |
| IMG-R113 | U | `plan` shall write in `gone` each file THERE has and HERE lacks, except under `ssh/` or `.old/`, and except `NOTES` and `.manifest`. | K20 8.11 |
| IMG-R114 | U | `plan` shall write in `gone-apps` each `Apps/!Name` or `bin/!Name` directory that has a file in THERE and none in HERE. | K20 8.11 |
| IMG-R115 | E | When LAST is not empty, `plan` shall write in `gone-files` each file LAST names, HERE lacks and THERE has. | K20 8.11 |
| IMG-R116 | E | When LAST is empty, `plan` shall write in `gone-files` each known leftover that THERE has and HERE lacks, when HERE has the file that must replace it. | K20 8.11 |
| IMG-R117 | U | The planner shall read the known leftovers from `roslin-update`'s `known_leftovers()`, so that the Mac and the machine follow one list. | K20 8.11 |
| IMG-R118 | U | The planner's guarded paths shall be the updater's. | K20 12 |
| IMG-R119 | O | Where `--beside` is given, `plan` shall write in `system` HERE without `ssh/` and `NOTES`, in HERE's order. | K20 8.12 |
| IMG-R120 | O | Where `--beside` is given and more than 4 applications are gone, `plan` shall take none out and say so. | K20-R29 |
| IMG-R121 | O | Where `--beside` is given, `plan` shall write in `remove` the files of the `gone-files` rule applied to `system`, less the guarded paths and the files of a gone application. | K20-R28 |
| IMG-R122 | O | Where `--beside` is given and four times the removals exceed the lines of LAST, `plan` shall remove nothing, say so, and keep in `system` LAST's names that the build lacks, with their old sums. | K20-R29 |
| IMG-R123 | O | Where `--beside` is given, `plan` shall print the gone applications, the files removed, and how many other files are left alone. | K20 8.12 |
| IMG-R124 | X | If the planner is given words it does not know, then it shall print its use and exit with a status other than 0. | K20 5.5 |

### 5.8 Reaching a machine

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R130 | U | Every connection the sender and `push-beside.sh` make to a machine shall use `BatchMode=yes`, `StrictHostKeyChecking=yes`, `UserKnownHostsFile=$ROSLIN_KNOWN_HOSTS`, `GlobalKnownHostsFile=/dev/null`, `LogLevel=ERROR` and `ConnectTimeout=6`. | K20-R23, K20 12 |
| IMG-R131 | U | The pinned keys shall be in `ROSLIN_KNOWN_HOSTS`, or `~/.roslin/known_hosts`, never in the repository. | K20 12 |
| IMG-R132 | U | `machine-ssh.sh` shall file a host's key as `HOST` for port 22 and as `[HOST]:PORT` otherwise, the port being `ROSLIN_UPDATE_PORT` or 2222. | K20 12 |
| IMG-R133 | X | If a host has no key pinned, then `machine_ssh_need()` shall say how to pin it and return 1, and its caller shall stop before it stages or sends anything. | K20-R23 |
| IMG-R134 | E | When asked to `pin HOST`, `machine-ssh.sh` shall scan the host's keys for at most 30 s, through `ROSLIN_UPDATE_JUMP` when it is set, add each key line not already there to the file with mode 0600, print their fingerprints and say to compare them with the machine's own. | K20 5.5 |
| IMG-R135 | X | If the host shows no key, then `pin` shall say so and return 1. | K20 5.5 |
| IMG-R136 | E | When asked `known HOST`, `machine-ssh.sh` shall print `known` and exit with 0, or `not known` and exit with 1. | K20 5.5 |

### 5.9 The sender

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R140 | U | The sender shall take `HOST [--look]` and stage for `ROSLIN_MACHINE`, `macbookpro16` by default. | K20 8.11 |
| IMG-R141 | X | If the host's key is not pinned, then the sender shall stop with status 1 before it stages anything. | K20-R23 |
| IMG-R142 | U | The sender shall reach the machine as `box` on `ROSLIN_UPDATE_PORT` (2222), through `ROSLIN_UPDATE_JUMP` when set, and run each command under an alarm of 20 to 900 s, and `apply` under 900 s and a tenth of a second for each line of its list. | K20 13 |
| IMG-R143 | U | Unless `ROSLIN_UPDATE_STAGED` is set, the sender shall stage the tree with the builder, staging only, logging to `out/image/stage.log`, and on a failure show the log's last five lines and stop with status 1. | K20 8.11 |
| IMG-R144 | X | If the machine's `/proc/mounts` has not exactly one line with ` /roslin ext4 `, then the sender shall stop with status 1 and say that the host is not a running ROSLIN system. | K20 8.11 |
| IMG-R145 | U | The sender shall make HERE from the sums without `ssh/` and without any file named `NOTES`. | K20 8.11 |
| IMG-R146 | U | The sender shall make THERE from the SHA-256 of every regular file under `/roslin` on its own file system, without `lost+found/` and without `gl/` except `gl/usr/bin/roslin-present`. | K20 8.11 |
| IMG-R147 | U | The sender shall take LAST from the machine's `/roslin/.manifest`, or empty when it has none, and work out the update with `plan`. | K20 8.11 |
| IMG-R148 | X | If HERE is empty or names no file under `Apps/!`, then the sender shall stop with status 1. | K20 8.11 |
| IMG-R149 | O | Where `ROSLIN_UPDATE_ONLY` names files, the sender shall send only those of them that differ, and the initrd when it differs, and shall take out and remove nothing. | K20 8.11 |
| IMG-R150 | O | Where the machine is `macmini2018` and `ROSLIN_UPDATE_ONLY` is not set, the sender shall add the build's `NOTES` to MANIFEST when the machine's differs. | K20 8.11 |
| IMG-R151 | E | When the staged initrd's SHA-256 differs from that of the machine's `/esp/roslin.cpio.gz`, or that cannot be read, the sender shall send the initrd. | K20 8.11 |
| IMG-R152 | U | The sender shall print the files it would send, the gone applications, the files to be removed, and the other files the machine has that the build lacks, which it leaves alone. | K20 8.11 |
| IMG-R153 | X | If more than 4 applications are gone, then the sender shall take none out and say so. | K20-R29 |
| IMG-R154 | E | Before it sends or changes anything, the sender shall ask the machine's `roslin-update room` with SENT (each file's KiB rounded up plus 4, plus 1 for its tar header, plus the initrd, HERE and MANIFEST), NEW (each content once), BIG (the largest) and the initrd's KiB, and the paths to be replaced, taken out or removed in `ROOM_LIST`. | K20-R30, K20 8.11 |
| IMG-R155 | U | The room the sender asks for shall include what the update writes in Home: the release notes and the Wi-Fi firmware it adds. | K20-R30 |
| IMG-R156 | X | If the answer is `REFUSED: not enough room`, then the sender shall print it and, unless `--look` is given, stop with status 1 saying that nothing was sent and nothing changed. | K20-R30 |
| IMG-R157 | X | If the room cannot be asked for any other reason, then the sender shall stop with status 1, `--look` or not. | K20 10 |
| IMG-R158 | E | When `--look` is given, the sender shall say that Home's samples and manuals would be brought up to date at the desktop's next start if the update carries a new `install/home.list`, and exit with 0 having written nothing to the machine. | K20 8.11 |
| IMG-R159 | E | When it is not looking, the sender shall write `docs/RELEASE-NOTES.txt` to `/home/ReleaseNotes,fff`, as a new file moved into place with the old one's owner, and say so and go on when that fails. | K20 8.11 |
| IMG-R160 | E | When it is not looking, the sender shall add each Wi-Fi firmware file of the staged Home's `.roslin/Firmware` that the machine's Home lacks, and replace nothing in Home but the release notes. The samples and manuals go with the system, for `homemerge`. | K20 8.11 |
| IMG-R161 | U | The sender shall send SYSTEM, as HERE, unless `ROSLIN_UPDATE_ONLY` is set or HERE is the same bytes as LAST. | K20 8.11 |
| IMG-R162 | E | When there is no file, no initrd, no gone application and no SYSTEM to send, the sender shall say `nothing to do` and exit with 0. | K20 8.11 |
| IMG-R163 | U | The sender shall build MANIFEST with a line `<sum>  esp:roslin.cpio.gz` for an initrd, `<sum>  list:SYSTEM` for SYSTEM and `<64 zeros>  gone:<dir>` for each gone application, and lay the files sent out under `files/` as `/roslin` has them. | K20 7.4, K12 7.8 |
| IMG-R164 | U | The sender shall send the update as one tar into UP, after removing UP's `files`, `esp`, MANIFEST and SYSTEM. | K20 8.11 |
| IMG-R165 | U | The sender shall run this checkout's `roslin-update` on the machine with `sh -s apply SUM`, SUM being MANIFEST's SHA-256, so that the machine needs no copy and applies exactly the list made here. | K20-R24, K20 5.5 |
| IMG-R166 | E | When the apply has ended, the sender shall print the first line of the machine's `/roslin/VERSION`, and say when Home is protected that each restart will wait for the key. | K20 8.11 |
| IMG-R167 | E | When the update is done, the sender shall keep the `x86_64` debugging data of `sys` under the machine's name, or `rig` when `ROSLIN_UPDATE_PORT` is set, and say so but still succeed when that fails. | K20 8.11 |
| IMG-R168 | U | The sender shall stop at the first step that fails and remove its temporary directory when it ends. | K20 10 |
| IMG-R169 | O | Where `ROSLIN_UPDATE_FAKE=DIR` is set, the sender shall send nothing over the network and ask for no key, run each of the machine's commands here with the machine's paths moved under DIR and `mount` only noted in `DIR/log`, and keep no debugging data. | K20 8.11 |
| IMG-R170 | U | The sender shall leave the machine's boot entries and running programs as they are. | K20 8.11 |

### 5.10 The updater: room

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R180 | U | `roslin-update room SENT NEW BIG INITRD [STAGED [UP PREV SYS ESP]]` shall take the sizes in KiB and the paths, one a line, on standard input or in `ROOM_LIST`. | K20 8.11 |
| IMG-R181 | U | The updater shall count a file as its length in KiB rounded up plus 4, a directory as its `du`, and a missing path as 0. | K20 13 |
| IMG-R182 | U | The updater shall count SENT on UP, unless STAGED is 1, and count the last update's staging there as freed first unless STAGED is 1. | K20 8.11 |
| IMG-R183 | U | The updater shall count on PREV a copy of each path given, a hard link as a copy of its own, and count the last update's copies there as freed first, unless `UNFINISHED` is there (a cut-off update's copies are kept, IMG-R221). | K20 8.11 |
| IMG-R184 | U | The updater shall count on `/roslin` NEW less the room of the old files the update replaces, each inode once, not below 0, plus BIG. | K20 8.11 |
| IMG-R185 | U | The updater shall not count as free on `/roslin` the room of a file the update removes, since it removes such files only after the new ones are written. | K20-R30 |
| IMG-R186 | E | When INITRD is above 0, the updater shall count on `/esp` the current initrd plus the new one less the previous one, and at least the current one. | K20 8.11 |
| IMG-R187 | U | The updater shall add up the needs of places on one file system, and take as free there what `df` reports plus what the update frees first. | K20 8.11 |
| IMG-R188 | X | If a file system lacks room, then the updater shall print `REFUSED: not enough room on FS`, what it needs and for what, and what is free, followed by `nothing changed`, and exit with 1. | K20-R30 |
| IMG-R189 | E | When every place has room, the updater shall print the room needed and free on each place that needs any, and exit with 0. | K20 8.11 |

### 5.11 The updater: the checks before apply

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R200 | X | If UP holds no MANIFEST, then `apply` shall say so and exit with 1. | K12 8.17 |
| IMG-R201 | X | If `/roslin` is not an ext4 mount, then `apply` shall say so and exit with 1. | K20 8.11 |
| IMG-R202 | X | If a SUM is given and MANIFEST's SHA-256 is not SUM, then `apply` shall refuse, saying `nothing changed`. | K20-R24 |
| IMG-R203 | X | If a stale hibernation mark cannot be taken off, then `apply` shall refuse, saying `nothing changed`. | K20 8.11, K12 10 |
| IMG-R204 | X | If a line's path begins with `/` or has a `..` part, then `apply` shall refuse, saying `nothing changed`. | K20-R25 |
| IMG-R205 | X | If a line names an `esp:` path other than `esp:roslin.cpio.gz`, a `list:` other than `list:SYSTEM`, or a `gone:` other than one directory `Apps/!Name` or `bin/!Name`, then `apply` shall refuse. | K20 8.11 |
| IMG-R206 | X | If a staged file, the staged initrd or the staged SYSTEM is not as its line's sum says, then `apply` shall refuse, saying `nothing changed`. | K20-R24, K12-R33 |
| IMG-R207 | X | If UP holds an initrd or a SYSTEM that MANIFEST has no line for, then `apply` shall refuse. | K20 8.11 |
| IMG-R208 | X | If the update carries SYSTEM and a file sent, other than `NOTES`, is not in SYSTEM, then `apply` shall refuse. | K20 8.11 |
| IMG-R209 | X | If the room check of the files as staged, made once the file system has been grown (IMG-R293), fails, then `apply` shall exit with 1, having changed nothing. | K20-R30 |
| IMG-R210 | U | `apply` shall make every check of this section before it changes any file of `/roslin`, `/esp` or PREV. | K12-R33 |
| IMG-R211 | X | If `/roslin` cannot be made writable, then `apply` shall refuse with the last update's copies, LIST and kept-list mark as they were and no `UNFINISHED` left. | K20-R24, K20-R27 |
| IMG-R212 | X | If a sent file's path is a directory on the machine and has no `/` in it, or a path under it would be guarded, then `apply` shall refuse, saying `nothing changed`. | K20-R28 |

### 5.12 The updater: putting the files in

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R220 | U | Once its checks pass, `apply` shall ignore `SIGPIPE` and `SIGHUP`, so that a dropped connection does not stop it. | K20 9 |
| IMG-R221 | E | When `UNFINISHED` is there at the start, `apply` shall say that the update before was cut off, keep its copies, `gone`, LIST, SAVED and kept-list marks, remove DONE, and put this one in over it, so that `back` undoes both. | K20 10, K20-R27 |
| IMG-R222 | U | Otherwise `apply` shall remove the last update's LIST, copies, `gone`, DONE, SAVED and kept-list marks, make an empty LIST, SAVED and `UNFINISHED`, and sync; in both cases only after it has remounted `/roslin` writable (IMG-R211) and before it changes any file there. | K20 8.11, K12 8.17 |
| IMG-R223 | E | When `/run/roslin-sysdir` exists, the updater shall remount only the bind mount on `/roslin`, never the partition under it. | K12 8.17 |
| IMG-R224 | E | When `/roslin/.old/BOOT` does not hold this boot's identifier, the updater shall empty `/roslin/.old` and write the identifier there. | K12 8.17 |
| IMG-R225 | U | Before it replaces or removes anything, the updater shall record the inodes of every file a process maps, runs or holds open. | K12 8.17 |
| IMG-R226 | E | When a file to be replaced exists, `apply` shall copy it with its attributes to `PREV/files`, log `old PATH` and note the copy's SHA-256 in SAVED; otherwise it shall log `new PATH`. A path that a cut-off update's LIST already names as `old`, `new` or `removed` shall keep the copy and the line it has. | K20-R27 |
| IMG-R227 | E | When a file of the same sum has already been put in by this apply, `apply` shall make `PATH.new` a hard link to it. | K20 8.11 |
| IMG-R228 | U | Otherwise `apply` shall copy the staged file to `PATH.new`, sync, check its SHA-256, and record it in DONE. | K20-R26, K12-R34 |
| IMG-R229 | U | `apply` shall rename `PATH.new` over the old file, so that a file is always wholly old or wholly new. | K20-R26, K12-R34 |
| IMG-R230 | E | When a file to be replaced or removed is in use, the updater shall give it a second name before it goes. | K20 8.11 |
| IMG-R231 | X | If a step for a file fails, then `apply` shall remove `PATH.new`, stop there, and put back what was replaced. | K20 8.11 |
| IMG-R232 | E | When the files are done, `apply` shall sync and remount `/roslin` read-only, and say that it stays writable until the replaced programs end when the kernel refuses. | K20 8.11 |
| IMG-R233 | X | If `apply` fails after it began, then it shall print `FAILED at PATH: putting back what was replaced`, put back, remove `UNFINISHED` only when everything went back, and exit with 1. | K20 8.11, K20 10 |
| IMG-R234 | E | When the apply has succeeded, the updater shall say how many files it put in and removed, remove UP's `files`, `esp`, MANIFEST and SYSTEM, remove `UNFINISHED` and sync. | K20 8.11 |
| IMG-R235 | U | The updater shall stop no running program. | K20 8.11 |
| IMG-R236 | U | PREV shall hold the copies of one update only, or of a cut-off update and the ones put in over it. | K20 7.5 |
| IMG-R237 | U | `apply` shall sync after a copy is logged and before the file it is of is replaced, removed or taken out, so that every line of LIST but the last has a whole copy. | K20-R27 |
| IMG-R238 | E | When `UNFINISHED` and SAVED are there, `apply` and `back` shall first drop LIST's last line if it is `old` or `removed` and its copy's SHA-256 is not the one SAVED has, or if it is `gone` and the directory is still in `/roslin`; and shall remove the `PATH.new` of a last line that is `old` or `new`. | K20-R27, K20 10 |
| IMG-R239 | E | When a file stands where a sent file's directory must be, `apply` shall treat it as a removed file (IMG-R247) unless it is guarded; when a directory stands where a sent file must be, `apply` shall take it out whole as a gone application's is (IMG-R240) and say so. | K20 8.11 |

### 5.13 The updater: what goes

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R240 | E | When a gone application's directory exists, `apply` shall copy it whole to `PREV/gone`, log `gone DIR`, sync, and move it into `/roslin/.old`; when it does not exist, `apply` shall pass over it. A directory that a cut-off update's LIST already names as `gone` shall keep the copy it has. | K20 8.11 |
| IMG-R241 | E | Before it removes any file, `apply` shall copy the kept list to `PREV/SYSTEM.last` (written beside and renamed), or make `PREV/SYSTEM.none` when there is none; when a cut-off update left either, it shall stand. | K20 8.11 |
| IMG-R242 | E | When the update carries SYSTEM and the machine has a kept list, the files to remove shall be those the kept list names and SYSTEM does not, names compared exactly. | K20-R28 |
| IMG-R243 | E | When the update carries SYSTEM and the machine has no kept list, the files to remove shall be the known leftovers that SYSTEM lacks and whose replacement SYSTEM names. | K20-R28 |
| IMG-R244 | U | The updater shall remove a file only when its path is not guarded and `/roslin` has a plain file, not a link, of exactly that name, case and all. | K20-R28 |
| IMG-R245 | X | If four times the files to remove exceed the lines of the kept list, then `apply` shall remove none, say so, and keep the old list's names in the new kept list. | K20-R29 |
| IMG-R246 | U | The updater shall work out the whole list of files to remove before it removes any. | K20 8.11 |
| IMG-R247 | E | When it removes a file, `apply` shall copy it to `PREV/files`, log `removed PATH`, note the copy's sum in SAVED (or keep the copy and line a cut-off update's LIST has for it), sync, give it a second name if in use, delete it, and remove each directory it leaves empty. | K20-R27 |
| IMG-R248 | X | If a removed file is still there, then `apply` shall treat it as a failure. | K20 8.11 |
| IMG-R249 | E | When the update carries SYSTEM, `apply` shall write the new kept list as `.manifest.new`, sync, and rename it to `.manifest`. | K20 7.4 |
| IMG-R250 | E | When the update carries no SYSTEM and the machine has a kept list, `apply` shall remove nothing and add the sent files' lines, without `esp:`, `gone:`, `list:` and `NOTES`, to the kept list. | K20 8.11, K12 8.17 |
| IMG-R251 | U | The updater shall never remove a file that no list names. | K20-R28 |
| IMG-R252 | U | The updater shall never take out an application that MANIFEST does not name in a `gone:` line. | K20-R29 |

### 5.14 The updater: the initrd

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R260 | E | When the staged initrd differs from `/esp/roslin.cpio.gz`, `apply` shall replace it once the files are in; when it is the same, `apply` shall leave it. | K20 8.11 |
| IMG-R261 | E | When `/esp/roslin-prev.cpio.gz` exists and the command line holds `roslin.initrd=previous` or an `initrd=` that names `roslin-prev`, the updater shall keep the previous initrd and its entry untouched and say so. | K20 8.11, K12 8.17 |
| IMG-R262 | E | Otherwise, when `/esp/roslin-prev.cpio.gz` exists and `/esp/roslin-prev.boot` holds this start's `boot_id` and that file's SHA-256, the current initrd was put in since the machine started and has started nothing: the updater shall keep the previous initrd and its entry untouched and say so. | K20-R31, K12-R35 |
| IMG-R263 | X | If the record cannot be written or the current initrd cannot be kept so, then the updater shall remove the `.new` file, say that the initrd is not changed, and exit with 1. | K20-R31 |
| IMG-R264 | E | When it keeps the previous initrd, the updater shall make `90-roslin-previous.conf` from the default entry (the first that matches `loader.conf`'s `default`), or from `roslin.conf` when that exists, titled "ROSLIN, the previous initrd", naming `/roslin-prev.cpio.gz`, with `roslin.initrd=previous` added to its options, written as `.new` and renamed. | K20-R31, K12 8.17 |
| IMG-R265 | X | If no entry can be found to make the previous one from, or it cannot be written, then the updater shall not replace the initrd, and shall say why. | K20-R31 |
| IMG-R266 | E | When the previous initrd is kept, the updater shall copy the new one to `/esp/roslin.new`, sync, check its sum, and rename it to `roslin.cpio.gz`. | K20-R26 |
| IMG-R267 | X | If the new initrd cannot be written so, then the updater shall remove `roslin.new`, say that the old one is still in place, and exit with 1. | K20 8.11 |
| IMG-R268 | E | When the new initrd is in, the updater shall say so, and that the old one is the entry "ROSLIN, the previous initrd", or under IMG-R262 that the entry is still the one the machine started from. | K20 8.11 |
| IMG-R269 | E | In every other case the updater shall write `/esp/roslin-prev.boot` (`boot_id`, a space, the current initrd's SHA-256; as `.new`, synced and renamed), then copy the current initrd to `roslin-prev.new`, sync, check it against the current one, and rename it to `roslin-prev.cpio.gz`. | K20-R31, K12-R35 |

### 5.15 The updater: back, status and the other commands

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R280 | X | If a stale hibernation mark cannot be taken off, then `back` shall refuse and put nothing back. | K20 8.11 |
| IMG-R281 | X | If PREV has no LIST, then `back` shall say `nothing to put back` and exit with 1. | K20 8.11 |
| IMG-R282 | U | `back` shall ignore `SIGPIPE` and `SIGHUP`, so that a dropped connection does not stop it half way. | K20 9 |
| IMG-R283 | E | When LIST says `new PATH`, `back` shall give the file a second name if in use, delete it, and remove each directory that leaves empty; a directory there shall go if it holds nothing but empty directories, and count as not put back otherwise. | K20-R27 |
| IMG-R284 | E | When LIST says `gone DIR` and `/roslin` has no such directory, or one that holds nothing but empty directories, `back` shall copy it back from `PREV/gone`. | K20-R27 |
| IMG-R285 | E | When LIST says `old PATH` or `removed PATH`, `back` shall write the kept copy as `PATH.back`, as a hard link to a file it has put back of the same sum or as a copy, give the present file a second name if in use, and rename `PATH.back` over it; a directory there that holds nothing but empty directories shall go first, and one that holds a file shall count as not put back. | K20 8.11 |
| IMG-R292 | U | `back` shall undo LIST from its last line to its first, so that a file put in where a directory was goes before the directory comes back. | K20-R27 |
| IMG-R286 | E | When every file went back, `back` shall remove the kept list if `SYSTEM.none` is there, or put `SYSTEM.last` back through `.manifest.new`. | K20 8.11 |
| IMG-R287 | U | `back` shall remount `/roslin` read-only when it ends. | K20 8.11 |
| IMG-R288 | X | If any file did not go back, then `back` shall say `FAILED: K of N file(s) could not be put back` and exit with 1; otherwise it shall say `put back: N file(s)`. | K20 8.11 |
| IMG-R289 | E | When asked for `status`, the updater shall warn when `UNFINISHED` is there, name the build from `/roslin/VERSION` or say there is none, print LIST or say no update has been applied, and list `/esp/roslin*.cpio.gz`. | K20 8.11 |
| IMG-R290 | E | When asked to `forget-image`, the updater shall take off every stale hibernation mark, say so when none is left, and exit with 1 when one is left. | K20 8.11 |
| IMG-R291 | E | When given no command or one it does not know, the updater shall print the help of its lines 2 to 16 and its use. | K20 5.5 |
| IMG-R293 | E | When asked to `grow`, and in `apply` once the staged files are checked and before it asks for room, the updater shall grow `/roslin`'s ext4 to its partition with `/roslin/bin/roslin-resize2fs` when its superblock says that it is 64 MiB or more short of it: `/roslin` writable for it, read-only again afterwards however it ended, `HUP`, `PIPE`, `INT` and `TERM` ignored meanwhile. `grow` first takes off every stale hibernation mark, and refuses if it cannot. | docs/MACHINE-BOOT.md |
| IMG-R294 | X | If the file system cannot be grown, then the updater shall say why; `grow` shall exit with 1, and `apply` shall go on with the room there is. | docs/MACHINE-BOOT.md |
| IMG-R295 | U | The updater shall not grow the partition of a system that is a directory on another system's (`/run/roslin-sysdir`). | docs/MACHINE-BOOT.md |
| IMG-R296 | E | When `ROOM_GROW` is set, `room` shall count 32/33 of what growing would add as free in SYS, say so, and change nothing. | docs/MACHINE-BOOT.md |

### 5.16 The updater: hibernation marks

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R300 | U | The updater shall look for a mark on page 0 of every partition of the disc `/roslin` is on, at the page `resume_offset=` names on the device `resume=` names (`/dev/…`, `PARTUUID=…` or a bare UUID), and at the page `/home/.roslin/hibernate` records. | K12 8.11 |
| IMG-R301 | E | When bytes 10 to 18 at `page × 4096 + 4076` are `S1SUSPEND`, the updater shall write back the signature, `SWAP-SPACE` when the 10 bytes before hold it and `SWAPSPACE2` otherwise, sync, and read it back. | K12 8.11 |
| IMG-R302 | U | The updater shall write only those ten bytes, and only where it has just read the mark. | K12 8.11 |
| IMG-R303 | X | If a mark is still there after it is written, then the updater shall say `ERROR: a stale hibernation image ... could not be forgotten` and fail the look. | K12 10 |

### 5.17 Beside BOX

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R310 | U | `push-beside.sh` shall take `HOST [--boot\|--look]` and stage for `ROSLIN_MACHINE`, `macmini2018` by default, with the system in `ROSLIN/sys` and Home in `ROSLIN/home` on BOX's data partition. | K20 8.12 |
| IMG-R311 | X | If the host's key on port 2222 is not pinned, or its control shell does not answer, then `push-beside.sh` shall stop with status 1. | K20-R23 |
| IMG-R312 | E | When the machine runs ROSLIN, `push-beside.sh` shall run the sender with `ROSLIN_MACHINE` and `--look` as given, and with `--boot` then set the one-shot entry and restart. | K20 8.12 |
| IMG-R313 | E | When `ROSLIN_BESIDE_STAGED` is set, `push-beside.sh` shall use the staged tree and its sums and stop when either is missing; otherwise it shall stage, staging only. | K20 8.12 |
| IMG-R314 | X | If the machine has no `/boxdata` ext4 mount whose partition is named "BOX data", or no partition 1 named "EFI system partition" on the same disc, then `push-beside.sh` shall stop with status 1. | K20 8.12 |
| IMG-R315 | E | When `ROSLIN_SSH_KEYS` is not given, `push-beside.sh` shall send nothing of `ssh/`, and stop when the machine's `ROSLIN/sys/ssh/authorized_keys` is empty or missing. | K20 8.12 |
| IMG-R316 | X | If `ROSLIN_SSH_KEYS` is given and names no file of public keys (none, a private key, or no key line), then `push-beside.sh` shall stop before it sends anything. | K20-R22 |
| IMG-R317 | U | `push-beside.sh` shall sum the machine's files with one `sha256sum` for many where `find` can, and one a file otherwise, without `gl/` but its `roslin-present`, and without `ssh/` unless keys are given. | K20 8.12 |
| IMG-R318 | U | `push-beside.sh` shall work out the update with `plan --beside`, and stop when the staged tree names no application. | K20 8.12 |
| IMG-R319 | E | When `--look` is given, `push-beside.sh` shall print what it would send and take out and whether the Mesa root is there, and exit with 0 having changed nothing. | K20 8.12 |
| IMG-R320 | E | When `ROSLIN/sys/gl/.whole` is not there, `push-beside.sh` shall send the Mesa root, check that four of its libraries exist and that its `libc.so.6` is as in the tar, make its mount points, and write `.whole`, or stop. | K20 8.12 |
| IMG-R321 | E | When the Mesa root has no `mime.cache`, `push-beside.sh` shall build it with the root's own `update-mime-database` in a chroot, and stop when it is not made. | K20 8.12 |
| IMG-R322 | E | When it has files to send, `push-beside.sh` shall send them as a tar owned by root, then check each on the machine against MANIFEST, and stop saying the files are not as sent when one differs. | K20 8.12 |
| IMG-R323 | E | When an application is gone, `push-beside.sh` shall move its directory, only an `Apps/!Name` or `bin/!Name` that is not a link, into `ROSLIN/home/.roslin-previous/gone`, replacing an older copy there. | K20 8.12 |
| IMG-R324 | E | When a file is to be removed, `push-beside.sh` shall check again on the machine that it is not guarded and is a plain file, delete it, and remove each directory it leaves empty. | K20-R28 |
| IMG-R325 | E | When `system` differs from LAST, `push-beside.sh` shall write it as `.manifest.new`, rename it to `.manifest`, and stop when its sum on the machine differs. | K20 8.12 |
| IMG-R326 | E | When the initrd on BOX's EFI partition differs from the staged one, `push-beside.sh` shall send it, check its sum, write it as `roslin.new` and rename it to `roslin.cpio.gz`. | K20 8.12 |
| IMG-R327 | X | If BOX's EFI partition is not mounted and `/boot` is in use, or the partition has no `current.efi` or `loader/loader.conf`, then `push-beside.sh` shall stop with status 1. | K20 8.12 |
| IMG-R328 | U | `push-beside.sh` shall write the entries `roslin.conf` ("ROSLIN (beside BOX)") and `roslin-trial.conf` (with `roslin.fallback=10`), each booting `/roslin-kernel.efi` when it exists and `/current.efi` otherwise, with `roslin.sysuuid`, `roslin.sysdir`, `roslin.homeuuid`, `roslin.homedir`, the staged options and `roslin.present=on` for `macmini2018` or `ROSLIN_BESIDE_OPTIONS` for another machine. | K20 8.12 |
| IMG-R329 | U | `push-beside.sh` shall change no partition, no `loader.conf` and no file of BOX's beside those named in this section. | K20 8.12 |
| IMG-R330 | E | When the entries are written, `push-beside.sh` shall drop the page cache, check the initrd's sum on the disc, unmount what it mounted, and stop when the sum differs. | K20 8.12 |
| IMG-R331 | E | When `--boot` is given, `push-beside.sh` shall set `LoaderEntryOneShot` to `roslin-trial.conf` (attributes 7, the name in UTF-16 with its NUL), built in a new directory of mode 0700, with efivarfs writable only while it writes, and then ask the machine to restart. | K20 8.12 |
| IMG-R332 | X | If the one-shot variable cannot be written, then `push-beside.sh` shall say so and stop with status 1. | K20 8.12 |
| IMG-R333 | O | Where `ROSLIN_BESIDE_FAKE=DIR` is set, `push-beside.sh` shall run each of the machine's commands here with its paths under DIR, note `mount`, `umount`, `chattr` and `ros` in `DIR/log`, and keep no debugging data. | K20 8.12 |
| IMG-R334 | E | When it is done with a real machine, `push-beside.sh` shall keep the debugging data under the machine's name, and say so but still succeed when that fails. | K20 8.12 |

### 5.18 The installer: the disc to write

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R350 | U | The installer shall take `--dry-run`, `--wipe-internal`, `--disc NAME` (with or without `/dev/`), `--protected-home`, `--hardkey`, `--hardkey-fd FD`, `--choices FILE`, `--keyboard FILE`, `--ssh-key FILE`, `--no-firmware` and `--progress`, and print its use and exit with 2 for any other word. | K12 5.8 |
| IMG-R351 | U | `--dry-run` shall win over `--wipe-internal`. | K20 8.13 |
| IMG-R352 | E | When `/esp/loader/loader.conf` can be read, the installer shall append everything it says to `/esp/INSTALL.LOG`, synced line by line. | K20 8.13, K12 5.5 |
| IMG-R353 | X | If the command line has no `roslin.sysuuid`, or no disc has a partition of that UUID, then the installer shall refuse with status 3. | K12 8.16 |
| IMG-R354 | X | If the machine's kernel (IMG-R479), `/esp/roslin.cpio.gz`, `/esp/EFI/BOOT/BOOTX64.EFI`, the two disc tools, `install/loader.conf` or the machine's options cannot be read, then the installer shall refuse with status 3. | K12 8.16 |
| IMG-R355 | U | The installer shall list each disc but loop, RAM, zram, optical and device-mapper ones, with its model, size and sector size, and whether it may be written or why not. | K12 8.16 |
| IMG-R356 | U | The installer shall refuse a disc that is the one the system started from, is neither NVMe nor SATA, is on USB, is removable, has a model that does not begin `APPLE SSD` (or `QEMU NVMe`, on NVMe under a hypervisor), has sectors of other than 512 or 4096 bytes, is smaller than 8 GiB, or has a partition mounted. | K12-R32, K20 8.13 |
| IMG-R357 | X | If the running system partition is mounted writable, then the installer shall refuse, since a copy of it would not be whole. | K20 8.13 |
| IMG-R358 | X | If `--disc NAME` names a disc that is refused, then the installer shall refuse with status 4 and the reason; if it names no disc, with status 4. | K12 8.16 |
| IMG-R359 | X | If no disc, or more than one, may be written, then the installer shall refuse with status 4. | K12-R32 |
| IMG-R360 | U | Every refusal shall print `REFUSED:` and the reason, then `nothing was written`, and exit with its status. | K12-R32 |

### 5.19 The installer: the plan and the dry run

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R370 | U | The installer shall plan a GPT in the disc's sector size, with a protective MBR, 128 entries of 128 bytes, and the backup entries and header at the disc's end. | K20 8.13 |
| IMG-R371 | U | The installer shall plan a 1 GiB EFI partition from 1 MiB, a system partition of the source's size rounded up to 256 MiB and at least 32 GiB on a disc of 100 GiB or more (16 GiB on one of 64 GiB or more), and Home on the rest up to the last whole MiB before the backup entries. | K20 8.13, K12 13 |
| IMG-R372 | X | If Home would have less than 1 GiB, then the installer shall refuse with status 4. | K12 8.16 |
| IMG-R373 | U | The installer shall give the disc and each partition a new random version-4 UUID, and refuse with status 1 when no random numbers can be had. | K12 5.8 |
| IMG-R374 | U | The installer shall say what will be destroyed (the disc's partitions now), what it will have, and what is copied from the external disc. | K20 8.13 |
| IMG-R375 | U | The installer shall hash the kernel, the initrd, the loader and `install/loader.conf` before it writes anything, and refuse with status 5 when one cannot be read. | K12 8.16 |
| IMG-R376 | U | The installer shall make the new disc's entries from each external entry for this machine (IMG-R479) that names `roslin.sysuuid=`, with the new system's and Home's UUIDs put in, and refuse with status 5 when there is none. | K12 8.16 |
| IMG-R377 | U | The installer shall copy to the new EFI partition every file that an entry it writes names, or leave that entry out and say so. | K20 8.13 |
| IMG-R378 | X | If the target's first sector cannot be read, or the table built twice differs, then the installer shall refuse with status 5. | K12 8.16 |
| IMG-R379 | E | When `--dry-run` is given, the installer shall also read and hash the whole system partition, refuse with status 5 when it cannot, and end with `DRY RUN complete` and status 0. | K20 8.13 |
| IMG-R380 | E | When neither `--dry-run` nor `--wipe-internal` is given, the installer shall end with `looked only` and status 0. | K20 8.13 |
| IMG-R381 | S | While looking or on a dry run, the installer shall write nothing to any disc but its log on the external EFI partition. | K20 8.13 |

### 5.20 The installer: writing

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R390 | X | If the disc cannot be opened for writing with `O_EXCL`, then the installer shall refuse with status 6. | K12 8.16 |
| IMG-R391 | U | The installer shall zero the disc's first and last 4 MiB and the first MiB of each new partition, write the MBR and the first table, then the backup table, and sync. | K12 8.16 |
| IMG-R392 | E | When the table is written, the installer shall ask the kernel to read it with `BLKRRPART`, note it when the kernel will not, and wait up to 10 s for the three partition devices. | K12 8.16 |
| IMG-R393 | U | The installer shall make the EFI partition a FAT32 labelled `ROSLIN` in the disc's sector size with the image's `mkfs.fat`, run through the image's glibc loader. | K12 8.16 |
| IMG-R394 | U | The installer shall copy the kernel first, then the initrd, the loader and `loader.conf`, and check each copy's SHA-256 as it writes. | K20 8.13, K12 8.16 |
| IMG-R395 | U | The installer shall write the entries and a `NOTES.TXT` of NOTES, VERSION and a line saying it was installed from the external disc. | K12 8.16 |
| IMG-R396 | U | The installer shall copy the system partition raw in 4 MiB blocks, reporting every 512 MiB, and sync. | K12 8.16 |
| IMG-R397 | E | When neither `--protected-home` nor a hardware key is given, the installer shall make Home as ext4 with 4096-byte blocks, `-m 0` and the label `roslin-home`, and fail when its file system is less than nine tenths of its partition. | K12 8.16 |
| IMG-R398 | O | Where `--protected-home` is given, the installer shall zero Home's first 16 MiB and write `ROSLIN HOME TO BE MADE` and a newline at its start, so that the first start makes a protected Home. | HLD-R29, K12 8.16 |
| IMG-R399 | X | If a write fails once the disc has been opened, then the installer shall say `FAILED` and what failed, and exit with 7. | K12 10 |
| IMG-R400 | U | Once it has begun writing, the installer shall never say `nothing was written`. | K12 10 |
| IMG-R401 | U | The installer shall not change the firmware's settings. | K20 8.13 |

### 5.21 The installer: reading back

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R410 | U | The installer shall drop the kernel's cached copy and read both tables back, checking each header's and entry array's CRC and the three partitions' places and UUIDs. | K12 8.16 |
| IMG-R411 | U | The installer shall check that the kernel sees three partitions with the planned names and UUIDs. | K12 8.16 |
| IMG-R412 | U | The installer shall check that the EFI partition's boot sector says FAT32 and the disc's sector size. | K12 8.16 |
| IMG-R413 | U | The installer shall mount the EFI partition read-only and check each copied file's SHA-256 against its source. | K12 8.16 |
| IMG-R414 | U | The installer shall check that each entry is as made, with the new UUIDs, the shared options, `linux /roslin.efi` and `initrd /roslin.cpio.gz`. | K12 8.16 |
| IMG-R415 | U | The installer shall read the system partition back with `O_DIRECT`, check its SHA-256 against what was copied (before anything is left out of it, IMG-R482), and check that it mounts read-only with an executable `bin/wimpd`. | K12 8.16 |
| IMG-R419 | E | When the system partition read back is right, the installer shall grow its file system to the partition (`grow_system()`: mounted, `roslin-resize2fs`, unmounted) before it checks that it mounts; if it cannot, it shall say why and go on. | docs/INSTALLER.md |
| IMG-R416 | U | The installer shall check that Home mounts, or, with `--protected-home`, that it says it is to be made. | K12 8.16 |
| IMG-R417 | X | If anything reads back wrong, then the installer shall print `WRONG` for each fault, say `FAILED` with their number and that the disc is not to be trusted, and exit with 8. | K12 10 |
| IMG-R418 | E | When everything reads back right, the installer shall say `INSTALLED`, how to start the machine from the internal disc, and exit with 0. | K12 8.16 |

### 5.22 The initrd writer, roslin-grow and write-disc.sh

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R430 | U | `mkinitramfs.py INIT OUT [PATH=FILE ...]` shall write a newc cpio of `dev`, `proc`, `sys`, `tmp` and `host` (mode 0755), `dev/console` (character device 5,1, mode 0600), `init` (mode 0755), each extra file with the directories above it, and `TRAILER!!!`. | K20 7.7, K12 7.6 |
| IMG-R431 | U | Every record shall have owner and group 0, time 0, one link, and inode numbers from 1001, with names and data padded to 4 bytes. | K12 7.6 |
| IMG-R432 | U | `mkinitramfs.py` shall give each extra file mode 0755, and write each directory above it once. | K12 7.6 |
| IMG-R433 | X | If `roslin-grow` is given other than one word, then it shall print its use and exit with 2. | K20 5.5 |
| IMG-R434 | X | If the mount point is not a mounted ext4, or its device, the mount point or its size cannot be read, then `roslin-grow` shall say so and exit with 1. | K20 8.13 |
| IMG-R435 | U | `roslin-grow` shall grow the file system online to fill its partition with `EXT4_IOC_RESIZE_FS`, print its size before and after, and exit with 0, or with 1 when the resize fails. | K20 8.13 |
| IMG-R436 | X | If the image or its `.sha256` is missing, then `write-disc.sh` shall stop with status 1. | K20 5.5 |
| IMG-R437 | X | If not exactly one external drive of model `ROSLIN_DISC_MODEL` (`CT1000X6SSD9`) is attached, then `write-disc.sh` shall stop with status 1, finding the drive by its model and never by its number. | K20 5.5 |
| IMG-R438 | U | `write-disc.sh` shall show the drive and what it holds, and write only after the answer `y` or `Y`, or without asking where `--yes` is given, for ROSLIN Disc Maker, which has asked in its own window. | K20 5.5 |
| IMG-R439 | X | If the image's SHA-256 is not that of its `.sha256`, then `write-disc.sh` shall stop before it writes. | K20 5.5 |
| IMG-R440 | E | When the image is written, `write-disc.sh` shall move the backup table to the drive's end with `sgdisk -e`, read the drive back except its first and last 4 MiB, and say `IMAGE VERIFIED` or `IMAGE MISMATCH` (status 1). | K20 5.5 |

### 5.23 The builder: more of the tree

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R441 | U | The builder shall put in `sys/res` the compiled word lists, the API database (mode 0444), the font set's TrueType half and Catalogue, and the resources of the Toolbox's modules, and stop with status 1 when one of them is not made. | K20 8.10 |
| IMG-R442 | X | If `tools/mkfolders.py` finds an application of `sys/Apps` that has no folder in `tools/app-folders.tab`, then the builder shall stop with status 1. | K20 8.10 |
| IMG-R443 | X | If the processor's engine of `!GamePane` or `!Galaxigans` does not carry the stamp of the GPU engine and child staged beside it, then the builder shall stop with status 1. | K20 8.10 |
| IMG-R444 | X | If `tools/dyn-check.py` finds a program of `sys` that breaks `docs/DYNLOAD.md`'s rules, among them one that needs a library the tree lacks, then the builder shall stop with status 1. | K20-R33 |
| IMG-R445 | U | The builder shall give `!Capture`'s `!RunImage` mode 0711 after the debugging data is split, since wimpd refuses one that can be read. | K20 8.10 |
| IMG-R446 | U | The builder shall write `sys/install/catalogue` with `tools/mkcatalogue.py`, and stop with status 1 when it cannot be made. | K20 8.10 |
| IMG-R447 | O | Where `ROSLIN_INSTALL_HOME` is not `none`, the builder shall copy the staged Home to `sys/install/home`, with its sums as `home.list` and `tools/home-history.txt` as `home.history` beside it. | K20 7.4, K20 8.10 |
| IMG-R448 | O | Where `ROSLIN_WIFI_FIRMWARE` names a store, the builder shall put each Mac's Wi-Fi firmware in Home's `.roslin/Firmware/brcm`, and stop with status 1 when a file of it is missing. | K20 8.10 |
| IMG-R449 | O | Where `ROSLIN_TEST_APPS=1`, the builder shall put the test applications, documents and ARM programs in Home's `Tests`, and stop when `ROSLIN_PRIVATE` is not set. | K20 11.4 |
| IMG-R450 | X | If a language has no book, or a manual's site has no `index.html`, then the builder shall stop with status 1. | K20 8.10 |

### 5.24 The disc for all the Macs, QEMU and the Raspberry Pi

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R451 | X | If the machine is `macs` and `ROSLIN_STAGE_ONLY` is set, then the builder shall stop with status 2. | K20 8.10 |
| IMG-R452 | E | When the machine is `macs`, the builder shall copy each Mac's kernel to `esp/roslin-<machine>.efi`, and write each Mac's entries with that kernel, the options of IMG-R02, IMG-R03 and IMG-R05, `roslin.machine=<machine>`, a file name that begins with the machine's, a title that begins with the Mac's name, and a sort key that keeps each Mac's entries together. | K20 8.10 |
| IMG-R453 | E | When the machine is `macs`, the builder shall write `loader.conf` as `default macbookpro16-00-roslin.conf`, `timeout menu-force`, `console-mode keep` and `editor no`, so that the loader waits for a choice. | K20 8.10 |
| IMG-R454 | U | The entries for `macmini2018` shall be `00-roslin` (`roslin.gpu=intel` and the presenter's word) and `20-roslin-safe` (`roslin.gpu=none`). | K20 8.10 |
| IMG-R455 | E | When the machine is `qemu-arm` or `qemu-x86`, the builder shall use `console=hvc0 roslin.hostweb=1` as the options, and write beside the image, by its name, the kernel (`.Image` or `.bzImage`), one initrd (`ROSLIN_KINITRD`, when given, followed by ROSLIN's) and the command line (`.cmdline`), for QEMU to load. | K20 7.8, K20 8.10 |
| IMG-R456 | O | Where `ROSLIN_GL_SOFT` is given, there is no Mesa root and staging only is off, the builder shall unpack it into `sys/gl` with `roslin-present`, and name each GPU program that is not built. | K20 8.10 |
| IMG-R457 | X | If `sys/gl`, or for `rpi` any of `sys`, holds a program or library for another processor, then the builder shall stop with status 1 and name some of them. What !Oberon links into the programs it makes is not looked at. | K20 8.10 |
| IMG-R458 | X | If the machine is `rpi` and the boards' device trees (`ROSLIN_RPI_DTBS`) or the firmware (`ROSLIN_RPI_FIRMWARE`) is missing, then the builder shall stop with status 1. | K20 8.10 |
| IMG-R459 | E | When the machine is `rpi`, the builder shall give the card a random 4-byte signature and name the system's and Home's partitions by it, as `<signature>-02` and `<signature>-03`. | K20 7.8 |
| IMG-R460 | E | When the machine is `rpi`, `rpi-disc.sh` shall lay out the card: an MBR, a FAT32 boot partition of `RPI_BOOT_MIB` MiB (256 by default, more when its files need it) labelled `ROSLINBOOT` with the firmware, `config.txt`, `cmdline.txt`, `cmdline5.txt`, the kernel, the initrd, the device trees and overlays and `NOTES.TXT`, then the system's and Home's partitions; and write the image's `.sha256` and `.txt`. | K20 7.8 |
| IMG-R461 | O | Where `ROSLIN_RPI_BOARDS=pi400`, `rpi-disc.sh` shall leave out what only a Raspberry Pi 5 reads; it shall stop with status 2 when the word is neither `both` nor `pi400`. | K20 8.10 |

### 5.25 Public images

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R462 | X | If `ROSLIN_PUBLIC=1` is set for a machine other than `macs`, `qemu-arm`, `qemu-x86` or `rpi`, or with `ROSLIN_STAGE_ONLY`, `ROSLIN_WIFI_FIRMWARE` or `ROSLIN_TEST_APPS=1`, then the builder shall stop with status 2. | K20 8.10 |
| IMG-R463 | O | Where the image is public, the builder shall take no login key, no samples' gallery and none of Impression, and put no host key in it, so that each machine makes its own. | K20-R32, K20 12 |
| IMG-R464 | X | If a public `macs` image is not given the Mac Pro's public kernel, or neither Broadcom's `wl` as a file of its own (`ROSLIN_WL_APART`) nor `ROSLIN_PUBLIC_WL=0`, then the builder shall stop with status 2. | K20 8.10 |
| IMG-R465 | O | Where the image is a public one for the Macs (`macs`), the builder shall put `wl.ko` in `sys/lib/modules-apart` with Broadcom's agreement beside it, or a file there that says it was left out. | K20 8.10 |
| IMG-R466 | O | Where the image is public, the builder shall take out `!ImpStyle`, `!OvnPro`, `!Maestro` and its tunes, RISC OS's own StrongHelp manuals and, unless `ROSLIN_PUBLIC_TOWER=1`, `!Tower`, before the catalogue is made. | K20 8.10 |
| IMG-R467 | X | If a public image has a login key or the mark of developer mode staged in it, then the builder shall stop with status 1. | K20-R32 |
| IMG-R468 | X | If `tools/check-public.py` finds in the staged system or Home, or in a public card's boot partition or initrd, a private file, a name of ours, or a file with no licence in `tools/public-licences.tab`, then the build shall stop with status 1. | K20-R32 |
| IMG-R469 | X | If the notes beside an image do not say that it may be handed on, then `package-public.sh` shall refuse it with status 1, unless `ROSLIN_PACKAGE_UNCHECKED=1`. | K20 5.5 |
| IMG-R470 | U | `package-public.sh` shall compress the image with xz and test the result, split it into parts of 1900 MiB when it is 2047 MiB or more, and write `SHA256SUMS` with the sum of each file made, of the parts joined, and of the image. | K20 5.5 |

### 5.26 The sender and the updater: further rules

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R471 | X | If the sender's second word is not `--look`, then the sender shall stop with status 2 having sent nothing. | K20 5.5 |
| IMG-R472 | O | Where `ROSLIN_UPDATE_STAGED` is set, the sender shall use the staged tree and its sums as they are, and stop with status 1 when either is missing. | K20 11.4 |
| IMG-R473 | X | If the staged tree has names that differ only in case and the sender's temporary directory is on a volume that takes them for one, then the sender shall stop with status 1 and say to set `TMPDIR`. | K20 8.11 |
| IMG-R474 | E | When it is not looking, the sender shall run the updater's `grow` before it asks for room; when it is looking, it shall set `ROOM_GROW` instead (IMG-R296). | K20 8.11 |
| IMG-R475 | E | When it is not looking, the sender shall give root the files in Home that belong to the sending Mac's user, and remove `/home/.roslin/desktop-owner` when it changed or added any, so that roslin-init gives them to the desktop's user at the next start. | K20 8.11 |
| IMG-R476 | E | When `/roslin/.deselected` names paths, `apply` shall leave out every line of MANIFEST that is one of them or under one, and say how many; it shall refuse, saying `nothing changed`, when the file cannot be read. | K20 7.5, K20 8.11 |
| IMG-R477 | E | When the files are in, `apply` shall give root every file under `/roslin` that is not root's, before it remounts `/roslin` read-only. | K20 8.11 |

### 5.27 The installer: the machine, the choices and Home

| id | pat. | requirement | trace |
|---|---|---|---|
| IMG-R478 | X | If the command line has `roslin.machine=` and it names no Mac the installer knows, or the machine's DMI product name is another's and there is no hypervisor, then the installer shall refuse with status 3. | K12 8.16 |
| IMG-R479 | E | When the command line names a machine, the installer shall take that machine's kernel (`/esp/roslin-<machine>.efi`), options and entries alone, and write them under the names a disc for one machine has. | K12 8.16, K20 8.13 |
| IMG-R480 | O | Where `--choices FILE` is given, the installer shall install the items FILE names and those always there; it shall refuse with status 2 when FILE names an item the catalogue lacks or one for another Mac, or leaves out what a chosen item needs, and with status 3 when there is no catalogue or it is not whole. | K20 8.13 |
| IMG-R481 | U | The installer shall leave out the catalogue's items for other Macs than this one, with or without `--choices`. | docs/INSTALLER.md 4 |
| IMG-R482 | E | When anything is left out, the installer shall read the copied system back whole, then remove each path from the copy and name it in the new system's `.deselected`, with what the copied system's own list names, and read back that the paths are gone and named. | K20 8.13 |
| IMG-R483 | E | When `/roslin/install/home` is there and `--protected-home` is not given, the installer shall copy it, without the items not chosen, into the new Home, read each file back by its SHA-256, and count the files and bytes. | K20 8.13 |
| IMG-R484 | X | If the Mac's Wi-Fi firmware is neither in the running Home nor in the Home to start with, the disc has a macOS, and neither `--no-firmware` nor `--protected-home` is given, then the installer shall refuse with status 2. | K12 5.8, docs/INSTALLER.md 2 |
| IMG-R485 | E | When the running Home has the Mac's Wi-Fi firmware and the new Home lacks it, the installer shall carry it over, and say so and go on when it cannot. | docs/INSTALLER.md 2 |
| IMG-R486 | U | The installer shall write the public keys of `--ssh-key FILE`, or else those of the running Home, to the new Home's `.ssh/authorized_keys`, and refuse with status 2 when FILE holds no public key or anything that is not one. | K12 5.8 |
| IMG-R487 | O | Where `--keyboard FILE` is given, the installer shall write its choice to `ROSLIN.KBD` on the new EFI partition, and exit with 2 when FILE has no choice of keyboard in it. | K12 5.8, docs/KEYBOARDS.md 8 |
| IMG-R488 | O | Where a hardware key is asked for, the installer shall have `roslin-hardkey install-enrol` enrol it and show the recovery code before anything is written, and refuse with status 9 when no key was enrolled. | HLD-R29, K20 8.13 |
| IMG-R489 | O | Where a key was enrolled, the installer shall make Home a LUKS2 volume through that helper with the ext4 inside it, and check that it is one; if that cannot be done, it shall wipe the volume's header, make Home a plain ext4, and say why. | HLD-R29, K20 8.13 |
| IMG-R490 | X | If both a hardware key and `--protected-home` are asked for, then the installer shall exit with 2. | K12 5.8 |
| IMG-R491 | O | Where `--progress` is given, the installer shall also print lines that begin `@ ` for !Install, on its output and never in the log. | docs/INSTALLER.md 5 |
| IMG-R492 | O | Where `--show` is given, `write-disc.sh` shall show the drive and what it holds, write nothing, and exit with 0. | K20 5.5 |
| IMG-R493 | X | If there is no `sgdisk`, then `write-disc.sh` shall stop with status 1 before it writes. | K20 5.5 |

## 6. Interfaces

K20 and K12 hold them: the commands (K20 5.5, K12 5.8), the lists and
their form (K20 7.4), the machine's update state (K20 7.5, K12 7.8), the
initrd (K20 7.7, K12 7.6), the disc image and its entries (K20 7.8, K12
7.7), the image and update variables (K20 11.4, K12 11.4) and the limits
(K20 13, K12 13). Not listed there:

| interface | what it is |
|---|---|
| `ROSLIN_MAKEVARS` | make variables for the builder's `make -q linux` |
| `ROSLIN_SOURCE_COMMIT`, `ROSLIN_SOURCE_CHANGES`, `ROSLIN_SOURCE_DATE`, `ROSLIN_SOURCE_DIRTY`, `ROSLIN_KERNEL_NOTE` | what ROSLINSRC says of a build it made (IMG-R20, R64, R67) |
| `ROSLIN_RELEASE` | the release's name, in NOTES and VERSION (IMG-R64, R65) |
| `ROSLIN_GL_SOFT` | Mesa's software drawing for a QEMU disc (IMG-R456) |
| `ROSLIN_INSTALL_HOME=none` | no Home to start with in the system (IMG-R447) |
| `ROSLIN_HD4`, `ROSLIN_HD4_APPS` | where the test applications' HardDisc4 is, and which of its programs go in (IMG-R449) |
| `ROSLIN_WL_APART`, `ROSLIN_WL_SOURCE`, `ROSLIN_PUBLIC_WL`, `ROSLIN_PUBLIC_TOWER` | a public disc's `wl` and `!Tower` (IMG-R464 to R466) |
| `ROSLIN_RPI_DTBS`, `ROSLIN_RPI_FIRMWARE`, `ROSLIN_RPI_BOARDS`, `ROSLIN_RPI_WIFI` | the Raspberry Pi's device trees, firmware, boards and Wi-Fi firmware (IMG-R458, R461) |
| `RPI_*` | `rpi-disc.sh`'s inputs, which its head lists (IMG-R460) |
| `ROSLIN_PACKAGE_UNCHECKED`, `ROSLIN_PACKAGE_LIMIT`, `ROSLIN_PACKAGE_PART`, `ROSLIN_XZ_THREADS` | `package-public.sh` (IMG-R469, R470) |
| `ROSLIN_STICK_DOCUMENTS`, `ROSLIN_FILMS` | further stamped inputs (IMG-R21) |
| `ROSLIN_BESIDE_STAGED`, `ROSLIN_BESIDE_OPTIONS` | `push-beside.sh`: a tree staged already, and options for a machine other than the mini (IMG-R313, R328) |
| `ROSLIN_UPDATE_FAKE` | the sender's stand-in machine (IMG-R169) |
| `PREV/UNDO`, `PREV/BACK`, `PREV/REMOVE` | the updater's working lists while `back` and `apply` run |
| `roslin-update` exit status | 0 done; 1 refused or failed, with `REFUSED:` or `FAILED` |
| `roslin-install` exit status | as K12 5.8: 0, 1 (no random numbers), 2 (use, or something asked for that cannot be done), 3 (not a whole ROSLIN disc, or not this machine's), 4 (no single disc), 5 (a source or the table), 6 (no exclusive open), 7 (a write), 8 (read back wrong); and 9 (no hardware key enrolled) |

## 7. Verification

| check | requirements |
|---|---|
| `updatetest` (`tests/updatetest.c`, in `tests/suites.tab`) | IMG-R154, IMG-R180 to IMG-R184, IMG-R187 to IMG-R189, and what `tests/updateseq.sh` checks, which it runs |
| `growtest` (`tests/growtest.c`; the boxes) | IMG-R293, IMG-R294, IMG-R296, IMG-R419 (`grow_system()`) |
| `dynload` (`tests/dynload-check.sh`) | IMG-R444 (`dyn-check.py`) |
| `tests/public-image-test.sh` (by hand) | IMG-R468 (`check-public.py`), IMG-R470 (`package-public.sh`) |
| `debugtest` (staged trees) | IMG-R50 |
| `tests/run-image.sh live` | IMG-R72 to IMG-R74, IMG-R76 to IMG-R78, IMG-R90 to IMG-R95 (the image boots, as staged) |
| `tests/run-image.sh refuse` | IMG-R355, IMG-R356, IMG-R358 to IMG-R360 |
| `tests/run-image.sh install512`, `install4096` | IMG-R350 to IMG-R352, IMG-R370 to IMG-R381, IMG-R390 to IMG-R397, IMG-R410 to IMG-R419 |
| `tests/run-image.sh update` | IMG-R133, IMG-R134, IMG-R140 to IMG-R148, IMG-R151, IMG-R156, IMG-R161 to IMG-R166, IMG-R200 to IMG-R210, IMG-R220 to IMG-R235, IMG-R240 to IMG-R251, IMG-R260 to IMG-R268, IMG-R281, IMG-R283 to IMG-R289 |
| `tests/updateseq.sh` (run by `updatetest`, on the Mac: a copy of the updater with its paths moved, no machine) | IMG-R211, IMG-R212, IMG-R221, IMG-R226, IMG-R237 to IMG-R239, IMG-R261, IMG-R262, IMG-R269, IMG-R283 to IMG-R285, IMG-R292 to IMG-R296 |
| `tests/run-image.sh macs` | IMG-R446, IMG-R452, IMG-R453, IMG-R479 to IMG-R483 |
| `tests/run-image.sh macs-public` | IMG-R447, IMG-R463, IMG-R465, IMG-R484 to IMG-R486 |
| `tests/run-image.sh hardkey` | IMG-R398, IMG-R416, IMG-R488, IMG-R489 |
| `tests/run-image.sh blank` | IMG-R290, IMG-R300 to IMG-R302 (through `ros hibernate forget`) |
| `tests/besidetest.sh` | IMG-R119 to IMG-R123, IMG-R150, IMG-R310, IMG-R312, IMG-R315, IMG-R317 to IMG-R326, IMG-R328, IMG-R329, IMG-R331, IMG-R333, and IMG-R22 (the tree used again) |

`tests/run-image.sh` runs by hand on the Intel build host, and
`tests/besidetest.sh` and `tests/public-image-test.sh` by hand on the
Mac; none is a row of `tests/suites.tab` (HLD-R28), so no gate runs them.
`tools/dyn-check.py` and `tools/check-public.py` also run in every build
of a tree or a public image.

Tests we want:

- an install from an external disc whose EFI partition has the previous
  initrd's entry, as an update with a new initrd leaves it (IMG-R377);
- `back` with the connection dropped half way (IMG-R282);
- an update with a new initrd on a machine whose `loader.conf` default
  matches no entry (IMG-R265);
- the room check with Home short of room for the release notes and
  the firmware (IMG-R155), and
  with `/roslin` short of room until the removals are done (IMG-R185);
- a full image build after a staged-only run for the same machine, then
  a staged-only run with the same words (IMG-R25);
- `push-beside.sh` with `ROSLIN_SSH_KEYS` naming an empty file and a
  private key (IMG-R316);
- `roslin-install` with the system partition left writable (IMG-R357);
- every refusal of `apply` in section 5.11, each leaving `/roslin`,
  `/esp` and PREV as they were (IMG-R202 to IMG-R210);
- the quarter rule on the machine and in `plan --beside` (IMG-R245,
  IMG-R122), and more than four gone applications (IMG-R120, IMG-R153);
- `write-disc.sh` against a stand-in for `diskutil` (IMG-R436 to
  IMG-R440).

## 8. Where the code does not yet keep a requirement

Worst first.

| requirement | what the code does |
|---|---|
| IMG-R377 | The installer copies only `roslin.efi`, `roslin.cpio.gz`, `BOOTX64.EFI` and `loader.conf` (`tools/roslin-install.cpp`:1184-1187), but writes every external entry that names `roslin.sysuuid=` (1192-1209), and its read-back requires each to hold `linux /roslin.efi` and `initrd /roslin.cpio.gz` (1458-1465). `roslin-update` writes `90-roslin-previous.conf` with `initrd /roslin-prev.cpio.gz` and `roslin.sysuuid=` in it (`tools/roslin-update`:755-757). So an external disc that has taken an update with a new initrd, or that has an entry for another kernel, installs an entry naming a file the internal disc lacks, and the read-back calls it `WRONG` and exits with 8 after the internal disc is written. Medium. Confirmed in the code; the exit 8 needs a run to confirm. |
| IMG-R265 | When it keeps the previous initrd, the updater writes the previous entry only `if [ -n "$e" ]`, and drops a failed write with `rm -f` (`tools/roslin-update`:688-689, 754-758). With no entry matching `loader.conf`'s default and no `roslin.conf`, or a write that fails, it says nothing and goes on to replace the initrd (760): the old initrd is kept on the partition but no menu entry boots it (K20-R31). Medium. Confirmed in the code. |
| IMG-R282 | `back` runs `put_back` with no `trap '' PIPE HUP` (`tools/roslin-update`:502-505); only `apply` sets one (575). `back` over SSH whose connection drops can stop between files, with no `UNFINISHED` to say so. Medium. Confirmed in the code; that a hang-up ends it there needs a run to confirm. |
| IMG-R357 | The installer never looks at how `/roslin` is mounted (`tools/roslin-install.cpp`:988-1026) before it copies the system partition raw (1309). `roslin-update` can leave `/roslin` writable when a replaced program still runs (`tools/roslin-update`:131-134), and a raw copy of a file system mounted writable may not be consistent; the read-back compares it only with what was read. Low to medium. Confirmed in the code. |
| IMG-R25 | The builder removes the stamp and sums only when staging only (`tools/build-image.sh`:219-237), but deletes and restages `stage-<machine>` in both modes (241). After a staged-only run, a full image build for the same machine leaves the old stamp and sums beside the image's tree; a later staged-only run with the same words and inputs matches the stamp and uses the image's tree, which the image build's other words may have made differently (`ROSLIN_SDK`, `ROSLIN_SAMPLES_GALLERY`, `ROSLIN_IMPRESSION`). Low to medium. Confirmed in the code; the effect on an update needs a run to confirm. |
| IMG-R316 | The builder checks the keys file only when not staging only (`tools/build-image.sh`:176-181), and when staging only copies whatever file `ROSLIN_SSH_KEYS` names (525). `push-beside.sh` then sends `ssh/` whenever the variable is set (`tools/push-beside.sh`:159-165): an empty file locks everyone out of the machine's control shell, which its own comment (154-158) means to prevent, and a private key would be put on the machine. Low to medium. Confirmed in the code. |
| IMG-R155 | The room the sender asks for counts MANIFEST's files, the initrd, HERE and MANIFEST (`tools/push-update.sh`:177-198), but not the release notes (226) or the Wi-Fi firmware it then adds to Home through `/home/.roslin-home` (234-242). Both are small. Low. Confirmed in the code. |
| IMG-R185 | `room` subtracts from `/roslin`'s need the size of every path given (`tools/roslin-update`:336-348), and `apply` gives it the files it will remove too (571-572); but it writes the new files first (596-623) and removes the old ones only after (643-662). An update that frees room by removals can pass the check and run out of room part way, and `put_back` then needs room beside each file it restores (479-483). Low. Confirmed in the code; the failure needs a run to confirm. |
| IMG-R92 | The `debugfs` scripts that give files user 0 leave out every path with a `"` in it (`tools/build-image.sh`:796, 926), so such a file keeps the Mac user's number. Low. Confirmed in the code. |
| IMG-R75 | The builder runs `mkinitramfs.py` with `python3` without `-I` (`tools/build-image.sh`:832). Low. Confirmed in the code. |
| IMG-R118 | The updater guards `.deselected` (`tools/roslin-update`:274); the planner does not (`tools/updateplan.py`:75), nor does the check `push-beside.sh` makes on the machine (`tools/push-beside.sh`:234). No list names the file today, so nothing removes it. Low. Confirmed in the code. |

## 9. Known limitations

K20 15 and K12 15 list them. Those that bear on these requirements:

- Updates are not signed. They are trusted because the host key is
  pinned and MANIFEST's sum travels on the command line from the same
  sender. An update never carries a kernel.
- Nothing on the machine stops two updates at once; two senders to one
  machine would interleave in UP and PREV.
- The machine does not limit the number of `gone:` lines: the four
  applications' rule is kept by the sender and the planner (IMG-R120,
  IMG-R153), and the updater takes out what MANIFEST names.
- `back` puts back files and the kept list, not the initrd; the old
  initrd stays as the previous entry. After a second update with no
  restart between, the first's initrd is kept nowhere (IMG-R262). `back` leaves LIST and any
  `UNFINISHED` in place, so `status` cannot tell that it ran.
- A program started between the look at the files in use and the
  replacing of its file is not covered by a second name (IMG-R230).
- An update carries no symbolic links: the sums follow them, and the
  machine's list holds regular files only. The staged tree has none
  today.
- The kept list collects duplicate names after updates of a few files,
  and the quarter rule counts its lines (IMG-R245).
- The BOX path writes files and entries in place, not under a temporary
  name, and keeps nothing for `back`; BOX, the loader's default, is the
  way back.
- The sender's alarm on `apply` is 900 s and a tenth of a second for
  each line of the list. A longer apply carries on on the machine, but
  the sender stops without printing the build or keeping the debugging
  data.
- The installer's look at mounted partitions reads `/proc/mounts` only: a
  partition in use as swap or under the device mapper passes the look.
  The exclusive open refuses such a disc when it is written (needs a run
  to confirm).
- Each image that is not public has a host key of its own, and a public
  one has none until its machine makes it, so a machine installed from a new
  image must be pinned again.
- `macmini2018` gets no image of its own: the disc for all the Macs
  serves it.
- The sender and `push-beside.sh` keep debugging data for `x86_64` only.

## 10. Related documents

- [K20](../../ROSLINSPEC/key/K20-build-test.md): the build, packaging and
  test system's design.
- [K12](../../ROSLINSPEC/key/K12-init.md): roslin-init and the machine, with
  the tools, the update's files and the disc.
- docs/MACHINE-BOOT.md: the external disc, the
  installer and ROSLIN beside BOX.
- docs/INSTALLER.md: !Install, the catalogue, the
  Wi-Fi firmware and Home on a larger disc.
- docs/PUBLIC-IMAGE.md: the images that may be
  handed on.
- docs/RASPBERRY-PI.md: the Raspberry Pi's card.
- [init/spec.md](../init/spec.md): roslin-init, which mounts what these
  tools write and forgets hibernation marks at boot.
- [M17, the hardware key](../../ROSLINSPEC/minor/M17-hardkey.md): the
  protected Home the installer can leave to be made.
- docs/DYNLINK.md: the debugging data kept for each
  build a machine receives.
