# A service in each language

This chapter shows a small service in each language that the manager runs: Gleam and Elixir first, as [What a service is](01-what-a-service-is.md#the-languages-to-write-a-service-in) recommends, then Erlang, Python, Tcl and C, and finally a job in Lua. The Gleam service is the web page that `!Code` creates. The others are all the same service, `!Greeter`, which answers each connection to port 8087 on this machine with a line of greeting and closes it. Only one service named `Greeter` can be installed at a time, so each is an alternative to the others.

Every example takes its socket from descriptor 3 when the manager has supplied one, and otherwise opens port 8087 on 127.0.0.1 itself, so that it can be run and tried by hand in a task window first.

## Gleam

`!Code` creates a Gleam service with New Gleam service, or with New project and the type `gleam-service`. A project named `greeter` contains:

| File | Contains |
|---|---|
| `gleam.toml` | The project: its name, `target = "erlang"`, and no packages |
| `src/greeter.gleam` | The service, which takes its socket and answers each request with a page |
| `src/greeter_ffi.erl` | The part in Erlang that uses Erlang's `gen_tcp` |
| `!Service` | The description |

The description:

```
| !Greeter: a Gleam service, made by !Code
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8085 machine
```

The Gleam part:

```gleam
/// A listening socket: Erlang's gen_tcp, in greeter_ffi.erl
pub type Socket

@external(erlang, "greeter_ffi", "listen")
fn listen(port: Int) -> Result(Socket, String)

@external(erlang, "greeter_ffi", "answer_next")
fn answer_next(listener: Socket, page: fn(String) -> String) -> Nil

@external(erlang, "greeter_ffi", "log")
fn log(line: String) -> Nil

pub fn main() {
  case listen(8085) {
    Ok(listener) -> {
      log("greeter: answering")
      serve(listener)
    }
    Error(why) -> log("greeter: cannot listen: " <> why)
  }
}

fn serve(listener: Socket) -> Nil {
  answer_next(listener, page)
  serve(listener)
}

/// The page for a request's path.
pub fn page(path: String) -> String {
  case path {
    "/" -> "<!doctype html><title>Greeter</title><h1>Hello from Greeter</h1>"
    _ -> "<!doctype html><title>Not here</title><p>There is no " <> path <> " here."
  }
}
```

The Erlang part takes the socket that the manager handed over, or listens on 127.0.0.1 when it is run by hand, and answers each connection in a separate Erlang process:

```erlang
-module(greeter_ffi).
-export([listen/1, answer_next/2, log/1]).

listen(Port) ->
    Opts = [binary, {packet, http_bin}, {active, false}],
    R = case os:getenv("LISTEN_FDS") of
            false -> gen_tcp:listen(Port, [{ip, {127, 0, 0, 1}}, {reuseaddr, true} | Opts]);
            _ ->
                case gen_tcp:listen(0, [inet6, {fd, 3} | Opts]) of
                    {ok, L6} -> {ok, L6};
                    _ -> gen_tcp:listen(0, [inet, {fd, 3} | Opts])
                end
        end,
    case R of
        {ok, L} -> {ok, L};
        {error, Why} -> {error, unicode:characters_to_binary(io_lib:format("~p", [Why]))}
    end.

answer_next(L, Page) ->
    case gen_tcp:accept(L) of
        {ok, S} ->
            P = spawn(fun() -> receive go -> answer(S, Page) end end),
            ok = gen_tcp:controlling_process(S, P),
            P ! go;
        {error, _} ->
            timer:sleep(100)
    end,
    nil.

answer(S, Page) ->
    Path = case gen_tcp:recv(S, 0, 5000) of
               {ok, {http_request, _, {abs_path, P}, _}} -> P;
               _ -> <<"/">>
           end,
    skip_headers(S),
    Body = Page(Path),
    Status = case Path of <<"/">> -> <<"200 OK">>; _ -> <<"404 Not Found">> end,
    gen_tcp:send(S, [<<"HTTP/1.0 ">>, Status, <<"\r\nContent-Type: text/html; charset=utf-8\r\n">>,
                     <<"Content-Length: ">>, integer_to_binary(byte_size(Body)), <<"\r\n\r\n">>, Body]),
    gen_tcp:close(S).

skip_headers(S) ->
    case gen_tcp:recv(S, 0, 5000) of
        {ok, {http_header, _, _, _, _}} -> skip_headers(S);
        _ -> ok
    end.

log(Line) ->
    io:format("~ts~n", [Line]),
    nil.
```

A request that fails ends only its own process. To make the project a service:

1. Build it with Ctrl-Shift-B, and run it with Ctrl-F5. It answers on `http://127.0.0.1:8085/`, which `!Browser` shows.
2. Choose Install as a service from the Project menu. `!Code` runs `gleam export erlang-shipment` and creates `Home.Services.!Greeter` from the `!Service` and the shipment, without the sources.
3. Start it with Start in `!Services`, or `*ServiceStart Greeter`.

`erl-shipment erlang-shipment` reads the package's name from the shipment, adds each of its packages' compiled modules to the code path, and runs the package's `main`. To reach the local network, change `machine` to `network` in the `!Service`.

### Saying it is ready

A Gleam service with `ready notify` writes `READY` through a small Erlang function, which opens a port on the notify descriptor:

```erlang
-module(notify_ffi).
-export([notify/1]).

%% Sends one line to the service manager, such as <<"READY">>.
notify(Line) ->
    case os:getenv("SERVICE_NOTIFY") of
        false -> nil;
        Fd ->
            N = list_to_integer(Fd),
            Port = case get(notify_port) of
                       undefined ->
                           P = open_port({fd, N, N}, [out, binary]),
                           put(notify_port, P),
                           P;
                       P -> P
                   end,
            port_command(Port, [Line, $\n]),
            nil
    end.
```

```gleam
@external(erlang, "notify_ffi", "notify")
pub fn notify(line: String) -> Nil
```

The port belongs to the process that opened it, so call `notify` from one long-lived process. [Writing a service](../../gleam/riscos/03-writing-a-service.md) in the Gleam manual, and [!Backup](../../gleam/riscos/04-the-backup-service.md), give more detail.

## Elixir

An Elixir service is built as an escript, one file that contains the program together with Elixir, which `!Erlang`'s `escript` runs. The manager has no command for `elixir` itself. A mix project `greeter` contains `mix.exs`:

```elixir
defmodule Greeter.MixProject do
  use Mix.Project

  def project do
    [app: :greeter, version: "0.1.0", elixir: "~> 1.20",
     escript: [main_module: Greeter.CLI], deps: []]
  end
end
```

and `lib/greeter/cli.ex`:

```elixir
defmodule Greeter.CLI do
  def main(_args) do
    {:ok, listener} = listen(8087)
    notify("READY")
    IO.puts("greeter: answering")
    loop(listener)
  end

  defp loop(listener) do
    {:ok, socket} = :gen_tcp.accept(listener)
    pid =
      spawn(fn ->
        receive do
          :go -> answer(socket)
        end
      end)
    :ok = :gen_tcp.controlling_process(socket, pid)
    send(pid, :go)
    loop(listener)
  end

  defp answer(socket) do
    :gen_tcp.send(socket, "Hello from Elixir\r\n")
    :gen_tcp.close(socket)
  end

  defp listen(port) do
    opts = [:binary, active: false]
    case System.get_env("LISTEN_FDS") do
      nil -> :gen_tcp.listen(port, [ip: {127, 0, 0, 1}, reuseaddr: true] ++ opts)
      _ -> :gen_tcp.listen(0, [:inet, fd: 3] ++ opts)
    end
  end

  defp notify(line) do
    case System.get_env("SERVICE_NOTIFY") do
      nil -> :ok
      fd ->
        n = String.to_integer(fd)
        port = Port.open({:fd, n, n}, [:out, :binary])
        Port.command(port, [line, ?\n])
        :ok
    end
  end
end
```

`*Mix escript.build` in the project's folder creates the file `greeter`. `Home.Services.!Greeter` then contains `greeter` and this `!Service`:

```
| !Greeter: says hello to programs on this machine
run        escript greeter
start      asked
ready      notify
listen     tcp 8087 machine
```

`main/1` must not return while the service is to run, because when it returns the escript ends and the manager starts it again. A larger service starts an OTP application with its supervision tree in `main/1` and then sleeps with `Process.sleep(:infinity)`. [Writing a service](../../elixir/riscos/04-writing-a-service.md) in the Elixir manual describes both methods, and Livebook.

## Erlang

An Erlang service can also be an escript. `greeter.escript`:

```erlang
#!/usr/bin/env escript
%% greeter.escript: answers each connection with a line.
main(_) ->
    {ok, L} = listen(8087),
    io:format("greeter: answering~n"),
    loop(L).

loop(L) ->
    {ok, S} = gen_tcp:accept(L),
    gen_tcp:send(S, "Hello from Erlang\r\n"),
    gen_tcp:close(S),
    loop(L).

listen(Port) ->
    Opts = [binary, {active, false}],
    case os:getenv("LISTEN_FDS") of
        false -> gen_tcp:listen(Port, [{ip, {127, 0, 0, 1}}, {reuseaddr, true} | Opts]);
        _ -> gen_tcp:listen(0, [inet, {fd, 3} | Opts])
    end.
```

```
| !Greeter: says hello to programs on this machine
run        escript greeter.escript
start      asked
listen     tcp 8087 machine
```

A service of compiled modules runs with `erl -noshell -pa ebin -s greeter start`, and an OTP application with `erl -noshell -pa ebin -eval application:ensure_all_started(greeter,permanent)`. [Writing a service](../../erlang/riscos/04-writing-a-service.md) in the Erlang manual describes them.

## Python

`greeter.py`:

```python
"""Greeter: answers each connection with a line."""
import os
import socket
import time

def listener():
    if os.environ.get("LISTEN_FDS"):
        return socket.socket(fileno=3)          # the manager's socket
    return socket.create_server(("127.0.0.1", 8087))

srv = listener()
notify = os.environ.get("SERVICE_NOTIFY")
if notify:
    os.write(int(notify), b"READY\nSTATUS=answering\n")
print("greeter: answering")
while True:
    conn, _ = srv.accept()
    with conn:
        conn.sendall(f"Hello from Python at {time.strftime('%H:%M:%S')}\r\n".encode())
```

```
| !Greeter: says hello to programs on this machine
run        python3 -u greeter.py
start      asked
ready      notify
listen     tcp 8087 machine
```

`-u` makes Python write each line of its output immediately, so that the log is up to date. One connection is answered at a time. A service that must answer many at once uses `asyncio` or `socketserver`. The Python manual's [Writing a service](../../python3/riscos/06-writing-a-service.md) gives more detail.

## Tcl

Tcl's `socket -server` binds its port itself, so its `listen` line ends with `own`. `greeter.tcl`:

```tcl
# Greeter: answers each connection with a line.
proc answer {chan addr port} {
    puts $chan "Hello from Tcl at [clock format [clock seconds] -format %H:%M:%S]"
    close $chan
}

socket -server answer -myaddr 127.0.0.1 8087
puts "greeter: answering"
flush stdout
vwait forever
```

```
| !Greeter: says hello to programs on this machine
run        tclsh greeter.tcl
start      asked
listen     tcp 8087 machine own
```

`vwait forever` runs Tcl's event loop, which calls `answer` for each connection. Because the program binds its own port, it can only be a `machine` service. The Tcl manual's [Writing a service](../../tcl/riscos/11-writing-a-service.md) gives more detail.

## C

`greeter.c`:

```c
/* greeter: answers each connection with a line. */
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static int listener(int port)
{
    if (getenv("LISTEN_FDS"))
        return 3;                               /* the manager's socket */
    int s = socket(AF_INET, SOCK_STREAM, 0), on = 1;
    struct sockaddr_in a = {0};
    a.sin_family = AF_INET;
    a.sin_port = htons(port);
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &on, sizeof on);
    if (bind(s, (struct sockaddr *)&a, sizeof a) < 0 || listen(s, 16) < 0) {
        perror("greeter");
        exit(1);
    }
    return s;
}

int main(void)
{
    int l = listener(8087);
    const char *n = getenv("SERVICE_NOTIFY");
    if (n) {
        const char *m = "READY\nSTATUS=answering\n";
        write(atoi(n), m, strlen(m));
    }
    printf("greeter: answering\n");
    fflush(stdout);
    for (;;) {
        int c = accept(l, NULL, NULL);
        if (c < 0)
            continue;
        const char *m = "Hello from C\r\n";
        write(c, m, strlen(m));
        close(c);
    }
}
```

Build it with `make` in a project of the type `c-cli`, and copy the program into the service's directory:

```
| !Greeter: says hello to programs on this machine
run        greeter
start      asked
ready      notify
listen     tcp 8087 machine
```

The program needs none of ROSLIN's libraries. A C++, Mojo or other compiled program is run in the same way, by its name in the service's directory. For C++, `!Code`'s project type `cpp-service` creates a web service on Boost.Asio, with its `!Service`, on port 8086.

## Lua

The manager has no command for Lua, but a `run` line can name `!LuaJIT`'s program by its path, and the manager then makes `!LuaJIT` visible in the service's cell. Lua's standard library has no sockets, and on ROSLIN LuaJIT's FFI cannot call C functions, so a Lua service cannot answer connections. Lua is suited to a job that runs and ends. `starts.lua` records the time of each start of the machine in a file in its state folder:

```lua
-- starts.lua: notes the time of each start of the machine
local state = os.getenv("SERVICE_STATE") or "."
local f = assert(io.open(state .. "/Starts", "a"))
f:write(os.date("%Y-%m-%d %H:%M:%S"), "\n")
f:close()
print("starts: noted at " .. os.date("%H:%M:%S"))
```

```
| !Starts: notes the time of each start
run        /roslin/Apps/!LuaJIT/luajit starts.lua
start      boot
restart    never
```

None of ROSLIN's test suites runs a Lua service yet.

## Other languages

BBC BASIC, FasterBASIC, BCPL, Beef, Modula-2, Oberon, Pascal, Dylan, Forth, Common Lisp, Logo, Scheme and Smalltalk have no command in the manager. A program in one of them that is built into a Linux executable runs as the C program does. The others have not been tried as services.

## See also

- [The description](02-the-description.md)
- [What a service is given](03-what-a-service-is-given.md)
- [Testing a service](07-testing-a-service.md)
