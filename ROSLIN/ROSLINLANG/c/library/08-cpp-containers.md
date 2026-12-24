# C++ containers

A container holds a collection of elements of one type, and manages their memory. This chapter describes the standard library's containers: how each is laid out, what it is good at, and its members. Every container frees its elements when it is destroyed, copies them when it is copied, and is moved cheaply.

## Choosing a container

| Container | Holds | Good at |
|---|---|---|
| `std::vector<T>` | A growing array | Almost everything: the default choice |
| `std::array<T, N>` | A fixed array | A size known when compiling, with no heap |
| `std::deque<T>` | Blocks of elements | Adding and removing at both ends |
| `std::list<T>`, `std::forward_list<T>` | Linked lists | Inserting in the middle while other elements stay where they are |
| `std::map<K, V>`, `std::set<K>` | Sorted trees | Looking up by key, in order |
| `std::multimap`, `std::multiset` | The same, with keys repeated | |
| `std::unordered_map<K, V>`, `std::unordered_set<K>` | Hash tables | The fastest lookup by key, in no order |
| `std::flat_map<K, V>`, `std::flat_set<K>` | Sorted vectors (C++23) | Lookup in a collection built once and read often |
| `std::stack<T>`, `std::queue<T>`, `std::priority_queue<T>` | Adaptors over another container | Last in first out; first in first out; the largest first |
| `std::span<T>` | A view of a run of elements | Passing part of an array or vector without copying |
| `std::bitset<N>` | N bits | Fixed sets of flags |

## std::vector

```cpp
#include <algorithm>
#include <print>
#include <vector>

int main()
{
    std::vector<int> v{5, 2, 9};
    v.push_back(1);                     // add at the end
    v.insert(v.begin(), 7);             // add at the front: moves every element
    std::ranges::sort(v);
    std::println("{} elements, first {}, last {}: {}", v.size(), v.front(), v.back(), v);
    v.erase(std::remove(v.begin(), v.end(), 9), v.end());   // remove every 9
    std::erase_if(v, [](int x) { return x < 3; });         // C++20: remove by a test
    std::println("{}", v);
}
```

| Member | Does |
|---|---|
| `v[i]`, `v.at(i)` | An element; `at` checks the index |
| `front()`, `back()`, `data()` | The first and last; a pointer to the elements, for a C function |
| `size()`, `empty()`, `capacity()` | The count; whether there are none; how many fit before it must grow |
| `push_back(x)`, `emplace_back(args...)` | Add at the end; `emplace_back` builds the element in place |
| `pop_back()` | Remove the last |
| `insert(pos, x)`, `erase(pos)`, `erase(first, last)` | Add, remove in the middle |
| `clear()`, `resize(n)`, `reserve(n)`, `shrink_to_fit()` | Empty it; change its size; make room; release unused room |
| `begin()`, `end()` | Iterators to the first element and past the last |

A vector's elements are adjacent in memory, as an array's are, which makes it fast to traverse. Adding an element may move them all to a larger block, so a pointer, reference or iterator to an element may be invalid after a `push_back` or `insert`.

`std::array<int, 4> a{1, 2, 3, 4};` is a C array with the container's members, which knows its size and can be copied and compared.

## Maps and sets

```cpp
#include <map>
#include <print>
#include <string>
#include <unordered_map>

int main()
{
    std::map<std::string, int> brew{{"Green", 3}, {"Black", 4}};
    brew["Herbal"] = 6;                         // [] adds the key if it is not there
    brew.insert({"Oolong", 5});
    if (auto it = brew.find("Black"); it != brew.end())
        std::println("Black: {} minutes", it->second);
    if (brew.contains("Rooibos")) std::println("we have rooibos");
    for (const auto &[tea, minutes] : brew)    // in order of key
        std::println("{:<8} {}", tea, minutes);

    std::unordered_map<std::string, int> words;
    for (const char *w : {"tea", "milk", "tea", "sugar", "tea"}) ++words[w];
    std::println("tea appears {} times", words["tea"]);
}
```

| Member | Does |
|---|---|
| `m[k]` | The value for `k`, created with a default value if it is absent |
| `m.at(k)` | The value for `k`; throws `std::out_of_range` if it is absent |
| `find(k)` | An iterator to the element, or `end()` |
| `contains(k)`, `count(k)` | Whether it is present; how many |
| `insert({k, v})`, `emplace(k, v)`, `try_emplace(k, args...)` | Add, if the key is not already present |
| `insert_or_assign(k, v)` | Add or replace |
| `erase(k)`, `erase(it)` | Remove |
| `lower_bound(k)`, `upper_bound(k)`, `equal_range(k)` | In a sorted map: the first element not less than `k`, greater than `k`, both |

An element of a map is a `std::pair<const K, V>`, with `first` and `second`. A `std::map` keeps its keys sorted by `<`. A `std::unordered_map` needs a hash for its keys, which the library provides for numbers, strings and pointers. `std::set` and `std::unordered_set` are the same with keys alone.

## deque, list, stack, queue

`std::deque` has `push_front` and `pop_front` as well as the vector's members. `std::list` is doubly linked. Its `splice` moves elements between lists without copying, and `sort` sorts it. `std::stack` has `push`, `pop` and `top`; `std::queue` has `push`, `pop`, `front` and `back`; `std::priority_queue` has `push`, `pop` and `top`, the largest element.

## std::span

`std::span<T>` is a pointer and a count, a view of elements that something else owns: a C array, a `std::array`, a `std::vector`, or part of one. It is C++'s way of passing "these elements" to a function:

```cpp
#include <cstdio>
#include <span>
#include <vector>

static double mean(std::span<const double> xs)
{
    double sum = 0;
    for (double x : xs) sum += x;
    return xs.empty() ? 0 : sum / xs.size();
}

int main()
{
    std::vector<double> v{1, 2, 3, 4};
    double a[] = {10, 20};
    std::printf("%g %g %g\n", mean(v), mean(a), mean(std::span(v).subspan(2)));
}
```

`std::mdspan` (C++23) is a view of a flat array as several dimensions: `m[i, j]`.

## Iterators

An iterator points into a container, as a pointer points into an array: `*it` is the element, and `++it` is the next. `begin()` is the first element and `end()` one past the last, so a range is `[begin, end)`. `rbegin()` and `rend()` iterate backwards, and `cbegin()` and `cend()` cannot change what they point at. Algorithms take ranges as pairs of iterators, or, with `std::ranges`, whole containers.

Changing a container may invalidate its iterators. A `vector`'s are invalidated by any insert that grows it and by any erase before them, but a `map`'s or `list`'s only for the element erased. `erase` returns the iterator after the one removed, for loops that remove as they go.

## Containers of objects

A container owns its elements and copies them in. A container of objects that must not be copied, or of different classes derived from one base, holds `std::unique_ptr`s to them: see [C++ classes](../language/11-cpp-classes.md#inheritance). `emplace_back` and `emplace` build an element in place from its constructor's arguments, without a copy.

## See also

- [C++ algorithms and ranges](09-cpp-algorithms-and-ranges.md)
- [C++ utilities](10-cpp-utilities.md)
