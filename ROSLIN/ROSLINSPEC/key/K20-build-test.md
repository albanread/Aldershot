# K20 Build, packaging and test system

The build, packaging and test system turns the ROSLIN checkout into programs, application directories, an SDK, initial RAM discs, disc images and machine updates, and it proves them by running test suites. It consists of one GNU Makefile, the scripts under `tools/` and the test programs and runners under `tests/`.

## 1. Purpose

This document specifies how ROSLIN is built for its three kinds of target, how the results are packed into application directories, images and updates, how an installed machine is updated safely, and how the test suites are chosen, run and counted. It is written for a reader who changes the build, adds a suite, or needs to know what a gate result means.

The [high-level design](../01-high-level-design.md#13-the-build-and-the-targets) gives the outline of the build and the [outline of testing](../01-high-level-design.md#14-how-the-system-is-tested). This document gives the detail.

## 2. Scope and context

The component covers these sources:

- `Makefile`, with the fragments it includes: the `.mk` files of the applications (`apps/mojo/mojo.mk`, `apps/code/code.mk`, `apps/pdf/pdf.mk` and the others of that form), `gfx/skia/skpdf.mk` for the PDF writer, `libriscos/roslin-lib.mk` for the shared library, and `out/gen/hdrdeps.mk`, which `tools/hdrdeps.py` writes at every make with the headers each source can include.
- `deps.lock`, the record of what the build read from outside the checkout.
- `tools/`: the build scripts (`build-*.sh`), the staging scripts (`*-stage.py`), the generators (`mk*.py`), the deployment scripts (`push-*.sh`, `updateplan.py`, `roslin-update`), the debug-data tools, the SDK assembly (`tools/sdk/`), the tools that make and check what may be handed on (`check-public.py`, `licences.py`, `package-public.sh`, `public-source*.sh`) and `tools/mac-app/`, which makes ROSLIN.app for the Mac.
- `tests/`: the table of suites, the runners and the test programs.

Three words recur throughout. The **host** is the Mac on which the build runs. A [box](../glossary.md#b) is a QEMU virtual machine running BOX, in which ROSLIN's Linux programs run from a shared folder. **Metal** is a real ROSLIN or BOX machine reached over its [control shell](../glossary.md#c). [BOX](../glossary.md#b) is the sister project whose checkouts, caches and test rigs the build reads.

A few outside terms also recur. musl is a small C library that allows fully static Linux programs. Skia is the 2D graphics library that ROSLIN draws with, used from prebuilt libraries. cargo is Rust's build tool, which builds the ROSAPPS engines. HVF is macOS's Hypervisor framework, which lets QEMU run a box at native speed. Antiquity is the ROSAPPS strategy game whose engine plays 0 A.D. data. A **public image** is one built with `ROSLIN_PUBLIC=1`, which may be handed on.

```mermaid
flowchart LR
    src["ROSLIN checkout"] --> make["Makefile"]
    sib["Sibling checkouts (read only)"] --> stage["tools/*-stage.py"]
    stage --> gen["out/gen"]
    gen --> make
    tc["clang, zig, cargo"] --> make
    make --> outs["out/host, out/aarch64, out/x86_64"]
    outs --> runners["tests/run-host.sh, run-box.sh, run-metal.sh"]
    runners --> gate["tests/gate.sh, gate-boxes.sh"]
    outs --> image["tools/build-image.sh"]
    image --> disc["Disc image"]
    image --> push["tools/push-update.sh"]
    push --> machine["roslin-update on the machine"]
```

The component uses, but does not specify, the programs it builds and tests. [wimpd](K01-wimpd.md) and [soundd](K16-sound.md) are started by every suite. [roslin-init](K12-init.md) is packed into the initial RAM disc.

## 3. Responsibilities

The component has these responsibilities:

- It builds every ROSLIN program, library and application directory for the Mac host and for two Linux targets.
- It assembles RISC OS-style [application directories](../glossary.md#a) and gives each its vector icon.
- It stages third-party and RISC OS sources from BOX's checkouts into `out/gen`, with patches that are asserted, and builds them.
- It builds the ROSAPPS [engines](../glossary.md#e) with cargo and copies each into its application.
- It generates resources: sprites, application icons, samples, manuals, the Acorn look and test data.
- It gives every Linux program a [build ID](../glossary.md#b), splits its debugging data off, keeps the debugging data of each build a machine received, and turns a fault's offsets into source lines.
- It records and checks what the build read from outside the checkout.
- It holds the single table of test suites and chooses suites by name, program or tag.
- It runs suites on the host, in boxes and on real machines, under time limits and locks.
- It runs sanitizer builds and a protocol fuzzer.
- It joins the runners into a [gate](../glossary.md#g) and sums the failures.
- It builds the SDK, the initial RAM discs and disc images for the Intel Macs, the Raspberry Pi and our QEMU, and the bundle that installs ROSLIN on an Apple silicon Mac.
- It checks that a public image holds nothing private.
- It updates installed machines with checksums, a room check, an atomic apply and an undo.
- It installs ROSLIN beside BOX on the Mac mini, and onto an internal disc.

## 4. Requirements

- **K20-R01** Every ROSLIN program shall build for `aarch64` and `x86_64` Linux with zig 0.15 and musl: static, but for the programs of `SHARED_PROGS`, which use `libroslin.so.N`, `roslin-hardkey` and !Python3's `bin/python3`, which use shared libraries beside musl's loader, and the programs that run in the Mesa root, which are for its glibc ([HLD-R27](../01-high-level-design.md#3-design-requirements)).
- **K20-R02** Every program that does not need memory below 2 GB shall also build for the Mac host with clang ([HLD-R27](../01-high-level-design.md#3-design-requirements)).
- **K20-R03** Every Linux link but cargo's shall pass through `tools/zigwrap/zig`, which shall add a SHA-1 build ID. Cargo's engines, linked by rust-lld, shall have one from their own link options ([HLD-R27](../01-high-level-design.md#3-design-requirements)).
- **K20-R04** An interrupted Linux link shall never leave a partly linked or partly split program under its real name.
- **K20-R05** Under `ROSLIN_DEBUG=split`, every Linux program shall be stripped of its debugging data and shall carry a `.gnu_debuglink` to a file named by its build ID.
- **K20-R06** Every staging script shall assert that each edit it makes to a staged source has taken place.
- **K20-R07** The build shall only read the sibling checkouts, never write them.
- **K20-R08** Every test suite shall be one row of `tests/suites.tab` ([HLD-R28](../01-high-level-design.md#3-design-requirements)).
- **K20-R09** A row of `tests/suites.tab` with fewer than six columns, or with a duplicate suite name, shall be an error.
- **K20-R10** A suite tagged `manual` shall run only when it is named.
- **K20-R11** A suite that is not run because a part it needs is missing shall be reported `NOT RUN` and counted with the failures ([HLD-R28](../01-high-level-design.md#3-design-requirements)).
- **K20-R12** The host and box runners shall refuse to run, with status 99, when a program they need is missing or older than its sources.
- **K20-R13** Each suite shall run with its own wimpd and its own soundd.
- **K20-R14** Each suite shall run under a time limit, and a suite that passes its limit shall fail.
- **K20-R15** A suite shall pass only when its status is 0 and its log reports no failure and no sanitizer finding.
- **K20-R16** The host, box and metal runners shall each print one summary line of the form `GATE <target>: N passed, M failed`, followed by `, K not run` when any suite was not run.
- **K20-R17** The host, box and metal runners shall exit with the number of failed and not-run suites, capped at 98, and shall exit with 99 only when the run was refused or cut short.
- **K20-R18** A box run shall hold a box slot from before QEMU starts until QEMU has been killed.
- **K20-R19** A metal run shall hold the machine's lock and shall refuse to start unless the machine's heat guard has written its heartbeat within the last 60 s.
- **K20-R20** Tests shall not print on real printers, look up mDNS names or play sound.
- **K20-R21** A full gate that passes with no suite words shall rewrite `deps.lock`.
- **K20-R22** An image shall take its SSH keys only from the public key file named by `ROSLIN_SSH_KEYS`, and shall refuse a file that holds a private key.
- **K20-R23** Every connection that a deployment tool (`push-update.sh`, `push-beside.sh`, `push-gl.sh`, `push-debug.sh` or `push-firmware.sh`) makes to a machine shall check the machine's pinned host key, and shall be refused when no key is pinned.
- **K20-R24** `roslin-update apply` shall change nothing unless the SHA-256 of `MANIFEST` equals the sum given on its command line, when one is given, and the SHA-256 of every staged file equals its line in `MANIFEST`.
- **K20-R25** `roslin-update apply` shall refuse an absolute path and a path with a `..` part.
- **K20-R26** `roslin-update` shall write each file it copies under a temporary name, verify its SHA-256, and only then rename it into place.
- **K20-R27** `roslin-update` shall keep a copy of every file it replaces or removes, so that `roslin-update back` can restore the machine.
- **K20-R28** An update shall remove only files that the last kept list names, or, on a machine with no kept list, the known leftovers that `roslin-update` lists, and shall never remove a guarded path.
- **K20-R29** An update shall remove at most 4 application directories, and shall remove no file when the removals would exceed a quarter of the kept list.
- **K20-R30** An update shall refuse to start when any of the file systems it writes lacks room for it.
- **K20-R31** An update that installs a new initial RAM disc shall keep the previous one bootable.
- **K20-R32** A public image shall hold no key that may log in, and its build shall stop when `tools/check-public.py` finds a private file or a part with no licence in the staged tree.
- **K20-R33** The build shall refuse a staged tree in which a program needs a library that the tree lacks.
- **K20-R34** A box run shall run no suite until the box has given back the run's own mark.

## 5. Interfaces provided

### 5.1 Make goals

| Goal | What it makes |
|---|---|
| `make`, `make all` | The host build in `out/host`: `lib.a`, every program in `PROGS`, the application directories in `APPDIRS` and `ROSAPPS_APPS` (whose names `ROSAPP_NAMES` lists), and the host-only helpers |
| `make linux` | The same for `TARGETS = aarch64 x86_64`, plus `out/<cpu>/roslin-lib/libroslin.so.N`, the ARM32 test images in `out/arm32`, runarm32 and runarm26, Edit, Draw, Paint, NetSurf, the Browser, Tk and `wish`, the hardware key's helper and its libraries, `!Erlang`, `!Gleam`, `!Elixir` and the Gleam services, the font set, the word lists, the API database, `beatdropd` (Arm only), `roslin-init`, `roslin.cpio`, the Toolbox objects and the `!Boot` files |
| `make test` | `all`, then `tests/panes/run.sh`, `apps/glazier/doctest.sh`, `apps/glazier/gentest.sh` and `tests/run-host.sh` |
| `make check` | `all`, then `all` again with `HOST=check` and the address and undefined-behaviour sanitizers into `out/check`, then `tests/check.sh` |
| `make tsan` | The programs in `TSAN_PROGS` with `-fsanitize=thread` into `out/tsan`, then `tests/run-tsan.sh` |
| `make check-wimpd` | `out/check/wimpd` alone, for `tests/run-fuzz.sh` |
| `make deps-check` | `tests/deps.sh check` |
| `make engines`, `make engines-linux` | The ROSAPPS engines, the Antiquity engine and `gfx/scene`, with `cargo build --locked --release`, for the host and both musl targets, or for the musl targets alone |
| `make engine-app APP=Name` | The one engine of the application `Name` for the musl targets, put in its directory |
| `make apidb` | The API database `out/gen/APIs,a70` (`docs/APIDB.md`) and its pages for !ViewHelp. It is part of `all` and of `linux` |
| `make manuals` | ROSLIN's StrongHelp manuals |
| `make html-libs` | The HTML engine's shared library for both targets |
| `make testwheels` | The Python wheels that the `pip` suites install, from a cache or from the network. `make linux` does not make it |
| `make chess-selftest`, `make swix-tables-check` | The tests of the board games' rules, and the check of the SWI tables against the sources |
| `make antiq-engine` | Antiquity's engine alone, refused unless its sources and the built engine contain `ANTIQ_WRITE`, followed by `tools/antiq-pair.sh` |
| `make sdk` | `out/<cpu>/sdk` for both targets through `tools/build-sdk.sh` (the rule is in `apps/code/code.mk`) |
| `make tk` | `out/<cpu>/tkwish` and `out/<cpu>/tk-sdk` for both targets (`apps/tk/tk.mk`) |
| `make hardkey`, `make hardkey-linux` | The Mac's `hktest`, and the boxes' `roslin-hardkey`, `softfido`, `hktest`, shared libraries and e2fsprogs programs |
| `make linux26` | `out/<cpu>/runarm26` alone |
| `make arm26-test`, `make arm26-bench`, `make arm26-pack` | The 26-bit engine's hosted test and timing on the Mac, and a pack of the x86-64 programs and images for an Intel Mac. None is part of `all`, `linux` or the gate |
| `make livebook` | `out/services/!Livebook`, the Livebook service, through `tools/build-livebook.sh` |

`TSAN_PROGS` is `wimpd wimpctl soundd wimptest surftest composebench layertest robusttest`. The sanitizer flags of `make check` are `-fsanitize=address,undefined -fno-omit-frame-pointer -g`.

### 5.2 Test commands

| Command | What it does |
|---|---|
| `tests/run-host.sh [WORD...]` | Runs the chosen suites on the host |
| `tests/mac-compilers.sh` | On an Apple silicon Mac: compiles and runs a loop that subtracts, with clang, clang++ and cargo. LLVM 22 makes a program there that gives the wrong answer, so a wrong compiler is found before the tests it builds |
| `tests/run-box.sh arm\|intel [WORD...]` | Stages the share, starts a box and runs the chosen suites in it |
| `tests/box-suites.sh ARCH PORT ROWS LOGDIR [JOBS]` | Runs suites in a box that is already running, over SSH, `JOBS` at a time (1 by default), but one that draws a 3D game (the tag `3d`) at a time |
| `tests/run-metal.sh mini\|macbook\|air [WORD...]` | Runs suites on a real machine: a 2018 Mac mini, a 16-inch MacBook Pro or an M4 MacBook Air |
| `tests/gate-boxes.sh arm\|intel [WORD...]` | Runs the box suites in several boxes at once, as section 8.6 describes, and gives one GATE line for them all |
| `tests/box-try.sh FILE... -- COMMAND` | Runs one command in an Arm box, with the FILEs in the share's `TRY` directory |
| `tests/gate.sh quick\|full [WORD...]` | Builds, then runs the runners on the gate's targets |
| `tests/repeat.sh SUITE N` | Runs one suite N times and keeps each failure in `out/repeat/<suite>/fail-<i>` |
| `tests/deps.sh show\|write\|check` | Shows, writes or checks `deps.lock` |
| `tests/check.sh`, `tests/run-tsan.sh`, `tests/run-fuzz.sh` | The sanitizer and fuzz runners |

A WORD chooses the suites whose name, program or tag it matches. With no words, every suite that is not tagged `manual` is chosen. A quick gate adds the word `quick` to the words it is given. A suite tagged `manual` is chosen by its own name alone.

### 5.3 The GATE line

The host, box and metal runners and `gate-boxes.sh` print one summary line:

```
GATE <target>: N passed, M failed[, K not run]
```

`run-host.sh` and `run-box.sh` end with this line. `run-metal.sh` prints it and then one line with the machine's heat reading. `tests/check.sh` and `tests/run-tsan.sh` print the host runner's line and then their own count of sanitizer findings. `tests/run-fuzz.sh` prints no GATE line and ends with `exit <status>`.

A refused run prints `GATE <target>: not run (status 99)`, optionally followed by `: ` and the reason. `gate-boxes.sh` adds in brackets the suites that passed only when they were run again. When the Intel run on the build host gives no GATE line, `run-box.sh` prints `GATE intel: 0 passed, N failed`, where N is the number of suites it sent, and exits with 99. Each test program prints a `PASS` or `FAIL` line for each check, and ends with `ALL PASSED: 0 failed` or `FAILED: n failed`.

### 5.4 The test program command line

A test program is run in one of two forms.

| Form | Command line |
|---|---|
| Host | `<prog> OUTDIR [APPS-OR-ENGINES-DIR] [WORD...]`, with `ROSLIN_WIMPD` and the rest of the environment set by the runner |
| Box | `<prog> --box OUTDIR WIMPD RES KIND-ARGS [WORD...]` |

The WORDs are the `+WORD` parts of the row's args column, given without the `+`. In the box form KIND-ARGS is the program's own path for `self`, the share's root for `decl`, the applications directory followed by a home directory for `apps`, and the engines directory for `engines`.

In the box form the program sets `ROSLIN_RES` to RES and `ROSLIN_WIMPD` to a socket named `/tmp/roslin-<suite>-wimpd.sock` (`box_name()` in `tests/boxnames.h`), and starts its own wimpd with `--theme Classic --control`. It waits up to 5 s for the socket, runs its checks, then sends the quit control request and waits for wimpd to end. `wimptest.cpp` and `rosappstest.cpp` show the pattern. `check(ok, what)` prints `PASS what` or `FAIL what` and counts the failures. `main()` returns 1 if any check failed and 0 otherwise.

### 5.5 Packaging and deployment commands

| Command | What it does |
|---|---|
| `tools/build-image.sh [MACHINE]` | Writes `out/image/roslin-<machine>.img` with `.sha256` and `.txt`, or stages `out/image/stage-<machine>` only. Section 8.10 lists the machines |
| `tools/rpi-disc.sh IMG` | Lays out the Raspberry Pi's card. `build-image.sh rpi` calls it |
| `tools/build-m4-installer.sh` | Makes `out/image/roslin-m4air/` and its `.tar`, the bundle whose `roslin-m4-install` (`tools/m4-install.sh`) puts ROSLIN on an Apple silicon Mac beside Gravity (`docs/M4-INSTALLER.md`) |
| `tools/mac-app/make-app.sh CPU` | Makes ROSLIN.app, a public image and a QEMU of its own in one Mac application (`docs/MAC-APP.md`) |
| `tools/run-qemu-arm.sh`, `tools/run-qemu-x86.sh` | Start the `qemu-arm` and `qemu-x86` images in our QEMU's Metal window. `tools/run-qemu-rpi4.sh` starts the Pi's card in QEMU's `raspi4b` machine |
| `tools/check-public.py`, `tools/package-public.sh IMAGE NAME OUTDIR` | Say whether a tree holds anything that may not be handed on, and compress a public image, in parts when it is too large for one file, with `SHA256SUMS` (`docs/PUBLIC-IMAGE.md`) |
| `tools/public-copy.sh COMMIT CACHES OUT`, at the top of the repository | Makes the copy of our source that is published at <https://github.com/albanread/roslin-source> (`docs/PUBLIC-IMAGE.md` 5) |
| `tools/push-update.sh HOST [--look]` | Updates an installed machine over SSH, or with `--look` reports what it would do |
| `tools/push-beside.sh HOST [--look\|--boot]` | Installs or updates ROSLIN beside BOX on the Mac mini. When the machine is running ROSLIN, it runs `push-update.sh` with `ROSLIN_MACHINE=macmini2018` instead |
| `roslin-update apply [SUM]\|back\|status\|forget-image\|grow\|room SENT NEW BIG INITRD` | The applier on the machine. `push-update.sh` sends `tools/roslin-update` with each command and runs it with `sh -s`, so the machine needs no copy. The initial RAM disc also carries a copy as `usr/bin/roslin-update` |
| `tools/push-gl.sh`, `tools/push-debug.sh`, `tools/push-firmware.sh` | Send the [Mesa root](../glossary.md#m), the debug files and the Wi-Fi firmware to a machine |
| `tools/write-disc.sh [--show\|--yes] [IMAGE]` | Checks the image against its `.sha256`, writes it to an external SSD found by its model name (`CT1000X6SSD9` by default) after asking, moves the backup partition table to the drive's end, and reads the drive back. `--show` only names the drive, and `--yes` does not ask: `tools/mkdiscmaker.sh` makes ROSLIN Disc Maker, the Mac application that asks in its own window and calls it |
| `tools/machine-ssh.sh pin\|known HOST [PORT]` | Pins a machine's host key, or reports whether it is pinned |
| `tools/applist.sh [--stale] TARGET` | Lists the application directories the Makefile makes for a target |
| `tools/symbolise.sh` | Turns a build ID and offsets, or a log, into `function:file:line` |

On the machine, `roslin-install` installs the running image onto the internal disc. `roslin-firmware` takes the Mac's Wi-Fi firmware from its own macOS, and `roslin-growhome` grows Home on a disc larger than the image. `roslin-grow` grows a mounted ext4 file system to fill its partition. It is not part of the image: `tools/push-gl.sh` copies it to the machine, runs it on `/roslin` and deletes it.

### 5.6 Shell drivers

`tools/wimpctl.cpp` drives wimpd from a shell through its [control connection](../glossary.md#c): pointer, click, drag, key, modifiers, shot, theme, stats, windows and quit. The runners use `wimpctl quit`. `tools/soundctl.cpp` does the same for soundd. `tools/uin.c` makes a tablet and a keyboard through Linux's uinput device, so that a test can feed input as real hardware would.

### 5.7 Build helper scripts

The Makefile calls these scripts for parts that are not built from the checkout's own sources alone. Each writes only under `out/` and reads the sibling checkouts without changing them.

| Script | What it builds |
|---|---|
| `tools/build-basic.sh TARGET OUT` | BBC BASIC V's library, `OUT/libbbc.a`, from the `BBCBASICVforMac` checkout |
| `tools/build-luajit.sh TARGET OUT` | 64-bit LuaJIT for `apps/lua`, as `OUT/lib/libluajit.a` and `OUT/include`, with its `jit.*` modules in `OUT/jit`; the trace compiler on for every target |
| `tools/build-tcl.sh` | Tcl 9.1 as a static Linux program, from BOX's pinned source |
| `tools/get-tk.sh`, `tools/build-tk.sh` | Tk 9.1.0's pinned tarball, and Tk's libraries with ROSLIN's port in a copy under `out/gen`, each rename asserted |
| `tools/build-hardkey-deps.sh host\|aarch64\|x86_64`, `tools/get-hardkey-src.sh` | The hardware key's libraries from the sources `tools/hardkey.pin` pins by SHA-256: libcbor, libfido2, json-c and libuuid static; libdevmapper and libcryptsetup shared beside musl's loader; e2fsprogs' programs static |
| `tools/arm26-build.sh`, `tools/arm26-scl.sh` | The dynarmic engine with the 26-bit patch, kept in BOX's caches by the patch's hash, and the 26-bit SharedCLibrary, built on the farm |
| `tools/build-erlang.sh`, `tools/build-gleam.sh`, `tools/build-elixir.sh`, `tools/build-nft.sh`, `tools/build-gleam-service.sh`, `tools/build-livebook.sh` | OTP, Gleam, Elixir, `nft`, the Gleam services and Livebook's release, as [services, the firewall and the BEAM runtimes](K21-services.md) specifies. One Erlang build and one Gleam build run at a time, each by its own lock |
| `tools/build-netsurf.sh TARGET [PART]` | NetSurf 3.11's core, its libraries and the front end in `apps/netsurf/frontend`, as one static program |
| `tools/langlibs.sh` | The FasterBASIC, Modula-2 and BCPL libraries at the commits that `tools/langlibs.pin` names |
| `tools/toolbox-build.sh TARGET MODULE` | One staged Toolbox module, client library or application. The Toolbox is RISC OS's library of ready-made window objects |
| `tools/pipedream-build.sh TARGET` | PipeDream's staged units, eight at a time |
| `tools/build-present.sh [OUT]` | `presenter/roslin-present.c` for `ARCH` (`x86_64` by default, or `aarch64`) against the [Mesa root](../glossary.md#m)'s glibc, Mesa and libraries, which `tools/gl-sysroot.sh` finds |
| `tools/build-gl-presenters.sh`, `tools/build-gp-engine.sh`, `tools/build-gp-gates.sh` | The GPU drawing programs, the [game pane](../glossary.md#g)'s GPU engine and BOX's game pane checks, for glibc against the Mesa root. The first two take `ARCH`; the checks are for `x86_64` |
| `tools/build-media.sh`, `tools/build-wpe-engine.sh` | The media helper of !Movies and !Reel and the WebKit engine of !Browser, for either processor, against the Mesa root |
| `tools/build-sdk.sh aarch64\|x86_64 [OUT]` | The SDK at `out/<cpu>/sdk`. It uses `tools/sdk/build-lldb.sh` and `tools/sdk/build-llvm-ar.sh` to build lldb and llvm-ar 22.1.2 as static musl programs, and `tools/sdk/port-make.py` and `tools/sdk/make-riscos.py` to make the SDK's `make` from BOX's `*Make`. Before it puts the SDK in place, `tools/sdk/header-links.py` links, for each header in `roslin/include` and `roslin/include/riscosc`, a program that refers to every function and object the header leaves to a library, with a desktop program's libraries from `roslin/lib`; a header that does not link stops the build with the names it lacks |
| `tools/engines-from.sh CHECKOUT` | Copies what cargo built in another ROSLIN checkout, in place of `make engines` |
| `tools/gp-stamp.sh` | Prints the game pane's 16-digit source stamp, `GP_STAMP` |
| `tools/get-soundfont.sh`, `tools/get-mojo-host.sh` | Fetch the General MIDI SoundFont into a store outside the repository, and place the Mojo compiler. Mojo is the language in which BOX's ROSAPPS applications describe their configuration |

### 5.8 Staging scripts

A staging script copies sources from a sibling checkout into `out/gen`, applies ROSLIN's edits, asserts each one, and writes a `.staged` stamp. These scripts exist:

- `tools/rlib-stage.py` stages [RISC_OSLib](../glossary.md#r), and `tools/draw-stage.py`, `tools/drawfile-stage.py` and `tools/mod-stage.py` stage BOX's Draw module, RISC OS's DrawFile and BOX's native modules for RISC OS's own C programs.
- `tools/toolbox-stage.py` stages RISC OS's Toolbox modules.
- `tools/changefsi-stage.py`, `tools/pipedream-stage.py`, `tools/stronged-stage.py`, `tools/stronghelp-stage.py`, `tools/sparkfs-stage.py`, `tools/smalltalk-stage.py`, `tools/tcl-stage.py`, `tools/rospdf-stage.py`, `tools/paige-stage.sh`, `tools/games-stage.py` and `tools/fireworkz-stage.py` stage ChangeFSI, PipeDream, StrongED, StrongHelp, SparkFS, !Smalltalk, Tcl's packages, BOX's PDF core, the Paige engine, BOX's BASIC games and Fireworkz.
- `tools/hd4-stage.py` stages RISC OS 5.30's HardDisc4 applications.
- `tools/stage4-res.py` and `tools/stage4-fixtures.py` make the Toolbox resource file and the archives that `stage4test` reads.

`tools/patch-string.py` changes a text in a built binary in place, and `tools/elf-localize.py` and `tools/elf-rename.py` rename the symbols of one relocatable ELF object, so that two staged libraries with clashing names can be linked together.

### 5.9 Generators

The generators write resources into `out/gen` or `res/`:

- `tools/appicons.py` puts an application's vector icon into its directory. `tools/mkappicons.py` and `tools/mktypesprites.py` draw the icons of ROSLIN's own applications and the file-type icons they add.
- `tools/mkbarsprites.py`, `tools/mkbatterysprites.py`, `tools/mkdisplaysprites.py`, `tools/mkfreesprites.py`, `tools/mkmusicsprites.py`, `tools/mkpinboardsprites.py` and `tools/mklangsprites.py` draw the [sprites](../glossary.md#s) of the small desktop tasks and the languages.
- `tools/mkacornlook.py` writes what the Archimedes and Acorn Flat [themes](../glossary.md#t) are drawn from.
- `tools/mkbeep.py` writes `res/Sounds/Beep.wav`, the bell that soundd plays for VDU 7.
- `tools/mkmanuals.py` writes ROSLIN's StrongHelp manuals, and `tools/mksamples.py` and `tools/mkovation.py` write the samples gallery of `Documents.Samples`.
- `tools/mkmusictest.py` writes the files that `musictest` reads.
- `tools/rosapp-config.py` writes a ROSAPPS application's [AppConfig](../glossary.md#a), `!Boot` and `!Run`.
- `tools/mkfolders.py` writes the folders in which the Filer shows the applications, from `tools/app-folders.tab`, and `tools/mkcatalogue.py` writes `install/catalogue`, what !Install offers, from `tools/install-groups.tab`.
- `tools/licences.py` writes the book Licences and checks that it has every package.
- `tools/mkinitramfs.py` writes the initial RAM disc, as [the initial RAM disc](#77-the-initial-ram-disc) describes.
- `tools/mkwpe-root.py` and `tools/mkwpe-dev.py` make the Mesa root and the Debian development packages whose headers the Mesa-root programs build against.

## 6. Interfaces required

| From | What is used |
|---|---|
| [wimpd](K01-wimpd.md) | Started by every suite with `--theme Classic --control`, and with `--display mem` by the fuzzer. It must answer the control requests quit, shot, pointer and key |
| [The Wimp client](K03-libriscos-wimp.md) | The client and `riscos::ctl` (quit, shot, drag, stats), used by the test programs |
| [The Wimp protocol](K02-wimp-protocol.md) | The wire protocol, which `wirefuzz` fuzzes and `robusttest` checks |
| [Sound](K16-sound.md) | soundd, started for each suite writing to a file. `roslin-synth` and `synthrender` |
| [roslin-init](K12-init.md) | `roslin-init`, packed into the initial RAM discs, and its boot options |
| [The presenter](K11-presenter-display.md) | `roslin-present`, built by `tools/build-present.sh`, and the Mesa root |
| [ROSAPPS](K14-rosapps.md) | The shell `apps/rosapp` and its engines |
| [BBC BASIC](K15-bbc-basic.md) | The `!BASIC` engine, built by `tools/build-basic.sh` |
| [netd](K17-netd.md) | `roslin-netd`, `fakenetd`, `nettest`, `roslin-shares`, `roslin-fetch`, `roslin-tls` |
| [Declaritive](K13-declaritive.md) | Its portable C files from the `declaritive` checkout |
| [RISC_OSLib](K09-risc-oslib.md) | Staged by `tools/rlib-stage.py` into `out/<t>/rlib.a` and `rlib_g.a` |
| [Development tools](../minor/M09-dev-tools.md) | The SDK's contents |
| [runarm32](../minor/M14-runarm32.md) | `runarm32` and the `out/arm32` test images |
| BOX | Read-only sources and built trees. From `src/A7232ToolChain/rosgd`: `tools/boxslot.sh` and `tools/macpro-slot.sh` for slots, and `run/run-qemu.sh` and `run/run-x86_64.sh` to start boxes. The boxes' kernel, initramfs and QEMU are the tree's own, from `build/testbox.sh` and `build/qemu-metal.sh` at the top of the tree. Its `platform/*.c` files, compiled into roslin-init. Its kernels and systemd-boot loader |
| Sibling checkouts | `declaritive`, `BBCBASICVforMac`, `riscos-src`, `Antiquity`, `third_party` |
| Toolchains | zig 0.15.2, Apple clang, cargo with rust-lld, Homebrew LLVM (`llvm-objcopy`, `llvm-readelf`, `llvm-symbolizer`, `llvm-strip`), Skia m157, `python3 -I`, perl |
| macOS | e2fsprogs (`mke2fs`, `debugfs`), mtools, gptfdisk (`sgdisk`), `shasum`, `uuidgen`, ssh and scp, `cp -c`, `ippeveprinter`, QEMU with HVF |
| Machines | An Intel Mac build host (`INTEL_HOST`) for Intel boxes and image tests. A real machine's control shell on port 2222 as user `box`. The lock directories under BOX's `pub/`. `/run/rosgd-heat`, the heat guard's heartbeat |

Perl is used only as a time-limit wrapper: `perl -e alarm` runs a command and kills it when the alarm fires.

## 7. Data structures

### 7.1 A row of `tests/suites.tab`

The table has one row a suite, in whitespace-separated columns. Lines that start with `#`, and blank lines, are ignored.

| Column | Meaning |
|---|---|
| suite | The suite's name. Its logs go to `out/test/<suite>` on the host. From a box its log goes to `out/box-<arch>/<suite>.log` and its pictures to `out/box-<arch>/share/RL/out/<suite>` |
| program | The test program, `out/<target>/<program>` |
| args | A kind, `self`, `decl`, `apps` or `engines`, then `+WORD` for each further argument |
| host | The time limit on the host in seconds, or `-` if the suite does not run there |
| box | The time limit in a box in seconds, or `-` |
| tags | Comma-separated tags, or `-`: `quick`, `manual`, `3d` (it draws a 3D game, and one such suite runs in a box at a time), and the names of groups, such as `classic-menus` and `arm26` |
| what | Free text to the end of the line |

The argument kinds mean the following:

- `self` gives the program, in a box, its own path, so that it can start itself as a task. On the host it gives nothing.
- `decl` gives the program, in a box, the share's root, where the look's scenes are. On the host it gives nothing.
- `apps` gives the build's directory of programs and applications, and in a box also a home directory for the suite.
- `engines` gives the directory of ROSAPPS engines.

The table of release rr38 holds 549 suites. 73 are tagged `quick`, 29 `manual` and 16 `3d`. 236 run on the host and 510 run in a box.

### 7.2 Result, run and not-run files

| File | Contents |
|---|---|
| `out/test/<suite>/result`, or `<logs>/<suite>.result` from a box | `STATUS SECONDS`. Under `ROSLIN_HOST=check` or `tsan` the host directory is `out/<host>/test/<suite>` |
| `out/test/<suite>/` | `test.log`, `wimpd.log`, `soundd.log`, `result` and `sound.wav` |
| `suites.run` | One line a suite: `<suite> <limit> <command...>` |
| `suites.notrun` | One line a suite: `<suite> <why>` |
| `suites.big` | The names of the suites tagged `3d` |
| `suites.setup` | Commands to run once in the box before any suite. Their output goes to `setup.log` |
| `suites.token` | The run's own mark, which is also in the share as `RL/boxtoken` |
| `out/box-<arch>/failed/<time>-<suite>/` | A failed suite's log and pictures. The newest 40 are kept |
| `tests/suites-long.txt` | The times by which `gate-boxes.sh` shares the suites out |

### 7.3 `deps.lock`

Each line records one input from outside the checkout:

| Line | Meaning |
|---|---|
| `checkout <name> <sha>` | The commit of a sibling checkout, followed by ` changed:<16 hex>` when it had uncommitted changes, or `missing` |
| `tree <path> <40 hex>` | A hash of one of BOX's built trees |
| `skia <host\|box-aarch64\|box-x86_64> <40 hex>` | The SHA-256 of that set's `libskia.a`, cut to 40 hexadecimal digits, or `missing` |
| `tool zig <version>`, `tool clang <first line of clang --version>` | The versions of the two compilers |

A tree's hash is the SHA-256 of its sorted list of per-file SHA-256 sums, cut to 40 hexadecimal digits. A tree that does not exist is recorded as `missing`. The four trees are BOX's `build/capps/pre`, `build/gen/romapps/Resources/Chars`, `build/graphtask/rom/Apps/!GraphTask` and `build/gamepane/rom/Apps/!GamePane`. The `changed:` value is the SHA-256 of the checkout's diff and status, cut to 16 digits. The checkouts recorded are `A7232ToolChain`, `declaritive`, `BBCBASICVforMac`, `riscos-src`, `Antiquity` and `third_party`.

### 7.4 Sums, MANIFEST and SYSTEM

The lists share one format: one line a file, `<sha256>  <path>`, with 64 hexadecimal digits, two spaces and the path from column 67, sorted by path.

- **sums** lists every file of a staged tree.
- **MANIFEST** lists the files one update sends. It may also hold special paths: `esp:roslin.cpio.gz` for a new initial RAM disc, `list:SYSTEM` for the full list of the system's files, and `gone:Apps/!Name` or `gone:bin/!Name`, with a sum of 64 zeros, for an application directory to take out.
- **SYSTEM** lists every file the system should hold after the update. Once applied, it becomes the **kept list**, `/roslin/.manifest`.

- **system.list**, `/roslin/install/system.list`, lists the files of the system as released, each with its SHA-256 (`updateplan.py system`), but not `ssh/`. An updater reads it to tell which files the person changed.
- **home.list** lists the files of the release's Home, `/roslin/install/home`, for `homemerge` ([roslin-init](K12-init.md#818-bringing-home-up-to-date)). Beside it, `home.history` is `tools/home-history.txt`: a line for each path a release has put in Home, a tab, and the first 32 hexadecimal digits of each content's SHA-256. `tools/home-history.py` adds a release's Home to it.

### 7.5 The machine's update state

| Path | Contents |
|---|---|
| `/home/.roslin-update` | The staged update: `MANIFEST`, `files/`, `esp/` and possibly `SYSTEM` |
| `/home/.roslin-previous/files/` | Copies of the files the last update replaced or removed |
| `/home/.roslin-previous/gone/` | Copies of the whole application directories the last update took out |
| `/home/.roslin-previous/LIST` | Lines `old\|new\|gone\|removed <path>` |
| `/home/.roslin-previous/DONE` | The files written so far, by sum, so that repeats become hard links |
| `/home/.roslin-previous/SAVED` | The sum of each copy kept, by which the last line of `LIST` is believed or dropped after a cut-off update |
| `/home/.roslin-previous/SYSTEM.last`, `SYSTEM.none` | The kept list before the update, or a mark that there was none |
| `/home/.roslin-previous/UNFINISHED` | Present while an apply is in progress |
| `/home/.roslin-previous/UNDO`, `BACK`, `REMOVE` | Working lists while `back` and `apply` run |
| `/roslin/.manifest` | The kept list |
| `/roslin/.old/` | Hard links to replaced files that a running process still uses, and the directories of applications taken out. `BOOT` holds the boot ID, and the directory is reset on a new boot |
| `/roslin/.deselected` | What was not chosen when the system was installed, one path a line. An update leaves it out |
| `/esp/roslin-prev.boot` | The boot ID of the start at which the previous initial RAM disc was kept, and its sum |
| `/roslin/VERSION` | `ROSLIN <release>, <8 hex> of <date UTC>`, `release <name>`, `commit <sha>`, `date <when>`, and an `uncommitted` line when the tree had changes |

`NOTES` belongs to the image, and an update of a machine installed from an image never sends it. The Mac mini beside BOX has no image: it is sent the build's `NOTES` when its own differs.

### 7.6 The debug store

The debug store holds the debugging data of programs that machines received. Its default place is BOX's `caches/roslin-debug`.

- `ROSLIN-DEBUG-STORE` marks the directory as a store and records the `llvm-objcopy` version.
- `.build-id/ab/cdef….debug` holds one program's debugging data, named by the first two and the remaining 38 hexadecimal digits of its build ID. The store keeps it with its debug sections compressed by zstd.
- `kept/<label>.<YYYYmmddTHHMMSSZ>.<cpu>.ids` lists the build IDs of one build that a machine received.

### 7.7 The initial RAM disc

`tools/mkinitramfs.py` writes a newc cpio archive. It holds the directories `dev`, `proc`, `sys`, `tmp` and `host`, the character device `dev/console` (5, 1, mode 0600), `init` (mode 0755), any extra `PATH=FILE` entries (mode 0755) with the directories above them, and the `TRAILER!!!` record. Inode numbers start at 1001.

### 7.8 The disc image

Every image but the Raspberry Pi's has this partition table:

| Partition | Type | Contents | Size |
|---|---|---|---|
| 1 | `ef00`, FAT32 | The EFI system partition (ESP), from sector 2048 | `ROSLIN_ESP_MIB`, 512 MiB by default, and more when the kernels need it |
| 2 | `8300`, ext4 `roslin-sys` | "ROSLIN system", mounted read-only at `/roslin` | Computed |
| 3 | `8300`, ext4 `roslin-home` | "ROSLIN home" | At least `ROSLIN_HOME_MIB`, 1024 MiB by default, and twice what Home holds plus 512 MiB |

The disc has 1 MiB free at each end. The ESP holds `EFI/BOOT/BOOTX64.EFI` (systemd-boot), `roslin.efi` (the kernel), `roslin.cpio.gz`, `loader/loader.conf`, the boot entries and `NOTES.TXT`. The disc for all the Macs has a kernel `roslin-<machine>.efi` and entries for each. A disc for QEMU has no loader: QEMU loads the kernel, the initial RAM disc and the command line from the files beside the image.

The Raspberry Pi's card has an MBR and a FAT32 boot partition with the board's firmware, `config.txt`, `cmdline.txt`, the kernel, the initial RAM disc and the device trees (`docs/RASPBERRY-PI.md`). Its system and Home partitions are the second and third, as here.

A boot entry has this form:

```
title T
linux /roslin.efi
initrd /roslin.cpio.gz
options roslin.sysuuid=U roslin.homeuuid=V <machine options> <extra>
```

## 8. Behaviour

### 8.1 The host build

1. The Makefile rewrites `out/gen/curdir` only when the checkout's path changes. Objects depend on it, because `ROSLIN_DEFAULT_RES` and `GPB_BLOCKS` compile the path in.
2. `PATH` starts with `tools/zigwrap`. `SHELL` is `/bin/../bin/sh`, which makes make 3.81 send every recipe to the shell, so the wrapper is always found.
3. The C++ files of `LIB_SRC` are compiled with `-std=c++20 -O2`, libc++ hardening at the extensive level, `-DSK_RELEASE`, and include paths for Skia, `proto`, `libriscos`, `wimpd`, `declaritive` and `gfx`.
4. Declaritive's `json.c`, `spec.c`, `layout.c` and `links.c`, and the C files of `DECL_PORT`, are compiled with `-std=c11 -O2`.
5. `ar` makes `out/host/lib.a`. Each program in `PROGS` links against `lib.a`, `skpdf.a`, the Skia host libraries and the CoreFoundation, CoreGraphics, CoreText, ImageIO and ApplicationServices frameworks.
6. The `appdir` macro copies a program to `!Name/!RunImage.new` and renames it to `!RunImage`. The rename leaves a running program's file intact, so macOS does not kill it. The macro then copies `!Sprites,ff9` and runs `tools/appicons.py`.
7. The `rosappdir` macro runs `tools/rosapp-config.py` over `rosapp.mojo` and the application's Mojo source, which writes `AppConfig`, `!Boot` and `!Run`. It copies the BOX application's `!SpritesV,a6f`, copies `res/TypeSprites/<Name>,ff9` as `Types,ff9` when it exists, and copies the BOX application's other files except its `!Boot`, `!Run`, `!Build`, `Rebuild`, Mojo sources and engines. It then copies the shell `rosapp` as `!RunImage` and runs `tools/appicons.py`.
8. `out/<t>/.appicons` reruns `appicons.py` on every `!` directory when `res/AppIcons/SpritesV,a6f` or the tool changes.

### 8.2 The Linux build

1. For each target, the `linux_target` macro compiles with `zig c++ -target <t>-linux-musl`, the same flags as the host and `-DSK_R32_SHIFT=16`, and archives with `zig ar`.
2. `libriscos/roslin-lib.mk` links libriscos, Declaritive, the look and Skia, compiled position-independent into `out/<t>/pic`, as `out/<t>/roslin-lib/libroslin.so.N`. The programs of `SHARED_PROGS`, the desktop's tasks and the ROSAPPS shell among them, are linked on it, with musl's loader in `/roslin/lib` as their interpreter (`docs/DYNLOAD.md`). Each other program of `PROGS` is linked static against `lib.a`, the program's extra objects (`EXTRA_<t>_<prog>`) and the Skia libraries for that target.
3. Each link passes through the zig wrapper, as section 8.3 describes.
4. The `init_target` macro builds `roslin-init` from `init/roslin-init.cpp`, the C files of `init/` and BOX's platform files. It passes `dhcp_linux.c` through `sed` so that it writes `/run/roslin/net/resolv.conf`, and then checks with `grep -q` that the edit took place. `tools/mkinitramfs.py` then writes `out/<t>/roslin.cpio`.
5. Staged ports are built in two steps. A `*-stage.py` script writes the staged sources and a `.staged` stamp, mostly under `out/gen`, and the Makefile then builds a `.built` or `.a` output for each target. `.SECONDARY` keeps the intermediate files, so that `make -q` does not report them stale later.

### 8.3 Linking and the debug split

```mermaid
sequenceDiagram
    participant M as make
    participant W as tools/zigwrap/zig
    participant Z as real zig
    participant D as tools/debug-split.sh
    M->>W: zig c++ ... -o out/x
    W->>Z: link to out/x.linkedPID with --build-id=sha1
    Z-->>W: status
    W->>D: file CPU out/x.linkedPID out/x
    D->>D: llvm-objcopy --only-keep-debug
    D->>D: strip, add .gnu_debuglink, check .debug_info is gone
    D->>D: rename the result to out/x
    D-->>W: status
    W->>W: remove the old program's debug file
    W-->>M: status
```

1. The wrapper acts only on `zig cc` or `zig c++` with `-target aarch64-linux-…` or `x86_64-linux-…` and `-o`, and without `-c`, `-r`, `-Wl,-r`, `-E`, `-S`, `-M`, `-MM`, `-fsyntax-only` or `--version`. It leaves alone the outputs `conftest*`, `a.out`, `null`, `*.o` and `*.a`. A shared object is split as a program is. It passes every other call to the real zig unchanged. It links to `<out>.linked<pid>` with `-Wl,--build-id=sha1`, and its EXIT trap removes that file however it ends.
2. `debug-split.sh file` copies the debugging data to `out/<cpu>/debug/.build-id/<2>/<38>.debug` with `llvm-objcopy --only-keep-debug`.
3. It strips the program into `<out>.split<pid>` with `--strip-debug --add-gnu-debuglink`, or with `--strip-all` under `ROSLIN_DEBUG=none`, and checks that no `.debug_info` section is left. It then renames the result to the program's real name. Under `full`, or for a program with no debugging data, it only renames the linked file.
4. The wrapper deletes the debug file of the program it replaced when the build ID changed.

`debug-split.sh` has further modes:

- `tree` splits every ELF file under a staged directory. It skips `debug/`, `CMakeFiles/` and `gl/`, except `gl/usr/bin/roslin-present`. A program that has debugging data and no build ID makes it return 3.
- `keep` copies a build's debug files to the store, compressed, writes a list `kept/<label>.<stamp>.<cpu>.ids`, and keeps only the newest `ROSLIN_DEBUG_KEEP` lists of that label. It then removes every debug file in the store that no list names. It refuses to use a non-empty directory that lacks the `ROSLIN-DEBUG-STORE` marker. With `ROSLIN_DEBUG_KEEP=0` it does nothing.
- `gc CPU` removes the debug files in `out/CPU/debug` that no program under `out/CPU` names.
- `stale CPU [--remove]` names the programs under `out/CPU` that are not in the state `ROSLIN_DEBUG` asks for. With `--remove` it deletes them, so that the next `make linux` links them again.
- `id FILE` prints a program's build ID.

A faulting program logs `build ID` followed by offsets. `tools/symbolise.sh` looks the build ID up in `out/*/debug`, in the store or under `ROSLIN_DEBUG_PATH`, and runs `llvm-symbolizer` over the offsets.

```mermaid
stateDiagram-v2
    [*] --> Linked : zigwrap link
    Linked --> Split : debug-split.sh file
    Split --> Kept : debug-split.sh keep
    Split --> Collected : debug-split.sh gc, no program names it
    Kept --> Collected : no kept list names it
    Collected --> [*]
```

### 8.4 Choosing suites

`suites_select()` in `tests/suites.sh` chooses the rows:

1. awk reads `tests/suites.tab`, skipping comments and blank lines. A row with fewer than six columns, or a duplicate suite name, is an error.
2. A row is chosen when no words were given, or when a word equals its suite, its program or one of its tags.
3. A row tagged `manual` is chosen only by its own name.
4. The host limit (column 4) or the box limit (column 5) is taken, and rows with `-` there are dropped.
5. A word that names no suite, program or tag in the table makes the status 2.
6. Each chosen row is written as `suite program args limit`.

`suites_needs()` lists the parts a suite needs beyond its program:

- The `engines` kind needs `engines/rosapps-stub` and `engines/rosapps-scribe`.
- For the `apps` kind, a capitalised word W needs `!W/Engine-<cpu>`.
- Some lower-case words name the engines of the applications they open: `ole` needs Canvas and Present, `bars` needs FloorPlan, `metropole` and `metropolegl` need Metropole, `moviesgl` needs Movies, `keepa` to `keepd` need the editors whose unsaved work they lose and recover.
- Some name a program: `declpy` and `view3dpy` need `!Python3`, `lispprobe` and the other `lisp` words need the engine of `lisp-probe`, and `scenery` needs `scene-probe`.

`suites_passed()` accepts a log that holds `ALL PASSED: 0 failed` or `PASS: 0 failed` and no line starting `FAILED`, no `AddressSanitizer` and no `runtime error:`.

### 8.5 A host run

1. `tests/run-host.sh` selects the rows and deletes the old `test.log` and `result` of each chosen suite.
2. It refuses with status 99 if no chosen suite runs on the host, if wimpd, soundd, wimpctl or a suite's program is missing, if `make -q` reports the default host build stale, if `tests/mac-compilers.sh` finds a wrong compiler, or if `tools/applist.sh --stale` finds a leftover application directory.
3. A suite that lacks one of the parts `suites_needs()` names is reported `NOT RUN` and counted.
4. Up to `ROSLIN_JOBS` suites run at once. `run_one()` sets the suite's environment (section 11.3).
5. It starts soundd with `ROSLIN_SOUND=file:<out>/sound.wav`, and wimpd with `--theme Classic --control`. It waits up to 10 s for wimpd's socket.
6. It runs the program under `perl -e alarm` with the suite's limit multiplied by `ROSLIN_TIME_SCALE`. Status 142 means the time limit fired. It writes `STATUS SECONDS` to the result file.
7. It sends `wimpctl quit`, sleeps 0.3 s and kills wimpd and soundd.
8. A failed suite's log is shown through the first 20 lines that match `^FAIL`, `run-host.sh:`, `AddressSanitizer`, `runtime error` or `did not start`.
9. It prints the GATE line and exits with the number of failed and not-run suites, at most 98. When no suite could be run at all, it refuses with status 99 instead.

```mermaid
stateDiagram-v2
    [*] --> Selected
    Selected --> NotRun : a needed part is missing
    Selected --> Started : wimpd and soundd up
    Started --> Running : under the alarm
    Running --> Result : status and seconds
    Result --> Pass : status 0 and log accepted
    Result --> Fail : otherwise
    NotRun --> [*]
    Pass --> [*]
    Fail --> [*]
```

A refusal with status 99 can happen before any suite is selected for running.

### 8.6 A box run

1. `tests/run-box.sh` maps `arm` to `aarch64` and `intel` to `x86_64` and selects the box rows. It stages the program of every box suite, whether or not that suite is chosen.
2. It refuses if a program is missing, if `make -q linux` reports the build stale (or, for a build that the Linux builder made, if `out/BUILT-IN-VM` does), or if stale application directories exist. Its `cp` wrapper refuses the whole run on any failed copy, with `staging failed: cp <dest>`.
3. It stages `out/box-<arch>/share/RL`. Programs are copied with the `,e1f` suffix, which marks an ELF file. wimpd goes to `RL/wimpd,e1f`. `RL/apps` gets the filer, RISC OS's applications, the languages, the games, every ROSAPPS and own application, and the test helpers. `RL/res` gets the themes, Wimp sprites, fonts, wallpapers, SparkFS, dictionaries, sounds, the SoundFont and the Toolbox resources. Samples, the Draw files, archives and Toolbox resources that `stage4test` reads, the SDK when a suite needs it, private corpora when `ROSLIN_PRIVATE` is set, and 0 A.D. data are also staged.
4. Resource directories are copied under a `.new` name and then renamed, so that a copy cut short by a full disc is never used. The applications are staged afresh for every run.
5. A part that only some suites need is handled by `lack()`, which writes `suite why` to `suites.notrun`. Any other missing part refuses the run.
6. It writes the forwarded ports in `RL/apps/hostports`, and `suites.run`, `suites.big`, `suites.setup` and `suites.token`. Each line of `suites.run` is `<suite> <limit> RunBox HostFS::Host.$.RL.<prog> --box /host/RL/out/<suite> /host/RL/wimpd,e1f /host/RL/res <arg> <words>`.
7. For `arm`, it takes a box slot with `tools/boxslot.sh take`, retrying every 30 s for up to `ROSLIN_SLOT_WAIT` seconds. Its EXIT trap kills QEMU and releases the slot.
8. For `printtest`, it starts two `ippeveprinter` stand-ins on ports from 8640 + 2 × (slot letter − `A`). One accepts PDF and PWG Raster, the other PWG Raster only.
9. It starts QEMU through BOX's `run/run-qemu.sh` with no display, no sound and no MIDI, the share and a WebKit root, and runs `tests/box-suites.sh arm` against the slot's SSH port. A box has 4 GB of memory, and 6 GB when a suite uses the SDK (`ROSLIN_BOX_MEMORY` sets it).
10. For `intel`, it takes an Intel build host slot with `macpro-slot.sh`, writes `remote.sh`, copies the amd64 WebKit root that `WPE_AMD64_EXT4` names, if any, when its size differs, and sends the share as a tar to `/tmp/roslin-wimptest-<slot>` on the Intel Mac. `remote.sh` takes a box slot there, starts QEMU through `run/run-x86_64.sh` and runs `box-suites.sh intel`. The runner runs `remote.sh` under an alarm of the sum of the limits plus 600 s, fetches the pictures and logs, removes the remote directory (or keeps it under another name when a copy back failed), and reports the Intel Mac's GATE line.

`tests/box-suites.sh` drives the box once it is up:

1. It waits for `Echo up` over SSH, trying 60 times 2 s apart, then waits 5 s more. It refuses with status 99 when the QEMU of the run (`BOX_QEMU_PID`) has ended, and when the box does not give back `RL/boxtoken`, for then the box on that port is another run's.
2. It runs the setup commands, and then `JOBS` suites at once, but one suite of `suites.big` at a time, each under its limit. Status 142 means the time limit.
3. An SSH status of 255 with no `PASS` or `FAIL` in the log is retried up to 3 times.
4. On a pass it prints the log lines that report timings. On a failure it prints the first 20 lines matching `FAIL`, `failed` or `box-suites.sh:`.

`tests/gate-boxes.sh arm|intel` runs the same suites in several boxes, each a run of `run-box.sh` with a slot of its own and the directory `out/box-<arch>`, `out/box-<arch>-2` and so on:

1. It chooses the rows as `run-box.sh` does, and shares them out so that the boxes end together, by the times in `tests/suites-long.txt`. A suite that is not there counts as 10 s.
2. It starts `ROSLIN_BOXES` boxes (2 by default, 1 to 9) with `ROSLIN_BOX_JOBS` suites at once in each.
3. When one to ten suites fail, it runs them again, one at a time in each box. One that passes then counts as passed, and the GATE line names it. More than ten failures stand, and so does every failure with `ROSLIN_GATE_AGAIN=0`.
4. A box that was refused, or a suite with no result, is never a pass. Its own files are in `out/gate-<arch>`.

```mermaid
sequenceDiagram
    participant R as run-box.sh
    participant S as boxslot.sh
    participant Q as QEMU box
    participant B as box-suites.sh
    R->>R: stage share/RL, write suites.run
    R->>S: take
    S-->>R: slot and SSH port
    R->>Q: run/run-qemu.sh
    R->>B: arm PORT suites.run LOGDIR
    B->>Q: ssh: Echo up, then the run's mark
    B->>Q: ssh: RunBox suite, in parallel
    Q-->>B: logs and status
    B-->>R: GATE line
    R->>Q: kill (EXIT trap)
    R->>S: release
```

### 8.7 A metal run

1. `tests/run-metal.sh` takes the lock `lock-mini2018`, `lock-macbook` or `lock-m4air` under BOX's `pub/` by `mkdir`, and writes its owner and log. With `ROSLIN_METAL_LOCK_HELD=1` it accepts a lock its caller holds.
2. It refuses unless the machine's control shell answers `echo up` and `/run/rosgd-heat` on the machine is less than 60 s old. It finds a ROSLIN machine by the presence of `/roslin/bin`.
3. It stages through `run-box.sh intel` (`arm` for the M4 MacBook Air), which exits after staging when `ROSLIN_METAL_RL` is set. `ROSLIN_METAL_RUN` prefixes each command with `ROSLIN_PRINT_FILES_ONLY=1 taskset <mask>`.
4. It copies the share to `/disc/.box/roslin` on a BOX machine, or `/home/.roslin-suites` on a ROSLIN machine. It refuses if `RL` is already there.
5. It runs `box-suites.sh` against `box@<host>` on port 2222, with 5 tries for `echo up`. The logs go straight to `out/metal-<m>`, where `<m>` is `mini`, `macbook` or `air`. The suites that need what only a QEMU box has, such as `fw-rules` and `rosapps-movies-gl`, are reported `NOT RUN`. Each suite is given sound and keyring sockets that do not exist, so that none reaches the machine's own.
6. It fetches the pictures into `out/metal-<m>/share/RL`. With `ROSLIN_METAL_STAGED=1` the share is one that another machine staged, and the words are names of suites. Its EXIT trap kills every process started from the share, removes the share and the suites' `/tmp/roslin-<suite>-*` files from the machine unless `ROSLIN_METAL_KEEP` is set, and releases the lock only if this run took it.

### 8.8 The gate

1. `tests/gate.sh` prints the commit and whether the tree has changes, then runs `tests/deps.sh check`. The gate reports what has moved and goes on.
2. It runs `make`, and `make linux` and `make sdk` when `arm` or `intel` is a target. A build failure ends the gate with `GATE gate: not run (status 99)`.
3. When `intel` is one of several targets, it starts the Intel run in the background first.
4. It runs the targets in the order `GATE_TARGETS` gives them. `host` runs once for `quick`, or twice for `full`, the second time as `host-again`. It then waits for `intel`. Each target's output also goes to `out/gate/<target>.log`.
5. `account()` takes each target's last GATE line, records `not run` when the status was 99, and adds the names of the suites that were not run.
6. A full gate with no words and a total of 0 runs `tests/deps.sh write`, and asks for `deps.lock` to be committed when the file has changed.
7. The exit status is the total, at most 99.

### 8.9 Sanitizers and the fuzzer

1. `tests/check.sh` copies the engines, `scene-probe`, `synthrender` and each application's `Engine-*`, `Scene-*` and `Synth-*` files from `out/host` to `out/check`. GamePane, GraphTask and BASIC are left out.
2. It runs `run-host.sh` with `ROSLIN_HOST=check`, a time scale of 4, 4 jobs and `UBSAN_OPTIONS=print_stacktrace=1`.
3. It collects the `runtime error:`, `ERROR: AddressSanitizer` and `SUMMARY:` lines, strips process IDs and addresses, and writes counts to `out/check/findings.txt`. It exits 1 when no suite failed but findings exist.
4. `tests/run-tsan.sh` runs wimptest, surftest, composebench, layertest and robusttest by default, with a time scale of 5, 2 jobs and `TSAN_OPTIONS=halt_on_error=0 second_deadlock_stack=1`. It counts `WARNING: ThreadSanitizer` reports.
5. `tests/run-fuzz.sh [COUNT] [SEED]` builds `wirefuzz`, `wimpctl` and `out/check/wimpd`, and exits 1 when that fails. It starts `out/check/wimpd` with `--display mem` and runs `out/host/wirefuzz` against it under an alarm of `ROSLIN_FUZZ_ALARM` seconds. The count defaults to 1000000 packets and the seed to 72. The run passes only if wirefuzz passes, wimpd is still alive at the end, wimpd quits with status 0 when asked (it is killed after 20 s), and wimpd's log holds no sanitizer report. The output goes to `out/fuzz`.

### 8.10 Building an image

`tools/build-image.sh` takes one of these machines:

| Machine | What it makes |
|---|---|
| `macbookpro16` (the default) | A disc for the 16-inch MacBook Pro (2019) |
| `macpro` | A disc for the Mac Pro (2013) |
| `macs` | One installer disc for the three Intel Macs, with each one's kernel and entries. The loader waits for a choice |
| `macmini2018` | A staged tree only, for `push-beside.sh` |
| `qemu-arm`, `qemu-x86` | A disc for our QEMU on Apple silicon or on an Intel Mac, with the kernel, the initial RAM disc and the command line in files beside it |
| `rpi` | A card for the Raspberry Pi 4 and Pi 5, or for the Pi 400 alone with `ROSLIN_RPI_BOARDS=pi400` |

`qemu-arm` and `rpi` hold the `aarch64` programs, the others the `x86_64` ones.

1. It chooses the machine's options. For `macbookpro16` they are `rosgd.tempmax=78 rosgd.ntp roslin.sound=choice reserve_mem=4M:4096:oops ramoops.mem_name=oops ramoops.ecc=1 ramoops.record_size=0x40000`. `macmini2018` has `rosgd.ntp roslin.sound=choice`, and the QEMU discs have `console=hvc0 roslin.hostweb=1`.
2. It requires `ROSLIN_SSH_KEYS` unless it only stages or makes a public image: the file must exist, hold at least one key and contain no `PRIVATE KEY`. It requires the kernel, the loader, `mke2fs`, `roslin-init`, wimpd, mtools and gptfdisk, requires `make -q linux` to succeed, and reads the kernel's build number from the `rosgd-build` string in it.
3. When it only stages, it computes a stamp over the checkout's head, status and diff and over every input: `out/<cpu>` (without `sdkobj` and `debug`), `out/gen`, `res`, `tools`, `init`, the kernel, the loader, the keys, the SoundFont, BOX's caches, Skia, Declaritive's headers, `out/image/in`, the stick's documents, the films and the private corpus. `ROSLIN_SOURCE_COMMIT` gives the commit when it is set. `tools/updateplan.py stamp` counts each file by its name, size, time and mode, and adds the `ROSLIN_*` environment words except those that only say where an update goes. If the stamp matches and the staged tree and its sums exist, it reuses them and exits 0.
4. It stages `sys/bin` with the system programs: wimpd, wimpctl, soundd, soundctl, filer, filer_action, taskwindow, runarm32, runarm26, roslin-ipp, roslin-btd, roslin-netd, roslin-shares, roslin-keyring, roslin-services, roslin-fw, nft, roslin-fetch, roslin-getdata, roslin-tls, roslin-archive, roslin-printers, homemerge, maclink, roslin-model, roslin-synth, roslin-media, roslin-dap and apidoc, `beatdropd` on an Arm disc, and roslin-install, roslin-firmware and roslin-growhome when they are built. It stages `sys/res` with the themes, Wimp sprites, fonts, wallpapers, dictionaries, sounds, the archive and file type icons, the compiled word lists, the Toolbox's resources and the API database, `sys/Services` with the services that come with ROSLIN, and `res/Synth` with the General MIDI SoundFont and its licence when the store has them.
5. It takes the application directories from `tools/applist.sh`. `!Pinboard`, `!TaskManager`, `!Help`, `!Display`, `!Unlock` and `!Clipboard` go in `bin`, and the rest, `!Keyring` and `!HardKey` among them, in `Apps`. `project` goes in `bin` and its templates in `share/templates`. `roslin-hardkey` and the e2fsprogs programs go in `bin`, and `libroslin.so.N`, the hardware key's shared libraries, musl's loader and the 3D view's engine `roslin-3d` in `lib`. `tools/mkfolders.py` writes the folders in which the Filer shows `Apps`. `tools/antiq-pair.sh` must pass, and the game pane's processor and GPU engines must be of one build.
6. It builds the SDK into `sys/sdk`. It hard-links files that are identical: `make` into `bin`, the `clangd` and `mojo-lsp-server` copies, and every `!RunImage` in `Apps` that equals `rosapp`.
7. When `roslin-present` is built, it unpacks the Mesa root into `sys/gl`, unless it only stages or `ROSLIN_GL_ROOT=none`, and then adds `roslin.present=on` to the default entry of a Mac's disc. `none` is the default for `qemu-arm`, `qemu-x86` and `rpi`. `ROSLIN_GL_SOFT` names a smaller root with Mesa's software drawing for a QEMU disc. Every program in the root must be for the image's processor. The root is given its mount points, its MIME database (`update-mime-database`) and the mark `.whole`. It copies `roslin-present` into `gl/usr/bin`. It copies the public keys of `ROSLIN_SSH_KEYS` into `ssh/authorized_keys`, which is empty without them. An image that is not public also gets a host key of its own in `ssh/`, for a protected Home that opens only after the control shell has started.
8. It writes `NOTES` and `VERSION`, copies the installer's glibc disc tools into `sys/install/tools` (but not on the Pi's card), and runs `debug-split.sh tree`, tolerating status 3. It makes `home` from `res/Home`, the samples gallery and the language samples of `tools/mksamples.py`, the sites of ROSLINLANG and of this specification, and, when `ROSLIN_WIFI_FIRMWARE` names a store, the Macs' Wi-Fi firmware. A copy of it goes in `sys/install/home` with `home.list` and `home.history`, for the installer and for `homemerge`. `tools/mkcatalogue.py` writes `sys/install/catalogue`.
9. It writes the ESP's files. `roslin.cpio.gz` is `gzip -9 -n` of the initial RAM disc with `usr/bin/ros` and `usr/bin/roslin-update` added. `loader.conf` is `default 00-roslin*`, `timeout 5`, `console-mode keep`, `editor no`. It also writes `loader.conf` and the kernel options to `sys/install`, for the installer.
10. It writes the entries. For `macbookpro16` they are `00-roslin` with `roslin.gpu=amd`, `10-roslin-intel` with `roslin.gpu=intel`, both with the presenter's word, and `20-roslin-safe` with `roslin.gpu=none`. The Mac Pro's second entry is `10-roslin-own`, with no presenter, and the mini has the first and the last. On the `macs` disc each entry's name starts with its machine's, and it carries `roslin.machine=<machine>`. `tools/dyn-check.py` then refuses a tree in which a program needs a library that is not there.
11. When it only stages, it writes the sums with `updateplan.py`, then the stamp, and exits.
12. Otherwise it sizes the system partition as the staged size in KiB × 1.15 / 1024 + 200 MiB, rounded up to a multiple of 256 MiB, or `ROSLIN_SYS_MIB` when that is larger. `mke2fs` makes it as ext4 with `-O ^orphan_file`, 4096-byte blocks, label `roslin-sys`, `-m 0`, `root_owner=0:0` and `-d` the staged tree. `debugfs` sets user and group 0 on every file. The home partition is made the same way with label `roslin-home`. For `rpi`, `tools/rpi-disc.sh` then lays out the card, and the steps for the ESP and the partition table do not apply.
13. `mformat` makes the ESP as FAT32 with the volume label `ROSLIN`, and the kernel is copied first so that it is not fragmented.
14. `sgdisk` writes the partition table with the chosen UUIDs, as section 7.8 shows.
15. It writes `.sha256` and `.txt`, then runs `debug-split.sh keep` with the machine's name as the label, or `trial` when `ROSLIN_IMAGE_NAME` is set.

```mermaid
stateDiagram-v2
    [*] --> Stale
    Stale --> Staging : stamp differs or ROSLIN_RESTAGE
    Staging --> Staged : sums written, then stamp written
    Staged --> Staged : stamp matches, reused
    Staged --> Stale : an input changes
```

The stamp is written after the sums, so a staging cut short leaves no stamp and is never reused.

With `ROSLIN_PUBLIC=1` the image may be handed on (`docs/PUBLIC-IMAGE.md`). It is made for `macs`, `qemu-arm`, `qemu-x86` or `rpi`. It takes no SSH key, no Wi-Fi firmware of Apple's, no test applications and no samples gallery, and the build takes out the applications and manuals that are not ours to give. The build stops when a key is staged, or when `tools/check-public.py` finds a file whose SHA-256 is that of a private input, or a part with no licence in `tools/public-licences.tab`. The control shell of such an image is off until the person at the machine turns it on in !Services.

### 8.11 Updating a machine

`tools/push-update.sh` prepares the update on the Mac:

1. `machine_ssh_need()` refuses a host whose key is not pinned.
2. `build-image.sh` stages the tree with `ROSLIN_STAGE_ONLY` for `ROSLIN_MACHINE`, which is `macbookpro16` by default. The machine must show `/roslin` as ext4 in `/proc/mounts`.
3. It forms three lists. "here" is the staged sums without `ssh/` and any file named `NOTES`. "there" is the SHA-256 of every file under `/roslin` on the machine, skipping `gl/` except `gl/usr/bin/roslin-present`. "last" is the machine's kept list.
4. `updateplan.py plan` writes `MANIFEST` (files that differ or are new), `gone` (files on the machine that the build lacks), `gone-apps` (application directories with no file in "here") and `gone-files` (from "last", or from the known leftovers when there is no kept list). `push-update.sh` refuses a staged tree with no application. When more than 4 applications are gone, it takes none out. With `ROSLIN_UPDATE_ONLY`, only the named files are sent and nothing is removed.
5. A new initial RAM disc is sent when the SHA-256 of `/esp/roslin.cpio.gz` differs.
6. It runs `roslin-update grow`, so that the system's file system fills its partition. Then it sends the sizes, and in `ROOM_LIST` the paths to be replaced or removed, to `roslin-update room`. Each file counts as its size in KiB, rounded up, plus 4 KiB, and each file sent adds 1 KiB for its tar header. The check covers `/home/.roslin-update`, `/home/.roslin-previous`, `/roslin` and `/esp`. Places on one file system are counted together, and a file system's free space includes what the update frees there first. `REFUSED: not enough room` stops the update, except under `--look`.
7. With `--look` it reports and exits, and grows nothing. Otherwise it writes `/home/ReleaseNotes,fff`, and adds the Wi-Fi firmware files that Home lacks when the staged Home has them. The release's samples and manuals go with the system, as `install/home`, and `homemerge` brings Home up to date at the desktop's next start.
8. It sends `SYSTEM` unless `ROSLIN_UPDATE_ONLY` is set or the list equals the machine's kept list. When there are no files, no initial RAM disc, no gone applications and no `SYSTEM` to send, it prints `nothing to do` and ends.
9. It builds `up/` with `MANIFEST`, its special lines, `files/` and `esp/`, sends it as a tar to `/home/.roslin-update`, and runs `roslin-update apply` with the SHA-256 of `MANIFEST`. It then prints the first line of the machine's `/roslin/VERSION`.
10. Afterwards it runs `debug-split.sh keep` with the machine's name as the label, or `rig` when `ROSLIN_UPDATE_PORT` is set.

`roslin-update apply` makes the change on the machine:

1. It refuses if `/roslin` is not an ext4 mount, if the `MANIFEST` sum differs from the one given, if a stale hibernation image cannot be forgotten, if any path is absolute or has a `..` part, or if a `gone:` line names anything but an application's own directory. It leaves out what `/roslin/.deselected` names. It checks every staged file against its sum, refuses a staged initial RAM disc or SYSTEM list that `MANIFEST` does not name, and refuses a sent file that SYSTEM does not list.
2. It grows the system's file system to its partition when 64 MB or more is unused, checks room again, ignores the PIPE and HUP signals, remounts `/roslin` read-write and creates `UNFINISHED`. When the last update was cut off, it keeps that one's copies and `LIST` and adds to them, so that `back` undoes both.
3. For each file, it copies the old one to `prev/files`, logs `old` or `new` in `LIST`, writes `<path>.new`, syncs, verifies the sum and renames it into place. A sum it has already written becomes a hard link. A file that a running process maps or holds open is hard-linked into `.old/<n>` first, so that the process keeps its file. A file where the update has a directory is kept and removed first. A directory where the update has a file is taken out whole, but never one at the top of `/roslin` or a guarded one, for which the update is refused.
4. It copies each gone application to `prev/gone`, logs it as `gone`, and moves its directory into `/roslin/.old/<n>`.
5. With a SYSTEM list, it removes the files that the kept list names, that SYSTEM does not name, that are not guarded and that exist under exactly that name. On a machine with no kept list, it considers only the known leftovers. It keeps copies in `prev`, logs them as `removed` and removes the directories they leave empty. If the removals would exceed a quarter of the kept list, it removes nothing and keeps the old names listed. It then writes `.manifest`. Without a SYSTEM list, it adds the names of the files sent to the kept list, if there is one, and removes nothing.
6. It gives root every file of the system and remounts `/roslin` read-only. On any failure, it prints `FAILED at <path>: putting back what was replaced` and `put_back()` restores what was replaced.
7. For a new initial RAM disc that differs from the current one, it copies the current one to `/esp/roslin-prev.cpio.gz` and verifies it. It leaves the kept one alone when the machine booted from it, and when `/esp/roslin-prev.boot` shows that the current one was put in since the machine started and so has started nothing. It writes the entry `90-roslin-previous.conf`, made from the default entry (or from `roslin.conf` beside BOX), titled "ROSLIN, the previous initrd", with `/roslin-prev.cpio.gz` and `roslin.initrd=previous`. It writes the new one as `roslin.new`, verifies it and renames it.
8. It clears the staging directory and removes `UNFINISHED`.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Staged : tar into /home/.roslin-update
    Staged --> Idle : REFUSED, nothing changed
    Staged --> Applying : checks pass, UNFINISHED made
    Applying --> Applied : all files verified and renamed
    Applying --> RolledBack : a step fails, put_back
    Applying --> CutOff : power lost
    CutOff --> Applying : pushed again
    Applied --> Restored : roslin-update back
    RolledBack --> Idle
    Applied --> Idle
    Restored --> Idle
```

`roslin-update back` refuses while a stale hibernation image cannot be forgotten. Otherwise it restores the files that `LIST` records and the kept list from before the update, and files with equal contents go back as hard links to one copy. `roslin-update status` warns when `UNFINISHED` is present, and reports the first line of `VERSION`, the `LIST` of the last update and the initial RAM discs on the ESP. `roslin-update forget-image` takes the hibernation mark off any swap header that holds one. `roslin-update grow` grows the system's file system with the system's own `roslin-resize2fs`. A machine that booted with `roslin.initrd=previous` keeps its previous initial RAM disc untouched on the next apply.

### 8.12 Installing beside BOX

On the Mac mini, ROSLIN lives beside BOX. `tools/push-beside.sh` writes `ROSLIN/sys` and `ROSLIN/home` on BOX's data partition, sends the Mesa root once into `ROSLIN/sys/gl`, and checks every file sent against its sum. On BOX's ESP it writes `roslin.cpio.gz` and two entries, `roslin.conf` ("ROSLIN (beside BOX)") and `roslin-trial.conf` (with `roslin.fallback=10`). Both boot `/roslin-kernel.efi` when the ESP has one, and BOX's `/current.efi` otherwise. It does not change `loader.conf`. `--boot` sets the EFI variable `LoaderEntryOneShot` to `roslin-trial.conf` and reboots. The trial returns to BOX after 10 minutes unless `ros stay` is typed. `updateplan.py plan --beside` applies the same guards on the Mac and writes the `system` and `remove` lists. A gone application is moved into `ROSLIN/home/.roslin-previous/gone`. `ssh/` is sent only when `ROSLIN_SSH_KEYS` is given, and a machine without a key is refused without it. `ROSLIN_BESIDE_STAGED` names a tree staged already, and `ROSLIN_BESIDE_OPTIONS` the options for another machine: `macpro` is one it knows. Of what it replaces it keeps only the applications taken out, and it keeps no previous initial RAM disc.

### 8.13 Installing onto an internal disc

`roslin-install` with no option, or with `--dry-run`, reports what it would do and writes nothing but its log. It writes to a disc only with `--wipe-internal`, and only when exactly one disc is NVMe or SATA, not on USB, not removable, has a model starting `APPLE SSD` (or is a QEMU NVMe disc under a hypervisor), is not the boot disc, has nothing mounted, has 512-byte or 4096-byte sectors, and holds at least 8 GiB. It makes a GPT in the disc's sector size with a new 1 GiB FAT32 ESP (kernel first), a system partition holding a whole copy of the running one, and a new ext4 home on the rest. The system partition is the source's size rounded up to 256 MiB, and at least 32 GiB on a disc of 100 GiB or more, 16 GiB on one of 64 GiB or more. With `--hardkey` (or `--hardkey-fd FD` from !Install), Home is instead a LUKS2 volume that `roslin-hardkey install-enrol` makes for the keys enrolled before the disc was written, with the ext4 made inside it; if that fails, its header is zeroed and Home is a plain ext4, and the log says why ([the hardware key](../minor/M17-hardkey.md#33a-home-made-at-install)). `--choices FILE` leaves out what was not chosen in !Install, and records it in `/roslin/.deselected`. The new Home starts as `/roslin/install/home`. From the disc for all the Macs it takes only the machine's own kernel, entries and options, and refuses a machine that is not the one its entry names. `--disc`, `--protected-home`, `--keyboard`, `--ssh-key`, `--no-firmware` and `--progress` are described in [the init's chapter](K12-init.md#816-installing-on-the-internal-disc). It reads everything back and logs to `INSTALL.LOG` on the external ESP. The installer grows the copied system to fill its partition (`tools/grow_system.h`). `roslin-grow` does the same on a running system that has no `roslin-resize2fs`, by ext4's online resize ioctl.

## 9. Concurrency and resources

Suites run in parallel, and the default number of jobs depends on the runner.

| Runner | Default jobs |
|---|---|
| Host | 6 (`ROSLIN_JOBS`) |
| Box | 3 (`ROSLIN_BOX_JOBS`), of them one tagged `3d` |
| `gate-boxes.sh` | 2 boxes (`ROSLIN_BOXES`) with 3 in each |
| Metal | 2 (`ROSLIN_METAL_JOBS`) |
| ASan and UBSan | 4 |
| TSan | 2 |

Each suite owns its wimpd and soundd. On the host their sockets live in the suite's own output directory. In a box they are at `/tmp/roslin-<suite>-<what>`, named by `box_name()` in `tests/boxnames.h`. `own_name()` falls back to `box_name()` for a path of 100 characters or more, because a Unix socket path has a short fixed limit. The host runner reaps finished background jobs every 0.2 s. In `tests/gate.sh`, the Intel target runs alongside the host and Arm targets.

The rigs are shared, so access goes through locks:

- Box slots A to D, taken and released with `tools/boxslot.sh`, and waited for in 30 s steps.
- Intel build host slots, taken with `tools/macpro-slot.sh`. Remote directories are named by slot, as `/tmp/roslin-wimptest-<slot>`.
- Printer stand-in ports, derived from the slot letter.
- Metal locks, made by `mkdir` under BOX's `pub/`.

The EXIT traps of `run-box.sh` and `run-metal.sh` release slots and locks and kill QEMU by its process ID. In those runners HUP, INT, TERM and ALRM end a run with status 99. On the machine, `roslin-update` ignores PIPE and HUP, so a dropped SSH connection does not stop an apply.

## 10. Errors and failure

| Condition | Result |
|---|---|
| Missing or stale program, no slot, failed staging | The run is refused with status 99 and the GATE line says `not run` |
| A suite passes its time limit | Status 142 from the alarm. The log gets `<runner>: <suite> passed its time limit of N seconds`. The suite fails |
| SSH status 255 with no `PASS` or `FAIL` in the log | The suite is retried up to 3 times |
| The box does not give back the run's mark, or the run's QEMU has ended | The run is refused with status 99 |
| A private file, or a part with no licence, in a public image's tree | `build-image.sh: this tree is not fit to hand on (ROSLIN_PUBLIC=1)` |
| A needed part is missing for one suite | The suite is `NOT RUN` and counted with the failures |
| A staged copy fails | `staging failed: cp <dest>` and the box run is refused |
| A missing input to `build-image.sh` | The script runs under `set -eu` and stops with `build-image.sh: no <file>` |
| A manifest or checksum mismatch, a bad path, a stale hibernation image, lack of room | `roslin-update: REFUSED: ... nothing changed` |
| A failure during apply | `FAILED at <path>: putting back what was replaced`, then `put_back()` |
| An apply cut off by power loss | `UNFINISHED` remains. `status` warns, and the next push repairs the machine |
| A program with debugging data and no build ID | `debug-split.sh` returns 3, which `build-image.sh` tolerates |
| An interrupted link | The wrapper's EXIT trap removes `<out>.linked<pid>`, and `<out>` keeps its previous content, if any |
| A sibling checkout, tree or tool has moved | `tests/deps.sh check` lists each change and exits 1. The gate reports it and goes on |
| A sibling named by the Makefile that `deps.sh` does not know | `deps.sh write` and `check` fail |

A staging script that cannot apply one of its edits stops with an error rather than producing an unpatched source.

## 11. Configuration

### 11.1 Build variables

| Variable | Default | Meaning |
|---|---|---|
| `TREE_TOP` | `$(CURDIR)/../..` | The top of the tree, which holds `src/` and `caches/` |
| `SKIA` | `$(TREE_TOP)/caches/shared/skia-m157` | Skia's prebuilt libraries |
| `ROSAPPS` | `$(TREE_TOP)/src/A7232ToolChain/rosgd/ports/rosapps` | The ROSAPPS sources |
| `DECL` | `$(TREE_TOP)/src/declaritive` | The Declaritive checkout |
| `ANTIQUITY` | `$(CURDIR)/../Antiquity` | The Antiquity checkout |
| `BOXPLAT` | `../A7232ToolChain/rosgd/platform` | BOX's platform files |
| `HOST`, `HOSTCC`, `HOSTCXX` | `host`, `clang`, `clang++` | The host target and compilers, which `check` and `tsan` override |
| `TARGETS` | `aarch64 x86_64` | The Linux targets |
| `SHARED_PROGS` | The desktop's tasks and the ROSAPPS shell | The programs linked on `libroslin.so.N`. Empty, every program is static |
| `ROSLIN_DEBUG` | `split` | `split`, `full` or `none` |
| `ROSLIN_DEBUG_OUT` | `$(CURDIR)/out` | Where per-build debug files go |
| `ROSLIN_DEBUG_STORE` | BOX's `caches/roslin-debug` | The debug store |
| `ROSLIN_DEBUG_KEEP` | 4 | Builds kept for each label |
| `ROSLIN_LLVM_BIN` | `/opt/homebrew/opt/llvm/bin` | The LLVM tools |
| `ROSLIN_ZIG` | The next zig on `PATH` after the wrapper | The real zig behind the wrapper |
| `ROSLIN_SIBLINGS` | The directory above the checkout | Where `tests/deps.sh` finds the sibling checkouts |

`CARGO_ENV` sets `CARGO_TARGET_DIR=out/cargo`, the rust-lld linkers, `-Clink-arg=--build-id=sha1`, and `CC`, `AR` and `CXX` to ROSAPPS's zig wrappers for each processor. `GP_STAMP` is a 16-digit SHA-256 of the game pane's sources, from `tools/gp-stamp.sh`, compiled into its programs so that mismatched processor and GPU engines refuse each other.

### 11.2 Test variables

| Variable | Default | Meaning |
|---|---|---|
| `ROSLIN_TESTS` | | Suite words for the host runner |
| `ROSLIN_JOBS` | 6 | Host jobs |
| `ROSLIN_TIME_SCALE` | 1 | Multiplier for time limits |
| `ROSLIN_VERBOSE` | | Show full logs |
| `ROSLIN_HOST` | `host` | Which Mac build to test |
| `ROSLIN_BOX_SUITES` | | Suite words for the box runner |
| `ROSLIN_BOX_JOBS` | 3 | Box jobs |
| `ROSLIN_SLOT_WAIT` | 1800 | Seconds to wait for a box slot |
| `ROSLIN_BOXES`, `ROSLIN_GATE_AGAIN` | 2, 1 | The boxes of `gate-boxes.sh`, and whether it runs failures again |
| `ROSLIN_BOX_MEMORY` | 6 GB for a suite with the SDK | The box's memory |
| `ROSLIN_BOX_KERNEL` | | A kernel to boot in place of the box's own |
| `INTEL_HOST`, `ROSLIN_INTEL_TREE` | | The Intel build host's ssh name, and the tree's clone there |
| `ROSLIN_PRIVATE` | | Private corpora to stage |
| `ROSLIN_SAMPLES`, `ROSLIN_PARTS`, `ROSLIN_HD4`, `ROSLIN_0AD_CACHE`, `ROSLIN_SOUNDFONT` | | Optional parts to stage |
| `WPE_ARM64_EXT4`, `WPE_AMD64_EXT4` | | The WebKit roots for the boxes |
| `GATE_TARGETS` | `host arm` | The gate's targets. `intel` is optional |
| `ROSLIN_BOX_LONGEST` | | 1: the suites of `tests/suites-long.txt` go first. `gate-boxes.sh` sets it |
| `ROSLIN_BOX_KERNEL_ARM`, `ROSGD_INITRD_ARM` | | The Arm box's kernel and initial RAM disc alone |
| `MACPRO_SLOT_WANT` | the first free | The Intel build host's slot to take |
| `ROSLIN_TKSUITE_FILES`, `ROSLIN_TKSUITE_TRACE` | | Only these of Tk's test files, and a trace of the Wimp's events for each `wish` |
| `ARM32_*`, `ARMRUN_*` | | Debugging switches for the suites that run ARM programs, listed in `tests/run-box.sh` |
| `BOX_SSH_TO`, `BOX_SSH_UP`, `BOX_SSH_TRIES` | `root@127.0.0.1`, `Echo up`, 60 | How `box-suites.sh` reaches a machine. `run-metal.sh` sets them |
| `ROSLIN_FUZZ_ALARM` | 3000 | The fuzzer's alarm in seconds |
| `ROSLIN_METAL_JOBS` | 2 | Metal jobs |
| `ROSLIN_METAL_CPUS`, `ROSLIN_METAL_KEEP`, `ROSLIN_METAL_LOCK_HELD`, `ROSLIN_METAL_HOST`, `ROSLIN_METAL_STAGED` | | Metal run controls |

### 11.3 The environment a suite receives on the host

| Variable | Value |
|---|---|
| `ROSLIN_WIMPD` | The suite's wimpd socket |
| `ROSLIN_SOUNDD` | The suite's soundd socket |
| `ROSLIN_SOUND` | `file:<out>/sound.wav` for soundd |
| `ROSLIN_ROOT` | The checkout |
| `ROSLIN_RES` | Not set by the host runner. A box test program sets it to its RES argument |
| `ROSLIN_HOME` | `<out>/home` |
| `ROSLIN_SYNTH_BIN` | The music service program |
| `ROSLIN_PRINT_FILES_ONLY` | 1 |
| `ROSLIN_MDNS` | `off` |
| `BASENGINE_HURRY` | 1 |
| `ROSLIN_REPORTS` | `<out>/reports.txt`, where the tasks' error boxes are written as they are shown |
| `ROSLIN_3D_ENGINE`, `ROSLIN_MODEL` | The 3D view's engine and its model reader in the build |
| `ROSAPPS_FONTS` | `out/gen/fontset`, when it is made |
| `ROSAPP_KEEP_SECONDS` | 2, for a suite with the word `keep`: how often unsaved work is copied |
| `WIMPTEST_SELF`, `MENUTEST_SELF`, `KEYTEST_SELF`, `SURFTEST_SELF`, `NULLPACETEST_SELF` | The paths of those programs in the build |
| `ROSLIN_SWILOG`, `ROSLIN_SWI_TRACE`, `ROSLIN_SWI_PROFILE` | Set by rosappstest in a box, to log, trace and profile SWIs |
| `ROSLIN_DESKTOP_CPU` | Set by wimptest in a box, from the `+0` of the `wimptest-pinned` row, to pin the desktop to one processor |

### 11.4 Image and update variables

| Variable | Default | Meaning |
|---|---|---|
| `ROSLIN_SSH_KEYS` | | The public key file for the image |
| `ROSLIN_PUBLIC` | | 1: an image that may be handed on |
| `ROSLIN_RPI_BOARDS`, `ROSLIN_RPI_DTBS`, `ROSLIN_RPI_FIRMWARE`, `ROSLIN_RPI_WIFI` | | The Raspberry Pi's boards, device trees and firmware |
| `ROSLIN_KERNEL_<machine>` | `out/image/in/kernel-<machine>.efi` | Each Mac's kernel for `macs` |
| `ROSLIN_KINITRD` | | The kernel's own initramfs, under ROSLIN's, for the QEMU discs and the Pi |
| `ROSLIN_WIFI_FIRMWARE`, `ROSLIN_TEST_APPS`, `ROSLIN_IMPRESSION` | | Private parts for our own machines' images |
| `ROSLIN_KERNEL`, `ROSLIN_LOADER`, `ROSLIN_E2FSPROGS` | | Inputs to the image |
| `ROSLIN_ESP_MIB` | 512 | The ESP's size |
| `ROSLIN_HOME_MIB` | 1024 | The home partition's size |
| `ROSLIN_SYS_MIB` | computed | The system partition's size |
| `ROSLIN_STAGE_ONLY`, `ROSLIN_RESTAGE` | | Stage only, or force a fresh staging |
| `ROSLIN_SDK=none`, `ROSLIN_SAMPLES_GALLERY=none` | | Leave the SDK or the gallery out |
| `ROSLIN_GL_ROOT`, `ROSLIN_OPTIONS`, `ROSLIN_SYS_UUID`, `ROSLIN_HOME_UUID`, `ROSLIN_IMAGE_NAME` | | Further image controls |
| `ROSLIN_MACHINE` | | The machine being updated |
| `ROSLIN_UPDATE_PORT` | 2222 | The control shell's port |
| `ROSLIN_UPDATE_JUMP` | | An SSH jump host |
| `ROSLIN_UPDATE_ONLY` | | Send only the named files, with no SYSTEM list |
| `ROSLIN_UPDATE_STAGED` | | 1: the tree and its sums are staged already |
| `ROSLIN_KNOWN_HOSTS` | `~/.roslin/known_hosts` | The pinned host keys |
| `ROSLIN_BESIDE_FAKE`, `ROSLIN_UPDATE_FAKE` | | A fake machine directory for `push-beside.sh` and for `push-update.sh` |
| `ROSLIN_BESIDE_STAGED`, `ROSLIN_BESIDE_OPTIONS` | | For `push-beside.sh`: a tree staged already, and another machine's options |
| `ROSLIN_MAKEVARS` | | Make variables for the builder's `make -q linux` |
| `ROSLIN_RELEASE`, `ROSLIN_KERNEL_NOTE`, `ROSLIN_SOURCE_COMMIT`, `ROSLIN_SOURCE_CHANGES`, `ROSLIN_SOURCE_DATE`, `ROSLIN_SOURCE_DIRTY` | | The release's name, and what ROSLINSRC says of a build it made, for `NOTES` and `VERSION` |
| `ROSLIN_INSTALL_HOME=none` | | Leaves out the Home to start with |
| `ROSLIN_WL_APART`, `ROSLIN_WL_SOURCE`, `ROSLIN_PUBLIC_WL`, `ROSLIN_PUBLIC_TOWER` | | The Wi-Fi driver `wl` and !Tower on a public disc |
| `ROSLIN_PACKAGE_UNCHECKED`, `ROSLIN_PACKAGE_LIMIT`, `ROSLIN_PACKAGE_PART`, `ROSLIN_XZ_THREADS` | | For `package-public.sh` |
| `ROSLIN_DISC_MODEL` | `CT1000X6SSD9` | The model name `write-disc.sh` looks for |

### 11.5 Input locations for the helper scripts

The helper scripts find their outside inputs through these variables. Each has a default inside BOX's tree.

| Variable | Default | Meaning |
|---|---|---|
| `ROSLIN_CACHES` | BOX's `caches` | The caches that `build-sdk.sh` and `build-image.sh` read |
| `ROSLIN_BOX_CACHES` | The tree's `caches` | The caches that the Mesa-root builds read |
| `ROSLIN_GL_ROOT_TAR` | BOX's `caches/pc/wpe/wpe-root-amd64.tar` | The Mesa root that `build-media.sh` builds against |
| `ROSLIN_WPE_ARM64` | `out/wpe-arm64/wpe-root-arm64.tar` | The `arm64` WebKit root for `build-wpe-engine.sh` |
| `ROSLIN_MEDIA_SRC` | BOX's `ports/media/rosgd-media.c` | The media helper's source |
| `ROSLIN_BOX_GAMEPANE` | BOX's `ports/gamepane` | The game pane's sources |
| `ROSLIN_BOX_INCLUDE` | BOX's `include/rosgd` | BOX's headers for the GPU drawing programs |
| `ROSLIN_BOX_PRESENT` | BOX's `ports/present/rosgd-present.c` | The source that `tools/box-gl.py` takes parts from |
| `ROSLIN_STRIP` | `/opt/homebrew/opt/llvm/bin/llvm-strip` | The strip program for the SDK |
| `ROSLIN_SOUNDFONT_STORE` | BOX's `caches/music` | Where `get-soundfont.sh` keeps the SoundFont, and where `run-box.sh` finds it |
| `ROSLIN_FIRMWARE` | BOX's `private/firmware/<machine>` | The Wi-Fi firmware that `push-firmware.sh` sends |
| `ROSLIN_QEMU`, `ROSLIN_PCBIOS` | The build host clone's `out/qemu-metal` and its `pc-bios` | The QEMU that `tests/imageq.sh` runs an image under |
| `ROSLIN_METAL_OUT` | `box-<arch>` | The directory under `out/` where `run-box.sh` stages. `run-metal.sh` sets it to `metal-<m>` |

## 12. Security

- An image never takes SSH keys from the Mac's own key files. `ROSLIN_SSH_KEYS` must name one public key file with at least one key, and a file that contains `PRIVATE KEY` is refused. A public image has no key and no host key: the machine makes its own.
- Every connection that a deployment tool makes to a machine uses `BatchMode=yes`, `StrictHostKeyChecking=yes`, `UserKnownHostsFile=$ROSLIN_KNOWN_HOSTS`, `GlobalKnownHostsFile=/dev/null`, `LogLevel=ERROR` and `ConnectTimeout=6`, from the array `machine_ssh_opts` in `tools/machine-ssh.sh`. The known-hosts file is outside the repository. `machine_ssh_need()` refuses a host whose key is not pinned, before anything is staged or sent.
- Connections to a box go to a forwarded port on 127.0.0.1 with `StrictHostKeyChecking=no`. The test runners that reach a real machine, `run-metal.sh` and `run-gp-gates.sh`, also connect with `StrictHostKeyChecking=no` and do not check a pinned key.
- Wi-Fi firmware, private corpora, 0 A.D. data and the SoundFont are never in the repository. They are staged only at test time, and the EXIT trap of `run-box.sh` removes the private files from the share.
- An update's integrity is checked end to end. The manifest's own sum travels on the command line, apart from the files, and every file is checked against the manifest.
- Absolute paths and paths with a `..` part are refused. Guarded paths are never removed: `ssh/`, `gl/` except `gl/usr/bin/roslin-present`, `.old/`, `lost+found/`, `NOTES`, `.manifest`, `.deselected`, and paths with `.` or `..` parts.
- Tests print only to files or to `ippeveprinter` stand-ins, never look up mDNS names, and never make a sound, because soundd writes a file.
- rosappstest refuses to run when `ROSLIN_HOME` lies outside its output directory, so that a test cannot change a real home directory.
- `run-metal.sh` and `run-gp-gates.sh` need the machine's lock and a fresh heat-guard reading, so that tests cannot overheat a machine.
- The `NOTES` file says whether the image may be handed on. An image built without `ROSLIN_PUBLIC=1` says that it is for the project's own machines and is not for publishing.
- `tools/check-public.py` compares every file of a public image's tree, by SHA-256, with the private inputs, and `tools/check-kernel-firmware.py` accepts only the firmware that `tools/public-firmware.txt` names for a public kernel.

## 13. Limits and performance

| Limit | Value |
|---|---|
| A suite's time limit | 30 to 7200 s, from `tests/suites.tab`, multiplied by `ROSLIN_TIME_SCALE` (4 under `check`, 5 under `tsan`) |
| Host wait for wimpd's socket | 10 s, as 100 tries of 0.1 s |
| Box test program's wait for wimpd's socket | 5 s, as 100 tries of 50 ms |
| Pause after `wimpctl quit` | 0.3 s |
| Box SSH | `ConnectTimeout` 5 s, 60 tries 2 s apart, each under a 20 s alarm, then 5 s to settle |
| Slot wait | 1800 s in 30 s steps |
| Intel run alarm | The sum of the suite limits plus 600 s |
| Intel copies | The share out 1200 s, logs and pictures back 300 s each, the WebKit root 1800 s, plain ssh 60 s |
| wirefuzz | 200000 packets in the gate's suite, 1000000 in `run-fuzz.sh`, seed 72 |
| Image partitions | ESP at least 512 MiB, home at least 1024 MiB, system rounded up to 256 MiB with 15% plus 200 MiB headroom |
| `imageq.sh` guest | 4 processors and 6144 MB |
| Update removals | At most 4 application directories, and no more than a quarter of the kept list |
| Update room | Each file counts as its size in KiB, rounded up, plus 4 KiB |
| Update SSH alarms | 20 to 900 s, and for `apply` 900 s and a tenth of a second for each file |
| Debug store | 4 builds for each label |
| SDK | About 400 MB for each processor, which is why `make linux` does not build it |
| Mesa root | About 1 GB |
| Samples gallery | About 200 MB |
| Box printer ports | From 8640 + 2 × (slot letter − `A`) |

## 14. Verification

| Requirement | Covered by |
|---|---|
| K20-R01, K20-R02 | `make` and `make linux` in every gate. `tests/gate.sh` refuses when either fails |
| K20-R03, K20-R04, K20-R05 | The `debugtest` suite, which runs `tests/debug-check.sh` over a small program under `split`, `full` and `none`, over the build's `out/<cpu>` programs and over the staged trees |
| K20-R06 | Each staging script's own assertions, checked on every build |
| K20-R07, K20-R21 | `tests/deps.sh check` at the start of every gate, and `deps.sh write` after a passing full gate |
| K20-R08 to K20-R10 | `suites_select()` on every run |
| K20-R11, K20-R12, K20-R16, K20-R17 | The runners' GATE lines and exit statuses, read by `account()` in `tests/gate.sh` |
| K20-R13 to K20-R15 | Every suite of `tests/suites.tab`. `tests/repeat.sh` repeats one suite to find intermittent failures |
| K20-R18, K20-R19 | The EXIT traps of `run-box.sh` and `run-metal.sh`, and the heat check in `run-metal.sh` and `run-gp-gates.sh` |
| K20-R20 | `printtest`, which prints to `ippeveprinter` stand-ins. The runners' fixed environment |
| K20-R22, K20-R23 | The checks in `tools/build-image.sh` and `tools/machine-ssh.sh` |
| K20-R24 to K20-R31 | `tests/run-image.sh`, which boots the image under UEFI QEMU on the Intel build host with the words `live`, `refuse`, `install512`, `install4096`, `pad`, `fallback`, `update`, `orphan`, `crash`, `blank`, `hardkey`, `macs`, `macs-public` and `macs-public-hard`. The `updatetest` suite, which checks `roslin-update room` on made-up trees, among them a sparse 1 TiB program, and runs `tests/updateseq.sh`, the sequences of `apply` and `back` that are cut off, repeated or change a file into a directory. `tests/besidetest.sh`, which runs `push-beside.sh` against a fake machine directory: `--look`, a push, a second `--look`, a removal and `--boot` |
| K20-R32 | `tests/public-image-test.sh`, which gives `check-public.py` made-up private inputs. `run-image.sh macs-public` |
| K20-R33 | `tools/dyn-check.py`, in every staging. The `dynload` suite |
| K20-R34 | `box-suites.sh`, on every run |

Other test tools serve the component:

- `tests/run-vm.sh arm|intel` boots ROSLIN alone in QEMU (`tests/vmtest.py`) and checks the desktop, a restart, the time, shares and the keyring, under an alarm of 400 s on Arm or 500 s on Intel.
- `tests/run-vmkeys.sh arm` types into RISC OS's applications through a virtio evdev keyboard (`tests/vmkeys.py`).
- `tests/run-gp-gates.sh HOST` runs BOX's game pane GLES checks in a machine's Mesa root.
- `tests/run-desktest.sh arm|intel PORT [HOST]` tries, on a running ROSLIN, what the desktop's user must not be able to do (`tests/desktest.c`).
- `tests/mac-app-test.sh APP` asks ROSLIN.app what it would do, and starts nothing. `tests/applist-test.sh` and `tests/promise-check.sh` check two of the build's own checks.
- `tools/scratch-run.sh` starts a program on a real machine's desktop with a Home of its own.
- The `maketest` suite checks the SDK's `make`.
- `tests/wimpcmp/` compares the Wimp's behaviour with RISC OS 5.30 on the [farm](../glossary.md#f). The gate uses its stored `expected/` and `known/` logs, so the farm is needed only to record them again.

The test programs share four headers. `tests/boxnames.h` names each suite's files in `/tmp`. `tests/boxsound.h` starts a soundd in a box for a suite whose application reads aloud. `tests/trust.h` writes `trusted <dir>` lines to `$ROSLIN_HOME/Choices/Boot`. `tests/swilog_check.h` holds the list of SWIs known to be missing, against which rosappstest checks its SWI log.

## 15. Known limitations

- `run-host.sh` checks only the default host build for staleness. The `check` and `tsan` builds are not checked.
- Neither `make` nor `make linux` builds the engines. Without `make engines` or `tools/engines-from.sh`, the suites that need engines are reported `NOT RUN`.
- `make sdk` is not part of `make linux`. `run-box.sh` checks only that the SDK is up to date, and `gate.sh` builds it.
- `macmini2018` gets no image of its own: the disc for all the Macs serves it. `run-image.sh` tests the Intel images only. The Raspberry Pi's card and the Apple silicon bundle are proved on the machines.
- `push-update.sh` keeps debugging data for `x86_64` only.
- The Intel box and the image tests need the Intel build host and one of its slots. `pngdiff` runs only on the Mac.
- `llvm-objcopy` comes from Homebrew and its version is not pinned. A new version may change every stripped program, so the next update then sends every program again.
- Logs are read with fixed `grep` patterns. Sanitizer findings in programs that a suite does not start are not collected.
- Suites tagged `manual`, among them `compose-*`, `arm32-scl`, `arm32-ovation`, `ports-ovation*`, `ovation-samples` and `arm32-apps`, are in no gate unless named, and several need private data. Ovation Pro is not distributed with ROSLIN. The suites that use it need a private copy.

## 16. Related documents

- [High-level design: the build and the targets](../01-high-level-design.md#13-the-build-and-the-targets)
- [High-level design: how the system is tested](../01-high-level-design.md#14-how-the-system-is-tested)
- [Glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md), which every suite starts
- [The Wimp protocol](K02-wimp-protocol.md), which the fuzzer exercises
- [The Wimp client](K03-libriscos-wimp.md), whose control calls the tests use
- [The presenter and the displays](K11-presenter-display.md), for `roslin-present` and the Mesa root
- [roslin-init and the machine](K12-init.md), for the initial RAM disc and the boot options
- [ROSAPPS](K14-rosapps.md), for the shell, the engines and `AppConfig`
- [BBC BASIC](K15-bbc-basic.md), for the `!BASIC` engine
- [Sound](K16-sound.md), for soundd and the music service
- [netd and networking](K17-netd.md), for the network programs and their test doubles
- [Development tools](../minor/M09-dev-tools.md), for the SDK's contents
- [runarm32](../minor/M14-runarm32.md), for the ARM32 test images
- [GraphTask](../minor/M06-graphtask.md) and [the game pane](../minor/M07-gamepane.md), whose built trees `deps.lock` records
- [Shared libraries](../minor/M16-shared-libraries.md), for build IDs and fault reports
- [The hardware key](../minor/M17-hardkey.md), for a Home that is encrypted at install
- `docs/PUBLIC-IMAGE.md`, `docs/INSTALLER.md` and `docs/DYNLOAD.md`, for the reasons behind the public images, the installer and the shared library
