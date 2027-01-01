# Writing a service

A **service** is a program that ROSLIN's service manager runs in the background. It is started when the machine starts, when asked, or when a connection arrives, and is restarted whenever it ends. Gleam is the language of most of ROSLIN's own services, and the manager runs a Gleam program from its erlang-shipment. This chapter explains `!Code`'s `gleam-service` template, describes what the manager provides to a service and what the description can contain, and shows how a service reports that it is ready and reports its state.

## The shape of a service

A service is a directory whose name starts with `!`, in `Home.Services` (`/home/Services`) for your own, or `System.Services` (`/roslin/Services`) for those that come with ROSLIN. A Gleam service contains:

```
Home.Services.!Greeter.!Service            the description
Home.Services.!Greeter.erlang-shipment     what gleam export erlang-shipment made
```

and any other files it reads from its own directory, such as a settings file. The source, `gleam.toml` and the build are not needed there.

The manager reads every description when it starts and whenever either Services folder changes, so a service copied into place is noticed immediately.

## Making one

```
*Project new gleam-service greeter
```

This creates `Home.projects.gleam.greeter`, with `gleam.toml`, `src/greeter.gleam`, `src/greeter_ffi.erl`, `!Service` and a `README`. In `!Code`:

1. Ctrl-Shift-B builds it.
2. Ctrl-F5 runs it here, answering at `http://127.0.0.1:8085/`. Open that in `!Browser`. Stop ends it.
3. *Install as a service*, in the Project menu, runs `gleam export erlang-shipment` and creates `Home.Services.!Greeter` from the `!Service`, any other files beside it, and the shipment.
4. Start it in `!Services`, or with `*ServiceStart Greeter`.

Without `!Code`, the same is done by hand:

```
*Dir /home/projects/gleam/greeter
*Gleam export erlang-shipment
```

Then create `Home.Services.!Greeter`, and copy `!Service` and `build/erlang-shipment` into it, the latter as `erlang-shipment`.

## The template's code

### The Gleam part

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

pub fn page(path: String) -> String {
  case path {
    "/" -> "<!doctype html><title>greeter</title><h1>Hello from greeter</h1>"
    _ -> "<!doctype html><title>Not here</title><p>There is no " <> path <> " here."
  }
}
```

`Socket` is an external type, which Gleam passes around and Erlang works with. `main` obtains the socket and loops for ever in `serve`, which waits for each connection and has it answered with `page`. `main` must not return while the service is to run, because when it returns the program ends and the manager starts it again. If `listen` fails, `main` logs why and returns, and the manager's back-off then spaces out the attempts.

The whole program uses no packages, so it builds without the network.

### The Erlang part

`greeter_ffi.erl` contains the parts that need Erlang's `gen_tcp`:

```erlang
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
```

Under the manager, `LISTEN_FDS` is set, and the listening socket the manager opened is file descriptor 3. `gen_tcp` takes it with `{fd, 3}`, port 0, and the socket's address family: IPv6 for a port open to the network, which the manager binds for IPv4 and IPv6 together, and IPv4 for one on this machine only. When run in `!Code`, with no `LISTEN_FDS`, it opens port 8085 on 127.0.0.1 itself. `{packet, http_bin}` makes Erlang parse each HTTP request line and header.

```erlang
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
```

Each connection is answered in its own process. A request that fails ends only its process, and the next connection is answered as if nothing had happened. `answer` reads the request's path, skips the headers, calls the Gleam `page` function and sends the reply. `log` writes a line to standard output, which is the service's log. Each function returns `nil` where Gleam expects `Nil`.

### The description

```
| !Greeter: a Gleam service, made by !Code
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8085 machine
```

`run erl-shipment erlang-shipment` runs `!Erlang`'s `erl-shipment` on the folder `erlang-shipment` in the service's directory. `start asked` runs it only when started from `!Services` or `*ServiceStart`. `listen tcp 8085 machine` has the manager open port 8085 for this machine only. Change `machine` to `network` to let the local network reach it. The firewall then opens the port while the service runs.

## How erl-shipment runs it

`gleam export erlang-shipment` writes a folder for each package, with its `ebin`, and a start script, `entrypoint.sh`, which needs a command shell. `erl-shipment DIR` does what the script does, without one:

1. It reads the package's name from the line `PACKAGE=` of `DIR/entrypoint.sh`.
2. It adds every `DIR/*/ebin` to the code path.
3. It runs `erl` with `-eval "PACKAGE@@main:run(PACKAGE)"`, `-noshell`, and any further arguments after `-extra`.

`PACKAGE@@main:run/1`, made by the compiler, starts the package's OTP application, calls the main module's `main`, and ends the emulator with status 0 when it returns, or prints a panic as `runtime error` and ends with status 1.

## The description in full

| Setting | Values | Meaning |
|---|---|---|
| `run` | A command | Required. For a Gleam service, `erl-shipment erlang-shipment`. Split at spaces, with no quoting |
| `start` | `boot` (the default), `desktop`, `asked`, `kept`, `connection` | When it runs. `kept`: as `asked`, but once started it starts with the machine too, until it is stopped |
| `restart` | `always` (the default), `failed`, `never` | When it is started again |
| `stop`, `stopwait` | `term` or `int`; seconds, 10 by default | How it is asked to stop, and how long it has |
| `listen` | `tcp` or `udp`, a port, `machine`, `network` or `anywhere`, and optionally `own` after `machine` | A port it is given; one line each |
| `ready`, `startwait` | `started` or `notify`; seconds, 30 by default | When it counts as running |
| `memory` | A size, 16M or more; 512M by default | Its address-space limit |
| `files` | 16 to 65536; 1024 by default | Its open-files limit |
| `reads`, `writes` | A folder of Home, such as `Home.Documents` | Folders it may read, or write |
| `environment` | `NAME=value`, no spaces | A variable for it |
| `needs` | Another service's name | Started only once that one runs |
| `network` | `on`, `off` | Whether it runs on the machine's network. Without this line it does so when it has a `network`, `anywhere` or `own` port, or `distribution loopback`. Any other service has a network of its own that holds only loopback; its `machine` ports work all the same, but a service that makes connections to other machines needs `network on` |
| `distribution` | `off` or `loopback` | Its own Erlang node on 127.0.0.1, for `*ServiceShell` |
| `user` | `desktop` | Runs as the desktop's user; for `System.Services` only |

A service in `Home.Services` does not follow its `start` rule until you have started it once, because any program could put a folder there. Its log says so, and says it again when its description changes. `*ServiceStart` and Start in `!Services` are enough, and so is dropping the service's folder on `!Services`, which copies it into `Home.Services`. The tick Start with the machine in `!Services` makes a `start asked` service start with the machine as well, and so does `roslin-services boot NAME on`, typed in a task window.

A setting the manager does not know is refused, and the service is not run. The Erlang manual's chapter on writing a service describes every setting at length.

## What the manager gives it

The service runs in a **cell**. It runs as its own user, with its directory read-only and its own state folder read-write. It sees none of Home except the folders that its `reads` and `writes` lines name, the system read-only, and only its own processes.

| Variable | Value |
|---|---|
| `HOME`, `SERVICE_STATE` | Its state folder: the place for its data |
| `SERVICE_NAME` | Its name, without the `!` |
| `SERVICE_DIR` | Its directory, where its own files are |
| `SERVICE_HOME` | `/home`, when it reads or writes folders of Home |
| `LISTEN_FDS`, `LISTEN_NAMES` | The number of its sockets, from descriptor 3, and what each is |
| `SERVICE_NOTIFY` | The descriptor for `READY` and `STATUS=` |
| `PATH` | `/roslin/bin:/usr/bin:/bin` |
| `LANG` | `C.UTF-8` |

It starts in its own directory, so a settings file beside its `!Service` is read by its name:

```gleam
let settings = files.read_text(getenv("SERVICE_DIR", ".") <> "/Settings")
```

## Saying it is ready, and how it is

With `ready notify` in its description, a service counts as running only when it writes `READY` on the descriptor in `SERVICE_NOTIFY`. Any service may also write `STATUS=` and a line, which `!Services` shows beside it. The descriptor is a pipe that is already open, and Erlang writes to it through a port:

```erlang
-module(notify_ffi).
-export([notify/1]).

%% Sends one line to the service manager, as <<"READY">> or <<"STATUS=...">>.
notify(Line) ->
    case os:getenv("SERVICE_NOTIFY") of
        false -> nil;
        Fd ->
            Port = case get(notify_port) of
                       undefined ->
                           N = list_to_integer(Fd),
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

notify("READY")
notify("STATUS=serving, 3 notes")
```

The port belongs to the process that opened it, and is kept in that process's dictionary, so call `notify` from one long-lived process. `!Backup` writes `STATUS=` lines such as `backed up 19 Nov 02:15, 2 copied`.

## Its log

Everything the program writes to standard output and standard error, `io.println` and `io.println_error` included, is sent to the manager, which keeps it, with the time of each line, as the service's log. The log is the last 1 MB and one older 1 MB file. A panic's report is written there too. `*ServiceLog Greeter` prints the last 20 lines, `*ServiceLog Greeter 100` the last hundred, and `!Services` shows it as it grows.

## Being started again

The manager restarts a service that ends, according to its `restart` setting, after a wait. The wait grows with each quick end, which is a run of under ten seconds: 1, 2, 4 and 8 seconds, then 60. After ten quick ends in a row the service is marked failed, and waits until you start it.

Inside the program, `gleam_otp`'s supervisors restart its failed parts immediately, as [gleam_otp](../library/11-gleam-otp.md#supervisors) describes. The manager is the last resort, for a program that ends.

## Being stopped

`*ServiceStop`, `!Services` and the machine's shutdown send the program `SIGTERM`. The emulator responds by stopping its applications in order and ending. A program that has not ended within its `stopwait`, ten seconds unless set, is killed.

## !Hello

ROSLIN's first Gleam service, `!Hello` in `System.Services`, is the template's model. It answers on port 8080 from the local network with a page that names the machine and how long it has been up. Its description is:

```
| !Hello: a small Gleam web service
run        erl-shipment erlang-shipment
start      asked
listen     tcp 8080 network
```

Its `hello_ffi.erl` adds `host_name/0`, from `inet:gethostname/0`, and `seconds_up/0`, from `erlang:statistics(wall_clock)`. Start it in `!Services` and open `http://127.0.0.1:8080/`, or the machine's address from another machine on the network.

## See also

- [!Backup, a service in Gleam](04-the-backup-service.md)
- [Logs, ports, the firewall and the desktop](05-logs-ports-firewall-desktop.md)
- [Externals](../language/10-externals.md)
