# K22 The layered build: the tree, the layers, the builder and the test box

The layered build makes the whole of ROSLIN from one repository: the toolchains, the libraries, the parts taken from RISC OS, the languages, ROSLIN's own programs, the Linux kernels and the disc images. It runs on Linux only, normally inside a virtual machine of its own, the builder, which has no network. It also makes the box in which the test suites run, so that a gate tests what this tree built and nothing else.

## 1. Purpose

This document specifies the build that sits above ROSLIN's own Makefile: how the repository is laid out, how its inputs are named and checked, what each of the seven layers makes, how the builder runs them, how a step's output is kept and found again, and how the test box and the release are made. It is written for a reader who builds ROSLIN from a fresh clone, adds an input, or needs to know why a step was or was not rebuilt.

[Build, packaging and test system](K20-build-test.md) specifies ROSLIN's own Makefile, its test runners and its image and update tools. This document specifies what runs them. The repository keeps a contract of its own for the driver and the import, `build/spec.md`, whose requirements are numbered `BLD-Rnn`, and one for the builder, `build/vm/spec.md`, numbered `VM-Rnn`. This chapter cites both rather than repeating them.

Paths in this chapter are from the root of the repository unless they start with `src/ROSLIN/`. The sources are:

| Path | Content |
|---|---|
| `Makefile` | The driver: `layer0` to `layer6`, `all`, `testbox`, `app`, `vm`, `images`, `queue`, `clean`, `check-inputs` |
| `config/env.sh` | Every path a layer uses, the refusal of a host that is not Linux, and `ROSLIN_MAKEVARS` |
| `manifest.txt` | Every entry of the tree, its kind and where it came from |
| `locks/` | `imported.lock`, `upstream.lock`, `prebuilt.lock`, `seed.lock` and `debian.lock` |
| `import/` | `fresh-inputs.sh`, which fills a fresh clone. `dynarmic.sh` makes `src/dynarmic` again at its pins. `patches.py`, `exclude.txt` and `redact.py` serve a copy taken from another repository, and no build runs them |
| `build/layer0.sh` to `build/layer6.sh` | One script for each layer |
| `build/*.sh` | The scripts the layers call: `toolchain.sh`, `libs.sh`, `skia.sh`, `rust.sh`, `gnu-cc.sh`, `sbcl.sh`, `lem.sh`, `kernel-initramfs.sh`, `samples.sh` and others |
| `build/step.sh` | Steps: keys, stamps and the local cache |
| `build/cache-publish.sh`, `build/vm/cache-export.sh` | The shared cache's publishing side |
| `build/vm/mkroot.py`, `mkinitrd.py`, `run.py`, `builder_queue.py` | The builder: its root, its initial RAM disc, its runner and the queue for it |
| `build/vm/images-out.sh`, `copy-back.sh`, `copy-back-app.sh` | What a job copies from the build disc to the host |
| `build/app.sh` | One application, and only what it is made from |
| `build/release.sh`, `build/suites-for.py` | A release from one build, and the suites that a change touches |
| `build/testbox.sh`, `build/qemu-metal.sh` | The test box and the QEMU that runs it |
| `build/links.sh`, `build/check-inputs.sh`, `build/clean.sh` | The links, the input check and the clean |
| `RELEASE` | The name of the release the tree is making |
| `BUILD.md`, `BUILD-CACHE.md`, `PRIVATE-INPUTS.md`, `OUR-SOURCE.md` | The build's notes, the cache's notes, the private inputs, and what source is ours |

The following terms are used throughout.

- The **tree** is the repository's working tree: `src/`, `caches/`, `locks/`, `build/`, `config/`, `import/` and `manifest.txt`.
- An **entry** is one line of the manifest. Its **kind** says how it reaches the tree (section 7.1).
- A **layer** is one script, `build/layerN.sh`, that makes one stage of the system from the tree and the layers below it.
- A **step** is one run of a script that makes one output folder, for one processor where that matters.
- The **builder** is the Linux virtual machine in which the layers run.
- The **test box** is the virtual machine that ROSLIN's `tests/run-box.sh` boots to run the suites.
- A [private input](../glossary.md#p) is a file that is ours to use but never in git: it is supplied by the user.

## 2. Scope and context

```mermaid
flowchart LR
    M["manifest.txt and locks/"] --> I["import/fresh-inputs.sh"]
    I --> T["The tree: src/, caches/"]
    P["Private inputs, supplied by the user"] --> T
    T --> V["make vm: the builder"]
    V --> L0["Layer 0: toolchains"]
    L0 --> L1["Layer 1: libraries"]
    L1 --> L2["Layer 2: parts of RISC OS"]
    L2 --> L3["Layer 3: languages"]
    L3 --> L4["Layer 4: ROSLIN"]
    L4 --> L6["Layer 6: kernels"]
    L6 --> L5["Layer 5: images"]
    L5 --> TB["testbox"]
    S["build/step.sh: local and shared cache"] -.-> L0
    S -.-> L1
    S -.-> L3
    TB --> G["src/ROSLIN/tests/run-box.sh"]
```

The component covers the driver, the layers, the builder, the steps and their caches, the test box and the release name. It does not cover what layer 4 runs: ROSLIN's own Makefile, its suites and `tools/build-image.sh` are [K20](K20-build-test.md)'s. The kernel's own build script and the box's initial RAM disc come from `src/A7232ToolChain/rosgd`, and are used here as they are.

The repository's `src/` holds each source repository under its own name, so that ROSLIN's relative paths, such as `$root/../A7232ToolChain` and `$root/../../caches`, find the copies in the tree without change. `config/env.sh` sets every path that a layer uses.

## 3. Responsibilities

- It names every input of the build in one manifest, and records what was taken in locks.
- It fetches the inputs that git does not hold, checks each one, and leaves private inputs out of git.
- It checks the tree against the locks.
- It runs the layers in order, each from the tree and the layers below it, and logs each one.
- It runs the build inside a builder that needs nothing of its host but QEMU and plain files, and that has no network.
- It keys each step by what it is built from, keeps its output, and finds it again in a local or a shared cache.
- It builds the kernels and the disc images, and writes into each image the commit and the release it was made from.
- It builds the test box and the QEMU that runs it.
- It makes a release's images from the build that passed the gate.

## 4. Requirements

- **K22-R01** The build shall run on Linux only. Started on any other host, a layer shall say to use the builder and exit with status 2 (BLD-R01, BLD-R02).
- **K22-R02** `make all` shall run layers 0, 1, 2, 3, 4, 6 and 5 in that order, then `testbox`, and shall stop at the first that fails (BLD-R05).
- **K22-R03** A layer shall not run the layers below it. It shall use what they made (BLD-R06).
- **K22-R04** Every layer shall be incremental: run again over its own output, it shall make only what changed (BLD-R07).
- **K22-R05** Every layer shall take its paths from `config/env.sh`, and every such path shall lie inside the tree (BLD-R08).
- **K22-R06** No layer shall fetch anything from the network (BLD-R38). The builder shall have no network device.
- **K22-R07** No private input shall be committed, and no step whose inputs include a private input shall be published to the shared cache (BLD-R87).
- **K22-R08** Every patch in `import/patches.py` shall assert that its text is found exactly once (BLD-R85).
- **K22-R09** A step's key shall be computed from what the step is built from, never from file times.
- **K22-R10** A cached pack shall be used only when its stamp holds the key that was asked for.
- **K22-R11** Every image shall record the commit it was built from, the commit's date, whether the tree had uncommitted changes, and the release named by `RELEASE` (BLD-R35).
- **K22-R12** The test box shall be made from the tree alone: layer 6's box kernel and the box's initial RAM disc built by the tree's own tools ([HLD-R28](../01-high-level-design.md#37-build-and-test)).
- **K22-R13** Layer 4 shall build ROSLIN with ROSLIN's own Makefile, given the tree's paths as command-line variables, so that the Makefile needs no change to build here (BLD-R09, [HLD-R27](../01-high-level-design.md#37-build-and-test)).
- **K22-R14** One builder shall run at a time on a machine, whatever its tree and its build disc.
- **K22-R15** A release's images shall be made only from a build that has passed its gate, on the build disc that holds it.

## 5. Interfaces provided

### 5.1 Commands

| Command | What it does |
|---|---|
| `make check-inputs` | Makes the links, then reports every input missing from the tree, and every pinned download with another SHA-256. A private input that is not there is named, and is no fault. `FULL=1` also compares tree hashes |
| `make layer0` ... `make layer6` | Makes the links, then runs one layer, logging to `out/logs/layerN.log` |
| `make all` | Layers 0 to 4, 6 and 5, then the test box |
| `make testbox` | The test box, logged to `out/logs/testbox.log` |
| `make vm L="1 2"` | Those layers (or `testbox`) inside the builder; with no `L`, `make all` |
| `make vm L=app APP=Trace` | One application in the builder, with only what it is made from, on a build disc that has the layers. It is copied back, and its suites are named |
| `make images` | Copies QEMU's two images from the build disc to `src/ROSLIN/out/image` and checks each against its SHA-256. `MACHINES=qemu-arm` takes one |
| `make queue` | Says who has this machine's builder and who waits for it |
| `make clean` | Removes what layers 1 to 4 made. `CLEAN0=1` also removes layer 0's toolchains |
| `bash import/fresh-inputs.sh [--private DIR] [DEST ...]` | Fetches every input that git does not hold, or the named ones. `--private` copies the private inputs from a folder |
| `bash build/release.sh build\|gate\|regate\|images\|keep\|suites` | The steps of a release (section 8.9) |
| `bash build/qemu-metal.sh` | On a Mac: builds the QEMU that runs the builder, the test box and the QEMU images |
| `bash build/cache-publish.sh [--yes] [DIR]` | Uploads step packs to the shared cache. Without `--yes` it only says what it would do |

### 5.2 Outputs

| Path | Written by |
|---|---|
| `out/logs/` | The driver, one log for each layer |
| `out/vm/` | The builder's root, initial RAM disc, build disc, job, status and logs |
| `out/cache/NAME/KEY.tar.gz`, `out/cache/NAME.key` | `build/step.sh`, the local cache |
| `out/kernel/` | Layer 6 |
| `src/ROSLIN/out/` | Layer 4 |
| `src/ROSLIN/out/image/roslin-<machine>.img` | Layer 5 |
| `out/testbox/<cpu>/` | `build/testbox.sh` |
| `out/qemu-metal/<cpu>/` | `build/qemu-metal.sh` |

### 5.3 Environment

| Variable | Effect |
|---|---|
| `ROSLIN_CPUS` | The processors to build for. The default is `aarch64 x86_64` |
| `ROSLIN_JOBS` | The number of jobs. The default is 8 |
| `ROSLIN_KERNELS` | Layer 6's kernel flavours. The default is `box box-aarch64 pc macpro macmini2018 macbookpro16`. `macpro-public`, `rpi` and `m4` are made only when they are named |
| `ROSLIN_MACHINES`, `ROSLIN_MACHINE` | Layer 5's machines (section 8.4) |
| `ROSLIN_RPI_BOARDS` | `pi400` makes the public card for that board alone. The default is `both` |
| `ROSLIN_SSH_KEYS`, `ROSLIN_LOADER`, `ROSLIN_KERNEL` | Layer 5's inputs, in place of the tree's |
| `ROSLIN_TESTBOX_CPUS` | The test box's processors. The default is the builder's own |
| `ROSLIN_CACHE` | `shared` (the default), `local` or `off` |
| `ROSLIN_STEP_CACHE` | The local cache. The default is `out/cache` |
| `ROSLIN_CACHE_FROM` | A folder of packs that stands in for the shared cache |
| `ROSLIN_VM_DISC`, `ROSLIN_VM_BASE` | The build disc, and the disc that a new one begins as a clone of |
| `ROSLIN_VM_CACHE` | The cache disc, a file that the builders of one machine take in turn. Without it there is none |
| `ROSLIN_RELEASE` | The release name, in place of `RELEASE` |
| `VMARCH`, `CPUS`, `MEM` | The builder's processor, its number of processors (8) and its memory in MB (24576) |
| `CLEAN0`, `FULL` | As in section 5.1 |

## 6. Interfaces required

| Component | What is used |
|---|---|
| [Build, packaging and test system](K20-build-test.md) | ROSLIN's `make linux`, `make sdk`, `tools/build-image.sh`, `tests/run-box.sh` and `tests/run-image.sh` |
| The host | Python 3 and QEMU for the builder's processor. On a Mac, Apple's command-line tools to build the QEMU of section 8.8 |
| GitHub | The repository's release assets, for inputs too large to commit and for the shared cache. Only `import/fresh-inputs.sh` and the host side of the shared cache reach it |
| The pinned Debian index | The builder's root and kernel, the WPE and Mesa roots, the boot loader and the installer's disc tools |

## 7. Data structures

### 7.1 The manifest and its kinds

Each line of `manifest.txt` names a kind, a path in the tree and where it came from. The kinds are these:

| Kind | Meaning | In git |
|---|---|---|
| `repo` | A source repository, copied as `git archive` of a named commit | yes |
| `overlay` | Files laid over a repository | yes |
| `source` | A source tarball or data, small enough to commit | yes |
| `upstream`, `upstream-git` | A source too large to commit | no |
| `fetched` | A file from its project, pinned by SHA-256 | some |
| `asset`, `asset-tree` | A file, or a folder as a tar, from the repository's own release, pinned by SHA-256 | no |
| `prebuilt`, `seed` | A binary input that the tree does not yet build | no |
| `private` | A private input | never |
| `link`, `outlink` | A symbolic link that the build makes; an `outlink` may point at something a layer has yet to make | no |

The locks record what was taken: a repository's full commit, or a file's or a tree's hash.

### 7.2 A step's stamp and key

A step names its inputs in four forms: `file:PATH` (a file, by its SHA-256), `tree:PATH` (a folder, by the SHA-256 of every file's path and SHA-256, with symbolic links by their targets), `key:NAME` (another step's key, as `out/cache/NAME.key` last recorded it) and `str:TEXT` (a value, such as a version or a processor). Every key also holds the step format's version and the builder's Debian index. The key is the SHA-256 of this list.

The stamp is the file `.roslinsrc-step` in the step's output folder. Its first line is the key, and the rest is the list of inputs, so that reading it shows why a step was or was not rebuilt. A pack is the output folder as a gzipped tar, `out/cache/NAME/KEY.tar.gz`, with the stamp inside it.

### 7.3 The image's record

Layer 5 passes the commit of the tree, its date in UTC, whether tracked files had changed, and the SHA-256 of those changes to `tools/build-image.sh`. In the builder, whose copy of the tree has no `.git`, these come from `out/vm/source-version`, which the runner writes on the host. The image's `VERSION` and `NOTES` carry them, with the release name from `RELEASE`. `ros version` shows the first line of `VERSION`.

## 8. Behaviour

### 8.1 The inputs

`import/fresh-inputs.sh` reads the manifest and brings each entry into a fresh clone. The `repo`, `overlay` and `source` entries are committed, so it only looks that they are there. A `fetched` or `asset` entry that is already present at its SHA-256 is kept, and an `asset-tree` folder whose stamp holds its SHA-256 is too. Any other is downloaded and checked. A file with the wrong SHA-256 is removed. The links are made in the tree. A private entry is copied from the folder that `--private` names, or is said to be missing, and the build runs without it. Private entries go only to `caches/`, and git does not track them.

The script goes on after an input that it cannot get, names each one, and ends with status 1 when anything needed is missing.

### 8.2 The driver

`make layerN` first runs `build/links.sh`, which makes every `link` and `outlink` entry as a symbolic link. A link that is already right is left. A wrong link is replaced without being followed. A real file or folder where a link belongs is left, reported, and fails the run. The driver then runs `build/layerN.sh` under `pipefail`, so that the layer's failure fails `make` although its output passes through `tee`.

### 8.3 The layers

| Layer | Name | What it makes |
|---|---|---|
| 0 | Toolchains | zig 0.15.2; LLVM 22's clang, lld, libc++, clangd and libraries for both processors, and a host LLVM; Rust for the musl targets; the crate cache; ninja, gn and CMake for the host; GCC and binutils for the kernels |
| 1 | Libraries | GNU make and bash; Skia m157; the musl libraries (image libraries, OpenSSL, libgit2, Boost and dynarmic); Linux's headers for programs; CPython for both processors; the WPE and Mesa roots from the pinned index; ninja, gn and CMake for the SDK; the host's OpenSSL |
| 2 | Parts of RISC OS | rosasm; RISC OS's C applications staged and compiled; the ROM applications' resources; `!GraphTask`'s and `!GamePane`'s trees; Declaritive's C header |
| 3 | Languages | Smalltalk and Scheme for each processor, each by its repository's own `box/build-all.sh`; SBCL for both processors; Lem's image for the builder's processor |
| 4 | ROSLIN | The box's Mojo compilers; NetSurf's engine and the hardware key's libraries; `make linux` for both processors; the Livebook service; the ROSAPPS engines; the SDK; the GPU presenter, the GL presenters and the media helper for both processors. BBC BASIC, LuaJIT, rosbas, BCPL, Modula-2, FasterBASIC, Forth and Dylan are built here by ROSLIN's make |
| 6 | Kernels | Linux 6.18.54 for each flavour that `ROSLIN_KERNELS` names, with ROSLIN's initial RAM disc and, for a Mac, that Mac's firmware. Two flavours have trees of their own: `rpi` is Linux 6.18.66 from the Raspberry Pi tree, and `m4` is the M4 Macs' Linux 7.3.0. Neither holds an initial RAM disc or firmware |
| 5 | Images | `roslin-<machine>.img` for each machine that `ROSLIN_MACHINES` names |

Layer 1 ends by checking that every prebuilt and seed input is present. Layer 6 stamps each kernel with the source commit's time and a fixed user and host, never the build's own, so that every builder makes the same kernel. A Mac's kernel whose firmware is missing is skipped with a message.

A release runs layer 4 without the layers below it. So layer 4 first brings the crates, Rust and the Smalltalk and Scheme engines up to date, and checks Lem's images. At its end it asks `make -q linux` whether every program is up to date, and fails when one is not.

Lem's image is a dump of SBCL's memory, so it can be saved only on its own processor. Both processors' images are pinned inputs, `asset-tree` entries of `manifest.txt` that unpack into `caches/pc/lem`. Layer 3 makes the builder's own again when the one it has is not of the tree's inputs. An image carries a stamp, the SHA-256 of what it was made from. Layers 3 and 4, and the build of `!Lem` or `!Lisp` alone, stop when the image of a processor they build for is missing or has another stamp ([editors](../minor/M23-editors.md)). `ROSLIN_STALE_LEM=1` lets a build of other things go on. After a change to `apps/lem/lisp`, each image is made on a machine of its processor with `build/vm/lem-image.sh`, and packed with `build/lem.sh pack`.

### 8.4 The machines

Layer 5 runs `src/ROSLIN/tools/build-image.sh` for each machine. Its default list is `macbookpro16`, `macpro` and `macmini2018`, each only when that Mac's firmware is present, `macs` when all three are, and `qemu-arm` and `qemu-x86`. `rpi`, `public-arm`, `public-x86`, `public-macs` and `public-rpi` are made only when they are named.

| Machine | What layer 5 makes |
|---|---|
| `macbookpro16`, `macpro` | A bootable image with that Mac's kernel from layer 6 |
| `macmini2018` | A staged tree only, for `tools/push-beside.sh`. That machine runs ROSLIN beside BOX and keeps BOX's kernel |
| `macs` | One installer disc for all three Macs, with each Mac's kernel |
| `public-arm`, `public-x86`, `public-macs`, `public-rpi` | The images of `qemu-arm`, `qemu-x86`, `macs` and `rpi` with nothing private in them, so that they may be handed on (`src/ROSLIN/docs/PUBLIC-IMAGE.md`). The last two are also packed, with their checksums, in `out/image/public` and `out/image/public-rpi` |
| `qemu-arm`, `qemu-x86` | An image and its kernel, initial RAM disc and command line, for the QEMU of section 8.8 |
| `rpi` | An SD card image for the Raspberry Pi 4, Pi 400 and Pi 5 |

`qemu-arm`, `qemu-x86` and `rpi` are specified in [ROSLIN in QEMU and on the Raspberry Pi](../minor/M29-qemu-and-pi.md). Layer 5 has no machine for the M4 Macs: `src/ROSLIN/tools/build-m4-installer.sh` makes their installer from an Arm image and the `m4` kernel.

Before it builds an image, layer 5 makes the sample documents (`build/samples.sh`), and takes the boot loader from the pinned index's `systemd-boot-efi` package. It stops if the control shell's public keys are missing, saying that they are a private input to copy in. Except for the four `public-` images, the images carry those keys, and a Mac's carries its firmware, so they are for our own machines and not for publishing.

### 8.5 The builder

`make vm` boots a Linux virtual machine on the host's QEMU and runs the asked-for layers in it. One builder runs at a time on a machine. `run.py` waits its turn and says what is ahead of it. A release goes before the rest, and one application's build goes before a whole build that has not yet waited an hour. Nothing starts while the machine's load is over 20.

1. `build/vm/mkroot.py` makes the builder's root, `out/vm/root-<arch>.tar`, from the pinned Debian index. It takes the closure of the packages it lists, checks each package file against the index, and unpacks it with Python's own libraries. It runs no Debian tool and no maintainer script.
2. `build/vm/mkinitrd.py` makes `out/vm/initrd-<arch>.cpio`: Debian's static busybox, the modules for virtio, ext4 and 9p from the same index's kernel, and an `/init`.
3. `build/vm/run.py` boots that kernel with that initial RAM disc, a sparse build disc and the tree shared over 9p. It gives the virtual machine no network device.
4. On its first boot, `/init` formats the build disc. It unpacks the root onto it whenever the root's stamp changes.
5. For each job, `/init` copies the tree's sources onto the build disc with rsync: what git tracks, the inputs that the manifest names and the caches that `OTHER_INPUTS` in `run.py` names. It leaves out `.git`, `out/` and what earlier jobs built. It compares files by content, and a changed file gets the time of the copy, so that make sees the change. The build runs on ext4 on the build disc, never on the share.
6. When the job ends, `/init` copies the job's logs to `out/vm/logs` on the share, writes the job's status, closes the build disc, and powers the builder off. The next builder checks a disc that was not closed before it uses it.

### 8.6 Steps and the caches

A layer's script uses `build/step.sh` for each step it makes:

```
key=$(step_key NAME INPUT...)
if step_have NAME "$out" "$key"; then exit 0; fi
... build into $out ...
step_done NAME "$out" "$key"
```

`step_have` finds the step's output in this order:

1. **In place.** The output folder's stamp holds the key. Nothing is done.
2. **The local cache.** `NAME/KEY.tar.gz`, in `out/cache` or on the cache disc when there is one, is unpacked, and kept only if its stamp holds the key. A damaged pack is reported and the step is built.
3. **The shared cache.** The builder has no network, so it asks the host. The step writes `roslin-cache-want NAME KEY` on the console and waits on the share. The runner on the host fetches `NAME-KEY.tar.gz` and its `.sha256` from the repository's release, checks it, and answers with `NAME-KEY.ok` or `NAME-KEY.none` in `out/shared-cache`. The builder never holds a token.
4. **Build it.**

`step_done` writes the stamp, packs the output into the local cache, and keeps the eight newest packs of each step. With `ROSLIN_CACHE=local` the shared cache is not asked. With `ROSLIN_CACHE=off` neither cache is used, but the stamp still holds.

`build/vm/cache-export.sh` copies each step's latest pack, with its stamp, out of the build disc. `build/cache-publish.sh` uploads them to the shared cache. It refuses a pack whose stamp names a private input, an input from outside the tree, or `str:local-only`. It skips a pack that is there already, and keeps three packs of each step on the release. It needs `--yes`, and it is run only by hand, after a full build has passed its gates.

A step whose output is a tool that runs on the builder includes the builder's processor in its key, because an Arm and an Intel builder make different such tools. Layer 4 and layer 5 are not steps: make already rebuilds only what changed in ROSLIN, and the images carry private inputs.

### 8.7 The test box

`make testbox` runs `build/testbox.sh`. For each processor of `ROSLIN_TESTBOX_CPUS` it takes layer 6's box kernel (building it if it is missing), builds the box's initial RAM disc with the box's own make, and writes both to `out/testbox/<cpu>/`. It uses layer 0's Rust and host LLVM and the manifest's fonts and libraries, so nothing comes from outside the tree. `src/ROSLIN/tests/run-box.sh` boots this box on the QEMU of section 8.8.

### 8.8 The QEMU for Macs

`build/qemu-metal.sh` builds QEMU from a pinned archive in `caches/shared/qemu-metal`, with the Mac's hypervisor, a Metal window and the host channel ([M29](../minor/M29-qemu-and-pi.md)). It runs on a Mac only, because QEMU here is a Mac program. Its first build needs the network for QEMU's own subprojects. It builds nothing while `out/qemu-metal/<cpu>/`'s stamp matches the archive and the script. QEMU is GPL-2.0 and a program of its own: nothing of ROSLIN's links with it.

### 8.9 Releases

`RELEASE` names the release that the tree is making, for example `rr1`. Layer 5 writes it into each image. A release is the commit at which its gates passed, tagged with its name. `RELEASE` then names the next release.

`build/release.sh` makes a release from one build:

| Step | What it does |
|---|---|
| `build` | Runs layer 4 and the test box at this commit, on the release's own build disc, and copies the result back. The disc begins as a clone of main's |
| `gate` | Runs the suites on both processors at once, and records the commit when all pass |
| `regate` | After a small fix and its own `build`, runs only the suites that the fix touches, on both processors. It does so after a gate that passed, or one that failed at three suites or fewer |
| `images` | Runs layer 5 alone on that disc, and compares each image's SHA-256 on the host with the one it was made with. It refuses a disc that does not hold the gated commit |
| `keep` | Makes that disc main's, from which the next build begins |
| `suites` | Lists the suites that the changes since a commit touch |

## 9. Concurrency and resources

A builder holds its build disc for the length of a job. Several checkouts may share one disc, or have a disc each (`ROSLIN_VM_DISC`). Their builders run in turn in either case. Test boxes use box slots, which are lock folders in the tree's `out/locks`; `ROSLIN_LOCKS` names one folder for every checkout on a machine whose boxes would otherwise share ports. The default builder has 8 processors and 24 GB of memory.

## 10. Errors and failure

| Condition | What happens |
|---|---|
| A layer started on a host that is not Linux | The message names the builder, and the status is 2 |
| An input missing from the tree | `make check-inputs` lists it and exits with status 1 |
| A file where a link belongs | `build/links.sh` reports it and fails |
| A patch's text not found exactly once | `import/patches.py` stops |
| An input that cannot be fetched, or has the wrong SHA-256 | `import/fresh-inputs.sh` names it, goes on, and exits with status 1 |
| An input with another SHA-256 than the manifest's at the start of a job | The builder is not started |
| A prebuilt or seed input missing after layer 1 | Layer 1 fails |
| A kernel's log that does not end with `ROSGD-KERNEL-DONE` | Layer 6 stops, naming the log |
| The control shell's keys missing | Layer 5 stops, saying they are a private input |
| A damaged pack in the local cache | The step is built |
| No answer from the shared cache in an hour | The step is built |
| The builder cannot mount its disc or the share | `/init` prints a `builder:` line and powers off |

## 11. Security

- The builder has no network, and the tree is the only thing it can read. What a build used is therefore what the manifest names.
- The builder never holds a credential. The host fetches shared packs with its own access, and only `build/cache-publish.sh`, run by hand, uploads.
- Private inputs are kept out of git by `.gitignore`, and out of the shared cache by the publishing check. `PRIVATE-INPUTS.md` lists them and says where the user puts each one. The build runs without them, and each one adds only its own part, except that layer 5 stops without the control shell's public keys.

The [security chapter](../02-security.md) describes the system's threat model.

## 12. Limits and performance

A first build with no cache builds every toolchain from source, which takes hours: LLVM twice for each processor, Rust, GCC, Skia and every language. With layer 0 found in place, a build with nothing changed takes a few minutes, most of it the kernels and the images. Layer 0's packs are about 420 MB.

## 13. Verification

The build is checked by use: the builder runs the layers, and the gates that follow test the result in the test box. `build/spec.md` section 7 lists the tests of the driver and the import that are wanted, and its section 8 lists the requirements that the code does not yet keep. There is no automatic test of the driver, the import or the step cache.

## 14. Known limitations

- Layer 5 stops when the control shell's public keys are missing, even for an image that does not carry them. A fresh clone cannot finish `make all` until a file of keys is supplied.
- A download that breaks off part of the way is reported as a file with the wrong SHA-256.
- `make check-inputs` checks a `repo` entry only for its presence.
- Layer 0 is not yet built from the tree's sources alone. Some toolchains remain pinned binaries with their provenance recorded, Mojo among them.
- After a change to Lem's extension, the second processor's image has to be made on a machine of that processor before a build for both can go on.
- The layers' inner scripts were first written for a Mac, and some comments still speak of one.

## 15. Related documents

- [High-level design: the build and the targets](../01-high-level-design.md#13-the-build-and-the-targets)
- [Build, packaging and test system](K20-build-test.md)
- [ROSLIN in QEMU and on the Raspberry Pi](../minor/M29-qemu-and-pi.md)
- [roslin-init and the machine](K12-init.md)
- [The glossary](../glossary.md)
- `BUILD.md`, `BUILD-CACHE.md`, `PRIVATE-INPUTS.md`, `build/spec.md` and `build/vm/spec.md` at the repository's root
