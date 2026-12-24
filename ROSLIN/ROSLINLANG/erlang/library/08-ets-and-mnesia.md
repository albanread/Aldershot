# ETS and Mnesia

ETS keeps tables of terms in memory, outside any process's heap, so that many processes can read and write them quickly. DETS keeps similar tables on disc. Mnesia is a database built on both, with transactions and queries. This chapter describes the three.

## ETS

An ETS table contains tuples, each with a **key** at a fixed position, the first by default. A table belongs to the process that created it, and is removed when that process ends.

```erlang
T = ets:new(prices, [set, public, named_table]),
ets:insert(prices, [{apple, 30}, {pear, 45}]),
ets:lookup(prices, apple),          % [{apple,30}]
ets:update_counter(prices, apple, 5),   % 35
ets:delete(prices, pear),
ets:tab2list(prices).               % [{apple,35}]
```

### Table types and options

| Option | Meaning |
|---|---|
| `set` | One tuple for each key (the default) |
| `ordered_set` | One for each key, kept in key order |
| `bag` | Several tuples for each key, no two the same |
| `duplicate_bag` | Several tuples for each key, duplicates allowed |
| `public`, `protected`, `private` | Who may write and read: every process; only the owner may write (the default); only the owner |
| `named_table` | The table is accessed by its name instead of the value `new/2` returned |
| `{keypos, N}` | The key is element N |
| `{read_concurrency, true}`, `{write_concurrency, true}` | Tuned for many readers or writers at once |
| `{heir, Pid, Data}` | The process that inherits the table when its owner ends |

### Functions

| Function | Does |
|---|---|
| `new(Name, Options)` | Creates a table |
| `insert(T, Tuples)`, `insert_new(T, Tuples)` | Stores tuples; `insert_new` stores none if any key exists |
| `lookup(T, Key)` | The tuples with the key, as a list |
| `lookup_element(T, Key, Pos)`, `lookup_element(T, Key, Pos, Default)` | One element of the tuple |
| `member(T, Key)` | Whether the key is present |
| `delete(T, Key)`, `delete_object(T, Tuple)`, `delete_all_objects(T)` | Removes tuples |
| `delete(T)` | Removes the table |
| `update_counter(T, Key, Incr)` | Adds to an integer element, atomically |
| `update_element(T, Key, {Pos, Value})` | Changes one element |
| `match(T, Pattern)`, `match_object(T, Pattern)` | Tuples that match a pattern with `'$1'` and `'_'` |
| `select(T, MatchSpec)` | Tuples chosen and transformed by a match specification |
| `fun2ms(Fun)` | A match specification from a fun, with `ms_transform` |
| `first(T)`, `next(T, Key)`, `last(T)`, `prev(T, Key)` | Steps through the keys |
| `foldl(Fun, Acc, T)`, `tab2list(T)` | Every tuple |
| `info(T)`, `info(T, size)` | Facts about the table |
| `tab2file(T, File)`, `file2tab(File)` | Saves a table to a file and reads it back |
| `all()` | Every table |

```erlang
-include_lib("stdlib/include/ms_transform.hrl").

expensive() ->
    ets:select(prices, ets:fun2ms(fun({Name, P}) when P > 40 -> Name end)).
```

Each `lookup` copies the tuple out of the table into the caller's heap. Keep large values that many processes read as binaries, which are shared.

## persistent_term

`persistent_term` stores terms that are read very often and seldom changed, such as settings. Reading one costs nothing and copies nothing, but changing one makes the emulator scan every process, which is slow:

```erlang
persistent_term:put({myapp, folder}, "/home/Documents/Notes"),
persistent_term:get({myapp, folder}).
```

## counters and atomics

`counters` and `atomics` are arrays of integers that many processes can change at once without a table or a server:

```erlang
C = counters:new(1, [write_concurrency]),
counters:add(C, 1, 1),
counters:get(C, 1).
```

## DETS

DETS tables are kept in a file, and survive the emulator's end. They are of type `set`, `bag` or `duplicate_bag`, and are limited to 2 GB each.

```erlang
{ok, T} = dets:open_file(notes, [{file, "/home/Erlang/notes.dets"}, {type, set}]),
ok = dets:insert(T, {1, "first note"}),
dets:lookup(T, 1),           % [{1,"first note"}]
ok = dets:close(T).
```

Close a DETS table before the emulator ends. A table that was not closed is repaired the next time it is opened, which can take a long time.

## Mnesia

Mnesia is a database of tables of records, with transactions. A table can be kept in memory only (`ram_copies`), in memory and on disc (`disc_copies`), or on disc only (`disc_only_copies`). Mnesia keeps its files in a **schema directory**, which a program names before it starts Mnesia.

```erlang
-record(note, {id, text, made}).

setup(Dir) ->
    application:set_env(mnesia, dir, Dir),
    ok = mnesia:create_schema([node()]),
    ok = mnesia:start(),
    {atomic, ok} = mnesia:create_table(note,
        [{attributes, record_info(fields, note)}, {disc_copies, [node()]}]).

add(Id, Text) ->
    mnesia:transaction(fun() ->
        mnesia:write(#note{id = Id, text = Text, made = erlang:system_time(second)})
    end).

find(Id) ->
    mnesia:transaction(fun() -> mnesia:read(note, Id) end).
```

`create_schema/1` is called once, the first time. On later starts the program calls `mnesia:start()` and `mnesia:wait_for_tables/2`.

| Function | Does |
|---|---|
| `mnesia:transaction(Fun)` | Runs the fun as a transaction: `{atomic, Value}` or `{aborted, Reason}` |
| `mnesia:read/2`, `mnesia:write/1`, `mnesia:delete/1` | Inside a transaction |
| `mnesia:dirty_read/2`, `mnesia:dirty_write/1` | Outside one, faster and without its guarantees |
| `mnesia:select/2`, `mnesia:match_object/1` | Queries |
| `mnesia:wait_for_tables(Tables, Timeout)` | Waits until the tables are loaded |
| `mnesia:info()`, `mnesia:system_info(Item)` | The database's state |
| `mnesia:stop()` | Stops it |

QLC, in `stdlib`, provides a query language over ETS, DETS and Mnesia tables.

### Mnesia in a service

A service's state folder is the place for its Mnesia files, so that they survive the service's restarts and its directory stays read-only. The service manager sets `HOME` and `SERVICE_STATE` to that folder:

```erlang
application:set_env(mnesia, dir, os:getenv("SERVICE_STATE") ++ "/mnesia")
```

Mnesia's tables on more than one node need distribution, which ROSLIN allows a service on loopback only. See [Writing a service](../riscos/04-writing-a-service.md#where-it-runs).
