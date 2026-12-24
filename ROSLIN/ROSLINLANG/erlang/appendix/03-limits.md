# Limits

This appendix lists the limits of the emulator, the defaults that `!Erlang` runs with, and the limits that ROSLIN's service manager sets for a service.

## The emulator

| Limit | Default | Changed by |
|---|---|---|
| Processes at once | 1,048,576 | `+P N`, up to 134,217,727 |
| Ports at once | 65,536; each open file or socket also needs a file descriptor | `+Q N` |
| Atoms | 1,048,576 | `+t N` |
| Atom length | 255 characters | Fixed |
| ETS tables | No fixed limit; each uses memory | Not set |
| Arguments of a function | 255 | Fixed |
| Elements of a tuple | 16,777,215 | Fixed |
| Integer size | Limited by memory, up to about 4 million bits | Fixed |
| Binary size | Limited by memory and the address space | Not set |
| Schedulers | One for each processor | `+S N` |
| Dirty I/O schedulers | 10 | `+SDio N` |
| A new process's heap | 233 words, about 1.9 KB; a new process uses about 2.7 KB in all | `+h N` |
| A message queue | No limit; each message uses memory | `max_heap_size` flag |
| Remote nodes | Limited by ports and memory | Not set |

`erlang:system_info/1` reports the current figures: `process_limit`, `process_count`, `port_limit`, `atom_limit`, `atom_count`, `ets_count`, `schedulers_online`.

Running out of atoms, processes or ports raises `system_limit`. Running out of atoms ends the emulator, because atoms are never freed. Do not create atoms from text that comes from outside.

## Timeouts and timers

| Limit | Value |
|---|---|
| The longest `after` time | 4,294,967,295 ms, about 49.7 days |
| `gen_server:call/2`'s timeout | 5000 ms |
| A supervisor's restart limit | 1 restart in 5 seconds, unless set |
| A child's shutdown time | 5000 ms for a worker; `infinity` for a supervisor |

## A service

| Limit | Default | Set by |
|---|---|---|
| Address space, for each process | 512 MB | `memory`, at least 16 MB |
| Open files and sockets, for each process | 1024 | `files`, 16 to 65536 |
| Time to stop | 10 s | `stopwait`, 1 to 600 |
| Time to write `READY` | 30 s | `startwait`, 1 to 600 |
| A quick end | Under 10 s | Fixed |
| Quick ends in a row before it is marked failed | 10 | Fixed |
| Its log | The last 1 MB, and one older 1 MB file | Fixed |

The open-files limit also limits the emulator's ports and sockets, because each connection uses a file descriptor. A service that serves many connections at once needs a `files` line.
