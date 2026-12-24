# The C++ library

The C++ standard library on ROSLIN is LLVM's libc++, version 22, linked statically into each C++ program with libc++abi, which provides C++'s exceptions and type information, and libunwind. This chapter lists its headers by purpose, and describes which parts of C++23 it lacks and how it is linked. The chapters after it describe the parts a program uses most.

Everything is in the namespace `std`. A header is included by its name, with no `.h`: `#include <vector>`. C's headers are included in C++ as `<cstdio>`, `<cstring>`, `<cmath>` and so on, which put C's names in `std` too.

## The headers

| For | Headers |
|---|---|
| Strings and text | `<string>`, `<string_view>`, `<format>`, `<print>`, `<charconv>`, `<regex>`, `<cctype>`, `<cstring>` |
| Input and output | `<iostream>`, `<fstream>`, `<sstream>`, `<iomanip>`, `<istream>`, `<ostream>`, `<syncstream>`, `<cstdio>` |
| Containers | `<vector>`, `<array>`, `<deque>`, `<list>`, `<forward_list>`, `<map>`, `<set>`, `<unordered_map>`, `<unordered_set>`, `<flat_map>`, `<flat_set>`, `<stack>`, `<queue>`, `<span>`, `<mdspan>`, `<bitset>` |
| Algorithms | `<algorithm>`, `<numeric>`, `<ranges>`, `<iterator>`, `<functional>` |
| Memory | `<memory>`, `<memory_resource>`, `<new>`, `<scoped_allocator>` |
| Values | `<optional>`, `<variant>`, `<any>`, `<expected>`, `<tuple>`, `<utility>`, `<compare>` |
| Numbers | `<cmath>`, `<numbers>`, `<complex>`, `<valarray>`, `<random>`, `<ratio>`, `<bit>`, `<limits>`, `<cstdint>` |
| Time | `<chrono>`, `<ctime>` |
| Files | `<filesystem>` |
| Concurrency | `<thread>`, `<mutex>`, `<shared_mutex>`, `<condition_variable>`, `<future>`, `<atomic>`, `<latch>`, `<barrier>`, `<semaphore>`, `<stop_token>` |
| Errors | `<exception>`, `<stdexcept>`, `<system_error>`, `<cassert>`, `<cerrno>` |
| Types | `<type_traits>`, `<concepts>`, `<typeinfo>`, `<typeindex>`, `<source_location>`, `<version>` |
| Coroutines | `<coroutine>` |
| Locales | `<locale>`, `<codecvt>` |

## What is not there

libc++ 22 has nearly all of C++23. These are missing:

| Header or feature | Instead |
|---|---|
| `<generator>`: `std::generator` | An iterator by hand, or Boost.Cobalt's generators |
| `<stacktrace>`: `std::stacktrace` | The debugger |
| `<execution>`'s parallel algorithms | Threads; `riscos_workers.h` |
| Time zones in `<chrono>` | UTC, or C's `localtime` |
| Named locales' own rules | musl's locales have C's rules |
| `views::enumerate`, `views::chunk`, `views::slide`, `views::stride`, `views::cartesian_product`, `views::as_const` | `views::zip` with `views::iota`; loops by hand |
| `std::move_only_function` | `std::function` |
| `<text_encoding>`, `<hazard_pointer>`, `<rcu>`, `<linalg>`, `<debugging>` | Later standards, not yet in libc++ |

## Linking

`clang++` links libc++ itself, so `*C++`, `!Code`'s builds and the templates' Makefiles need to add nothing. `libc++.a` contains libc++abi's parts too, so `-lc++` alone is the whole library. However, when a C++ program is linked by `clang` rather than `clang++` (a C project with one C++ file), add `-lc++ -lc++abi -lunwind`.

A C++ program is larger than a C one, because the C++ library's streams, locales and exceptions add about a megabyte. `std::print` and `std::format` add less than `<iostream>`.

## Debugging the library

`!Code`'s debugger shows libc++'s types as their contents: a `std::vector` as its size and elements, a `std::string` as its text, a `std::map` as its pairs, a `std::unique_ptr` as what it points at.

libc++ can check the program's use of it while it runs. `-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST` makes `operator[]` on a vector, a string or a span check its index, among other cheap checks, and stop the program at a mistake. `_LIBCPP_HARDENING_MODE_DEBUG` checks much more, but slowly. Neither needs a library beyond libc++.

## The library's headers as a reference

The SDK has libc++'s headers in `/roslin/sdk/usr/include/c++/v1`. They are hard to read, but `!Code`'s F4 jumps from a name to its declaration there, and clangd's hover (F1) shows a function's signature and comment. These chapters are the readable reference.

## See also

- [C++ strings and text](07-cpp-strings-and-text.md)
- [C++ containers](08-cpp-containers.md)
- [C++ language versions and modules](../language/14-cpp-versions-and-modules.md)
