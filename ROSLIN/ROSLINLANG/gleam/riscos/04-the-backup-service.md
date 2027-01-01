# !Backup, a service in Gleam

`!Backup` is one of the services that come with ROSLIN, in `System.Services`. It makes timed, versioned copies of Home on a removable disc or a network share, keeping each file's RISC OS type and access. It is written in Gleam, with a small Erlang module for files, and uses `gleam_stdlib`, `gleam_erlang` and `gleam_otp`. This chapter describes what it does and how to use it, and then explains how its code is arranged, as an example of a real service.

## Using it

`!Backup` does not run until it is started. Start it once in `!Services`, and from then on it runs whenever its disc is present, and starts again each time the machine does. **Stop** ends that. The tick **Start with the machine** in `!Services` shows whether it does.

1. Name a USB disc `Backup`, or connect a share named `Backup`.
2. Start `Backup` in `!Services`, or `*ServiceStart Backup`.
3. It backs up Home immediately if it has not done so since the last time in its timetable, and then at 02:00 each day while the disc is present.

`!Services` shows its last line, such as `backed up 19 Nov 02:15, 2 copied` or `not done 19 Nov 02:00: the disc is full`. To back up now, choose **Run now** in `!Services`, or type in a task window:

```
roslin-services ask Backup run
```

### Its settings

Its settings are in the file `Backup` beside its `!Service`. To change them, copy that file to `Home.Choices.Backup` and edit the copy, which `!Backup` reads instead:

```
to      Disc.Backup        | the disc, or Share.NAME
folder  Backup             | its folder on the disc
what    Home               | or Home.Documents, Home.Pictures ...; one a line
skip    Home.Inbox         | a folder left out; one a line
every   day 02:00          | or hour, or week Sun 02:00
keep    30                 | days of versions kept
```

`!Backup` never copies `.roslin/Firmware`, whatever the settings say. That folder holds a Mac's Wi-Fi firmware, which is Apple's and stays on the Mac it came from.

### What it makes on the disc

Its folder, `Backup` by default, contains:

| Object | Contains |
|---|---|
| `Latest` | A complete copy of what is backed up, as it was at the last completed run |
| `Versions.<date>` | For each run, the files it replaced or removed in `Latest`, as they were |
| `Runs` | A line for each run: when, how many files copied, kept and removed, how long, and done or not done with the reason |
| `Attributes` | On a disc that keeps no extended attributes, each file's access where it differs from a new file's |
| `Last-done` | The start time of the last completed run |

A file's history is its copy in `Latest` and its copies in the `Versions` folders, newest first. Versions older than `keep` days are removed at the end of a run. The space used is one complete copy plus what has changed.

A run that is interrupted, because the disc is removed or the machine is switched off, leaves every file in `Latest` complete, some new and some old, and is recorded as "not done". The next run finishes the job.

## Its description

```
| !Backup: timed, versioned copies of Home to a removable disc or a share
run        erl-shipment erlang-shipment
start      kept
reads      Home
user       desktop
writes     Disc.Backup
writes     Share.Backup
```

- `start kept` leaves it off until the user starts it. The manager then keeps that choice, and starts it with the machine until the user stops it.
- `reads Home` shows it the whole of Home, read-only.
- `user desktop` runs it as the desktop's user, still in its cell. A disc's files belong to the desktop's user, so a service running as its own user could not write them. Only a service in `System.Services` may use this setting.
- `writes Disc.Backup` and `writes Share.Backup` let it write that disc and that share. A service that writes a disc is started when the disc appears, and stopped before the disc is released.

## How its code is arranged

| Module | Does |
|---|---|
| `backup` | The main module: reads the settings, then watches for the disc, the timetable and a requested run, and runs |
| `backup/config` | Reads the settings file into a `Settings` record, with a list of problems |
| `backup/copier` | One run: the two passes over Home and `Latest`, and pruning old versions |
| `backup/every` | The `Every` type: `Hourly`, `Daily(hour, minute)`, `Weekly(day, hour, minute)` |
| `backup/ffi` | The external functions, with their Gleam types |
| `backup_ffi.erl` | Erlang: walking folders, copying files piece by piece, renames, times, the timetable, the environment, `STATUS=` |
| `riscos_file.erl` | The Erlang half of the `riscos_file` NIF |

### The main loop

`main` finds its settings, `Home.Choices.Backup` or its own `Backup` file, logs any problems in them, and calls `watch`. `watch` checks every two seconds:

```gleam
let by_hand = case ffi.read_text(asked) {
  Ok(t) -> string.contains(t, "run")
  Error(_) -> False
}
```

`asked` is the file `Asked` in its state folder, where the manager writes the word given by `roslin-services ask Backup run`. Then, if the disc is present and either a run was requested or the timetable's latest slot is later than the last completed run, it runs. Otherwise it reports, once, that it is waiting for its disc:

```gleam
fn say(line: String) -> Nil {
  ffi.log("backup: " <> line)
  ffi.notify(line)
}
```

`say` writes the line to the log and sends it to the manager as `STATUS=`, so that `!Services` shows `waiting for Disc.Backup`. `watch` then sleeps with `process.sleep` and calls itself. This makes a loop that never returns, because a service's `main` must not return.

### A run

`run` stamps the time, tells the manager `backing up since ...`, and calls `copier.run`, which returns `Ok(stats)` or `Error(#(stats, why))`. A `case` on the result builds the line for `Runs`, the log and `!Services`:

```gleam
let #(stats, line, done, short) = case result {
  Ok(stats) -> ...
  Error(#(stats, why)) -> #(
    stats,
    stamp <> " not done: " <> why <> "; " <> copier.summary(stats) <> took,
    False,
    "not done " <> when(stamp) <> ": " <> why,
  )
}
```

Errors are values here. A full disc is a `DestFailed(why, fatal: True)` from the copier, which stops the run, and the run is reported as not done.

### Whole or reported as not done

The copier copies each new or changed file to a **part file** beside its place in `Latest`, named with the prefix `.backup-part-`. Only when the whole file is written is the old copy moved into this run's `Versions` folder and the part file renamed into place. No file in `Latest` is ever incomplete, and a part file left by an interrupted run is removed by the next run. The method needs only renames, so it works on FAT, exFAT, ext4 and shares alike.

### Keeping file types

A file's type is in its name on ROSLIN, as a `,xxx` suffix or an extension, so a copied name keeps its type on any disc with no extra work.

### Keeping file access

A file's RISC OS access is in its mode bits and its `user.riscos.attr` byte. The copier keeps it on each copy:

```gleam
fn keep(acc: Stats, rel: String, src: String, dst: String) -> Stats {
  let a = ffi.access(src)
  case ffi.keep_access(dst, a) || a == plain_access {
    True -> acc
    False -> Stats(..acc, unkept: [#(rel, a), ..acc.unkept])
  }
}
```

`ffi.access` is `backup_ffi:access/1`, which works out the access byte from the mode bits and `riscos_file:get_attr/1`. `ffi.keep_access` sets the byte on the copy with `riscos_file:set_attr/2`, and its mode, and returns `False` when the disc keeps no extended attributes. Files on such a disc whose access differs from a new file's, &13, are collected in `unkept` and written at the end of the run into `Attributes`. Each has one line, with the byte in hexadecimal and the file's path in Home.

## How it is written

- **Errors as values.** Every file operation returns a `Result`, and the copier says which failures stop a run and which are noted.
- **One loop, plain state.** The settings, the last thing said and the time of the last run are arguments of `watch`, passed to each call.
- **The manager does the rest.** It starts the service when the disc appears, stops it before the disc is removed, keeps its log, and starts it again if it fails.
- **Erlang where Gleam has no library.** Files, times and the descriptor for `STATUS=` are Erlang, in one module, behind Gleam types.

## See also

- [Writing a service](03-writing-a-service.md)
- [Files and the Erlang side](02-files-and-the-erlang-side.md)
