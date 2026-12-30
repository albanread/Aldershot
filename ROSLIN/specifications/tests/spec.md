# The build and the test system: specification

The build turns the ROSLIN checkout into programs and application
directories for the Mac host and for two Linux targets. It gives every
Linux program a build ID and keeps its debugging data apart, stages and
builds the sources it takes from sibling checkouts, and records what it
read from outside the checkout. The test system holds one table of
suites, chooses suites from it by word, runs them on the host, in a box
or on a real machine under time limits and locks, runs the sanitizer
builds and a fuzzer, and joins the runners into a gate whose result is a
count of failures. This document states what each part shall do, in EARS
(section 3.1), one behaviour to a requirement.

It sits under [K20, build, packaging and test
system](../../ROSLINSPEC/key/K20-build-test.md), which is the design and
states the requirements at a higher level (K20-Rnn).
docs/DYNLINK.md 9 is the longer account of build
IDs and the debug split. Every requirement here refines one of K20's,
and says which, or covers a behaviour K20 describes without a
requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the make goals, the host and Linux builds, the application directory macros, the engines, the sanitizer goals | `Makefile` and the fragments it includes (`apps/*/*.mk`, `gfx/skia/skpdf.mk`) |
| the link wrapper | `tools/zigwrap/zig` |
| the debug split, the kept store, the collector | `tools/debug-split.sh` |
| fault offsets to source lines | `tools/symbolise.sh` |
| the applications a build makes, and the stale ones | `tools/applist.sh` |
| the build helper scripts of K20 5.7 | `tools/build-*.sh`, `tools/get-*.sh`, `tools/langlibs.sh`, `tools/toolbox-build.sh`, `tools/pipedream-build.sh`, `tools/arm26-*.sh`, `tools/engines-from.sh`, `tools/gp-stamp.sh`, `tools/antiq-pair.sh`, `tools/sdk/` |
| the staging scripts, as far as K20-R06 and K20-R07 go | `tools/*-stage.py`, `tools/paige-stage.sh` |
| the record of outside inputs | `tests/deps.sh`, `deps.lock` |
| the table of suites and its reader | `tests/suites.tab`, `tests/suites.sh` |
| the runners | `tests/run-host.sh`, `tests/run-box.sh`, `tests/box-suites.sh`, `tests/run-metal.sh` |
| the box gate over several boxes, and the times it shares the suites out by | `tests/gate-boxes.sh`, `tests/suites-long.txt` |
| the check of the Mac's compilers | `tests/mac-compilers.sh` |
| the gate and the repeater | `tests/gate.sh`, `tests/repeat.sh` |
| the sanitizer and fuzz runners | `tests/check.sh`, `tests/run-tsan.sh`, `tests/run-fuzz.sh` |
| the test programs' shared harness | `tests/boxnames.h`, `tests/trust.h`, the box form of the test programs (`boxrun()` in `tests/wimptest.cpp` and its like) |
| the debug suite's script | `tests/debug-check.sh`, `tests/debugtest.cpp` |

Out of scope: the image builder, the updater and the installers
(`tools/build-image.sh`, `tools/push-*.sh`, `tools/roslin-update`,
`tools/updateplan.py`, `tools/write-disc.sh`, `tools/machine-ssh.sh`,
`roslin-install`, `roslin-grow`, `tools/mkinitramfs.py`'s format; K20
7.4 to 7.8 and 8.10 to 8.13), which another specification states; what
each suite checks; the generators of K20 5.9, except as a build step;
`tests/run-image.sh`, `tests/run-vm.sh`, `tests/run-vmkeys.sh`,
`tests/run-gp-gates.sh`, `tests/besidetest.sh`, `tests/imageq.sh`,
`tests/public-image-test.sh`, `tests/mac-app-test.sh`,
`tests/run-desktest.sh`, `tests/metal-apps.sh`, `tests/box-try.sh` and
`tests/wimpcmp/`, which drive the image, a running system or the farm
rather than the suites of the table;
and the programs that the build makes and the suites start (wimpd,
soundd and the rest), which have specifications of their own.

## 2. Terms

K20 2 defines the host, a box, metal and BOX. This document adds:

| term | meaning |
|---|---|
| the table | `tests/suites.tab` |
| a row | one suite's line in the table: suite, program, args, host limit, box limit, tags, what |
| a word | an argument to a runner that names a suite, a program or a tag |
| the kind | the part of a row's args before the first `+`: `self`, `decl`, `apps` or `engines` |
| a part | a file outside the suite's program that a suite needs and a plain `make` or `make linux` may not build: an engine, the SDK, !Lem's image, `!Python3`, test data |
| refused | a run that does not start its suites, or stops before it can count them, and exits with 99 |
| not run | a chosen suite that was not started because a part it needs is missing |
| the GATE line | `GATE <target>: N passed, M failed[, K not run]`, or `GATE <target>: not run (status 99)[: REASON]` |
| the share | `out/<dir>/share/RL`, the tree staged for a box or a machine |
| a program's debug file | `out/<cpu>/debug/.build-id/<2 hex>/<38 hex>.debug` |
| the store | the kept debug store, `$ROSLIN_DEBUG_STORE` |
| a label | the name a build is kept under in the store (a machine's name) |
| the wrapper | `tools/zigwrap/zig` |
| the mark | 32 random hexadecimal digits that `run-box.sh` writes to `suites.token` and to `RL/boxtoken`, by which a box is known to be this run's |
| a sibling | a checkout beside this one that the build reads (`A7232ToolChain`, `declaritive`, `BBCBASICVforMac`, `riscos-src`, `Antiquity`, `third_party` and others) |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the build (the Makefile and the scripts it runs), the
wrapper, `debug-split.sh`, `symbolise.sh`, `deps.sh`, the table's reader
(`suites.sh`), a runner, the gate, or the script a requirement names.

### 3.2 Numbers and traces

A requirement is numbered `TST-Rnn`; a number is never reused for a
different requirement. The trace column names the K20 or HLD requirement
it refines, or "K20 n.n" for the section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R27 | every program builds for `aarch64` and `x86_64` Linux as a static musl program, and for the Mac host when it can |
| HLD-R28 | every suite is named in `tests/suites.tab`, and a suite that is not run is counted with the failures |

## 5. Requirements

### 5.1 The make goals and the host build

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R01 | E | When `make` or `make all` is run, the build shall make in `out/$(HOST)` `lib.a`, every program of `PROGS`, every application directory of `APPDIRS` and `ROSAPP_NAMES`, and the host-only helpers. | K20 5.1 |
| TST-R02 | E | When `make linux` is run, the build shall make the same for each target of `TARGETS` (`aarch64 x86_64`), with the ARM32 and 26-bit test images, `roslin-init` and `roslin.cpio`, and the other parts K20 5.1 lists. | K20-R01, K20 5.1 |
| TST-R03 | U | Every program that does not need memory below 2 GB shall build for the Mac host with `$(HOSTCXX)` or `$(HOSTCC)`, clang by default. | K20-R02, HLD-R27 |
| TST-R04 | E | When `make test` is run, the build shall make `all`, then run `tests/panes/run.sh`, `apps/glazier/doctest.sh` and `apps/glazier/gentest.sh`, and then `tests/run-host.sh`, and it shall fail when any of them fails. | K20 5.1 |
| TST-R05 | E | When `make check` is run, the build shall make `all`, then make `all` again with `HOST=check` and the compilers given `-fsanitize=address,undefined -fno-omit-frame-pointer -g`, into `out/check`, and then run `tests/check.sh`. | K20 5.1 |
| TST-R06 | E | When `make tsan` is run, the build shall make the programs of `TSAN_PROGS` with `-fsanitize=thread -g` into `out/tsan` and then run `tests/run-tsan.sh`. | K20 5.1 |
| TST-R07 | E | When `make check-wimpd` is run, the build shall make `out/check/wimpd` alone, with the sanitizers of `make check`. | K20 5.1 |
| TST-R08 | E | When `make deps-check` is run, the build shall run `tests/deps.sh check`. | K20 5.1 |
| TST-R09 | U | The build shall write `out/gen/curdir` only when the checkout's path differs from what it holds, and every host object that compiles the path in shall depend on it. | K20 8.1 |
| TST-R10 | U | The build shall put `tools/zigwrap` first on `PATH`, export `ROSLIN_DEBUG` (default `split`) and `ROSLIN_DEBUG_OUT` (`$(CURDIR)/out`), and set `SHELL` so that every recipe line is given to the shell. | K20 8.1, K20-R03 |
| TST-R11 | U | The build shall compile the C++ of `LIB_SRC` with `-std=c++20 -O2`, libc++ hardening at the extensive level, `-DSK_RELEASE` and the include paths of K20 8.1, and the C of Declaritive and `DECL_PORT` with `-std=c11 -O2`. | K20 8.1 |
| TST-R12 | U | The build shall write each `lib.a` under a `.new` name and rename it into place. | K20 8.1 |
| TST-R13 | U | The `appdir` macro shall copy a program to `!Name/!RunImage.new`, rename it to `!RunImage`, copy `!Sprites,ff9` and run `tools/appicons.py` on the directory. | K20 8.1 |
| TST-R14 | U | The `rosappdir` macro shall write `AppConfig`, `!Boot` and `!Run` with `tools/rosapp-config.py`, copy the BOX application's `!SpritesV,a6f`, its `Types,ff9` when `res/TypeSprites` has one, and its other files but those K20 8.1 names, then copy the shell as `!RunImage` and run `tools/appicons.py`. | K20 8.1 |
| TST-R15 | E | When `res/AppIcons/SpritesV,a6f` or `tools/appicons.py` changes, the build shall run `appicons.py` again on every `!` directory of the target. | K20 8.1 |
| TST-R16 | U | The build shall name every staged or intermediate output it keeps between runs in `.SECONDARY` or `.PRECIOUS`, so that `make -q` does not report the build stale for a removed intermediate. | K20 8.2 |
| TST-R17 | U | Every prerequisite of `all` or `linux` shall be a file, or a phony name with no recipe whose own prerequisites are files, as `tk` is, so that `make -q` and `make -q linux` can say the build is up to date. | K20 8.2 |

### 5.2 The Linux build and the engines

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R20 | U | The build shall compile each Linux object with `zig c++` or `zig cc` and `-target <t>-linux-musl`, the host's flags and `-DSK_R32_SHIFT=16`, and archive with `zig ar`. | K20 8.2 |
| TST-R21 | U | The build shall link every Linux program of ROSLIN's own sources static against musl, except the programs of `SHARED_PROGS`, which are linked on `libroslin.so.N`, !Python3's `bin/python3`, which is linked on its own shared library, `roslin-hardkey`, which is linked against `/roslin/lib`'s loader and libraries, and the programs built against the Mesa root, which are linked against its glibc. | K20-R01, HLD-R27 |
| TST-R22 | U | The build shall link each static program of `PROGS` against its target's `lib.a`, its `EXTRA_<t>_<prog>` objects and that target's Skia libraries. | K20 8.2 |
| TST-R23 | U | The build shall pass BOX's `dhcp_linux.c` through `sed` to write `/run/roslin/net/resolv.conf`, and fail unless `grep -q` then finds the new path in the copy. | K20 8.2, K20-R06 |
| TST-R24 | E | When `roslin-init` has been linked for a target, the build shall write `out/<t>/roslin.cpio` with `tools/mkinitramfs.py`. | K20 8.2 |
| TST-R25 | U | The build shall build a staged port in two steps: a staging script writes the sources and a `.staged` stamp under `out/gen`, and the Makefile builds a `.built` or `.a` output for each target from them. | K20 8.2 |
| TST-R26 | E | When `make engines` is run, the build shall build each ROSAPPS engine, Antiquity's engine and `gfx/scene` with `cargo build --locked --release`, for the host and for both musl targets, with `CARGO_ENV`. | K20 5.1 |
| TST-R27 | E | When `make engines` has built the engines, it shall copy each into `out/<t>/engines`, each application's engine as `!Name/Engine-<cpu>`, `scene-probe`, `roslin-scene` as `!Antiquity/Scene-<cpu>`, `synthrender` as `!Studio/Synth-<cpu>`, and `apihome`, `apidoc` and `dxlua` as !DataExplorer's `APIHome`, `APIDoc` and `EngineLua-<cpu>`. | K20 5.1 |
| TST-R28 | X | If a build or a copy of `make engines` or `make engines-linux` fails, then the goal shall stop with a non-zero status. | K20 10 |
| TST-R29 | U | `CARGO_ENV` shall put cargo's outputs in `out/cargo`, link the musl targets with rust-lld and `--build-id=sha1`, and give the C compilers ROSAPPS's zig wrappers. | K20 11.1, K20-R03 |
| TST-R30 | X | If Antiquity's sources or a built Antiquity engine lack `ANTIQ_WRITE`, then `make antiq-engine` shall refuse with a message, and it shall end with `tools/antiq-pair.sh` on every target. | K20 5.1 |
| TST-R31 | U | `tools/gp-stamp.sh` shall print the first 16 hexadecimal digits of the SHA-256 of the game pane's shared sources, and the build shall compile it into the game pane's programs as `GP_STAMP`. | K20 11.1 |
| TST-R32 | U | `make sdk`, `make engines`, `make livebook`, `make testwheels` and the `arm26-*` goals shall be goals of their own, not part of `all` or `linux`; `make linux26` shall build `runarm26` alone, and `make tk` Tk alone, which `make linux` also builds. | K20 5.1, 15 |

### 5.3 Linking: the wrapper

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R40 | U | Every link of a Linux program or shared object that the build makes with zig shall pass through the wrapper. | K20-R03 |
| TST-R41 | U | The wrapper shall act only on `zig cc` or `zig c++` with `-target aarch64-linux-…` or `x86_64-linux-…` and `-o`, and without `-c`, `-r`, `-E`, `-S`, `-M`, `-MM`, `-fsyntax-only`, `--version` or `-Wl,-r`, and with an output not named `conftest*`, `a.out`, `null`, `*.o` or `*.a`; it shall pass every other call to the real zig unchanged. | K20 8.3 |
| TST-R42 | U | The wrapper shall take the real zig from `ROSLIN_ZIG`, or else as the first `zig` on `PATH` that is not in its own directory. | K20 11.1 |
| TST-R43 | X | If there is no real zig, then the wrapper shall say so and exit with 127. | K20 10 |
| TST-R44 | U | The wrapper shall link to `<out>.linked<pid>` with `-Wl,--build-id=sha1`, so that every program it links carries a SHA-1 build ID. | K20-R03 |
| TST-R45 | U | The wrapper shall remove `<out>.linked<pid>` however it ends. | K20-R04 |
| TST-R46 | X | If the real link fails, then the wrapper shall exit with the link's status and leave `<out>` as it was. | K20-R04 |
| TST-R47 | E | When the link succeeds, the wrapper shall have `debug-split.sh file` split the linked file into `<out>`, and exit with its status if it fails. | K20-R05 |
| TST-R48 | E | When a link replaces a program whose build ID changes, the wrapper shall remove the old program's debug file. | K20 8.3 |
| TST-R49 | U | A program shall appear under its real name only once it has been linked and split whole. | K20-R04 |
| TST-R358 | X | If the real link fails because zig's cache lost a temporary object (`unable to rename temporary`), then the wrapper shall say so and link once more. | K20 8.3 |
| TST-R50 | U | The same link, of the same inputs, shall give the same bytes under every name and at every run. | K20 8.3, DYNLINK 9.4 |

### 5.4 The debug split, the store and symbolising

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R60 | X | If `ROSLIN_DEBUG` is not `split`, `full` or `none`, or `llvm-objcopy` or `llvm-readelf` is not in `ROSLIN_LLVM_BIN`, then `debug-split.sh` shall stop with a message and status 1. | K20 8.3 |
| TST-R61 | S | While `ROSLIN_DEBUG` is `split`, `debug-split.sh file` shall copy the program's debugging data to its debug file with `--only-keep-debug`, and write the program stripped of its debugging data, with its symbol table and a `.gnu_debuglink` to that file. | K20-R05 |
| TST-R62 | S | While `ROSLIN_DEBUG` is `none`, `debug-split.sh file` shall write the debug file as under `split`, and strip the program of its symbol table too. | K20 8.3 |
| TST-R63 | S | While `ROSLIN_DEBUG` is `full`, or for a program with no `.debug_info`, `debug-split.sh file` shall only rename the linked file to the program's name. | K20 8.3 |
| TST-R64 | X | If a split program still has a `.debug_info` section, then `debug-split.sh` shall remove it and stop with an error. | K20-R05 |
| TST-R65 | U | `debug-split.sh file` shall write each debug file and each split program under a temporary name, and rename it into place, keeping the linked file's mode. | K20-R04 |
| TST-R66 | X | If a step of a split fails, then `debug-split.sh` shall leave no temporary file behind. | K20-R04 |
| TST-R67 | E | When `debug-split.sh tree` splits a program in a staged tree, it shall change the file in place, so that its hard links change with it, and never leave a partly written program there. | K20 8.3 |
| TST-R68 | U | `debug-split.sh tree` shall pass over `debug/`, `CMakeFiles/` and `gl/`, except `gl/usr/bin/roslin-present`, and programs already split. | K20 8.3 |
| TST-R69 | X | If a program in a tree has debugging data and no build ID, then `debug-split.sh tree` shall name it, leave it whole, go on with the others, and exit with 3. | K20 8.3 |
| TST-R70 | E | When `debug-split.sh keep CPU DIR LABEL` is run, it shall copy each program's debug file not yet in the store into `.build-id`, its debug sections compressed by zstd where `llvm-objcopy` can, and write the list `kept/<LABEL>.<UTC stamp>.<CPU>.ids` of each program's build ID and path. | K20 8.3, 7.6 |
| TST-R71 | E | When it has written the list, `keep` shall remove the lists of LABEL and CPU beyond the newest `ROSLIN_DEBUG_KEEP` (4), and then every debug file in the store that no list of any label names. | K20 8.3 |
| TST-R72 | S | While `ROSLIN_DEBUG_KEEP` is 0, `keep` shall do nothing. | K20 8.3 |
| TST-R73 | X | If the store is a directory that is not empty and has no `ROSLIN-DEBUG-STORE` marker, then `keep` shall refuse it and change nothing in it. | K20 8.3 |
| TST-R74 | X | If the label holds a character other than a letter, a digit, `.`, `-` or `_`, then `keep` shall refuse it. | K20 8.3 |
| TST-R75 | E | When the `llvm-objcopy` version differs from the one the store's marker records, `keep` shall warn and record the new version. | K20 15 |
| TST-R76 | U | `debug-split.sh` shall remove files only in `out/<cpu>/debug`, among the programs `stale --remove` names under `out/<cpu>`, and in the store only its own `*.debug` files and lists. | K20 8.3 |
| TST-R77 | E | When `debug-split.sh gc CPU` is run, it shall remove each debug file in `out/CPU/debug` whose build ID no program under `out/CPU` carries. | K20 8.3 |
| TST-R78 | E | When `debug-split.sh stale CPU` is run, it shall name each program under `out/CPU` that is not in the state `ROSLIN_DEBUG` asks for, and with `--remove` delete it. | K20 8.3 |
| TST-R79 | E | When `debug-split.sh id FILE` is run, it shall print FILE's build ID, or fail when it has none. | K20 8.3 |
| TST-R80 | E | When `symbolise.sh` is given a build ID or a program and offsets, it shall look for the debug file in `out/x86_64/debug`, `out/aarch64/debug`, the store and each directory of `ROSLIN_DEBUG_PATH`, in that order, and print `function file:line` for each offset, inlined callers included. | K20 8.3 |
| TST-R81 | E | When `symbolise.sh` reads a log on its standard input, it shall print every line, and after each line holding `build ID offsets …` the resolved offsets. | K20 8.3 |
| TST-R82 | U | `symbolise.sh` shall take an offset from the image's lowest loaded page, and shall say of an offset in brackets that it is outside the program's image. | K20 8.3 |
| TST-R83 | X | If a program is given and no debug file is found, then `symbolise.sh` shall say so and resolve from the program's own symbols. | K20 8.3 |

### 5.5 Staging and the helper scripts

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R90 | U | The build and every helper and staging script shall write only under `out/`, the stores outside the repository that K20 11.5 names, and their own caches; they shall never write to a sibling checkout, its working tree or its `.git`. | K20-R07 |
| TST-R91 | U | Every staging script shall check that each edit it makes to a staged source took place, once where it means once, and stop with an error otherwise. | K20-R06 |
| TST-R92 | U | A staging script's checks shall hold however Python is started, so that no setting of the environment can turn them off. | K20-R06 |
| TST-R93 | E | When a staging script has written all its sources, it shall write the `.staged` stamp, and not before. | K20 5.8 |
| TST-R94 | U | Each helper that fetches a source shall check it against its pinned SHA-256 before it is used, and refuse a file that differs. | K20 5.7 |
| TST-R95 | U | Each fetch store (`get-tk.sh`, `get-hardkey-src.sh`, `get-soundfont.sh`) shall lie outside the checkout, and the script shall refuse one inside it. | K20 12 |
| TST-R96 | U | A helper that needs zig 0.15 shall check the version and refuse another. | K20 6 |
| TST-R97 | U | `build-tcl.sh` and `build-nft.sh` shall check that the program they built is statically linked. | K20-R01 |
| TST-R98 | U | `build-erlang.sh` and `build-gleam.sh` shall each run one build at a time, by a lock directory under `out/gen` that a build which died gives up to the next. | K20 5.7 |
| TST-R99 | X | If any unit of PipeDream fails to compile, then `pipedream-build.sh` shall show its log and fail. | K20 5.7 |
| TST-R100 | X | If the commit a library's source was imported from is not the one `tools/langlibs.pin` names, or, for a source that is a git checkout, its tree has changes, then `langlibs.sh` shall refuse to build it. | K20 5.7 |
| TST-R359 | U | In the one tree, `langlibs.sh` shall build a library again whenever a file of its source has changed since the library was built. | K20 5.7 |
| TST-R101 | E | When `tools/engines-from.sh CHECKOUT` is run, it shall copy cargo's outputs from that checkout's `out` without writing it, and refuse this checkout's own `out`. | K20 5.7 |
| TST-R102 | U | The build shall run its Python tools with `python3 -I`. | K20 6 |

### 5.6 deps.lock

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R110 | E | When `deps.sh show` is run, it shall print one line for each sibling it lists (`checkout NAME SHA`, with ` changed:<16 hex>` for uncommitted changes, or `missing`), one for each of BOX's four built trees, one for each Skia set, and the versions of zig and clang, as K20 7.3 gives them. | K20 7.3 |
| TST-R111 | U | A tree's hash shall be the first 40 hexadecimal digits of the SHA-256 of its sorted list of per-file SHA-256 sums with their paths, and a checkout's `changed:` value the first 16 of the SHA-256 of its diff and status. | K20 7.3 |
| TST-R112 | X | If a tool is not on `PATH`, then its line shall say `missing`. | K20 7.3 |
| TST-R113 | E | When `deps.sh write` is run, it shall write `deps.lock` under a new name and rename it into place. | K20-R21 |
| TST-R114 | E | When `deps.sh check` is run, it shall say `nothing has moved` and exit 0 when the lines equal `deps.lock`'s, and otherwise list each line that changed, went or is new, and exit 1. | K20 8.8 |
| TST-R115 | X | If there is no `deps.lock`, then `deps.sh check` shall say so and exit 1. | K20 10 |
| TST-R116 | X | If the Makefile or a fragment it includes reads a sibling that `deps.sh` does not list, then `deps.sh write` and `deps.sh check` shall name it and fail. | K20 10, K20-R07 |
| TST-R117 | U | `deps.sh` shall find the siblings in `ROSLIN_SIBLINGS`, or else the directory above the checkout. | K20 11.1 |

### 5.7 The table and choosing suites

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R120 | U | Every test suite shall be one row of the table. | K20-R08, HLD-R28 |
| TST-R121 | U | The reader shall skip lines that start with `#`, after any white space, and blank lines. | K20 7.1 |
| TST-R122 | X | If a row has fewer than six columns, or a suite's name is in the table twice, then the reader shall name the line and end with status 2. | K20-R09 |
| TST-R123 | X | If a row's host or box limit is neither `-` nor a whole number of seconds above 0, or its kind is not `self`, `decl`, `apps` or `engines`, then the reader shall name the line and end with status 2. | K20-R09, K20 7.1 |
| TST-R124 | E | When no word is given, the reader shall choose every row not tagged `manual`. | K20 8.4 |
| TST-R125 | E | When words are given, the reader shall choose each row whose suite, program or one of whose tags equals a word. | K20 8.4 |
| TST-R126 | U | The reader shall choose a row tagged `manual` only when a word equals its suite's name. | K20-R10 |
| TST-R127 | X | If a word equals no suite, program or tag in the table, then the reader shall name it and end with status 2. | K20 8.4 |
| TST-R128 | U | The reader shall leave out a chosen row whose limit for the place asked for (column 4 for the host, 5 for a box) is `-`, and write each other as `suite program args limit`, in the table's order. | K20 8.4 |
| TST-R129 | U | `suites_needs()` shall list, for a row's args, the parts its suite needs beyond its program: `engines/rosapps-stub` and `engines/rosapps-scribe` for the `engines` kind, and for the `apps` kind `!W/Engine-<cpu>` for each capitalised word W but `Oberon` and `Pascal`, and the engines and programs K20 8.4 lists for the lower-case words that need any. | K20 8.4 |
| TST-R130 | U | `suites_passed()` shall accept a log only when it holds `ALL PASSED: 0 failed` or `PASS: 0 failed` and holds no line starting `FAILED`, no `AddressSanitizer` and no `runtime error:`. | K20-R15 |
| TST-R131 | U | `suites.sh` shall run under bash 3.2. | K20 8.4 |
| TST-R360 | U | `suites_app()` shall list the box suites of an application: those whose program is `<app>test`, that have the application's name as a word, or whose description names `!<App>`, without the `manual` ones unless they are asked for. | K20 8.6 |

### 5.8 The test program's contract

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R140 | U | A test program shall print `PASS what` or `FAIL what` for each check, end with `ALL PASSED: 0 failed` or `FAILED: n failed`, and return 1 when any check failed and 0 otherwise. | K20 5.3, 5.4 |
| TST-R141 | U | A test program shall take the host form `<prog> OUTDIR [APPS-OR-ENGINES-DIR] [WORD...]`, and the box form `<prog> --box OUTDIR WIMPD RES KIND-ARGS [WORD...]`. | K20 5.4 |
| TST-R142 | E | When run in the box form, a test program shall set `ROSLIN_RES` to RES and `ROSLIN_WIMPD` to `box_name(OUTDIR, "wimpd.sock")`, remove that socket, and start its own wimpd with `--theme Classic --control`. | K20-R13, K20 5.4 |
| TST-R143 | E | When run in the box form, a test program shall start its own soundd writing to a file in its output directory, and give its tasks that soundd's socket. | K20-R13, K20-R20 |
| TST-R144 | E | When it has started wimpd in the box form, a test program shall wait up to 5 s for the socket, in tries 50 ms apart, run its checks, send the quit control request and wait for wimpd to end. | K20 5.4 |
| TST-R145 | U | `box_name(OUT, WHAT)` shall be `/tmp/roslin-<last part of OUT>-<WHAT>`, trailing slashes taken off first. | K20 9 |
| TST-R146 | U | `own_name(OUT, WHAT)` shall be `OUT/WHAT` on the Mac when that is shorter than 100 characters, and `box_name()`'s name otherwise, with a number made from all of `OUT` before `WHAT`, so that two trees' runs do not meet. On Linux it shall always be `box_name()`'s name. | K20 9 |
| TST-R147 | E | When a test calls `trust_discs()`, it shall write `$ROSLIN_HOME/Choices/Boot` with a `trusted` line for the test's Home and each root given, and write nothing when `ROSLIN_HOME` is unset or empty. | K20 14 |
| TST-R148 | X | If `ROSLIN_HOME` lies outside its output directory, then rosappstest shall refuse to run, with a `FAIL` and a `FAILED` line. | K20 12 |
| TST-R149 | E | When `debugtest` is run, it shall run `tests/debug-check.sh` on its output directory, and fail with a `FAILED` line when `ROSLIN_ROOT` is unset or the script did not run to its end. | K20 14 |

### 5.9 A host run

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R160 | E | When `run-host.sh` starts, it shall choose the host rows by its words and `ROSLIN_TESTS`, and delete each chosen suite's old `test.log` and `result` before anything that could refuse the run. | K20 8.5 |
| TST-R161 | X | If the words are refused by the reader, or no chosen suite runs on the host, then `run-host.sh` shall refuse the run. | K20 8.5 |
| TST-R162 | X | If wimpd, soundd, wimpctl or a chosen suite's program is missing from `out/$ROSLIN_HOST`, then `run-host.sh` shall refuse the run and name it. | K20-R12 |
| TST-R163 | X | If `make -q` reports the build being tested stale, whichever of `host`, `check` and `tsan` it is, then `run-host.sh` shall refuse the run. | K20-R12 |
| TST-R164 | X | If `tools/applist.sh --stale` names an application directory, or cannot list the applications, then the runner shall refuse the run and name it. | K20 8.5 |
| TST-R361 | X | If `tests/mac-compilers.sh` finds that clang, clang++ or cargo makes a wrong program on this Mac, then `run-host.sh` shall refuse the run. | K20 8.5 |
| TST-R165 | X | If a chosen suite lacks a part `suites_needs()` names, then `run-host.sh` shall not start it, print `NOT RUN <suite>: …` naming the parts, and count it. | K20-R11, HLD-R28 |
| TST-R166 | U | `run-host.sh` shall run up to `ROSLIN_JOBS` (6) suites at once, and at least one. | K20 9 |
| TST-R167 | U | `run-host.sh` shall give each suite the environment of K20 11.3, its own `ROSLIN_HOME` under its output directory, and its own wimpd and soundd sockets there. | K20-R13, K20 11.3 |
| TST-R168 | E | When a suite starts, `run-host.sh` shall start its soundd with `ROSLIN_SOUND=file:<out>/sound.wav`, and its wimpd with `--theme Classic --control`, and wait up to 10 s for wimpd's socket in tries of 0.1 s. | K20-R13, K20 13 |
| TST-R169 | X | If wimpd's socket has not appeared, then `run-host.sh` shall not run the program, write `wimpd did not start` to the log, and give the suite status 99. | K20 8.5 |
| TST-R170 | U | `run-host.sh` shall run the program under an alarm of the suite's limit times `ROSLIN_TIME_SCALE` (1), a whole number of seconds above 0. | K20-R14 |
| TST-R171 | E | When the alarm fires (status 142), `run-host.sh` shall add `run-host.sh: <suite> passed its time limit of N seconds` to the log, and the suite shall fail. | K20-R14 |
| TST-R172 | E | When the program ends, `run-host.sh` shall send `wimpctl quit`, wait 0.3 s, kill wimpd and soundd, remove their sockets, and write `STATUS SECONDS` to the suite's `result`. | K20 8.5, 7.2 |
| TST-R173 | U | `run-host.sh` shall count a suite passed only when its status is 0 and `suites_passed()` accepts its log, and failed otherwise, a missing result counting as status 99. | K20-R15 |
| TST-R174 | E | When a suite fails, `run-host.sh` shall print `FAIL <suite> (status S, N s): <log>` and the first 20 lines of the log that match `^FAIL`, `run-host.sh:`, `AddressSanitizer`, `runtime error` or `did not start`. | K20 8.5 |
| TST-R175 | O | Where `ROSLIN_VERBOSE` is 1, `run-host.sh` shall print each suite's whole log. | K20 11.2 |
| TST-R176 | S | While `ROSLIN_HOST` is not `host`, `run-host.sh` shall use `out/$ROSLIN_HOST` for the programs and `out/$ROSLIN_HOST/test` for the suites' directories. | K20 7.2 |
| TST-R177 | X | If no chosen suite could be run, all being not run, then `run-host.sh` shall refuse the run and name them. | K20 8.5 |

### 5.10 A box run: staging

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R190 | U | `run-box.sh` shall take `arm` as `aarch64` and `intel` as `x86_64`, and refuse any other first word. | K20 8.6 |
| TST-R191 | E | When `run-box.sh` starts, it shall choose the box rows by its words and `ROSLIN_BOX_SUITES`, and delete each chosen suite's old log, result and pictures before anything that could refuse the run. | K20 8.6 |
| TST-R192 | U | `run-box.sh` shall stage the program of every box suite not tagged `manual`, and of every chosen suite, whether or not it runs. | K20 8.6 |
| TST-R193 | X | If a staged program, `rosapp`, `probeengine`, `soundd`, `vdudemo` or `urlcatch` is missing, or the build is not up to date by `make -q linux` or TST-R362, or `applist.sh --stale` names an application directory, then `run-box.sh` shall refuse the run. | K20-R12 |
| TST-R362 | O | Where `out/BUILT-IN-VM` says that the Linux builder made the programs, `run-box.sh` shall take them as up to date only when that file names this commit, clean, and this tree is clean too; and when it says that one application alone was built, `run-box.sh` shall run only that application's suites and report the others not run. | K20-R12 |
| TST-R194 | X | If a copy into the share that every suite needs fails, then `run-box.sh` shall refuse the run with `staging failed: cp <dest>`. | K20 8.6, 10 |
| TST-R195 | U | `run-box.sh` shall remove the share's applications before it stages them, so that no application or file of an earlier staging is left there. | K20 8.6 |
| TST-R196 | U | `run-box.sh` shall stage each resource directory of `RL/res` again whenever its source has changed since it was staged, and `Themes` and `Fonts` at every run, under a `.new` name renamed into place. | K20 8.6 |
| TST-R197 | U | `run-box.sh` shall stage programs with the `,e1f` suffix, wimpd as `RL/wimpd,e1f`, and the applications, resources and data of K20 8.6. | K20 8.6 |
| TST-R198 | X | If a part that only some suites need is missing or out of date (an engine, the SDK, `tkwish`, `gpfakegl`, !Lem's image, the word lists, test data, a mismatched Antiquity pair), then `run-box.sh` shall write `<suite> <why>` to `suites.notrun` for each such chosen suite, take them out of the run, and run the rest. | K20-R11, K20 8.6 |
| TST-R199 | X | If `tkwish` is older than its sources, then `run-box.sh` shall treat it as missing for the suites that need it. | K20-R12 |
| TST-R200 | E | When a chosen suite needs the SDK, `run-box.sh` shall stage it only when it is up to date, by `make -q sdk` or by TST-R362, and shall give the box 6 GB of memory, unless `ROSLIN_BOX_MEMORY` says otherwise, when a suite is chosen that puts the SDK in the box's `/roslin/sdk`. | K20 8.6 |
| TST-R201 | X | If every chosen suite lacks a part, then `run-box.sh` shall refuse the run and name them. | K20 8.6 |
| TST-R202 | U | `run-box.sh` shall write `suites.run` with one line a chosen suite, `<suite> <limit> RunBox HostFS::Host.$.RL.<prog> --box /host/RL/out/<suite> /host/RL/wimpd,e1f /host/RL/res <kind args> <words>`, and refuse the run unless it holds one line for each. | K20 8.6 |
| TST-R363 | U | `run-box.sh` shall write beside `suites.run` the names of the suites tagged `3d` (`suites.big`), and, unless it stages for `run-metal.sh`, the commands to run once in the box before any suite (`suites.setup`) and a new mark for every run (`suites.token`, and `RL/boxtoken` in the share). | K20-R34, K20 8.6 |
| TST-R364 | O | Where `ROSLIN_BOX_LONGEST` is set, `run-box.sh` shall put the suites of `tests/suites-long.txt` first in `suites.run`, in that file's order. | K20 8.6 |
| TST-R203 | U | For the `apps` kind, `run-box.sh` shall give each suite a home directory of its own, `RL/home/<suite>`. | K20 7.1 |
| TST-R204 | O | Where `ROSLIN_PRIVATE` names BOX's private directory, `run-box.sh` shall stage the private programs and corpora into `RL/private`. | K20 8.6 |
| TST-R205 | U | However `run-box.sh` ends, refused, staged only for a machine, cut short or finished, it shall leave no private file in the share, and copy back `ARM32_KEEP_APP` first when it is set. | K20 12 |
| TST-R206 | E | When a suite fails, `run-box.sh` shall copy its log and pictures to `out/box-<arch>/failed/<time>-<suite>`, and keep the newest 40 such directories. | K20 8.6 |
| TST-R207 | S | While `ROSLIN_METAL_RL` is set, `run-box.sh` shall write the commands for that root, prefixed by `ROSLIN_METAL_RUN`, with each program by its `,e1f` name, and exit 0 after staging without starting a box. | K20 8.7 |

### 5.11 A box run: slots, QEMU and the suites

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R220 | E | When `arm` is staged, `run-box.sh` shall take a BOX slot with `tools/boxslot.sh take`, clearing `BOX_SLOT` before each try, and retry every 30 s for up to `ROSLIN_SLOT_WAIT` (1800) seconds. | K20 8.6 |
| TST-R221 | X | If no slot is free within `ROSLIN_SLOT_WAIT`, then `run-box.sh` shall refuse the run. | K20 10 |
| TST-R222 | U | A box run shall hold its slot from before QEMU starts until QEMU has ended. | K20-R18 |
| TST-R223 | E | When `run-box.sh` ends, however it ends, it shall kill the QEMU it started by its process ID, wait for it to end, and only then release the slot. | K20-R18 |
| TST-R224 | E | When `run-box.sh`, `run-metal.sh` or `box-suites.sh` receives HUP, INT, TERM or ALRM, it shall end with status 99 through its EXIT trap. | K20 9 |
| TST-R225 | O | Where `printtest` is chosen and `ippeveprinter` is present, `run-box.sh` shall start two stand-ins on ports from 8640 + 2 × (slot letter − `A`), one taking PDF and PWG raster and one PWG raster alone, and kill them by their process IDs at exit. | K20-R20 |
| TST-R226 | E | When the `arm` box is started, `run-box.sh` shall start QEMU through BOX's `run/run-qemu.sh` with no display, no sound and no MIDI, the share, and the WebKit root when there is one, and run `box-suites.sh arm` against the slot's SSH port. | K20 8.6 |
| TST-R227 | E | When `intel` is staged, `run-box.sh` shall take an Intel build host slot, send the share and `remote.sh` to `/tmp/roslin-wimptest-<slot>` there, and run `remote.sh` under an alarm of the sum of the suites' limits plus 600 s. | K20 8.6 |
| TST-R228 | E | When the Intel run ends, `run-box.sh` shall fetch the pictures and logs, remove the remote directory when both came back, and otherwise keep it under a new name and say so. | K20 8.6 |
| TST-R229 | X | If the Intel run gives no GATE line, then `run-box.sh` shall print `GATE intel: 0 passed, N failed`, N being the number of suites sent, and exit with 99. | K20 5.3 |
| TST-R230 | E | When `box-suites.sh` starts, it shall wait for the box to answer `Echo up` (or `BOX_SSH_UP`), trying `BOX_SSH_TRIES` (60) times 2 s apart, each under a 20 s alarm, and then wait 5 s more. | K20 8.6 |
| TST-R365 | X | If there is a `suites.token` and the box that answers does not give back its mark, then `box-suites.sh` shall refuse the run before it runs a suite. | K20-R34 |
| TST-R366 | X | If the QEMU of the run (`BOX_QEMU_PID`) is not running, before the box answers or while suites are left, then `box-suites.sh` shall refuse the run. | K20-R34 |
| TST-R367 | E | When there is a `suites.setup`, `box-suites.sh` shall run its commands in the box before any suite, print their output, and go on when one fails. | K20 8.6 |
| TST-R231 | X | If the box does not answer, then `box-suites.sh` shall print `GATE <arch>: not run (status 99): the box did not come up` and exit with 99. | K20 8.6 |
| TST-R232 | U | `box-suites.sh` shall run up to JOBS suites at once (1 by default, `ROSLIN_BOX_JOBS` (3) from `run-box.sh`), and at least one. | K20 9 |
| TST-R233 | U | `box-suites.sh` shall run each suite over SSH under an alarm of its limit, with `BatchMode`, a 5 s `ConnectTimeout` and the box's host key unchecked, and write `STATUS SECONDS` to `<suite>.result`. | K20 8.6, 12 |
| TST-R234 | X | If SSH ends with status 255 and the log holds no `PASS` or `FAIL`, then `box-suites.sh` shall run the suite again, up to 3 times. | K20 10 |
| TST-R235 | E | When a suite's alarm fires, `box-suites.sh` shall add `box-suites.sh: <suite> passed its time limit of N seconds` to its log, and the suite shall fail. | K20-R14 |
| TST-R236 | E | When a suite's limit passes, the runner shall end the suite's processes in the box or on the machine before it starts another suite. | K20-R14 |
| TST-R237 | U | `box-suites.sh` shall report each suite of `suites.notrun` as `NOT RUN <suite>: <why>`, write that to its log, and count it. | K20-R11 |
| TST-R238 | E | When a suite passes, `box-suites.sh` shall print `PASS <suite> (N s)` and its timing lines; when it fails, `FAIL <suite> (ssh status S, N s): <log>` and the first 20 lines matching `FAIL`, `failed` or `box-suites.sh:`. | K20 8.6 |
| TST-R357 | U | `box-suites.sh` shall run at most one suite of `suites.big` (the tag `3d` of `suites.tab`) at a time in a box, and shall start later suites that are not in it meanwhile. | K20 9 |

### 5.12 A metal run

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R250 | U | `run-metal.sh` shall take `mini`, `macbook` or `air`, and refuse any other first word. | K20 8.7 |
| TST-R251 | E | When `run-metal.sh` starts, it shall take the machine's lock, `lock-mini2018`, `lock-macbook` or `lock-m4air` under BOX's `pub/`, by `mkdir`, and write its owner and a line to the lock's log. | K20-R19 |
| TST-R252 | X | If the lock is held and `ROSLIN_METAL_LOCK_HELD` is not set, then `run-metal.sh` shall refuse the run and name the holder. | K20-R19 |
| TST-R253 | U | `run-metal.sh` shall release the lock when it ends only if it took it. | K20 8.7 |
| TST-R254 | X | If the machine's control shell does not answer `echo up`, or `/run/rosgd-heat` there is missing or 60 s old or older, then `run-metal.sh` shall refuse the run. | K20-R19 |
| TST-R255 | U | `run-metal.sh` shall find a ROSLIN machine by `/roslin/bin`, and put the share in `/home/.roslin-suites` there, and in `/disc/.box/roslin` on a BOX machine. | K20 8.7 |
| TST-R256 | U | `run-metal.sh` shall stage through `run-box.sh intel`, or `run-box.sh arm` for `air`, with `ROSLIN_METAL_RL`, and prefix each command with `ROSLIN_PRINT_FILES_ONLY=1 taskset <mask>`, the mask being `ROSLIN_METAL_CPUS` or every processor. | K20 8.7 |
| TST-R257 | X | If `RL` is already in the machine's share directory, then `run-metal.sh` shall refuse the run and touch nothing there. | K20 8.7 |
| TST-R258 | E | When the share is on the machine, `run-metal.sh` shall run `box-suites.sh` against `box@<host>` on port 2222 with 5 tries of `echo up`, `ROSLIN_METAL_JOBS` (2) at once, the logs to `out/metal-<m>`, then print the heat reading and fetch the pictures. | K20 8.7 |
| TST-R259 | E | When `run-metal.sh` ends, unless `ROSLIN_METAL_KEEP` is set, it shall kill every process started from the share or from the suites' `/tmp/roslin-<suite>-*` files, remove the share and those files, and say whether anything is left. | K20 8.7 |
| TST-R260 | U | `run-metal.sh` shall remove from `/tmp` only the suites' own names, and BASIC's `bbc-*` directories newer than its own copy. | K20 8.7 |
| TST-R368 | U | `run-metal.sh` shall report as not run the suites that need what only a QEMU box has: `fw-rules`, `fw-boot`, the `-gl` suites of ROSAPPS and `viewhelp-desktop`. | K20 8.7 |
| TST-R369 | U | `run-metal.sh` shall give every suite a `ROSLIN_SOUNDD` and a `ROSLIN_KEYRING_SOCKET` that are not there, so that none reaches the machine's own, and on `air` also `ROSLIN_SOUND=none`. | K20-R20, K20 8.7 |
| TST-R370 | O | Where `ROSLIN_METAL_STAGED` is 1, `run-metal.sh` shall stage nothing, take `out/metal-<m>` as another machine staged it, and take its words as the names of staged suites alone. | K20 8.7 |
| TST-R261 | U | `run-metal.sh` shall end its run with status 99 when it could not run, and otherwise with `box-suites.sh`'s status. | K20-R17 |

### 5.13 The GATE line and exit statuses

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R270 | E | When a host, box or metal run has counted its suites, the runner shall print one line `GATE <target>: N passed, M failed`, followed by `, K not run` when K is above 0. | K20-R16 |
| TST-R271 | U | The GATE line shall be the last line `run-host.sh`, `run-box.sh` and `gate-boxes.sh` print. | K20 5.3 |
| TST-R272 | E | When a run is refused, the runner shall print `GATE <target>: not run (status 99)`, with `: ` and the reason when there is one, and exit with 99. | K20-R16, K20-R17 |
| TST-R273 | U | The target in a refused run's GATE line shall be the runner's own: `host`, `arm`, `intel`, `mini`, `macbook` or `air`. | K20 5.3 |
| TST-R274 | U | A runner shall exit with the number of failed and not-run suites, at most 98. | K20-R17, HLD-R28 |
| TST-R275 | U | A runner shall exit with 99 only when the run was refused or cut short. | K20-R17 |
| TST-R276 | U | A runner shall print, before the GATE line, a line with the run's seconds, its jobs, where the logs are, and the names of the suites that failed and that were not run. | K20 8.5 |

### 5.14 The gate

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R290 | U | `gate.sh` shall take `quick` or `full`, then words; a quick gate shall add the word `quick` to them. | K20 5.2 |
| TST-R291 | X | If `GATE_TARGETS` (`host arm`) names a target other than `host`, `arm` and `intel`, then `gate.sh` shall refuse before it builds or starts a target. | K20 8.8 |
| TST-R292 | E | When the gate starts, it shall print the commit and whether the tree has changes, run `tests/deps.sh check`, print what moved, and go on whatever it found. | K20 8.8 |
| TST-R293 | E | When the gate builds, it shall run `make`, and `make linux` and `make sdk` when `arm` or `intel` is a target, each to its log in `out/gate`. | K20 8.8 |
| TST-R294 | X | If a build fails, then the gate shall print the last 20 lines of its log and `GATE gate: not run (status 99): <goal> failed`, and exit with 99. | K20 8.8 |
| TST-R295 | E | When `intel` is one of several targets, the gate shall start the Intel run in the background before the others, and wait for it after them. | K20 8.8 |
| TST-R296 | U | The gate shall run its targets in the order `GATE_TARGETS` gives, `host` once for `quick` and twice for `full`, the second as `host-again`, each target's output to `out/gate/<target>.log`. | K20 8.8 |
| TST-R297 | E | When a target ends, the gate shall keep its last GATE line, say `not run (status 99)` for it when its status was 99 and the line does not, say `no GATE line` when it gave none, and add the names of its suites not run. | K20 8.8 |
| TST-R298 | E | When a full gate with no words has a total of 0, it shall run `tests/deps.sh write`, and say so when `deps.lock` has changed. | K20-R21 |
| TST-R299 | U | The gate shall end by printing each target's line, and exit with 99 when any target was refused, and otherwise with the total of the targets' statuses, at most 98. | K20 8.8, K20-R17 |

### 5.15 Repeating a suite

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R310 | X | If `repeat.sh` is not given a suite and a count above 0, or the suite is not one suite that runs on the host, then it shall say so and exit with 99. | K20 5.2 |
| TST-R311 | E | When `repeat.sh SUITE N` runs, it shall run the suite N times on the host, each run's output to `out/repeat/<suite>/run-<i>.log`, and keep each failed run's directory as `fail-<i>`. | K20 5.2 |
| TST-R312 | X | If a run is refused, then `repeat.sh` shall stop, print `REPEAT <suite>: not run (status 99)` with the counts so far, and exit with 99. | K20 5.2 |
| TST-R313 | U | `repeat.sh` shall end with `REPEAT <suite>: N runs, P passed, F failed` and exit with F, at most 98. | K20 5.2 |

### 5.16 Sanitizers and the fuzzer

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R320 | X | If `out/check/wimpd` does not exist, then `check.sh` shall refuse with `GATE host: not run (status 99): there is no out/check: make check`. | K20 8.9 |
| TST-R321 | E | When `check.sh` starts, it shall copy the engines, `scene-probe`, `synthrender` and each application's `Engine-*`, `Scene-*` and `Synth-*` from `out/host` to `out/check`, leaving out GamePane, GraphTask and BASIC, and a missing engine shall make only the suites that need it not run. | K20 8.9 |
| TST-R322 | U | `check.sh` shall run `run-host.sh` with `ROSLIN_HOST=check`, `ROSLIN_TIME_SCALE` 4, `ROSLIN_JOBS` 4 and `UBSAN_OPTIONS=print_stacktrace=1`, each unless already set. | K20 8.9 |
| TST-R323 | E | When the suites have run, `check.sh` shall collect the `runtime error:`, `ERROR: AddressSanitizer` and `SUMMARY: …Sanitizer` lines of this run's logs alone, with process IDs and addresses taken out, and write how often each came to `out/check/findings.txt`. | K20 8.9 |
| TST-R324 | U | `check.sh` shall exit with the host runner's status, or with 1 when that is 0 and there are findings. | K20 8.9 |
| TST-R325 | U | `run-tsan.sh` shall delete the old logs of `out/tsan/test`, run `run-host.sh` with `ROSLIN_HOST=tsan`, `ROSLIN_TIME_SCALE` 5, `ROSLIN_JOBS` 2 and `TSAN_OPTIONS="halt_on_error=0 second_deadlock_stack=1"`, on `wimptest surftest composebench layertest robusttest` when no word is given. | K20 8.9 |
| TST-R326 | U | `run-tsan.sh` shall count the `WARNING: ThreadSanitizer` reports in the logs, print the count and the logs that hold them, and exit with the runner's status, or 1 when that is 0 and the count is not. | K20 8.9 |
| TST-R327 | X | If `out/tsan/wimpd` does not exist, then `run-tsan.sh` shall refuse with a `not run` GATE line and status 99. | K20 8.9 |
| TST-R328 | E | When `run-fuzz.sh [COUNT [SEED]]` runs, it shall build `wirefuzz`, `wimpctl` and `out/check/wimpd`, start that wimpd with `--theme Classic --control --display mem`, and run wirefuzz against it with COUNT (1000000) packets from SEED (72) under an alarm of `ROSLIN_FUZZ_ALARM` (3000) seconds. | K20 8.9 |
| TST-R329 | U | `run-fuzz.sh` shall pass only when wirefuzz passes, wimpd is still running at its end, wimpd quits with status 0 when asked (and is killed after 20 s otherwise), and wimpd's log holds no sanitizer report. | K20 8.9 |
| TST-R330 | U | `run-fuzz.sh` shall turn off ASan's container overflow check, give ASan exit code 99 and UBSan 98 with `halt_on_error`, start no soundd, and put its output in `out/fuzz`. | K20 8.9 |
| TST-R331 | U | `run-fuzz.sh` shall print the reasons wimpd gave for closing connections, with counts, and end with `exit <status>`. | K20 5.3 |

### 5.17 What tests may touch

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R350 | U | No suite shall print on a real printer: the runners shall set `ROSLIN_PRINT_FILES_ONLY=1`, and the only printers a suite reaches shall be the `ippeveprinter` stand-ins. | K20-R20 |
| TST-R351 | U | No suite shall look up an mDNS name: `run-host.sh` shall set `ROSLIN_MDNS=off`. | K20-R20 |
| TST-R352 | U | No suite shall play a sound: every soundd a suite reaches shall write to a file. | K20-R20 |
| TST-R353 | U | No suite shall write in a real user's home: each suite's `ROSLIN_HOME` shall lie under its output directory. | K20 12 |
| TST-R354 | U | Wi-Fi firmware, private corpora, 0 A.D. data and the SoundFont shall never be in the repository, and shall be staged only for a run. | K20 12 |
| TST-R355 | U | The runners shall reach a box only through a port forwarded on 127.0.0.1. | K20 12 |
| TST-R356 | U | A metal run shall not start a suite on a machine whose heat guard is not reading, and shall hold the machine's lock throughout. | K20-R19, K20 12 |

### 5.18 A box gate over several boxes

| id | pat. | requirement | trace |
|---|---|---|---|
| TST-R371 | U | `gate-boxes.sh arm\|intel [WORD...]` shall choose the box rows as `run-box.sh` does and run them in `ROSLIN_BOXES` (2) boxes at once, each a run of `run-box.sh` with `ROSLIN_BOX_JOBS` (3) suites at a time and a directory of its own, `out/box-<arch>`, `out/box-<arch>-2` and so on. | K20 8.6 |
| TST-R372 | U | `gate-boxes.sh` shall share the suites out by the seconds in `tests/suites-long.txt`, the longest first and each to the box with the least to do, a suite that is not there counting as 10 s. | K20 8.6 |
| TST-R373 | X | If one to ten suites fail, then `gate-boxes.sh` shall run them again, one at a time in each box, count those that pass then as passed, and name them in the GATE line, unless `ROSLIN_GATE_AGAIN` is 0. | K20 8.6 |
| TST-R374 | X | If a box is refused, a suite has no result, or the counts do not add up to the suites chosen, then `gate-boxes.sh` shall refuse the run with status 99. | K20-R17 |
| TST-R375 | X | If `ROSLIN_BOXES` is not 1 to 9, then `gate-boxes.sh` shall refuse the run. | K20 8.6 |

## 6. Interfaces

K20 holds them: the make goals (5.1), the test commands (5.2), the GATE
line (5.3), the test program's command line (5.4), the shell drivers
(5.6), the build helper scripts (5.7), the staging scripts (5.8), the
table's row (7.1), the result, run and not-run files (7.2), `deps.lock`
(7.3), the debug store (7.6), the build and test variables (11.1 to
11.3, 11.5) and the limits (13).

## 7. Verification

| suite or check | requirements |
|---|---|
| `debugtest` (`tests/debug-check.sh`) | TST-R44 to TST-R48, TST-R50, TST-R61 to TST-R63, TST-R67 (hard links), TST-R69, TST-R70 to TST-R73, TST-R77, TST-R78, TST-R80, TST-R81, TST-R82; and "no half-made file is left" for TST-R45 and TST-R65 on a link that succeeds |
| `make` and `make linux` in every gate | TST-R01 to TST-R03, TST-R20 to TST-R25 |
| `tests/deps.sh check` in every gate, `write` after a passing full gate | TST-R110, TST-R114, TST-R298 |
| every run of a runner | TST-R121, TST-R122, TST-R124 to TST-R128, TST-R160, TST-R191 |
| every suite of the table | TST-R140, TST-R142, TST-R144, TST-R168, TST-R170, TST-R172, TST-R173, TST-R233 |
| `tests/repeat.sh` | TST-R311, TST-R313 |
| `printtest` | TST-R225, TST-R350 |
| rosappstest's own guard | TST-R148 |
| `wirefuzz` (the gate's suite) and `tests/run-fuzz.sh` | TST-R328, TST-R329 |
| `make check`, `make tsan` | TST-R05, TST-R06, TST-R321 to TST-R326 |
| `tests/applist-test.sh`, run by hand | `tools/applist.sh --stale`, on which TST-R164 and TST-R193 rest |
| every run of `gate-boxes.sh` | TST-R371 to TST-R374 |
| every box run | TST-R363, TST-R365, TST-R367 |

No suite checks the harness itself: the runners, the reader, the gates
and `deps.sh` are proved only by being used. Tests we want:

- the reader on a table with a short row, a duplicate, a bad limit, a bad
  kind, an unknown word and a `manual` row chosen by its tag (TST-R122 to
  TST-R127);
- each runner refused in each way, its GATE line and its status
  (TST-R161 to TST-R164, TST-R193, TST-R252, TST-R254, TST-R272,
  TST-R273);
- a suite that passes its limit on the host and in a box, and that its
  processes are gone before the next suite starts (TST-R171, TST-R235,
  TST-R236);
- `ROSLIN_JOBS=0`, `ROSLIN_TIME_SCALE=0` and a limit of 0 (TST-R123,
  TST-R166, TST-R170);
- `account()` on a target that gives no GATE line, one that is refused,
  and totals of 98 and above (TST-R297, TST-R299);
- `deps.sh check` against a lock with a line changed, gone and new, and
  a fragment that names an unlisted sibling (TST-R114, TST-R116);
- `check.sh` with an old finding in a suite not run this time
  (TST-R323);
- the share after a refused run with `ROSLIN_PRIVATE` set, and after a
  metal run (TST-R205);
- the wrapper interrupted during the split, and `debug-split.sh` with a
  failing `llvm-objcopy` (TST-R45, TST-R66);
- `debug-split.sh stale` under `none` on a split program (TST-R78);
- a staging script run with `PYTHONOPTIMIZE` set (TST-R92);
- a box suite that makes a sound, on a ROSLIN machine (TST-R143,
  TST-R352).

## 8. Where the code does not yet keep a requirement

Worst first. Each was read in the code; those marked so need a run to
confirm.

| requirement | what the code does |
|---|---|
| TST-R205 | `run-box.sh` copies `ROSLIN_PRIVATE`'s files into `RL/private` (`run-box.sh`:324-345) before any EXIT trap is set; the traps that remove them are set only once a slot is taken (`run-box.sh`:665, 712). A refusal after the copy (any `notrun` from line 346 to 658) leaves the private programs and corpora in `out/box-<arch>/share`. A metal staging exits at `run-box.sh`:626 with no trap, so they stay in `out/metal-<m>/share` too, and `run-metal.sh` (`run-metal.sh`:131-133) copies them to the machine; its cleanup removes them there but not here. Medium. |
| TST-R116 | `known()` greps only the top-level Makefile, and only for three spellings of a path (`tests/deps.sh`:55-57). The build also reads its siblings through `$(TREE_TOP)/src` and `$(BOXSRC)`: `apps/taskwindow/taskwindow.mk`:74 reads `cpython-box`, and `apps/langs/langs.mk` reads `F66`, `JASM`, `roslin-gc`, `NewOpenDylan`, `zfb2026`, `MacModula2` and `MacBCPL`. `deps.sh` lists none of them (`tests/deps.sh`:18), so `deps.lock` does not record them and a change there is never reported. Medium. |
| TST-R90 | When `ROSLINSRC` is not set, `tools/langlibs.sh`:56 makes the source with `git -C "$BOXSRC/$repo" worktree add`, which writes a worktree record into the sibling's `.git`, and line 53 checks out in that worktree on later runs. With `ROSLINSRC` set, as in the one tree, it copies the source and writes nothing there. The sibling's working tree is not changed, but its repository is. Low to medium. |
| TST-R323 | `check.sh` greps `out/check/test/*/*.log` (`tests/check.sh`:34), every suite's logs, while `run-host.sh` deletes only the chosen suites' `test.log` and `result` (`tests/run-host.sh`:43). A `make check` with words, or after an earlier run, counts the old `wimpd.log` findings of suites not run this time, and exits 1 for them (`tests/check.sh`:43). `run-tsan.sh` deletes its logs first (`tests/run-tsan.sh`:17). Low to medium. |
| TST-R272 | Several refusals exit 99 with no GATE line: `run-metal.sh`:60, 63, 79, 106, 111, 126, 128, 133 and 157; `run-box.sh`:323 to 344 (`\|\| exit 99` after a failed copy, `mkovation.py` or `hd4-stage.py`); `check.sh`:15, 17 and 23; `run-tsan.sh`:15. When `run-box.sh` refuses during a metal staging, its line says `GATE intel` or `GATE arm` (`run-box.sh`:76, called at `run-metal.sh`:124), not the machine's name (TST-R273). Low. |
| TST-R170, TST-R123 | `suites_select()` does not check the limit columns (`tests/suites.sh`:18-30). A limit of 0, or `ROSLIN_TIME_SCALE=0`, gives `perl -e 'alarm 0; ...'` (`tests/run-host.sh`:62, 101; `tests/box-suites.sh`:44, 86), which sets no alarm, so the suite runs with no time limit. A limit that is not a number makes the shell's arithmetic fail in `run_one()`. Low. |
| TST-R166, TST-R232 | `ROSLIN_JOBS=0` makes `while [ ... -ge "$jobs" ]` true for ever (`tests/run-host.sh`:153), and the run hangs before its first suite; `box-suites.sh` waits for ever too with JOBS 0 (`tests/box-suites.sh`:158). Low. |
| TST-R164 | `left=$(bash tools/applist.sh --stale ...)` reads only standard output (`tests/run-host.sh`:56, `tests/run-box.sh`:142). When `applist.sh` cannot list the applications it prints to standard error and exits 2 (`tools/applist.sh`:49), `left` is empty and the stale check passes. Low. |
| TST-R163 | `run-host.sh` runs `make -q` only when `ROSLIN_HOST` is `host` (`tests/run-host.sh`:51), so `check.sh` and `run-tsan.sh` run on sanitizer builds that may be older than their sources. K20 15 lists this. Low. |
| TST-R28 | `make engines` copies with plain `cp` inside `for` loops whose status is that of their last command (`Makefile`:2851-2854, 2858, 2861, 2863, 2866, 2869, 2870), so a failed copy of all but the last engine is ignored and the goal succeeds. `make engines-linux` has `\|\| exit 1` on its copies (`Makefile`:2880-2886, 2890) but not on `synthrender`'s (2888). Low. |
| TST-R291 | An unknown target is found only when the loop reaches it (`tests/gate.sh`:93), after the builds and the earlier targets ran, and after the Intel run was started in the background (`tests/gate.sh`:77-85), which is left running and holding an Intel build host slot. Low. |
| TST-R299 | The gate caps its total at 99 (`tests/gate.sh`:109), so 99 or more failures over its targets read as a refused gate. Low. |
| TST-R321 | `cp "$from/engines/"* ... \|\| exit 99` (`tests/check.sh`:17) refuses the whole sanitizer run when `out/host/engines` is empty or missing, with only `cp`'s own message, rather than leaving only the engine suites not run. Low. |
| TST-R92 | `rlib-stage.py`, `pipedream-stage.py`, `draw-stage.py`, `mod-stage.py`, `drawfile-stage.py`, `sparkfs-stage.py`, `toolbox-stage.py` and `fireworkz-stage.py` check their edits with `assert` (`tools/rlib-stage.py`:305, 311, 353, for one) and are run as `python3` without `-I` (`Makefile`:937, 1309, 1330, 1353, 1479, 1584, 1690, 1782). With `PYTHONOPTIMIZE` set in the environment the checks are not made and an unpatched source is staged (also TST-R102). Low. |
| TST-R66 | `debug-split.sh` runs under `set -e` with no trap. A failure of `llvm-objcopy` at `tools/debug-split.sh`:95 leaves `<debug>.tmp<pid>`, and at line 99 or 100 leaves `<program>.split<pid>`. The program's real name is not touched. Low. |
| TST-R67 | In a tree the split program is written over the original with `cat "$tmp" > "$dst"` (`tools/debug-split.sh`:103), so an interruption leaves a partly written program under its real name in the staged tree. Low: the tree is staged again. |
| TST-R78 | `stale` names a program only by `.debug_info` (and, under `full`, by a debug link) (`tools/debug-split.sh`:222-225). Under `none` a program split under `split` (symbol table and debug link kept) is not named, nor under `split` one stripped under `none`. Low. |
| TST-R143 | In the box form `wimptest` starts wimpd only, with no soundd and no `ROSLIN_SOUNDD` (`boxrun()`, `tests/wimptest.cpp`:524); so do other test programs, while rosappstest and the sound suites start one. On the host `run-host.sh` gives every suite its own. No sound can be heard: a box has no sound card, and on a real machine `run-metal.sh` names a soundd that is not there (TST-R369). Low. |
| TST-R46 | The wrapper exits with 1 when the first link fails, whatever the link's own status was (`tools/zigwrap/zig`:48). Low. |
| TST-R223 | The EXIT trap sends `kill` to QEMU, sleeps 2 s and releases the slot (`tests/run-box.sh`:665, 684) without waiting for QEMU to end. Whether QEMU always ends within 2 s needs a run to confirm. On the Intel build host, `remote.sh`'s trap does the same (`tests/run-box.sh`:729); when the local alarm kills `ssh` (line 766), whether `remote.sh` there is ended too needs a run to confirm. |
| TST-R236 | The alarm wraps `ssh` on the host side (`tests/box-suites.sh`:44), so a suite that passes its limit goes on running in the box while later suites run. In a box QEMU is killed at the end; on metal `run-metal.sh`'s cleanup kills it (`tests/run-metal.sh`:94-95), but only at the end. Low. |
| TST-R48 | The wrapper deletes the old build ID's debug file (`tools/zigwrap/zig`:56-61) without looking whether another program in `out/<cpu>` carries the same build ID. Whether two programs ever share one needs a run to confirm. Low. |
| TST-R95 | `get-tk.sh`:17 and `get-hardkey-src.sh`:14 refuse a store inside the checkout; `get-soundfont.sh`:21 takes `ROSLIN_SOUNDFONT_STORE` as given, so the SoundFont can be fetched into the working tree, where nothing stops it being committed. Low. |
| TST-R112 | `clang --version 2> /dev/null \| head -1 \|\| echo missing` takes `head`'s status (`tests/deps.sh`:49), so a missing clang is recorded as `tool clang ` with nothing after it. Low. |

## 9. Known limitations

K20 15 lists them. Those that bear on these requirements:

- Logs are read with fixed patterns. A sanitizer finding in wimpd's log,
  or in a program the suite did not start, does not fail the suite
  (TST-R130); `check.sh` counts wimpd's logs only in its total.
- The engines are built by a goal of their own, which the gate does not
  run, so it reports the suites that need them `NOT RUN` until they are
  built or copied (TST-R165, TST-R198).
- A time limit ends the test program, not the tasks it or its wimpd
  started (TST-R171, TST-R236).
- `llvm-objcopy` is not pinned; a new version can change every split
  program (TST-R75).
- The Intel box needs the Intel build host and one of its slots; the runners that
  reach a real machine do not check a pinned host key (TST-R233).
- The same sources built in another checkout give other build IDs
  (DYNLINK 9.4).

## 10. Related documents

- [K20](../../ROSLINSPEC/key/K20-build-test.md): the design.
- docs/DYNLINK.md 9: build IDs, the debug split and the store.
- [High-level design 13 and 14](../../ROSLINSPEC/01-high-level-design.md): the build, the targets and the testing.
- [wimpd/spec.md](../wimpd/spec.md): wimpd, which every suite starts, and its control requests.
- [K16, sound](../../ROSLINSPEC/key/K16-sound.md): soundd, which writes to a file under test.
- [init/spec.md](../init/spec.md): roslin-init, packed into the initial RAM disc.
- [M16, shared libraries](../../ROSLINSPEC/minor/M16-shared-libraries.md): build IDs and fault reports.
