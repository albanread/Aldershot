# A teletext board: !Viewdata

This chapter describes `!Viewdata`, a service that comes with ROSLIN. It is a Viewdata board, as Prestel was, with pages of teletext, 24 rows of 40 cells in eight colours, read by page number over a telephone line. Here the line is the local network. A Viewdata terminal, or the desktop application `!Viewdata`, calls it by telnet on port 8023, and a browser reads it at port 8024. People can post messages in its message areas, and change its pages from the browser.

It is written in Gleam, with a small part in Erlang for the sockets and the files. It shows most of what a service on the BEAM does: a supervision tree, a process for each connection, one actor that owns what is shared, files in the service's state folder, two ports from the manager, and a `STATUS=` line for `!Services`. Its source is `apps/viewdata` in ROSLIN's sources, which are not published here.

## Its files

| File | Contains |
|---|---|
| `!Service` | The description |
| `Viewdata` | Its settings: the board's name, the message areas, the limits, an optional code for editing |
| `Starter` | The first pages, as markup, written into the state folder at the first start |
| `TTXFont` | The RISC OS kernel's teletext font, as text, for the web page. The build makes it from RISC OS 5's own source |
| `src/viewdata.gleam` | `main`: the settings, the first pages, the sockets and the supervision tree |
| `src/viewdata/frame.gleam` | A frame: markup, Viewdata's bytes, teletext's rules for each cell, and HTML |
| `src/viewdata/pages.gleam` | Frames on disc |
| `src/viewdata/board.gleam` | The actor that changes pages, and writes `STATUS=` |
| `src/viewdata/session.gleam` | A telnet connection: the keys, and the frames sent |
| `src/viewdata/web.gleam` | A request to the web page |
| `src/viewdata/acceptor.gleam` | Accepts connections, and has a supervisor start a process for each |
| `src/viewdata/starter.gleam`, `config.gleam` | The first pages and the settings |
| `src/viewdata_ffi.erl` | Erlang's `gen_tcp`, files, the notify descriptor, and the font as a PNG |

## The description

```
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8023 network
listen     tcp 8024 network
```

Two `listen` lines provide two sockets, in order. Descriptor 3 is telnet's, and descriptor 4 is the web page's. Both are open to the local network and not beyond it. The service writes nothing in Home, so it has no `reads` or `writes` line. Its pages are in its own state folder. `start asked` keeps it off until it is started in `!Services`.

## The supervision tree

`main` reads the settings, writes the first pages if there are none, and opens the two sockets. It opens them itself, before the tree, so that an acceptor restarted by the supervisor uses the same socket.

```gleam
let tree =
  supervisor.new(supervisor.OneForOne)
  |> supervisor.restart_tolerance(intensity: 10, period: 60)
  |> supervisor.add(
    supervision.worker(fn() {
      board.start(board_name, pages_dir, state, settings, sessions)
    }),
  )
  |> supervisor.add(
    factory.worker_child(fn(s) { session.start(s, ctx) })
    |> factory.named(sessions)
    |> factory.restart_strategy(supervision.Temporary)
    |> factory.supervised,
  )
  ...
  |> supervisor.add(
    supervision.worker(fn() {
      acceptor.start(telnet, sessions, settings.people, full)
    }),
  )
```

There are five children. The board is one actor. `sessions` and `requests` are factory supervisors, the BEAM's `simple_one_for_one`, which start a child from a template each time they are asked. Their children are `Temporary`, so a connection that ends or fails is not restarted, because its socket is lost with it. The two acceptors take connections and ask a factory for a process for each.

A dropped connection therefore ends one process. A fault in one connection ends that process alone, and the supervisor records it. If the board's actor fails, the supervisor restarts that actor alone, and the connections carry on. They reach it by its name, not by its process, so they find the new one.

## A process for each connection

The acceptor loops on `accept`. For each socket, it asks the factory to start a child, then hands the socket over:

```gleam
case factory.start_child(factory.get_by_name(children), socket) {
  Ok(started) -> ffi.hand_over(socket, started.pid)
  Error(_) -> ffi.close(socket)
}
```

A socket belongs to the process that accepted it. `hand_over` makes the new process its owner (`gen_tcp:controlling_process`) and then sends it a message to start. The child waits for that message before it reads, so it never reads a socket that is not yet its own:

```gleam
pub fn start(socket: ffi.Socket, ctx: Ctx) -> actor.StartResult(Nil) {
  let pid =
    process.spawn(fn() {
      case ffi.wait_go() {
        True -> run(socket, ctx)
        False -> ffi.close(socket)
      }
    })
  Ok(actor.Started(pid, Nil))
}
```

The factory runs this template in its own process, so `process.spawn` links the child to the supervisor.

## A frame

A frame is 960 bytes, which is 24 rows of 40. A byte from `&20` to `&7F` is a character, or a block of mosaic graphics after a graphics colour. A byte from `&80` to `&9F` is a teletext control code, which occupies a cell and is displayed as a space. The characters are teletext's own, so `&23` is a pound sign and `&5F` is a hash, as a Viewdata terminal shows them.

Row 0 is the header, which the board writes itself, with its name, and the page and frame at the right. Row 23 is for the board's own notices. A page's own rows are 1 to 22.

People write frames in markup, one line for each row, with codes in braces:

```
{blue}{nbg}{yellow}{dh}ROSLIN Viewdata
```

That is blue, then new background (the colour so far becomes the background), then yellow, then double height, then the text. `frame.markup_bytes` converts a line into bytes, and `frame.row_markup` converts bytes back into a line, for the web page's editor.

### Teletext's rules

What a cell shows depends on the codes before it on its row. Some codes act at their own cell, and some act after it. `frame.cells` applies the rules, keeping a record of the state so far, its "pen":

```gleam
fn set_at(p: Pen, b: Int) -> Pen {
  case b {
    0x89 -> Pen(..p, flash: False)
    0x8C -> Pen(..p, double: False, held: 0x20)
    0x98 -> Pen(..p, conceal: True)
    0x99 -> Pen(..p, separated: False)
    0x9A -> Pen(..p, separated: True)
    0x9C -> Pen(..p, bg: 0)
    0x9D -> Pen(..p, bg: p.fg)
    0x9E -> Pen(..p, hold: True)
    _ -> p
  }
}
```

`set_after` has the colours, flash, double height and release. Between the two, the code's own cell is a space, or, under hold, the last mosaic repeated. A row with a double-height code hides the row below it, because the lower halves of the double row are shown there.

### Viewdata's bytes

A terminal is sent seven bits. A control code is sent as ESC followed by the code less `&40`, so red, `&81`, is ESC A. `&0C` clears the screen first. A row ends with CR LF, unless it fills all 40 cells, in which case the terminal moves to the next row by itself:

```gleam
let bytes =
  list.flat_map(kept, fn(b) {
    case b >= 0x80 {
      True -> [0x1B, b - 0x40]
      False -> [b]
    }
  })
```

Spaces at the end of a row are not sent, unless the row has a new background, which would show them. Row 23 is not sent with the frame. `frame.say` writes it by moving home and then up one row, which a Viewdata terminal treats as a move to the bottom row.

## Pages on disc

Each frame is a file in the folder `Pages` of the state folder, named by its page and letter, for example `0a` or `31b`. It contains the 960 bytes and nothing else, so the folder can be copied out as a backup and back again.

A name is only ever constructed by `frame.name`, from two numbers. Input from the network is read by `frame.parse_name`, which accepts at most six digits and one letter, and nothing else. Therefore no path from the network reaches the disc.

A frame is written whole, to a part file first, which is then renamed into place. A reader therefore never sees half a frame.

## The board: one actor for what is shared

Any process may read a frame. Only the board writes one. Posting a message and saving a frame are messages to it, handled one at a time, so two people posting at once never write the same frame:

```gleam
pub type Message {
  Post(area: Int, from: String, text: String, reply: Subject(Result(Int, String)))
  Save(page: Int, n: Int, lines: List(String), reply: Subject(Result(Nil, String)))
  Tick
}
```

A connection asks with `process.call`, and waits for the reply:

```gleam
case process.call(ctx.board, 5000, board.Post(area, from, text, _)) {
  Ok(n) -> show(socket, ctx, s, area, n, False, "Thank you: your message is " <> frame.name(area, n))
  Error(why) -> show(socket, ctx, s, area, 0, False, "Not sent: " <> why)
}
```

A message area is a page whose frame `a` describes what the area is for. A new message becomes frame `b`, and those already there move down a letter, so the newest is first. Once the area holds its maximum (25, or fewer by the settings), the oldest is deleted. The board also refuses a new frame once it holds its maximum number of frames in all. These limits, with the limits on a name (20 characters) and a message (400), limit what a stranger on the network can create.

### STATUS=

Every three seconds the board sends itself `Tick`. It asks the sessions supervisor how many children it has, which is how many are connected, and builds a line from that and the count of messages posted. It tells the manager only when the line has changed:

```gleam
case line == s.said {
  True -> s
  False -> {
    ffi.notify(line)
    State(..s, said: line)
  }
}
```

`!Services` shows the line, for example `2 connected, 5 messages posted`. Only the board writes on the notify descriptor, so one process owns it. The count of messages is kept in the file `Posted`, beside `Pages`, so that it survives a restart.

## A telnet connection

`session.run` asks telnet to leave the echo to the board and to send each key as it is pressed, then sends page 0 and reads keys. Telnet's own commands (IAC and what follows) are removed from the input. A command cut off at the end of a read is kept for the next read.

The keys are Prestel's. The session is a small state machine, whose states are browsing, a command after `*`, and typing a name or a message.

| Keys | What they do |
|---|---|
| `*123#` | Page 123 |
| `#` | The page's next frame |
| `*#` | The page before |
| `*00` | The frame again |
| `1` to `9` | A route: from page 3, key 1 is page 31. From page 0, key 4 is page 4 |
| `0` | Up a level: from page 31, page 3 |
| `9` in a message area | Write a message: a name, then the text, each ended by Return or `#` |

A Viewdata keypad's `#` sends `&5F`. Telnet's `#` (`&23`) and Return do the same.

## The web page

A request is also a process, under the `requests` supervisor. Erlang's `{packet, http_bin}` reads the request line and the headers. The body is read only when the request gives its length, and only up to 16 KB.

The page draws a frame as HTML, with each row a `div`, each cell a `span`, and its colours as classes. To look as MODE 7 does, it uses the kernel's own teletext font. When it starts, the service creates a PNG of the font's characters side by side, with Erlang's own `zlib` and `crc32`, and the page serves it as `/ttx.png`. Each character's cell uses it as a mask over the cell's colour, placed on the character by its class. The text is also in the page, hidden, so that it can be found, copied and read aloud. A mosaic is six small blocks in a grid.

| Request | What it does |
|---|---|
| `GET /?p=31b` | Frame 31b, the page number to type, its routes and frames as links, and in a message area a form to post |
| `POST /post` | A message: `p` (the area), `name` and `text` |
| `GET /edit?p=31b` | The frame's rows as markup, to change |
| `POST /edit` | A frame saved. With `code` in the settings, the page asks for it first |

Without a code, anyone on the local network may change the pages while the board runs. A new frame must follow the page's last, so there are no gaps.

## Trying it

When it is run by hand in a task window, with no sockets from the manager, it listens on 127.0.0.1 itself, at 8023 and 8024, and keeps its pages in `./state`. The telnet client of a Viewdata terminal emulator, or `!Viewdata`, then calls `127.0.0.1` port 8023.

The suite `svc-viewdata` runs it under its own manager. It reads page 0 over telnet, follows a route, posts a message and reads it back, has two connections at once and drops one, reads `STATUS=` in the manager's list, posts and edits from the web page, kills the BEAM and checks that the pages are kept. `viewdata-app` checks the desktop application's drawing on a picture of the screen.

## The desktop application

`!Viewdata`, in the Internet folder of Apps, is a Tcl and Tk program consisting of one script. It calls a board over telnet, this machine's by default, or the host and port typed at its top. It writes the incoming data to a screen of 24 rows of 40, as a Viewdata terminal does, and draws each row by the same rules as `frame.cells`, into a Tk photo image of 640 by 480. Each cell is a picture of 16 by 20, made once from the kernel's font, or for a mosaic from its six bits, and kept. A key pressed in the window is sent to the board, which echoes what should be seen.

Tk was the simplest way to draw teletext in a window, because a photo image accepts pixels, Tcl has sockets, and the program is the same for both processors. ROSLIN's own drivers do not draw MODE 7.

## See also

- [A service in each language](06-a-service-in-each-language.md): the smallest Gleam service
- [Supervisors](../beam/05-supervisors.md)
- [Testing a service](07-testing-a-service.md)
