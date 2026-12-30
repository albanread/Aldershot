# The component specifications

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](../applications/README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

Each of these is a `spec.md` beside the source it describes in ROSLIN's
repository. Its requirements are written in EARS (the Easy Approach to
Requirements Syntax), each with an identifier, and each says where
the code does not yet keep a requirement.

| Specification | Component | Design |
| --- | --- | --- |
| [init/spec.md](init/spec.md) | roslin-init, process 1 | K12 |
| [wimpd/spec.md](wimpd/spec.md) | wimpd, the window server | K01, K02 |
| [libriscos/spec/wimp.md](libriscos/spec/wimp.md) | libriscos: the Wimp client | K03 |
| [libriscos/spec/os.md](libriscos/spec/os.md) | libriscos: the OS layer | K04 |
| [libriscos/spec/swi.md](libriscos/spec/swi.md) | libriscos: the SWI layer and the 32-bit-clean process | K05 |
| [libriscos/spec/swi-wimp-vdu.md](libriscos/spec/swi-wimp-vdu.md) | libriscos: the Wimp and VDU SWIs | K06 |
| [libriscos/spec/swi-graphics.md](libriscos/spec/swi-graphics.md) | libriscos: the graphics SWIs | K07 |
| [libriscos/spec/swi-system.md](libriscos/spec/swi-system.md) | libriscos: the system SWIs | K08 |
| [gfx/spec.md](gfx/spec.md) | gfx: the look and its rendering libraries | K10 |
| [presenter/spec.md](presenter/spec.md) | the presenter, roslin-present | K11 |
| [rlib/spec/ole.md](rlib/spec/ole.md) | Acorn OLE: the protocol, the shell and the application engines | K14 |
| [soundd/spec.md](soundd/spec.md) | soundd and the music service | K16 |
| [netd/spec.md](netd/spec.md) | roslin-netd, roslin-fetch, roslin-tls, roslin-shares | K17 |
| [tests/spec.md](tests/spec.md) | the build and test system | K20 |
| [tools/spec.md](tools/spec.md) | the image builder, the updater and the installer | K20 |
| [services/spec.md](services/spec.md) | the service manager and the firewall | K21 |
| [apps/keyring/spec.md](apps/keyring/spec.md) | the keyring keeper and !Keyring | M03 |
| [apps/runarm32/spec.md](apps/runarm32/spec.md) | runarm32, for 32-bit ARM programs | M14 |
| [apps/hardkey/spec.md](apps/hardkey/spec.md) | the hardware key, the protected Home and the lock screen's helper | M17 |
| [apps/runarm32/arm26/spec.md](apps/runarm32/arm26/spec.md) | runarm26, for 26-bit ARM programs | M19 |
| [apps/boardgames/spec.md](apps/boardgames/spec.md) | !Chess and !Go | M21 |
| [apps/nzap/spec.md](apps/nzap/spec.md) | !NZap, the editor Zap made again | M23 |
| [apps/ferry/spec.md](apps/ferry/spec.md) | !Ferry, two directories side by side | M25 |
| [apps/maps/spec.md](apps/maps/spec.md) | !Maps, the map viewer | M26 |
