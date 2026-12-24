# ExUnit

ExUnit is Elixir's test framework. A project's tests are files in `test` ending in `_test.exs`, which `mix test` runs. This chapter describes test modules, assertions, setup, tags and the options of `mix test`.

## A test module

```elixir
defmodule NotesTest do
  use ExUnit.Case, async: true
  doctest Notes

  test "a new note has no tags" do
    assert Notes.new("Shopping").tags == []
  end

  describe "find/2" do
    test "a missing note" do
      assert Notes.find(%{}, 1) == :error
    end
  end
end
```

`use ExUnit.Case` declares a module of tests. `async: true` lets its tests run at the same time as those of other async modules. `test "name" do ... end` defines a test, and `describe` groups them. `doctest Notes` runs the `iex>` examples in `Notes`'s documentation as tests.

`test/test_helper.exs`, which `mix new` creates, starts ExUnit with `ExUnit.start()`.

## Assertions

| Assertion | Passes when |
|---|---|
| `assert expr` | `expr` is truthy; a failing `==` shows both sides |
| `refute expr` | `expr` is `false` or `nil` |
| `assert {:ok, x} = expr` | The value matches, binding `x` |
| `assert_raise Error, fun`, `assert_raise Error, message, fun` | The function raises it |
| `assert_receive pattern, timeout \\ 100` | A matching message arrives |
| `refute_receive pattern, timeout` | None does |
| `assert_received pattern` | One is already in the mailbox |
| `assert_in_delta a, b, delta` | Two floats are close |
| `flunk(message)` | Never; fails the test |
| `catch_error(expr)`, `catch_exit(expr)`, `catch_throw(expr)` | Returns what was raised, exited or thrown |

```elixir
test "parsing" do
  assert {:ok, 42} = Parser.int("42")
  assert_raise ArgumentError, fn -> String.to_integer("x") end
end
```

## Setup

```elixir
setup do
  dir = Path.join(System.tmp_dir!(), "notes-test-#{System.unique_integer([:positive])}")
  File.mkdir_p!(dir)
  on_exit(fn -> File.rm_rf!(dir) end)
  %{dir: dir}
end

test "saves a note", %{dir: dir} do
  :ok = Notes.save(dir, "a", "text")
  assert File.exists?(Path.join(dir, "a"))
end
```

`setup` runs before each test, and its map is the test's **context**. `setup_all` runs once for the module. `on_exit/1` runs after the test, even if it failed. `start_supervised!/1` starts a process under the test's own supervisor, which is stopped when the test ends.

## Tags

```elixir
@tag :slow
test "a large file" do ... end

@moduletag :network
```

`mix test --exclude slow` omits the tagged tests, and `--only network` runs only those. `@tag timeout: 120_000` allows a test longer than the default 60 seconds.

## Capturing output

```elixir
import ExUnit.CaptureIO
import ExUnit.CaptureLog

assert capture_io(fn -> IO.puts("hi") end) == "hi\n"
assert capture_log(fn -> Logger.error("oops") end) =~ "oops"
```

## mix test

| Option | Does |
|---|---|
| `mix test test/notes_test.exs`, `mix test test/notes_test.exs:12` | Runs one file, or the test at a line |
| `--only tag`, `--exclude tag`, `--include tag` | Chooses by tag |
| `--failed` | Runs only the tests that failed last time |
| `--seed N` | Runs in a given order; the order is random otherwise |
| `--trace` | Runs one test at a time and names each |
| `--max-failures N` | Stops after N failures |
| `--repeat-until-failure N` | Runs again until one fails |
| `--cover` | Reports which lines the tests ran |
| `--dry-run` | Lists the tests without running them; new in 1.20 |
| `--warnings-as-errors` | Fails if compiling produces warnings |

The exit status is 0 if every test passed, and 2 if any failed.
