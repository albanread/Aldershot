# The three languages compared

ROSLIN provides three languages for the BEAM: Gleam, Elixir and Erlang. All three compile to BEAM files, run on `!Erlang`'s emulator, and use the same processes, messages, links, supervisors and OTP libraries that the earlier chapters describe. They differ in how a program is written and checked, and in what comes with them. ROSLIN recommends Gleam first for services, Elixir second, and Erlang as the language underneath both. This chapter gives the reasons and the costs, shows the same small supervised service in each, and points to each manual's chapter on writing a service.

## Gleam

Gleam is a statically typed language for the BEAM. Its compiler checks every function's types before the program runs, and rejects a program that could pass the wrong kind of value. It has no `null`, no exceptions for expected errors, and no way to forget a case. A `case` over a custom type must handle every constructor, and a function that can fail returns a `Result`, which the caller must take apart to reach the value inside.

It comes first for these reasons:

- **Mistakes are found at compile time.** A misspelt field, a missing case, a value of the wrong type and a message the receiving process does not handle are all compiler errors, each with a message saying where. In a dynamically typed language each is found when the code runs, which for a service may be weeks later, at the one request that reaches that line.
- **Messages are typed.** A Gleam process receives through a `Subject(Message)`, and the compiler checks every send against `Message`. A message that would remain unread for ever in an Erlang mailbox does not compile.
- **Expected errors are values.** A missing file is an `Error`, which the type system makes the program handle, and only the unforeseen is left to panics and supervisors. This is the division that [Failure and links](04-failure-and-links.md) describes, enforced by the compiler.
- **The language is small.** It has functions, custom types, pattern matching, a pipe operator and little else. It has no macros, no classes and no implicit conversions. A programmer who knows C can read a Gleam program without first learning much.
- **ROSLIN's own services are written in it.** `!Hello`, `!Feeds`, `!DropBox`, `!Backup`, `!Viewdata` and `!HelpView` are Gleam, and are working examples. `!Code` has a `gleam-service` template, builds Gleam with the compiler's language server, and installs a project as a service in one step.

It has these costs:

- **System access is through Erlang.** Gleam's standard library has no file module and no sockets. A service reaches files, the environment, `gen_tcp` and the service manager's descriptor through **externals**: functions written in Erlang, in a small module of the project, and given Gleam types. Every ROSLIN Gleam service has such a module, so a Gleam programmer on ROSLIN reads and writes some Erlang.
- **The standard library is fetched.** `!Gleam` does not contain `gleam_stdlib`, `gleam_erlang` or `gleam_otp`. A project that uses them fetches them from Hex when it is first built, which needs the network. ROSLIN's own services are built on the build machine, with their packages locked.
- **Its OTP library is smaller.** `gleam_otp` has actors and supervisors, but no wrapper for `gen_statem`, and its actors are built by `gleam_otp` itself on Erlang's processes, and are not `gen_server`s.
- **Its ecosystem is young.** There are fewer packages than for Elixir or Erlang, and some that exist include native code, which ROSLIN cannot load.
- **Values from outside need decoding.** Data that arrives untyped, such as JSON or an Erlang term from an external, must be decoded into Gleam types before it is used.

## Elixir

Elixir is a dynamically typed language for the BEAM, with a syntax that many find easier than Erlang's, and macros that let libraries add constructs to the language. Its compiler has a type checker that infers types from the code and warns about code that cannot work, and in Elixir 1.20 it understands every construct of the language. However, it does not reject a program as Gleam's compiler does.

It comes second for these reasons:

- **It has the larger ecosystem.** Elixir's packages on Hex, and its tools, are numerous and mature. Those written in Elixir and Erlang work on ROSLIN.
- **Mix and ExUnit.** Mix builds, tests and packages a project, and makes an escript, which is how an Elixir service is most simply run. ExUnit is a complete test framework.
- **Macros make OTP brief.** `use GenServer` and `use Supervisor` supply a behaviour's boilerplate, and `child_spec/1`, so that a supervised server takes only a few lines.
- **Livebook.** ROSLIN's Livebook service, written in Elixir, runs notebooks of Elixir code. It is a convenient place to try an idea against OTP's libraries before writing it as a service.

It has these costs:

- **Types are checked at run time.** The type checker gives many warnings, but a program it warns about still compiles and runs, and many mistakes are found only when the code runs.
- **Macros hide code.** A macro can expand into code the reader does not see, and a library's macros must be learnt as part of the language.
- **The manager has no `elixir` command.** An Elixir service is run as an escript, `escript NAME`, or by naming `!Elixir`'s `elixir` by its path. ROSLIN's suites test Livebook's way of running Elixir, `livebook-server`, and not these two, so a service should be tried by hand first.
- **It is one more application.** An Elixir program needs `!Elixir` as well as `!Erlang`, except as an escript, which contains Elixir.

## Erlang

Erlang is the language the BEAM and OTP were made for, and in which OTP is written. Every BEAM facility is available from it directly, with no wrapper, and OTP's documentation and source describe everything in Erlang's terms.

- **It is the common ground.** Gleam's externals are Erlang, and Elixir calls Erlang's modules as `:gen_tcp` and `:ets`. The shell that `*ServiceShell` opens is Erlang's, whatever the service's language.
- **It needs nothing else.** `!Erlang` alone builds and runs an Erlang service, with `erlc` and `erl`.

Its costs are that it is dynamically typed, like Elixir; that its syntax, with its full stops, semicolons and capitalised variables, is unfamiliar to most programmers; that `!Erlang` has no `rebar3`, so projects are built with `erlc` directly; and that its files have no RISC OS file type on ROSLIN.

## The same service in each

The service below starts a supervisor with one worker. The worker counts the minutes since it started, and writes a line to the log each minute. If the worker fails, the supervisor starts it again with the count at zero. If it fails more than five times in a minute, the supervisor gives up and the program ends with an error status, so that the service manager starts it again after its back-off. It is the smallest complete example of the arrangement [Supervisors](05-supervisors.md) describes.

### In Gleam

`src/ticker.gleam`, in a project that names `gleam_stdlib`, `gleam_erlang` and `gleam_otp`:

```gleam
import gleam/erlang/process.{type Subject}
import gleam/int
import gleam/io
import gleam/otp/actor
import gleam/otp/static_supervisor as supervisor
import gleam/otp/supervision

pub type Message {
  Tick
}

type State {
  State(minutes: Int, me: Subject(Message))
}

fn start_ticker() -> Result(actor.Started(Subject(Message)), actor.StartError) {
  actor.new_with_initialiser(1000, fn(me) {
    process.send_after(me, 60_000, Tick)
    actor.initialised(State(minutes: 0, me:))
    |> actor.returning(me)
    |> Ok
  })
  |> actor.on_message(handle)
  |> actor.start
}

fn handle(state: State, message: Message) -> actor.Next(State, Message) {
  case message {
    Tick -> {
      let minutes = state.minutes + 1
      io.println("ticker: " <> int.to_string(minutes) <> " minutes")
      process.send_after(state.me, 60_000, Tick)
      actor.continue(State(..state, minutes:))
    }
  }
}

pub fn main() -> Nil {
  let assert Ok(_) =
    supervisor.new(supervisor.OneForOne)
    |> supervisor.restart_tolerance(intensity: 5, period: 60)
    |> supervisor.add(supervision.worker(start_ticker))
    |> supervisor.start
  process.sleep_forever()
}
```

Its description, with the shipment that `gleam export erlang-shipment` makes:

```
run        erl-shipment erlang-shipment
start      asked
```

If the supervisor gives up, this ends `main`'s process, which is linked to it, and the generated main module prints the reason and stops the emulator with status 1.

### In Elixir

`lib/ticker.ex`, in a Mix project whose `mix.exs` has `escript: [main_module: Ticker.CLI]`:

```elixir
defmodule Ticker do
  use GenServer

  def start_link(_), do: GenServer.start_link(__MODULE__, 0, name: __MODULE__)

  @impl true
  def init(minutes) do
    Process.send_after(self(), :tick, 60_000)
    {:ok, minutes}
  end

  @impl true
  def handle_info(:tick, minutes) do
    IO.puts("ticker: #{minutes + 1} minutes")
    Process.send_after(self(), :tick, 60_000)
    {:noreply, minutes + 1}
  end
end

defmodule Ticker.CLI do
  def main(_args) do
    Process.flag(:trap_exit, true)
    {:ok, sup} = Supervisor.start_link([Ticker], strategy: :one_for_one, max_restarts: 5, max_seconds: 60)

    receive do
      {:EXIT, ^sup, reason} ->
        IO.puts("ticker: gave up: #{inspect(reason)}")
        System.halt(1)
    end
  end
end
```

Its description, with the file that `mix escript.build` makes:

```
run        escript ticker
start      asked
```

`main/1` traps exits and waits for its supervisor to end, so that the escript does not return while the service is to run, and ends with status 1 when the supervisor gives up.

### In Erlang

`src/ticker.erl`, the worker:

```erlang
-module(ticker).
-behaviour(gen_server).
-export([start_link/0]).
-export([init/1, handle_call/3, handle_cast/2, handle_info/2]).

start_link() -> gen_server:start_link({local, ?MODULE}, ?MODULE, 0, []).

init(Minutes) ->
    erlang:send_after(60000, self(), tick),
    {ok, Minutes}.

handle_info(tick, Minutes) ->
    io:format("ticker: ~b minutes~n", [Minutes + 1]),
    erlang:send_after(60000, self(), tick),
    {noreply, Minutes + 1}.

handle_call(minutes, _From, Minutes) -> {reply, Minutes, Minutes}.
handle_cast(_Request, Minutes) -> {noreply, Minutes}.
```

`src/ticker_sup.erl`, the supervisor and the start:

```erlang
-module(ticker_sup).
-behaviour(supervisor).
-export([main/0, init/1]).

%% Run by -s ticker_sup main: starts the tree, and ends the emulator if it gives up.
main() ->
    process_flag(trap_exit, true),
    {ok, Sup} = supervisor:start_link({local, ?MODULE}, ?MODULE, []),
    receive
        {'EXIT', Sup, Reason} ->
            io:format("ticker: gave up: ~p~n", [Reason]),
            halt(1)
    end.

init([]) ->
    {ok, {#{strategy => one_for_one, intensity => 5, period => 60},
          [#{id => ticker, start => {ticker, start_link, []}}]}}.
```

Compiled with `*Erlc -o ebin src/ticker.erl src/ticker_sup.erl`, and described by:

```
run        erl -noshell -pa ebin -s ticker_sup main
start      asked
```

### What the three show

The three programs have the same shape: a server with a timer, a supervisor with one child, and a start that waits on the supervisor. The differences are those described above. The Gleam program's message type, `Message`, lists every message its actor accepts, and the compiler checks every send. The Elixir and Erlang servers accept any term, and their `handle_info/2` fails at run time on a message it has no clause for. The Elixir program is the shortest, because `use GenServer` supplies the parts the others write out. The Erlang program needs only `!Erlang`.

In every version, a stop from the manager, with `SIGTERM`, ends the emulator through `init:stop()`. The waiting start may then write its "gave up" line as the supervisor is shut down, but that end was requested, so the manager does not start the service again.

## Choosing

| The service | Choose |
|---|---|
| A new service, written from the beginning | Gleam |
| One that needs a library that exists only for Elixir, or one written by a programmer who knows Elixir | Elixir |
| An idea to try out against OTP's libraries first | Elixir, in a Livebook notebook |
| A small module that a Gleam service calls for files, sockets or the manager's descriptor | Erlang |
| A service from elsewhere, already written in Erlang | Erlang |

| | Gleam | Elixir | Erlang |
|---|---|---|---|
| Types | Static, checked before running | Dynamic, with a checker that warns | Dynamic |
| A server | `gleam_otp` actor | `GenServer` | `gen_server` |
| Building | `gleam build`, `gleam export erlang-shipment` | `mix compile`, `mix escript.build` | `erlc` |
| Run as a service | `erl-shipment erlang-shipment` | `escript NAME` | `erl ... -s` or `-eval`, or `escript NAME` |
| Its library | Fetched from Hex, carried in the shipment | In `!Elixir` | In `!Erlang` |
| Its file type on ROSLIN | &A69, `Gleam` | &A68, `Elixir` | None |
| ROSLIN's services written in it | `!Hello`, `!Feeds`, `!DropBox`, `!Backup`, `!Viewdata`, `!HelpView` | Livebook | None |

Each manual has a chapter on writing a service in its language, with the service manager's settings, its environment, ports, the `READY` and `STATUS=` lines, and a complete example:

- [Writing a service, in the Gleam manual](../../gleam/riscos/03-writing-a-service.md), with [!Backup, a service in Gleam](../../gleam/riscos/04-the-backup-service.md)
- [Writing a service, in the Elixir manual](../../elixir/riscos/04-writing-a-service.md)
- [Writing a service, in the Erlang manual](../../erlang/riscos/04-writing-a-service.md)
