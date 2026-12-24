# C++ templates and concepts

A template is a function or class written once for any type, from which the compiler makes a version for each type it is used with. The standard library's containers and algorithms are templates. This chapter describes function and class templates, how their types are deduced, concepts, which state what a template requires of its types, variadic templates, and compile-time programming.

## Function templates

```cpp
#include <cstdio>
#include <string>

template <typename T>
T largest(T a, T b)
{
    return a < b ? b : a;
}

int main()
{
    std::printf("%d\n", largest(3, 7));                    // T is int
    std::printf("%.1f\n", largest(2.5, 1.5));               // T is double
    std::printf("%s\n", largest(std::string("tea"), std::string("coffee")).c_str());
}
```

The compiler deduces `T` from the arguments. `largest(3, 7.5)` fails, because `T` cannot be both `int` and `double`, but `largest<double>(3, 7.5)` states the type explicitly.

A template's definition must be visible wherever it is used, so templates are written in full in headers.

Since C++20, `auto` parameters make a function a template without the `template` line: `auto largest(auto a, auto b)`.

## Class templates

```cpp
#include <cstddef>
#include <cstdio>

template <typename T, std::size_t N>
class Ring {
public:
    void push(const T &v)
    {
        items_[head_ % N] = v;
        ++head_;
    }
    std::size_t size() const { return head_ < N ? head_ : N; }
    const T &operator[](std::size_t i) const { return items_[(head_ - size() + i) % N]; }

private:
    T items_[N]{};
    std::size_t head_ = 0;
};

int main()
{
    Ring<int, 3> r;
    for (int i = 1; i <= 5; i++) r.push(i * 10);
    for (std::size_t i = 0; i < r.size(); i++) std::printf("%d ", r[i]);   // 30 40 50
    std::printf("\n");
}
```

A template's parameters may be types (`typename T`) or constant values (`std::size_t N`). The arguments of a class template are often deduced from its constructor: `std::vector v{1, 2, 3};` is a `std::vector<int>`.

## Concepts

A *concept* names what a template requires of a type, and the compiler checks it at the call, with a clear message when it fails:

```cpp
#include <concepts>
#include <cstdio>

template <typename T>
concept Shape = requires(const T &s) {
    { s.area() } -> std::convertible_to<double>;
};

struct Square { double side; double area() const { return side * side; } };

template <Shape S>
void report(const S &s)
{
    std::printf("area %.2f\n", s.area());
}

int main()
{
    report(Square{3});
    // report(42);   would fail: "the constraints are not satisfied: s.area() ..."
}
```

`<concepts>` defines the common ones: `std::integral`, `std::floating_point`, `std::same_as<T, U>`, `std::convertible_to<T>`, `std::copyable`, `std::movable`, `std::equality_comparable`, `std::totally_ordered`, `std::invocable<F, Args...>`, and the ranges' `std::ranges::range` and `std::ranges::random_access_range`. A constraint may also be written as `requires` after the template's parameters, or on an `auto` parameter: `void report(const Shape auto &s)`.

## Variadic templates

A template may take any number of arguments, as a *pack*:

```cpp
#include <cstddef>
#include <cstdio>

template <typename... Ts>
auto sum(Ts... xs)
{
    return (xs + ... + 0);              // a fold: x1 + x2 + ... + 0
}

template <typename... Ts>
constexpr std::size_t count(const Ts &...)
{
    return sizeof...(Ts);
}

int main()
{
    std::printf("%d\n", sum(1, 2, 3, 4));
    std::printf("%zu values\n", count(1, "two", 3.0));
}
```

`sizeof...(xs)` is the number of elements in a pack, and `(expr op ...)` folds an operator over it. `std::print` and `std::make_unique` are variadic templates.

## Specialisation

A template may be given a different definition for particular arguments:

```cpp
#include <cstring>

template <typename T> bool same(const T &a, const T &b) { return a == b; }
template <> bool same<const char *>(const char *const &a, const char *const &b) { return std::strcmp(a, b) == 0; }
```

A class template may also be specialised in part, for a family of arguments (`template <typename T> class Ring<T, 0>`).

## Compile-time programming

`constexpr` functions run in the compiler when their arguments are constants, and `if constexpr` keeps or omits code according to a condition known at compile time:

```cpp
#include <cstdio>
#include <string>
#include <type_traits>

template <typename T>
std::string describe(const T &x)
{
    if constexpr (std::is_integral_v<T>)
        return "the integer " + std::to_string(x);
    else if constexpr (std::is_floating_point_v<T>)
        return "the number " + std::to_string(x);
    else
        return "something else";
}

int main()
{
    std::printf("%s; %s\n", describe(42).c_str(), describe(2.5).c_str());
}
```

`<type_traits>` answers questions about types: `std::is_integral_v<T>`, `std::is_same_v<T, U>`, `std::is_trivially_copyable_v<T>`, `std::remove_cvref_t<T>` and many more. `static_assert(cond, "message")` stops the compilation when a condition is false.

## Errors in templates

An error inside a template is reported where the template is used with a type that does not fit, often with a long list of the templates that led there. Read from the first `error:` line, find the line of your own program in the notes that follow (`note: in instantiation of ...`), and look at the types it names. A concept on the template turns most of these into one short message at the call.

## See also

- [C++ classes](11-cpp-classes.md)
- [C++ containers](../library/08-cpp-containers.md)
- [C++ algorithms and ranges](../library/09-cpp-algorithms-and-ranges.md)
