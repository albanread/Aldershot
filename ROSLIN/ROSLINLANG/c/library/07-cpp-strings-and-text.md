# C++ strings and text

This chapter describes C++'s text: `std::string`, which owns its characters, `std::string_view`, which refers to characters owned elsewhere, formatting with `std::format` and `std::print`, the streams of `<iostream>` and `<fstream>`, fast conversions between numbers and text in `<charconv>`, and regular expressions.

## std::string

```cpp
#include <cctype>
#include <print>
#include <string>

int main()
{
    std::string tea = "Black";
    tea += " tea";                              // append
    tea.insert(0, "Strong ");
    std::println("{} ({} characters)", tea, tea.size());
    if (tea.contains("Black")) std::println("found at {}", tea.find("Black"));
    std::string first = tea.substr(0, tea.find(' '));
    std::println("first word: {}", first);
    for (char &c : tea) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
    std::println("{}", tea);
}
```

A `std::string` holds its characters in its own memory, which grows as needed and is freed when the string is destroyed. It may hold any bytes, including `'\0'`. `c_str()` returns a C string for a C function, which is valid until the string is next changed.

| Member | Does |
|---|---|
| `size()`, `length()`, `empty()` | The number of bytes; whether there are none |
| `s[i]`, `at(i)` | A character; `at` checks the index and throws `std::out_of_range` |
| `front()`, `back()` | The first, the last |
| `c_str()`, `data()` | The characters, ended by `'\0'` |
| `+`, `+=`, `append(s)`, `push_back(c)` | Join, append |
| `insert(pos, s)`, `erase(pos, n)`, `replace(pos, n, s)` | Change in the middle |
| `substr(pos, n)` | A new string of `n` characters from `pos` |
| `find(s)`, `rfind(s)`, `find_first_of(set)`, `find_last_not_of(set)` | Search; `std::string::npos` when not found |
| `starts_with(s)`, `ends_with(s)`, `contains(s)` | Tests |
| `compare(s)`, `==`, `<` and the rest | Compare, byte by byte |
| `clear()`, `resize(n)`, `reserve(n)` | Empty it; change its length; make room |

`std::to_string(42)` makes a string from a number, and `std::stoi(s)`, `std::stol`, `std::stod` read one (they throw on bad input; `<charconv>` below does not). `std::getline(std::cin, line)` reads a line.

A `std::string` counts bytes, and ROSLIN's text is UTF-8, so a character outside ASCII occupies two to four of them. `std::u8string`, `std::u16string` and `std::u32string` hold the other encodings.

`"tea"s` (with `using namespace std::literals;`) is a `std::string` literal, and `"tea"sv` a `std::string_view` one.

## std::string_view

A `std::string_view` is a pointer and a length. It refers to characters that something else owns, without copying them, and has `std::string`'s reading members (`size`, `find`, `substr`, `starts_with` ...). Use `std::string_view` for a parameter that only reads text, because it accepts a `std::string`, a literal or a `char` array alike.

```cpp
#include <cstddef>
#include <string_view>

std::size_t count_words(std::string_view s)
{
    std::size_t n = 0;
    bool in = false;
    for (char c : s) {
        bool space = c == ' ' || c == '\n' || c == '\t';
        if (!space && !in) n++;
        in = !space;
    }
    return n;
}
```

A view must not outlive what it refers to, so never return a view of a local string, or keep a view of a temporary.

## std::format and std::print

`std::format` (C++20) builds a string from a format, and `std::print` and `std::println` (C++23) print one straight to `stdout`, or to a `FILE *`:

```cpp
#include <format>
#include <print>
#include <string>
#include <vector>

int main()
{
    std::string s = std::format("{} has {} items", "basket", 3);
    std::println("{}", s);
    std::println("{:>8}|{:<8}|{:^8}|", "right", "left", "centre");
    std::println("{:08.3f} {:x} {:#b} {:+d}", 3.14159, 255, 5, 42);
    std::println("{1} before {0}", "second", "first");
    std::vector<int> v{1, 2, 3};
    std::println("{}", v);                      // [1, 2, 3]
    std::println(stderr, "an error: {}", 7);
}
```

A replacement field is `{}`, or `{n}` for the nth argument, with a format after a colon: fill and alignment (`<`, `>`, `^`), sign (`+`, space), `#` for a prefix, `0` for zero padding, width, `.precision`, and a type: `d`, `x`, `X`, `o`, `b`, `c`, `s`, `f`, `e`, `g`, `a`, `p`, and `?` for a quoted, escaped string. `{{` and `}}` are braces. The format is checked at compile time. Containers, pairs and tuples print as lists in C++23. One of the program's own classes is made printable by specialising `std::formatter`.

`std::format_to(out, ...)` writes to an iterator, and `std::formatted_size` measures without writing.

## Streams

`<iostream>`'s streams are C++'s older form of output, and are still widely used:

```cpp
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>

int main()
{
    std::cout << "minutes? " << std::flush;
    int m = 4;
    if (!(std::cin >> m)) m = 4;                // a failed read leaves the stream failed
    std::cout << "brewing for " << m << " minutes\n";
    std::cout << std::fixed << std::setprecision(2) << 3.14159 << ' ' << std::setw(6) << 42 << '\n';

    std::ofstream out("/tmp/tea.txt");
    out << "Black " << m << '\n';
    out.close();

    std::ifstream in("/tmp/tea.txt");
    std::string line;
    while (std::getline(in, line)) {
        std::istringstream words(line);
        std::string tea;
        int minutes;
        if (words >> tea >> minutes) std::cout << tea << ": " << minutes << '\n';
    }
}
```

| Stream | Is |
|---|---|
| `std::cout`, `std::cerr`, `std::cin` | Standard output, error and input |
| `std::ofstream`, `std::ifstream`, `std::fstream` | A file, opened by its constructor and closed by its destructor |
| `std::ostringstream`, `std::istringstream` | A string |

`<<` writes and `>>` reads, a word or a number at a time. A stream that fails (no file, bad input) is false in a condition, and stays failed until `clear()` is called. `<iomanip>`'s manipulators set the format: `std::setw`, `std::setprecision`, `std::fixed`, `std::hex`, `std::setfill`. `'\n'` ends a line. `std::endl` also flushes, which is slow in a loop.

## Numbers and text: \<charconv\>

`std::to_chars` and `std::from_chars` convert between numbers and text as fast as possible, with no locale, no memory and no exceptions:

```cpp
#include <charconv>
#include <cstdio>
#include <string_view>
#include <system_error>

int main()
{
    std::string_view s = "1234 rest";
    int n = 0;
    auto [p, ec] = std::from_chars(s.data(), s.data() + s.size(), n);
    if (ec == std::errc()) std::printf("%d, then \"%s\"\n", n, p);
    char buf[32];
    auto r = std::to_chars(buf, buf + sizeof buf, 3.25);
    *r.ptr = '\0';
    std::printf("%s\n", buf);
}
```

## Regular expressions

`<regex>` matches text against patterns, in ECMAScript's syntax by default:

```cpp
#include <cstdio>
#include <regex>
#include <string>

int main()
{
    std::regex time(R"((\d{1,2}):(\d{2}))");
    std::string text = "Tea at 4:30, supper at 19:15";
    for (std::sregex_iterator i(text.begin(), text.end(), time), end; i != end; ++i)
        std::printf("%s hours, %s minutes\n", (*i)[1].str().c_str(), (*i)[2].str().c_str());
    std::printf("%s\n", std::regex_replace(text, time, "[$&]").c_str());
}
```

`std::regex_match` tests a whole string, `std::regex_search` finds a match in it, and `std::regex_replace` replaces matches. Build a `std::regex` once and use it many times, because constructing one is slow. Boost.Regex is also in the SDK, and is faster.

## Characters and case

`<cctype>`'s `std::toupper` and `std::isdigit` work on one byte, passed as `unsigned char`. For text beyond ASCII, convert to `char32_t` and work on code points, or use Boost.Locale's conversions.

## See also

- [C++ containers](08-cpp-containers.md)
- [C input and output](02-c-input-and-output.md), whose `printf` C++ can use too
