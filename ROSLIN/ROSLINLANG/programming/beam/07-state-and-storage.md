# State and storage

A service keeps things it knows: settings, counts, caches, records of what it has done. On the BEAM the question is always where each piece is kept, because each place survives a different kind of failure. This chapter describes the places: a process's own state, the node's tables, the disc, and ROSLIN's folders and files. It ends with a list of which of these are shipped with ROSLIN.

## What survives what

| Kept in | Survives a crash of the process using it | Survives the owner's crash | Survives the node's end |
|---|---|---|---|
| A process's state | No | No | No |
| An ETS table | Yes, if another process owns it | Only with an heir | No |
| `persistent_term` | Yes | Yes | No |
| A DETS table, or Mnesia on disc | Yes | Yes | Yes, once written |
| A file | Yes | Yes | Yes, once written |

The table follows from [Failure and links](04-failure-and-links.md). What a process holds is lost when it fails, and what the node holds is lost when the emulator ends, as it does at every restart by the service manager and every stop of the service. Data that must outlive the program is kept on the disc.

## A process's state

The simplest place is the state of a server, which is the value that a `gen_server` or a Gleam actor passes from one message to the next. It needs no locks, since only the process touches it, and it is the right place for most state. Other processes reach it by making a call, which keeps every change to it in one place.

Its limits are that it is lost when the process fails, and that it is reached one request at a time. A process that holds data many other processes read often can become the bottleneck of a service, with a long mailbox, and a large state makes its garbage collections long.

## ETS

**ETS**, the Erlang term storage, keeps tables of tuples in memory outside every process's heap. Many processes can read and write a table at once, without passing through a server.

```erlang
ets:new(sessions, [set, public, named_table, {read_concurrency, true}]),
ets:insert(sessions, {Token, User, erlang:system_time(second)}),
ets:lookup(sessions, Token).
```

- A table belongs to the process that created it, and is removed when that process ends. A table that should outlive the processes that use it is created by a long-lived process that does nothing else, or is given an **heir**, a process that takes it over when its owner ends.
- `lookup` copies the tuple out of the table into the caller's heap, and `insert` copies it in. Large values are best kept as binaries, which are shared instead.
- Single operations on one key are atomic, and `ets:update_counter/3` changes a count atomically. Two operations in a row are not, because another process can act between them.
- A table's access is `public`, where any process may write, `protected`, the default, where only the owner writes, or `private`, where only the owner reads or writes.

Elixir uses `:ets` directly. Gleam reaches it through externals, functions written in Erlang and given Gleam types. [ETS and Mnesia](../../erlang/library/08-ets-and-mnesia.md#ets), in the Erlang manual, lists the functions.

## persistent_term

`persistent_term` holds terms that are read very often and changed seldom, such as a service's settings once they are read. Reading one copies nothing and takes no lock. Changing or removing one is expensive, because the emulator must ensure that no process still refers to the old value, which means scanning every process and may cause collections across the node. It suits a value set once at start and read at every request. It does not suit a counter.

## counters and atomics

`counters` and `atomics` are arrays of integers that many processes can change at once without a table or a server. They suit statistics, such as requests answered, that every connection's process adds to.

## DETS and Mnesia

**DETS** keeps tables like ETS's in a file, so that they survive the emulator's end. A table holds at most 2 GB. A table not closed before the emulator ends is repaired the next time it is opened, which can take a long time. A service should therefore close its tables in a `terminate/2` callback, which runs when the manager stops it with `SIGTERM`, but not when the emulator is killed.

**Mnesia** is a database of tables of records, built on ETS and DETS, with transactions and queries. A table can be kept in memory, in memory with a copy on disc, or on disc only. Mnesia keeps its files in a schema directory, for which a service names a folder in its state folder. Mnesia can replicate tables between nodes, but that needs distribution, which ROSLIN provides to a service on the loopback address only, so on ROSLIN Mnesia is a database for one node.

Both are part of `!Erlang`. Neither is used by ROSLIN's own services, which keep their data in files.

## Files

A service on ROSLIN sees the disc as its cell allows, as the service manager arranges it:

| Place | Linux path | The service may |
|---|---|---|
| Its own directory | `SERVICE_DIR` | Read: its program and its settings |
| Its state folder | `SERVICE_STATE`, which is also `HOME` | Read and write: its data, caches, Mnesia's files |
| A folder of Home named by a `reads` line | Its usual path, under `/home` | Read |
| A folder of Home named by a `writes` line | Its usual path, under `/home` | Read and write; what it makes belongs to Home's owner |
| A disc or share named by `writes Disc.NAME` | The path in `SERVICE_DISCS` | Read and write, while the disc is there |

Files are read and written with Erlang's `file` module, Elixir's `File`, or, in Gleam, through externals to `file` or a package such as `simplifile`. All use Linux paths.

### File types and access

On ROSLIN a file's RISC OS type is part of its Linux name, as either a `,xxx` suffix, such as `Notes,fff`, or an extension that ROSLIN's table of types knows, such as `.txt`. A program that names a file gives it its type, and a program that copies a file under the same name keeps its type, with no further work. Erlang's source files, `NAME.erl`, are Text by that table. Its compiled modules, `NAME.beam`, are not in it, so they have no type and the Filer shows them as Data.

A file's RISC OS access attributes are kept in its Linux mode and in one byte of an extended attribute, `user.riscos.attr`, which holds what the mode cannot, chiefly the locked bit. Erlang's `file` module has no functions for extended attributes, so `!Erlang`'s emulator has ROSLIN's own NIF linked into it, `riscos_file`, with two functions:

| Call | Result |
|---|---|
| `riscos_file:get_attr(Path)` | `{ok, Byte}`, `none` when the file has none, or `{error, Why}` |
| `riscos_file:set_attr(Path, Byte)` | `ok`, or `{error, Why}`; `enotsup` on a disc that keeps no extended attributes |

The C half is in the emulator. The Erlang half, a module of a few lines that loads it, is not part of `!Erlang`, so a program that uses it includes `riscos_file.erl` in its own source, as `!Backup` does. [The riscos_file module](../../erlang/riscos/02-file-names-and-types.md#the-riscos_file-module), in the Erlang manual, lists it in full.

### Writing so that a failure leaves things usable

A process that fails while writing a file leaves the file incomplete. A service that must not leave half a file writes the new contents to another name in the same folder, and renames it into place when it is complete, because a rename within one filing system replaces the old file in one step. `!Backup` writes every copy as a part file beside its place, named with the prefix `.backup-part-`, and renames it only when the whole file is written, so that no file in its backup is ever incomplete, whether on FAT, exFAT, ext4 or a share.

## What is shipped

| Facility | On ROSLIN |
|---|---|
| ETS, `persistent_term`, `counters`, `atomics` | In `!Erlang`, as part of the emulator and `stdlib` |
| DETS, Mnesia, QLC | In `!Erlang` |
| `file`, `filelib`, `filename` | In `!Erlang` |
| `riscos_file` | Its NIF is in `!Erlang`'s emulator; its Erlang half is carried by each program |
| Gleam's standard library, `gleam_stdlib`, and `gleam_erlang` and `gleam_otp` | Not in `!Gleam`. A project fetches them from Hex when it is built, and they are then inside its erlang-shipment |
| Database drivers and other packages with native code, such as SQLite bindings | Cannot be used: a ROSLIN program cannot load a NIF that is not linked into the emulator |
| Elixir's `File`, `Path` and Erlang's modules from Elixir | In `!Elixir` and `!Erlang` |

## See also

- [ETS and Mnesia, in the Erlang manual](../../erlang/library/08-ets-and-mnesia.md)
- [File names and file types, in the Erlang manual](../../erlang/riscos/02-file-names-and-types.md)
- [Files and the Erlang side, in the Gleam manual](../../gleam/riscos/02-files-and-the-erlang-side.md)
- [Files and file types, in the Elixir manual](../../elixir/riscos/02-files-and-file-types.md)
