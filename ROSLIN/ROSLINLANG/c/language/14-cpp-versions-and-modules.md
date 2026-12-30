# C++ language versions and modules

C++ is revised every three years, and each version adds to the language and the library. ROSLIN's clang 22 and libc++ 22 have nearly all of C++20 and C++23. This chapter lists what each recent version provides, so that a program can use it with confidence, describes modules and `import std;`, and lists what is missing.

## Choosing a version

`*C++`, `!Code` and the templates compile with `-std=c++23`. Another version is chosen with `-std=`: `c++20`, `c++17`, `c++14`, `c++11`, or `c++2c` for the parts of the next version that clang has. `__cplusplus` tells a program which version it is compiled as: `201703L`, `202002L`, `202302L`. `<version>` defines a macro for each library feature, `__cpp_lib_expected` and the like, which a program can test.

## C++11, 14 and 17

These are the foundation of modern C++, and everything in them works:

| Version | Added |
|---|---|
| C++11 | `auto`, range `for`, lambdas, move semantics and rvalue references, `nullptr`, `constexpr`, `enum class`, `override` and `final`, `= default` and `= delete`, variadic templates, `static_assert`, uniform initialisation with braces, `std::unique_ptr` and `std::shared_ptr`, `std::thread` and `std::mutex`, `std::unordered_map`, `std::array`, `std::chrono`, `std::function`, regular expressions |
| C++14 | Generic lambdas (`auto` parameters), return type deduction, `std::make_unique`, binary literals and digit separators |
| C++17 | Structured bindings, `if` and `switch` with an initialiser, `if constexpr`, fold expressions, class template argument deduction, `inline` variables, nested namespaces `a::b`, `[[nodiscard]]` and `[[maybe_unused]]`, `std::optional`, `std::variant`, `std::any`, `std::string_view`, `std::filesystem`, `<charconv>` |

## C++20

| Feature | What it is |
|---|---|
| Concepts | Named requirements on template arguments: [C++ templates and concepts](12-cpp-templates.md#concepts) |
| Ranges | Algorithms on whole containers, and lazy views: [C++ algorithms and ranges](../library/09-cpp-algorithms-and-ranges.md) |
| `<=>` | Three-way comparison, and every comparison from one `= default` |
| Coroutines | Functions that suspend and resume: `co_await`, `co_yield`, `co_return`. The language has them, and Boost.Asio and Boost.Cobalt provide the types to use them with |
| Modules | `export module`, `import`: see below |
| `consteval`, `constinit` | Functions that must run when compiling; statics that must be initialised by a constant |
| Designated initialisers | `Point p{.x = 1, .y = 2}` |
| `std::format` | Python-style formatting: `std::format("{} of {}", a, b)` |
| `std::span` | A view of a run of elements |
| `std::jthread`, `std::stop_token`, `std::latch`, `std::barrier`, `std::counting_semaphore` | More threading facilities |
| `<bit>`, `<numbers>`, `std::source_location` | Bit operations; `std::numbers::pi`; the caller's file and line |
| `<chrono>` calendars | Dates: `2026y / December / 5d` |

## C++23

| Feature | What it is |
|---|---|
| `std::print`, `std::println` | Printing with `std::format`'s formats, to `stdout` or a `FILE *` |
| `std::expected` | A value or an error: [C++ errors and exceptions](13-cpp-errors.md#stdexpected) |
| Formatting ranges | `std::println("{}", v)` prints a vector as `[1, 2, 3]` |
| `std::flat_map`, `std::flat_set` | Sorted maps and sets kept in vectors |
| `std::mdspan` | A multi-dimensional view of an array |
| More ranges | `views::zip`, `views::adjacent`, `views::chunk_by`, `views::join_with`, `views::repeat`, `ranges::to<std::vector>()`, `ranges::fold_left`, `ranges::contains`, `ranges::find_last` |
| `if consteval`, deducing `this`, `auto(x)`, `[[assume]]`, multidimensional `operator[]` | Language refinements |
| `std::unreachable`, `std::to_underlying`, `std::byteswap` | Small utilities |
| `std::string::contains`, `std::stack` and `std::queue` from ranges, `std::make_unique_for_overwrite` | Library refinements |

## What is not there

| Missing | Instead |
|---|---|
| `<generator>` (C++23's `std::generator`) | Write the iterator by hand, or use a coroutine library: Boost.Cobalt has generators |
| `<stacktrace>` (`std::stacktrace`) | The debugger's stack. Boost.Stacktrace gives addresses only, in a static program |
| The parallel algorithms (`<execution>`'s `std::execution::par`) | `std::thread` or `std::jthread`, or `riscos_workers.h` |
| Time zones (`std::chrono::current_zone`, `zoned_time`) | ROSLIN has no time zone database. Work in UTC (`std::chrono::system_clock`), or use C's `localtime`, which follows `TZ` |
| Named locales' own rules | musl's locales have C's rules for sorting and classifying: `std::locale("en_GB.UTF-8")` exists, but compares as `"C"` does |
| `views::enumerate`, `views::chunk`, `views::slide`, `views::stride`, `views::cartesian_product`, `views::as_const` | `views::zip` with `views::iota`; loops written by hand |
| `std::move_only_function` | `std::function`, or a `std::unique_ptr` to the callable |

## Modules

A module is compiled once, and imported rather than included, which is faster than including a large header in every file, and keeps its private names private:

```cpp
// tea.cppm: the module
export module tea;

export int minutes_for(int strength)
{
    return 2 + strength;
}
```

```cpp
// main.cpp
import tea;
#include <cstdio>

int main()
{
    std::printf("%d\n", minutes_for(2));
}
```

A module's interface is precompiled first, then each file that imports it is compiled with the precompiled module, and all are linked:

```
clang++ -std=c++23 --precompile tea.cppm -o tea.pcm
clang++ -std=c++23 -fmodule-file=tea=tea.pcm -c main.cpp -o main.o
clang++ -std=c++23 -c tea.pcm -o tea.o
clang++ main.o tea.o -o main
```

The SDK's make does not know the order in which modules must be built, so write the rules out in the Makefile, as above.

### import std;

libc++ provides the whole standard library as a module, `std` (and `std.compat`, which also has C's names at the top level). Its source is in the SDK, at `/roslin/sdk/usr/share/libc++/v1/std.cppm`. Precompile it once for a project, which takes a few seconds:

```
clang++ -std=c++23 -Wno-reserved-module-identifier --precompile /roslin/sdk/usr/share/libc++/v1/std.cppm -o std.pcm
```

Then build with it:

```cpp
import std;

int main()
{
    std::vector<int> v{3, 1, 2};
    std::ranges::sort(v);
    std::println("{}", v);
}
```

```
clang++ -std=c++23 -fmodule-file=std=std.pcm prog.cpp std.pcm -o prog
```

`std.pcm` is on the link line because the module's own code is compiled from it. Precompile it again after the SDK is updated. `clang++ -print-library-module-manifest-path` prints the path of `libc++.modules.json`, which names the module's sources for CMake.

## See also

- [C++ for C programmers](10-cpp-for-c-programmers.md)
- [The C++ library](../library/06-the-cpp-library.md)
