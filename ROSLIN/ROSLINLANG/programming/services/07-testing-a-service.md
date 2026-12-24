# Testing a service

A service is easiest to correct before it is installed. This chapter describes how to run a service by hand as the manager would, how to try it with a small client, and how to follow it once it is installed.

## Running it by hand

Open a task window in the service's directory and run its `run` line, with the language's command:

```
*Python3 -u greeter.py
```

When it is run by hand, the program has no `LISTEN_FDS` and no `SERVICE_NOTIFY`, so each example in [A service in each language](06-a-service-in-each-language.md) opens its port on 127.0.0.1 itself and prints its log lines in the task window. Escape stops it.

A program run this way has the user's rights and sees the whole of Home. Under the manager it sees only its own directory, its state folder and the folders its description names. A program that reads a file outside those therefore works by hand but fails as a service, so name every folder it needs in a `reads` or `writes` line, and keep its own data in `SERVICE_STATE`.

A program that reads `SERVICE_STATE` or `SERVICE_NAME` should have a value to fall back on when it is unset, such as the current directory, as the Lua example in that chapter does, so that it runs by hand as well.

## Trying it with a client

A one-line client in Tcl or Python, in another task window, connects and prints the service's reply:

```tcl
set s [socket 127.0.0.1 8087]; puts [gets $s]; close $s
```

```python
import socket; print(socket.create_connection(("127.0.0.1", 8087)).recv(200).decode())
```

Try a web service with `!Browser`, at `http://127.0.0.1:PORT/`.

## Installing it

1. Create `Home.Services.!Name`, and copy into it the `!Service` and what the `run` line needs. `!Code`'s Install as a service does this for a Gleam project. A service directory dropped on `!Services` is copied there too.
2. Look at the service's row in `!Services`, or type `*Services`. A description with a mistake shows `refused` and the line at fault.
3. Start it with Start in `!Services`, or `*ServiceStart Name`.
4. Read its log with `*ServiceLog Name`. The manager's own lines show the start, the user it runs as and, for each port opened in the firewall, `firewall open`.
5. Try it with the client again.

## When it goes wrong

| Seen | Likely cause |
|---|---|
| `refused: line N: ...` | A setting the manager does not know, or a value out of range, on line N |
| `not started: ...` in the log | The program could not be found, a folder leads outside Home, or a port could not be bound |
| `waiting` | A service it needs is not up, or the wait after a quick end |
| `failed` after a few seconds | It ended ten times in a row, each within ten seconds of its start. The last lines of the log show why |
| `starting`, then killed | A `ready notify` service that did not write `READY` within its `startwait` |
| It answers by hand, but not from another machine | Its port is `machine`. Use `network` for the local network |
| Its log is empty while it runs | Its output is held in a buffer. Flush after each line |
| It cannot read a file | The file is in a folder its description does not name |

After a change to the files in `Home.Services.!Name`, the manager reads the description again, and a service that was running is stopped and started with the new one. If the program was changed but not its description, start it again with Restart.

## See also

- [Running and controlling services](05-running-and-controlling-services.md)
- [What a service is given](03-what-a-service-is-given.md)
- [A teletext board: !Viewdata](08-a-teletext-board.md): a service and its suite
- [HelpView walked through](09-helpview-walked-through.md), a service and its box test
