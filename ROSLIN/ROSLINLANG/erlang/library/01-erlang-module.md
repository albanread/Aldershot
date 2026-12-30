# The erlang module

The module `erlang` contains the built-in functions, the BIFs, which are part of the emulator. Those marked *auto* here are imported into every module and are called without `erlang:`. This chapter lists them by subject.

## Types and conversions

| Function | Auto | Returns |
|---|---|---|
| `is_atom/1`, `is_binary/1`, `is_bitstring/1`, `is_boolean/1`, `is_float/1`, `is_function/1,2`, `is_integer/1`, `is_list/1`, `is_map/1`, `is_number/1`, `is_pid/1`, `is_port/1`, `is_record/2,3`, `is_reference/1`, `is_tuple/1` | yes | Whether the term is of that kind |
| `abs/1` | yes | The absolute value |
| `float/1` | yes | An integer as a float |
| `round/1`, `trunc/1`, `floor/1`, `ceil/1` | yes | A number as an integer |
| `max/2`, `min/2` | yes | The larger or smaller of two terms |
| `atom_to_list/1`, `atom_to_binary/1,2` | yes | An atom's text |
| `list_to_atom/1`, `binary_to_atom/1,2` | yes | An atom, created if needed |
| `list_to_existing_atom/1`, `binary_to_existing_atom/1,2` | yes | An atom that exists already, or `badarg` |
| `integer_to_list/1,2`, `integer_to_binary/1,2` | yes | An integer's digits, in a base from 2 to 36 |
| `list_to_integer/1,2`, `binary_to_integer/1,2` | yes | An integer from its digits |
| `float_to_list/1,2`, `float_to_binary/1,2` | yes | A float's text; options `{decimals, N}`, `{scientific, N}`, `short`, `compact` |
| `list_to_float/1`, `binary_to_float/1` | yes | A float from its text |
| `list_to_binary/1`, `iolist_to_binary/1` | yes | A binary from an iolist |
| `binary_to_list/1,3`, `bitstring_to_list/1` | yes | A list of bytes |
| `list_to_tuple/1`, `tuple_to_list/1` | yes | Between tuples and lists |
| `term_to_binary/1,2`, `binary_to_term/1,2` | yes | A term in the external format, and back |
| `term_to_iovec/1,2` | no | The same, as a list of binaries |
| `list_to_pid/1`, `pid_to_list/1`, `list_to_ref/1`, `ref_to_list/1` | yes | For debugging only |

```erlang
float_to_binary(3.14159, [{decimals, 2}])   % <<"3.14">>
integer_to_list(255, 16)                    % "FF"
binary_to_term(term_to_binary({a, [1, 2]})) % {a,[1,2]}
```

## Tuples, lists, binaries and maps

| Function | Auto | Returns |
|---|---|---|
| `element(N, Tuple)` | yes | The Nth element, from 1 |
| `setelement(N, Tuple, Value)` | yes | A copy with the Nth element replaced |
| `tuple_size/1` | yes | The number of elements |
| `erlang:make_tuple(N, Init)` | no | A tuple of N elements |
| `erlang:insert_element/3`, `erlang:delete_element/2`, `erlang:append_element/2` | no | A copy with an element added or removed |
| `hd/1`, `tl/1` | yes | A list's first element, and the rest |
| `length/1` | yes | A proper list's length |
| `byte_size/1`, `bit_size/1` | yes | A bit string's size in bytes, rounded up, or in bits |
| `binary_part(Bin, Start, Len)` | yes | Part of a binary, from 0 |
| `split_binary(Bin, N)` | yes | `{First N bytes, the rest}` |
| `iolist_size/1` | yes | The size of an iolist's bytes |
| `map_size/1`, `map_get(Key, Map)`, `is_map_key(Key, Map)` | yes | A map's size, a value, whether a key is present |
| `size/1` | yes | A tuple's or binary's size; prefer the specific functions |

## Processes

| Function | Auto | Does |
|---|---|---|
| `self()` | yes | The caller's pid |
| `spawn/1,2,3,4`, `spawn_link/1,2,3,4`, `spawn_monitor/1,2,3,4`, `spawn_opt/2,3,4,5` | yes | Starts a process |
| `exit/1`, `exit/2` | yes | Ends the caller, or sends an exit signal |
| `link/1`, `unlink/1` | yes | Creates or removes a link |
| `monitor/2,3`, `demonitor/1,2` | yes | Starts or stops a monitor |
| `register/2`, `unregister/1`, `whereis/1`, `registered/0` | yes | Registered names |
| `is_process_alive/1` | yes | Whether a local process is running |
| `process_flag/2,3` | yes | Sets a process flag |
| `process_info/1,2` | yes | Information about a process |
| `processes()` | yes | Every process's pid |
| `erlang:send(Dest, Msg, Options)` | no | Sends, with options such as `nosuspend` and `priority` |
| `erlang:send_after/3,4`, `erlang:start_timer/3,4`, `erlang:cancel_timer/1,2`, `erlang:read_timer/1` | no | Timers |
| `erlang:alias/0,1`, `erlang:unalias/1` | no | Process aliases, for replies |
| `erlang:hibernate/3` | no | Waits with the smallest heap |
| `erlang:garbage_collect/0,1` | no | Collects a process's garbage now |
| `group_leader/0,2` | yes | The process that receives a process's output |

## Errors

| Function | Auto | Does |
|---|---|---|
| `error/1,2,3` | yes | Raises an `error` exception |
| `exit/1` | yes | Raises an `exit` exception |
| `throw/1` | yes | Raises a `throw` exception |
| `erlang:raise/3` | no | Raises an exception of any class with a stack trace |
| `erlang:nif_error/1,2` | no | The body of a function that a NIF replaces |

## Applying functions

| Function | Auto | Does |
|---|---|---|
| `apply(Fun, Args)`, `apply(M, F, Args)` | yes | Calls a function with a list of arguments |
| `erlang:function_exported(M, F, A)` | no | Whether a loaded module exports a function |
| `erlang:fun_info/1,2` | no | A fun's module, arity and environment |

## Code

| Function | Auto | Does |
|---|---|---|
| `erlang:load_module/2`, `erlang:delete_module/1`, `erlang:purge_module/1` | no | Loads and removes code; usually through the `code` module |
| `erlang:module_loaded/1` | no | Whether a module is loaded |
| `erlang:load_nif/2` | no | Loads a NIF library; see [File names and file types](../riscos/02-file-names-and-types.md#the-riscos_file-module) |

## The system

| Function | Auto | Returns |
|---|---|---|
| `node()`, `node(Pid)` | yes | The node's name, `nonode@nohost` without distribution |
| `nodes()` | yes | The connected nodes |
| `halt/0,1,2` | yes | Ends the emulator |
| `erlang:system_info(Item)` | no | Facts about the emulator: `otp_release`, `version`, `schedulers`, `process_count`, `process_limit`, `atom_count`, `atom_limit`, `wordsize`, `emu_flavor`, `system_architecture` |
| `erlang:memory/0,1` | no | Memory in use, by kind |
| `erlang:statistics/1` | no | `runtime`, `wall_clock`, `reductions`, `run_queue`, `garbage_collection` and more |
| `erlang:system_flag/2` | no | Changes a setting of the whole emulator |
| `erlang:phash2/1,2` | no | A hash of a term, from 0 to 2^27 or a given range |
| `make_ref()` | yes | A new reference |
| `erlang:unique_integer/0,1` | no | An integer unique in this run; options `positive`, `monotonic` |

```erlang
erlang:system_info(otp_release)          % "29"
erlang:system_info(emu_flavor)           % jit
erlang:system_info(system_architecture)  % "aarch64-pc-linux-musl", or the x86_64 form
```

## Time

| Function | Returns |
|---|---|
| `erlang:monotonic_time/0,1` | A time that only goes forward, for measuring intervals |
| `erlang:system_time/0,1` | The time since 1 January 1970 |
| `os:system_time/0,1` | The same, read from the operating system |
| `erlang:time_offset/0,1` | The difference between the two |
| `erlang:convert_time_unit(T, From, To)` | A time in another unit |
| `erlang:timestamp()` | `{MegaSecs, Secs, MicroSecs}`, for older code |
| `date()`, `time()` | The local date and time as tuples |
| `erlang:localtime()`, `erlang:universaltime()` | `{{Y, M, D}, {H, Mi, S}}` |

Units are `second`, `millisecond`, `microsecond`, `nanosecond` and `native`.

```erlang
T0 = erlang:monotonic_time(millisecond),
work(),
io:format("took ~p ms~n", [erlang:monotonic_time(millisecond) - T0]).
```

## Ports

| Function | Auto | Does |
|---|---|---|
| `open_port(PortName, Options)` | yes | Opens a port to another program, a file descriptor or a driver |
| `port_command/2,3` | yes | Sends data to a port |
| `port_close/1` | yes | Closes a port |
| `port_connect/2` | yes | Changes a port's owner |
| `erlang:port_info/1,2` | no | Information about a port |
| `erlang:ports()` | no | Every open port |

[The environment and processes](../riscos/03-environment-and-processes.md#running-other-programs) describes how ports run other programs on ROSLIN, where only the `spawn_executable` form works.

## See also

- [Data types](../language/02-data-types.md)
- [Processes](../language/07-processes.md)
