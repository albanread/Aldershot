# A first session

This chapter introduces Erlang on ROSLIN, from the shell to a small program of supervised processes. Each step builds on the one before. Type the lines after the prompt `1>` and the other prompts yourself. The lines that follow them are what the shell prints.

## 1. The shell

Double-click `!Erlang`. A task window opens with the prompt `1>`. Every expression ends with a full stop:

```
1> 2 + 3 * 4.
14
2> 7 / 2.
3.5
3> 7 div 2.
3
4> math:sqrt(2).
1.4142135623730951
5> 1 bsl 100.
1267650600228229401496703205376
```

`/` always returns a float, and `div` an integer. Integers have no size limit. For example, `1 bsl 100` shifts 1 left by 100 bits.

## 2. Atoms, tuples and lists

An atom is a constant that stands for itself. A tuple holds a fixed number of values, and a list any number:

```
6> Point = {point, 3, 4}.
{point,3,4}
7> {point, X, Y} = Point.
{point,3,4}
8> math:sqrt(X * X + Y * Y).
5.0
9> L = [1, 2, 3, 4, 5].
[1,2,3,4,5]
10> [H | T] = L.
[1,2,3,4,5]
11> H.
1
12> T.
[2,3,4,5]
```

Lines 7 and 10 are pattern matches. The left side is a pattern, and the variables in it are bound to the parts of the value on the right.

## 3. Strings

A string in double quotes is a list of character codes. A binary string, `<<"...">>`, is a sequence of bytes, and is the better choice for text that a program keeps:

```
13> "abc".
"abc"
14> [97, 98, 99].
"abc"
15> <<"Grüße"/utf8>>.
<<"Grüße"/utf8>>
16> string:uppercase(<<"roslin">>).
<<"ROSLIN">>
17> io:format("~s has ~p letters~n", ["ROSLIN", length("ROSLIN")]).
ROSLIN has 6 letters
ok
```

## 4. A module

In the Filer, create a directory named `Erlang` in your home directory. Leave the shell with `q().`, then open a task window and start a new shell in that directory:

```
*Dir /home/Erlang
*Erl
```

In an editor, save this as `/home/Erlang/geometry.erl`:

```erlang
-module(geometry).
-export([area/1, perimeter/1]).

%% The area of a shape.
area({square, Side}) -> Side * Side;
area({rectangle, W, H}) -> W * H;
area({circle, R}) -> math:pi() * R * R.

%% The distance round a shape.
perimeter({square, Side}) -> 4 * Side;
perimeter({rectangle, W, H}) -> 2 * (W + H);
perimeter({circle, R}) -> 2 * math:pi() * R.
```

Each function has one clause for each kind of shape, and the clause whose pattern matches is run. Compile and try it:

```
1> c(geometry).
{ok,geometry}
2> geometry:area({rectangle, 3, 4}).
12
3> [geometry:area(S) || S <- [{square, 2}, {circle, 1}]].
[4,3.141592653589793]
4> geometry:area({triangle, 3}).
** exception error: no function clause matching geometry:area({triangle,3})
```

The last call matches no clause, so it fails. The shell continues.

## 5. Processes

`spawn/1` starts a new process that runs a function. `!` sends it a message, and `receive` waits for one:

```
5> Echo = spawn(fun() -> receive {From, Msg} -> From ! {echo, Msg} end end).
<0.97.0>
6> Echo ! {self(), hello}.
{<0.89.0>,hello}
7> flush().
Shell got {echo,hello}
ok
```

The process answered and ended. A process that should keep running calls itself again after each message. Add this module, `counter.erl`:

```erlang
-module(counter).
-export([start/0, add/2, total/1, loop/1]).

start() -> spawn(?MODULE, loop, [0]).

add(Pid, N) -> Pid ! {add, N}, ok.

total(Pid) ->
    Pid ! {total, self()},
    receive {Pid, T} -> T after 1000 -> timeout end.

loop(Sum) ->
    receive
        {add, N} -> loop(Sum + N);
        {total, From} -> From ! {self(), Sum}, loop(Sum)
    end.
```

```
8> c(counter).
{ok,counter}
9> C = counter:start().
<0.104.0>
10> [counter:add(C, N) || N <- lists:seq(1, 100)], ok.
ok
11> counter:total(C).
5050
```

The sum exists only inside the process. No other process can change it except by sending it a message.

## 6. Thousands of processes

Processes are cheap. This starts ten thousand, each of which sends a message back:

```
12> Me = self().
<0.89.0>
13> [spawn(fun() -> Me ! {done, N} end) || N <- lists:seq(1, 10000)], ok.
ok
14> length([receive {done, _} -> x end || _ <- lists:seq(1, 10000)]).
10000
```

## 7. A server with OTP

Writing the loop by hand, as in step 5, is how processes work underneath. OTP's `gen_server` behaviour does the receiving, replying and error handling, and leaves the program only its own part. Save this as `tally.erl`:

```erlang
-module(tally).
-behaviour(gen_server).
-export([start_link/0, add/1, total/0]).
-export([init/1, handle_call/3, handle_cast/2]).

start_link() -> gen_server:start_link({local, ?MODULE}, ?MODULE, 0, []).

add(N) -> gen_server:cast(?MODULE, {add, N}).
total() -> gen_server:call(?MODULE, total).

init(Sum) -> {ok, Sum}.

handle_call(total, _From, Sum) -> {reply, Sum, Sum}.

handle_cast({add, N}, Sum) -> {noreply, Sum + N}.
```

The server is registered under the name `tally`, so the functions need no pid.

## 8. A supervisor

A supervisor starts its children and starts them again when they fail. Save this as `tally_sup.erl`:

```erlang
-module(tally_sup).
-behaviour(supervisor).
-export([start_link/0, init/1]).

start_link() -> supervisor:start_link({local, ?MODULE}, ?MODULE, []).

init([]) ->
    Child = #{id => tally, start => {tally, start_link, []}},
    {ok, {#{strategy => one_for_one, intensity => 5, period => 10}, [Child]}}.
```

```
15> c(tally), c(tally_sup).
{ok,tally_sup}
16> {ok, _} = tally_sup:start_link().
{ok,<0.140.0>}
17> tally:add(5), tally:add(6), tally:total().
11
18> exit(whereis(tally), kill).
true
19> tally:total().
0
```

Killing the server in step 18 did not stop the program. The supervisor started a new `tally` immediately, with a fresh total. A part that fails is started again in a known state, and the rest continues. ROSLIN's service manager does the same for whole programs. [Writing a service](../riscos/04-writing-a-service.md) shows how to write one.

## 9. Leaving

```
20> q().
ok
```

The emulator stops, and the window closes.

## Where to go next

- [Data types](../language/02-data-types.md) and [Pattern matching](../language/03-pattern-matching.md), for the language in full.
- [Processes](../language/07-processes.md) and [OTP behaviours](../library/09-otp-behaviours.md), for concurrency.
- [Writing a service](../riscos/04-writing-a-service.md), to run a program in the background under ROSLIN's service manager.
