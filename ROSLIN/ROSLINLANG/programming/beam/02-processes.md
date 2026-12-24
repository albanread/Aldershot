# Processes

A program on the BEAM is made of **processes**. These are small, separate computations inside the emulator, each running one function with its own memory, and they can only send each other messages. A server written for the BEAM normally starts a process for each connection, each job and each long-lived piece of state. This chapter describes what a process is, what it costs, how the emulator shares the processors between processes, and how memory is reclaimed. Together these explain why a slow or failing request in a BEAM service does not hold up the others.

## What a process is

A process is created by `spawn`, which takes a function and runs it in a new process. It returns the new process's **pid**, its process identifier, immediately, and the caller and the new process then run side by side.

```erlang
Pid = spawn(fun() -> io:format("hello from ~p~n", [self()]) end).
```

| Language | Creating a process |
|---|---|
| Erlang | `spawn(Fun)`, `spawn_link(Fun)` |
| Elixir | `spawn(fun)`, `Task.start(fun)` |
| Gleam | `process.spawn(fn)`, from `gleam_erlang` |

Each process has:

- a **pid**, by which other processes send to it;
- a **heap** and a **stack**, in one block of memory, which no other process can see;
- a **mailbox**, the queue of messages sent to it and not yet received;
- **links** and **monitors**, the processes that are told if it ends;
- a few flags, such as its priority and whether it traps exits.

A process ends when its function returns, or when an error is not caught in it, or when it is sent an exit signal it does not trap. All its memory is then released immediately.

## What a process costs

OTP's efficiency guide gives the size of a newly spawned process as 327 machine words. On ROSLIN's processors a word is 8 bytes, so a new process takes about 2.6 KB, of which 233 words are its first heap and stack. The heap grows as the process needs it. The size of a process can be read:

```erlang
1> P = spawn(fun() -> receive stop -> ok end end).
2> process_info(P, memory).
```

The emulator allows 1,048,576 processes at once by default, and the emulator flag `+P` raises the limit. [Limits](../../erlang/appendix/03-limits.md) lists the defaults. A server with a process for each of ten thousand connections is ordinary. On ROSLIN its limit is more often the service's memory or its number of open files, one for each socket, than the number of processes.

Starting a process needs no system call, because the emulator does it in its own memory, and it costs little more than creating a small data structure. A BEAM programmer therefore creates a process wherever a separate activity exists, as a C programmer creates a structure, and does not keep a pool of processes to save the cost of starting them.

## Separate heaps

Each process's data is on its own heap. When a process builds a list or a tuple, the list is in that process's memory, and nothing outside the process holds a pointer to it. Data in the BEAM languages cannot be changed once created, so there is nothing for two processes to change at once even when they hold equal values.

Three things are kept outside the heaps and shared:

| Kept outside | What it is |
|---|---|
| Large binaries | A binary of more than 64 bytes is kept once, with a count of the processes that refer to it. Sending one sends a reference |
| Literals | Constant terms in a module's code, which every process that uses them reads in place |
| ETS tables and `persistent_term` | Stores that belong to the node; reading copies the term out, except from `persistent_term`. See [State and storage](07-state-and-storage.md) |

Because a process's memory is its own, a process that fails cannot leave another's data half changed, and no lock is needed to protect data a process holds. The cost is that data passed from one process to another is copied, as [Messages](03-messages.md) describes.

## Garbage collection

The emulator reclaims memory **per process**. Each process has its own generational, copying garbage collector. When its heap is full, the process's live data is copied to a new heap and the rest is discarded. Data that has survived a collection is kept in an older generation, which is collected less often.

Several things follow from this:

- A collection stops only the process being collected. Other processes keep running, on the same scheduler and on the others.
- A small process has a small heap, and its collections are short. A process that holds a large amount of data has long collections, and a program with one process holding everything gains less from this design. Spreading state over several processes, or putting it in an ETS table, keeps each heap small.
- A process that ends is not collected at all, because its whole heap is released. A process that handles one request and ends often never collects.
- Large binaries are freed when the last process that refers to them drops them, at its next collection. A long-lived process that keeps a small part of a large binary keeps the whole binary alive. `binary:copy/1` makes a small copy of the part it needs.

## The schedulers

The emulator runs processes on **schedulers**, which are its own Linux threads. By default it starts one scheduler for each processor that Linux makes available to it, as OTP's `erl` documentation describes, and the flag `+S` changes the number. `erlang:system_info(schedulers_online)` reports the number in use. Each scheduler has a queue of processes ready to run, and the emulator moves processes between the queues to keep the schedulers evenly loaded.

A scheduler runs a process until the process waits, for a message or for a reply from a port, or until it has used its share of work. The share is counted in **reductions**: roughly one for each function call, with the built-in functions charged by the work they do. When a process has used its budget it is returned to the end of the queue and another process runs. The current emulator's source sets the budget at 4000 reductions. The programmer does nothing to cause this. There are no yield calls, and a loop without a function call cannot be written in a BEAM language, since every loop is a call.

This is **preemptive** scheduling, done by the emulator. A process that computes for a long time is interrupted as often as one that does little, and every ready process gets its turn within a short time.

Work that cannot be divided into reductions runs elsewhere:

| Work | Runs on |
|---|---|
| File operations, and other system calls that can block | The emulator's **dirty I/O schedulers**, 10 by default |
| A NIF marked as dirty, for long computations in C | The **dirty CPU schedulers**, one for each processor by default, or the dirty I/O schedulers; `riscos_file`'s functions run there |
| Waiting for a socket | Nothing: the emulator watches the socket and makes the process ready when data arrives |

A process can be given a priority, `low`, `normal`, `high` or `max`, with `process_flag(priority, P)`. Nearly every process should stay `normal`.

## Why one request cannot stall the others

A BEAM server answers each request in its own process. Together, the properties above give it these behaviours:

- **A slow request.** A request that needs a long computation is preempted after each budget of reductions, and the requests behind it keep being answered. Their answers are slower when the processors are busy, but none waits for the slow one to finish.
- **A request that waits.** A request waiting for a disc, a socket or another service waits in its process, which takes no processor time and holds no thread.
- **A request that fails.** An error in one request's process ends that process. No other process's memory is touched, and the server carries on. [Failure and links](04-failure-and-links.md) describes how the failure is noticed.
- **Garbage.** A request's garbage is collected in its own process, or released whole when it ends, so one request's memory does not cause pauses in the others.

The guarantees have limits, and a service on ROSLIN should be written with them in mind.

- **The node is one Linux program.** All its processes share the service's memory limit, its `memory` setting. A process whose heap or mailbox grows without bound can exhaust that limit. The whole node then ends, and the service manager starts it again. The process flag `max_heap_size` ends a single process that grows past a size, before it takes the others with it.
- **A NIF that runs long blocks a scheduler.** A NIF on an ordinary scheduler cannot be preempted. OTP's own NIFs and ROSLIN's `riscos_file` are written to avoid this, and ROSLIN cannot load any others.
- **Numeric work is slow.** Integers have no fixed size, floating-point numbers are kept on the heap, and the machine has no vector instructions. The just-in-time compiler helps, but a tight numeric loop on the BEAM runs many times slower than the same loop in C. The BEAM suits programs that spend their time waiting, passing data and keeping state, which is what most services do.
- **Fairness is not a deadline.** Preemption shares the processors evenly. It does not promise that a request is answered within a given time when the machine is overloaded.

## Processes and ROSLIN

To Linux, and to ROSLIN's Task Manager, a running service written in Gleam, Elixir or Erlang is one program, `beam.smp`, and its helper `erl_child_setup`. The Task Manager shows the memory and processor time of `beam.smp` as a whole. The processes inside it can be seen from the shell, as [Observing a running service](09-observing-a-running-service.md) describes.

## See also

- [Processes, in the Erlang manual](../../erlang/language/07-processes.md)
- [gleam_erlang](../../gleam/library/10-gleam-erlang.md)
- [Processes and OTP, in the Elixir manual](../../elixir/library/09-processes-and-otp.md)
