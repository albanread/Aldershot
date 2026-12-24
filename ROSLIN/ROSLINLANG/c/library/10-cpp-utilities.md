# C++ utilities

This chapter describes the standard library's general tools: smart pointers, which own heap objects; `optional`, `variant`, `expected` and `any`, which hold a value that may be absent or of one of several types; pairs and tuples; function objects; `<chrono>`'s times and durations; `<random>`; and `<filesystem>`.

## Smart pointers

A smart pointer owns an object on the heap and deletes it when the pointer is destroyed. `<memory>` provides these:

| Type | Owns |
|---|---|
| `std::unique_ptr<T>` | One object, with one owner. Moved, never copied. As small and fast as a plain pointer |
| `std::shared_ptr<T>` | One object, with many owners; deleted when the last is destroyed. Counts its owners |
| `std::weak_ptr<T>` | Nothing: watches a `shared_ptr`'s object, and returns a `shared_ptr` to it with `lock()` while it exists |

```cpp
#include <cstdio>
#include <memory>
#include <string>
#include <vector>

struct Document {
    std::string name;
    explicit Document(std::string n) : name(std::move(n)) { std::printf("open %s\n", name.c_str()); }
    ~Document() { std::printf("close %s\n", name.c_str()); }
};

int main()
{
    auto doc = std::make_unique<Document>("Notes");         // the one owner
    std::vector<std::unique_ptr<Document>> all;
    all.push_back(std::move(doc));                           // ownership moves into the vector
    all.push_back(std::make_unique<Document>("Shopping"));

    auto shared = std::make_shared<Document>("Shared");
    auto other = shared;                                     // two owners
    std::printf("%ld owners\n", shared.use_count());
}                                                            // every Document closed here
```

Make them with `std::make_unique<T>(args)` and `std::make_shared<T>(args)`, not with `new`. A function that only uses an object takes a plain pointer or a reference to it (`*p`, `p.get()`), not the smart pointer. `std::unique_ptr<FILE, decltype(&fclose)> f(fopen(path, "r"), &fclose);` gives a C resource an owner.

## optional, variant, expected and any

| Type | Holds |
|---|---|
| `std::optional<T>` (`<optional>`) | A `T`, or nothing (`std::nullopt`) |
| `std::variant<A, B, ...>` (`<variant>`) | One of several types at a time |
| `std::expected<T, E>` (`<expected>`) | A `T`, or an error `E`: see [C++ errors and exceptions](../language/13-cpp-errors.md#stdexpected) |
| `std::any` (`<any>`) | A value of any type |

```cpp
#include <optional>
#include <print>
#include <string>
#include <variant>
#include <vector>

static std::optional<int> find_minutes(const std::string &tea)
{
    if (tea == "Green") return 3;
    if (tea == "Black") return 4;
    return std::nullopt;
}

using Value = std::variant<int, double, std::string>;

int main()
{
    if (auto m = find_minutes("Green")) std::println("green: {}", *m);
    std::println("rooibos: {}", find_minutes("Rooibos").value_or(5));

    std::vector<Value> values{42, 2.5, std::string("tea")};
    for (const auto &v : values)
        std::visit([](const auto &x) { std::println("{}", x); }, v);
    if (std::holds_alternative<std::string>(values[2])) std::println("a string: {}", std::get<std::string>(values[2]));
}
```

An `optional` is tested like a pointer (`if (m)`), and read with `*m`, `m.value()` (which throws when empty) or `m.value_or(d)`. A `variant` is read with `std::get<T>` (which throws if it holds another type), `std::get_if<T>` (a pointer, or null), or `std::visit`, which calls a function with whichever it holds.

## pair and tuple

`std::pair<A, B>` holds two values, `first` and `second`. `std::tuple<A, B, C...>` holds any number, read with `std::get<0>(t)` or a structured binding: `auto [a, b, c] = t;`. `std::make_pair` and `std::make_tuple` build them, and `std::tie(a, b) = f();` assigns a returned tuple's parts to existing variables. Both compare element by element.

## Function objects

`std::function<R(Args...)>` (`<functional>`) holds anything that can be called with `Args` and returns `R`: a function, a lambda with captures, an object with `operator()`. It is the way to keep a callback whose type is not known in advance:

```cpp
#include <cstdio>
#include <functional>
#include <map>
#include <string>

int main()
{
    std::map<std::string, std::function<double(double, double)>> ops{
        {"add", [](double a, double b) { return a + b; }},
        {"mul", std::multiplies<double>{}},
    };
    std::printf("%g %g\n", ops["add"](2, 3), ops["mul"](2, 3));
}
```

`<functional>` also has `std::plus`, `std::less`, `std::greater` and the other operators as objects, `std::bind_front` to fix a function's first arguments, `std::invoke` to call anything callable, and `std::hash` for the unordered containers.

## Time: \<chrono\>

`<chrono>` measures time with types that carry their units, so that seconds cannot be mistaken for milliseconds:

```cpp
#include <chrono>
#include <print>
#include <thread>

int main()
{
    using namespace std::chrono;
    using namespace std::chrono_literals;
    auto start = steady_clock::now();
    std::this_thread::sleep_for(250ms);
    auto took = duration_cast<milliseconds>(steady_clock::now() - start);
    std::println("slept {}", took);                     // 250ms
    auto brew = 4min + 30s;
    std::println("{} seconds", duration_cast<seconds>(brew).count());
    auto today = floor<days>(system_clock::now());
    std::println("today is {}", year_month_day{today});
}
```

| Name | Is |
|---|---|
| `steady_clock` | A clock that never goes backwards, for measuring intervals |
| `system_clock` | The date and time, UTC |
| `duration<Rep, Period>`, `nanoseconds` ... `hours`, `days`, `weeks` | Lengths of time; `count()` returns the number |
| `time_point<Clock>` | A moment on a clock |
| `duration_cast<T>(d)`, `floor`, `ceil`, `round` | Converting units |
| `year_month_day`, `weekday`, `2026y / December / 5d` | Dates (C++20) |
| `1h`, `30min`, `5s`, `250ms`, `10us`, `1ns` | Literals, with `using namespace std::chrono_literals` |

Durations and times print with `std::format` and `std::println`. Time zones (`current_zone`, `zoned_time`) are not available on ROSLIN, which has no zone database.

## Random numbers: \<random\>

```cpp
#include <print>
#include <random>

int main()
{
    std::random_device seed;                    // the kernel's random numbers
    std::mt19937 gen(seed());                   // a fast generator, seeded once
    std::uniform_int_distribution<int> die(1, 6);
    std::normal_distribution<double> height(170.0, 8.0);
    std::println("{} {} {:.1f}", die(gen), die(gen), height(gen));
}
```

An *engine* produces raw random bits. `std::mt19937` and `std::mt19937_64` are the usual ones, and `std::minstd_rand` is a small one. A *distribution* shapes them: `uniform_int_distribution`, `uniform_real_distribution`, `normal_distribution`, `bernoulli_distribution`, `poisson_distribution`, `discrete_distribution` and more. An engine seeded with a fixed number produces the same sequence on each run, which is useful for tests and games' seeds. `std::random_device` reads the kernel's random numbers, which are suitable for seeds and keys.

## Files: \<filesystem\>

```cpp
#include <filesystem>
#include <print>

namespace fs = std::filesystem;

int main()
{
    fs::path home = "/home";
    for (const auto &e : fs::directory_iterator(home / "Documents")) {
        if (e.is_regular_file())
            std::println("{:<30} {:>10} bytes", e.path().filename().string(), e.file_size());
        else if (e.is_directory())
            std::println("{:<30} (directory)", e.path().filename().string());
    }
    std::error_code ec;
    fs::create_directories("/tmp/tea/logs", ec);
    if (ec) std::println("cannot make it: {}", ec.message());
}
```

| Function | Does |
|---|---|
| `exists(p)`, `is_regular_file(p)`, `is_directory(p)` | Tests |
| `file_size(p)`, `last_write_time(p)` | Size, time |
| `directory_iterator(p)`, `recursive_directory_iterator(p)` | Lists a directory, or a whole tree |
| `create_directory(p)`, `create_directories(p)` | Creates a directory, or every one on the path |
| `copy(a, b)`, `copy_file(a, b)`, `rename(a, b)` | Copies, renames |
| `remove(p)`, `remove_all(p)` | Deletes a file or empty directory; a whole tree |
| `current_path()`, `temp_directory_path()`, `absolute(p)`, `canonical(p)` | Places and whole paths |

A `fs::path` joins with `/`, and has `filename()`, `stem()`, `extension()`, `parent_path()` and `string()`. Each function throws `fs::filesystem_error` on failure, or sets a `std::error_code &` instead when one is passed as the last argument. The paths are Linux paths, and a RISC OS file type is part of a file's name (`Notes,fff`). Therefore `path("Notes,fff").extension()` is empty, and `ro_file_type()` returns the type.

## See also

- [C++ containers](08-cpp-containers.md)
- [C++ concurrency](11-cpp-concurrency.md)
