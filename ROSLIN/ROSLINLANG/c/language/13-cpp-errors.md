# C++ errors and exceptions

A C program reports an error by its return value: a function returns -1, `NULL` or an error code, and the caller checks it. C++ adds *exceptions*, which carry an error from where it is found to where it can be handled, through any number of calls, cleaning up on the way, and `std::expected`, which returns either a value or an error. This chapter describes both, when to use each, and how they work with RISC OS's errors on ROSLIN.

## Exceptions

```cpp
#include <cstdio>
#include <stdexcept>
#include <string>

static int minutes_for(const std::string &tea)
{
    if (tea == "Green") return 3;
    if (tea == "Black") return 4;
    throw std::invalid_argument("no such tea: " + tea);
}

int main()
{
    try {
        std::printf("%d\n", minutes_for("Black"));
        std::printf("%d\n", minutes_for("Grey"));
        std::printf("not reached\n");
    } catch (const std::invalid_argument &e) {
        std::printf("bad argument: %s\n", e.what());
    } catch (const std::exception &e) {
        std::printf("other error: %s\n", e.what());
    }
}
```

`throw` ends the function immediately, and every function between it and the matching `catch`. Their local objects are destroyed on the way, so RAII objects close their files and free their memory. The first `catch` whose type matches handles the exception, and `catch (...)` matches anything. A `catch` may `throw;` to pass the same exception on.

Catch by `const` reference. Throw objects of the standard exception classes, or classes derived from them:

| Class (`<stdexcept>`, `<exception>`, `<new>`, `<system_error>`) | For |
|---|---|
| `std::exception` | The base of them all; `what()` returns the message |
| `std::logic_error`, `std::invalid_argument`, `std::domain_error`, `std::length_error`, `std::out_of_range` | Mistakes in the program: a bad argument, an index out of range (`vector::at` throws this) |
| `std::runtime_error`, `std::range_error`, `std::overflow_error` | Failures the program could not prevent |
| `std::system_error` | A system call failed, with its `std::error_code` (an `errno` value) |
| `std::bad_alloc` | `new` could not allocate memory |
| `std::bad_cast`, `std::bad_optional_access`, `std::bad_variant_access`, `std::bad_function_call` | The library's own |

An exception that no `catch` handles calls `std::terminate`, which ends the program with SIGABRT. Under `!Code`'s debugger the program stops there, with the stack showing where it was thrown.

### noexcept

`noexcept` on a function promises that it does not throw. If it does, the program ends. Move constructors, destructors and swap functions should be `noexcept`, because containers move their elements, rather than copying them, only when the move cannot throw. Destructors are `noexcept` unless they are declared otherwise.

### Exceptions and C code

An exception must not pass through C code that cannot clean up after it, so a callback passed to a C library (`qsort`'s comparison, a C library's event handler) should catch everything inside itself. Declaritive's `declaritive.h` is compiled as part of the C++ program, so an exception from a handler reaches `dk_run()`'s caller. However, the task is then not closed down, so handle the exception inside the handler.

## std::expected

C++23's `std::expected<T, E>` holds either a value of type `T` or an error of type `E`. A function returns one when failure is a normal outcome that the caller should deal with immediately:

```cpp
#include <charconv>
#include <expected>
#include <print>
#include <string>
#include <string_view>

static std::expected<int, std::string> parse_minutes(std::string_view s)
{
    int n = 0;
    auto [end, ec] = std::from_chars(s.data(), s.data() + s.size(), n);
    if (ec != std::errc() || end != s.data() + s.size()) return std::unexpected("not a number: " + std::string(s));
    if (n < 1 || n > 15) return std::unexpected("out of range: " + std::string(s));
    return n;
}

int main()
{
    for (std::string_view s : {"4", "twenty", "40"}) {
        auto m = parse_minutes(s);
        if (m) std::println("{} minutes", *m);
        else std::println("error: {}", m.error());
    }
}
```

`if (m)` tests for a value, `*m` or `m.value()` returns it (`value()` throws if there is none), and `m.error()` returns the error. `m.value_or(4)` supplies a default. `and_then`, `transform` and `or_else` chain steps that each may fail. The C++ sample `calc` reports its errors this way.

Use exceptions for failures that the immediate caller cannot do much about, and that should unwind far, such as memory running out, or a required file that is missing. Use `std::expected`, or `std::optional` when there is nothing to say about the failure, for outcomes a caller handles as part of its work, such as input that does not parse, or a key that is not found.

## Error codes from the system

The C library's calls report their errors in `errno`. `std::system_error` wraps one in an exception, and `std::filesystem` and the threading library throw it:

```cpp
#include <cerrno>
#include <cstdio>
#include <system_error>

std::FILE *open_or_throw(const char *path)
{
    std::FILE *f = std::fopen(path, "r");
    if (!f) throw std::system_error(errno, std::generic_category(), path);
    return f;
}
```

Most of `std::filesystem`'s functions have a second form that takes a `std::error_code &` and does not throw.

## RISC OS errors

ROSLIN's own calls do not throw. Those in `riscos_wimp.h` return an error number, those in `riscos_os.h` return 0 or -1 with a message, and `_swix` returns a `_kernel_oserror *`. A C++ program may wrap them:

```cpp
#include <stdexcept>
#include <string>

#include "kernel.h"
#include "swis.h"

struct riscos_error : std::runtime_error {
    int number;
    explicit riscos_error(const _kernel_oserror *e) : std::runtime_error(e->errmess), number(e->errnum) {}
};

inline void check(const _kernel_oserror *e)
{
    if (e) throw riscos_error(e);
}

// check(_swix(OS_File, _INR(0, 1), 6, "/home/old-notes"));
```

## assert

`assert(cond)` (`<cassert>`) ends the program with a message giving the file, the line and the condition, when a condition that the program relies on is false. It is for mistakes in the program, not for failures of input, and is compiled out by `-DNDEBUG`. `static_assert` checks a condition at compile time.

## Without exceptions

`-fno-exceptions` builds a program, or a library meant for C, without exceptions. `throw` and `try` are then errors, and the standard library ends the program where it would throw. ROSLIN's SDK builds with exceptions on, and Boost and libc++ use them.

## See also

- [C++ utilities](../library/10-cpp-utilities.md#optional-variant-expected-and-any)
- [Debugging](../guide/06-debugging.md)
