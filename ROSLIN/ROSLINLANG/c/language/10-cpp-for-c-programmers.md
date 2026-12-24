# C++ for C programmers

C++ began as C with classes, and almost every C program is a C++ program too. This chapter describes what C++ adds to C for everyday work outside classes: references, `const` and `constexpr`, namespaces, overloading, `auto`, lambdas, the casts, and the places where C and C++ differ. Classes, templates and exceptions follow in their own chapters. `*C++` and `!Code` compile C++ as C++23.

## A first look

```cpp
#include <algorithm>
#include <print>
#include <string>
#include <vector>

int main()
{
    std::vector<std::string> teas{"Green", "Black", "Herbal", "Oolong"};
    std::ranges::sort(teas);
    for (const auto &t : teas)
        std::println("{:>8} brews for {} minutes", t, t.size() > 5 ? 5 : 3);
}
```

`std::vector` is an array that grows, `std::string` is a string that manages its own memory, `std::ranges::sort` sorts anything sortable, and `std::println` prints with a format. Nothing is freed by hand, because each object frees its own memory when it ends.

## References

A reference is another name for an object. It must be bound when it is created, and cannot be bound again:

```cpp
#include <cstdio>
#include <string>

static void add_milk(std::string &tea) { tea += " with milk"; }     // changes the caller's string
static std::size_t length(const std::string &s) { return s.size(); }  // reads it without a copy

int main()
{
    std::string tea = "Black";
    add_milk(tea);
    std::printf("%s (%zu)\n", tea.c_str(), length(tea));
}
```

Pass by `const T &` what a function only reads and is costly to copy (strings, containers, large structures). Pass by `T &` what it changes, and by value what is small (numbers, pointers) or what it keeps a copy of anyway.

An *rvalue reference*, `T &&`, binds to a temporary value, which is about to end. C++ uses it to move an object's contents rather than copying them (see [C++ classes](11-cpp-classes.md#copying-and-moving)).

## const, constexpr and consteval

`const` means the same as in C: not changed through this name. In C++ a `const` integer initialised by a constant is itself a constant expression, so it can size an array.

`constexpr` on a variable states that it is evaluated by the compiler, and on a function that it can be, when its arguments are constants:

```cpp
constexpr int square(int x) { return x * x; }
constexpr int cell = 96;
int board[square(8)];                   // 64 elements, sized when compiling
static_assert(square(cell) == 9216);
```

`consteval` declares a function that must be evaluated by the compiler, and `constinit` a static variable that must be initialised by a constant.

## Namespaces

A namespace keeps names apart, so that two libraries' `open` functions do not clash. The standard library is in `std`:

```cpp
#include <cstdio>

namespace tea {
    int minutes(int strength) { return 2 + strength; }
    namespace detail { int secret = 7; }
}

int main()
{
    std::printf("%d\n", tea::minutes(2));
    using tea::minutes;                 // minutes alone, from here on
    std::printf("%d %d\n", minutes(3), tea::detail::secret);
}
```

`using namespace std;` brings in every standard name together. In a header it does so for every file that includes the header, so confine it, if it is used at all, to a function or a source file. A namespace with no name, `namespace { ... }`, makes its contents private to the file, as `static` does in C.

## Overloading and default arguments

Several functions may share a name if their parameters differ, and the call chooses one by the types of its arguments:

```cpp
#include <cstdio>
#include <string>

static void show(int n) { std::printf("number %d\n", n); }
static void show(const std::string &s) { std::printf("text %s\n", s.c_str()); }
static void show(double x, int places = 2) { std::printf("%.*f\n", places, x); }

int main()
{
    show(3);
    show(std::string("three"));
    show(3.14159);
    show(3.14159, 4);
}
```

A default argument is given in the declaration and may be omitted from a call, starting from the right. Because overloaded names are distinguished by their types, C++ *mangles* each function's name with its parameters' types in the object file. `extern "C"` turns this off for functions shared with C.

## auto and decltype

`auto` takes a variable's type from its initialiser: `auto n = v.size();` is a `size_t`, and `auto it = m.find(key);` saves writing an iterator's long type. `auto` drops references and top-level `const`, so write `const auto &` to bind to an element without copying it. `decltype(expr)` is the type of an expression.

A function may declare its return type `auto`, and let its `return` statements determine it.

## Structured bindings

```cpp
#include <cstdio>
#include <map>
#include <string>
#include <tuple>

static std::tuple<int, int> divide(int a, int b) { return {a / b, a % b}; }

int main()
{
    auto [q, r] = divide(17, 5);
    std::printf("%d %d\n", q, r);
    std::map<std::string, int> brew{{"Green", 3}, {"Black", 4}};
    for (const auto &[tea, minutes] : brew)
        std::printf("%s: %d\n", tea.c_str(), minutes);
}
```

`auto [a, b] = x;` names the parts of a structure, a pair, a tuple or an array.

## Lambdas

A lambda is a function written where it is used, which may *capture* the variables around it:

```cpp
#include <algorithm>
#include <cstdio>
#include <vector>

int main()
{
    std::vector<int> v{5, 2, 9, 1, 7};
    int limit = 4;
    auto big = std::count_if(v.begin(), v.end(), [limit](int x) { return x > limit; });
    std::sort(v.begin(), v.end(), [](int a, int b) { return a > b; });     // largest first
    std::printf("%td above %d; the largest is %d\n", big, limit, v.front());
}
```

| Capture | Means |
|---|---|
| `[]` | Nothing: such a lambda converts to a plain function pointer, as Declaritive's handlers require |
| `[x]`, `[=]` | A copy of `x`; of everything used |
| `[&x]`, `[&]` | A reference to `x`; to everything used. The lambda must not outlive them |
| `[this]` | The object, in a member function |
| `[n = compute()]` | A new variable, initialised |

A lambda's parameters may be `auto`, which makes it a template: `[](auto a, auto b) { return a < b; }`. `std::function<int(int)>` holds any function, lambda or object that can be called in that way.

## new and delete, and why not to use them

`new T` creates an object on the heap and returns a pointer, and `delete p` destroys it. `new T[n]` and `delete[] p` do the same for arrays. Every `new` needs exactly one `delete`, which is as easy to get wrong as `malloc` and `free`. Modern C++ instead holds heap objects in owners that delete them: `std::vector`, `std::string`, `std::unique_ptr` (from `std::make_unique<T>(args)`) and `std::shared_ptr`. See [C++ utilities](../library/10-cpp-utilities.md#smart-pointers).

## Casts

C's cast `(T)x` does any of several things, and C++ has a name for each:

| Cast | For |
|---|---|
| `static_cast<T>(x)` | An ordinary conversion: between numbers, from `void *`, down a class hierarchy when the type is known |
| `const_cast<T>(x)` | Adding or removing `const` |
| `reinterpret_cast<T>(x)` | Reading the bits as another type: an address as an integer, one pointer type as an unrelated one |
| `dynamic_cast<T>(x)` | Down a class hierarchy, checked while running: a null pointer, or an exception for a reference, if the object is not a `T` |
| `std::bit_cast<T>(x)` | A value's bytes as another type of the same size (`<bit>`) |

The named casts are easy to find in a program, and the compiler refuses one that does not fit its purpose.

## Where C and C++ differ

Most C is valid C++. These are the differences a C programmer meets:

| C | C++ |
|---|---|
| `void *` converts to any pointer silently: `int *p = malloc(n);` | It needs a cast: `int *p = static_cast<int *>(malloc(n));` |
| `'a'` is an `int` | `'a'` is a `char` |
| `f()` takes unstated arguments (C17) | `f()` takes none |
| A `struct`'s tag needs `struct` before it | The tag is a type name alone: `point p;` |
| Designated initialisers in any order, and of array elements | In declaration order only, and not of array elements (C++20) |
| Variable-length arrays | None: use `std::vector` |
| `restrict`, `_Generic`, flexible array members, compound literals | Not standard C++ (clang accepts some as extensions) |
| `enum` values are `int`s | An `enum` is a type; `enum class` keeps its names inside it |
| A union's other member may be read | Only the member last written may be read |

A C header that C++ includes wraps its declarations in `extern "C" { }` when `__cplusplus` is defined, as every header in ROSLIN's SDK does. C's standard headers are included in C++ by their C++ names, `<cstdio>`, `<cstring>`, `<cstdlib>`, which put the names in `std` (`std::printf`) as well.

## Input and output

C++ has its own streams, `std::cout << x << '\n'` and `std::cin >> x` (`<iostream>`), and, since C++23, `std::print` and `std::println` with `std::format`'s formats (`<print>`), which are quicker to write and to run. C's `printf` works too. See [C++ strings and text](../library/07-cpp-strings-and-text.md).

## See also

- [C++ classes](11-cpp-classes.md)
- [C++ templates and concepts](12-cpp-templates.md)
- [The C++ library](../library/06-the-cpp-library.md)
