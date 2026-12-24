# Messages

BEAM processes share no memory. A process can affect another only by sending it a **message**, a value that is copied into the other's mailbox, or an exit signal, which [Failure and links](04-failure-and-links.md) describes. This chapter describes how messages are sent and received, the request and reply that most servers are built from, timeouts, and what happens when messages arrive faster than they are handled.

## Sending

A message is any value: a number, an atom, a tuple, a list, a map, a binary, a pid. Erlang sends one with `!`:

```erlang
Pid ! {add, 5}
```

| Language | Sending |
|---|---|
| Erlang | `Pid ! Message` |
| Elixir | `send(pid, message)` |
| Gleam | `process.send(subject, message)` |

Sending is **asynchronous**. The sender does not wait for the message to be received, or even for the receiving process to exist. A message sent to a process that has ended is discarded without an error. A program that needs to know its message was handled waits for a reply.

Between two processes, messages arrive in the order they were sent. Messages from different senders have no defined order relative to each other.

## What sending costs

The message is **copied**, which means that its whole structure is built again in the receiver's memory, or in memory kept for its mailbox. The cost grows with the size of the message. Two kinds of data are not copied within a node:

- binaries of more than 64 bytes, which are shared, with a count of their users, and sent as a reference;
- literals, the constant terms of a module's code.

Copying also loses sharing. A term in which the same sub-term appears many times, such as a list made by repeating one large tuple, is copied as if every appearance were separate, and can become much larger as a result. OTP has an experimental build that keeps sharing; ROSLIN's `!Erlang` is the ordinary build.

Copying is the price of separate heaps. A service that passes large data between processes should pass it as binaries, or keep it in one place, an ETS table or a process that owns it, and pass a key.

## Receiving

Each process has one **mailbox**. A process takes a message from it with `receive`, which has patterns like a `case`:

```erlang
loop(Total) ->
    receive
        {add, N} ->
            loop(Total + N);
        {total, From} ->
            From ! {total, Total},
            loop(Total)
    end.
```

`receive` searches the mailbox from the oldest message, and takes the first message that matches one of its patterns. Messages that match none remain in order for a later `receive`. This is **selective receive**. If no message matches, the process waits, using no processor time, until one arrives.

Selective receive lets a process wait for one particular message, such as the reply to a request it has just made, while others queue behind it. It has a cost, because each `receive` that skips messages examines every one of them again, so a process whose mailbox contains many messages it never takes slows down at every `receive`. The compiler recognises the common case of waiting for a reply tagged with a reference made just before, and starts the search after the messages that were already there. A process that loops over one `receive` with a pattern for every kind of message, as OTP's `gen_server` does, has no such cost.

A message that no pattern will ever match stays in the mailbox for the process's life. A long-lived process should have a clause that takes messages it does not expect, and logs or discards them.

### Typed messages in Gleam

In Gleam a process receives through a **subject**, a typed channel that the receiving process owns. A `Subject(Message)` accepts only values of the type `Message`, so the compiler rejects a send of the wrong kind of message, which in Erlang and Elixir would wait unread in the mailbox. [gleam_erlang](../../gleam/library/10-gleam-erlang.md#subjects) describes subjects and selectors.

## Timeouts

A `receive` can give up after a time, in milliseconds:

```erlang
receive
    {total, T} -> {ok, T}
after 1000 ->
    timeout
end
```

`after 0` takes a matching message if one is present and otherwise returns immediately. `after infinity` is the same as no `after`.

## Request and reply

A **call** is a request sent with the sender's identity, followed by a wait for the reply. Written by hand in Erlang, it is:

```erlang
call(Server, Request) ->
    Ref = monitor(process, Server),
    Server ! {call, self(), Ref, Request},
    receive
        {Ref, Reply} ->
            demonitor(Ref, [flush]),
            Reply;
        {'DOWN', Ref, process, _, Reason} ->
            exit({server_down, Reason})
    after 5000 ->
        demonitor(Ref, [flush]),
        exit(timeout)
    end.
```

The reference tags the reply, so it cannot be confused with any other message. With the monitor, the caller learns immediately of a server that ends before replying, and does not wait five seconds. OTP's behaviours do all this for the programmer:

| Language | A call |
|---|---|
| Erlang | `gen_server:call(Server, Request)`, waiting 5000 ms by default |
| Elixir | `GenServer.call(server, request)`, waiting 5000 ms by default |
| Gleam | `process.call(subject, 1000, make_request)`, with the time given in each call |

A call that times out ends the caller, with an exit in Erlang and Elixir and a panic in Gleam, unless the caller catches it. That is usually right, because a caller that cannot get its answer cannot continue, and its supervisor deals with it. A reply that arrives after the caller gave up is a stray message, which a caller that catches the timeout and carries on should expect.

## Back-pressure

Sending never waits, and a mailbox has no built-in limit. A process that receives messages faster than it handles them accumulates an ever longer mailbox. Nothing stops the senders, and the mailbox uses memory until the process, or the node, runs out. Making the senders slow down to the pace of the receiver is called **back-pressure**, and on the BEAM the program has to arrange it.

A service can arrange it in these ways:

- **Calls instead of sends.** A sender that makes a call waits for the reply before it sends again, so each sender has at most one request outstanding. With a fixed number of senders, the mailbox is bounded. Most servers are written this way.
- **Sockets read on demand.** A socket opened with `{active, false}` is read only when the process calls `gen_tcp:recv`, and one with `{active, once}` delivers one message and waits to be asked again. Data that is not read stays in Linux's buffers, and TCP then tells the far end to stop sending. A socket in `{active, true}` mode delivers everything as messages as fast as it arrives, with no back-pressure at all.
- **Bounded work.** A server that starts a process for each job can count them, and refuse or queue new jobs past a limit.
- **Watching the mailbox.** `process_info(Pid, message_queue_len)` returns a mailbox's length. A producer can check it before it sends, or a supervisor's helper can report a mailbox that keeps growing.
- **A last guard.** The flag `max_heap_size` ends a process whose heap, which includes its mailbox when the mailbox is kept on the heap, passes a size. The process fails, its supervisor starts it again with an empty mailbox, and the messages it held are lost.

These methods have limits. A call adds a round trip to each request, and a chain of calls through several processes adds a timeout at each step, which can expire in turn when the last one is slow. Reading a socket on demand protects one connection, and does not limit the number of connections. Moreover, none of these is automatic. Back-pressure is a matter of design in a BEAM program, as it is with threads and queues in C.

From OTP 28 a process can make a **priority alias** for a few messages, such as a request to stop, that must not wait behind a long mailbox. [Processes](../../erlang/language/07-processes.md#priority-messages), in the Erlang manual, describes it.

## Messages and ports

A **port** is the BEAM's connection to something outside the emulator: a socket, a file descriptor, another program. A port belongs to one process, its owner, and sends that process its data as messages, such as `{Port, {data, Bytes}}` for a program's output. A service that reads a socket in active mode receives the socket's data in the same mailbox as its other messages. The service manager's descriptor for `READY` and `STATUS=` is reached through a port in the same way; see [Writing a service](../../erlang/riscos/04-writing-a-service.md#saying-it-is-ready).

## See also

- [Processes, in the Erlang manual](../../erlang/language/07-processes.md#sending-messages)
- [gleam_erlang](../../gleam/library/10-gleam-erlang.md)
- [Networking, in the Erlang manual](../../erlang/library/10-networking.md)
