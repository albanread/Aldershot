# C++ algorithms and ranges

`<algorithm>` and `<numeric>` contain the standard library's algorithms: searching, counting, sorting, copying, transforming and summing, each written once for any container. `<ranges>` adds versions that take a whole container, and *views*, which filter and transform lazily. This chapter lists the algorithms by what they do and describes the views.

## Two forms

Every algorithm has a classic form, which takes a pair of iterators, and since C++20 a ranges form in `std::ranges`, which takes the container itself:

```cpp
#include <algorithm>
#include <print>
#include <vector>

int main()
{
    std::vector<int> v{5, 3, 8, 1, 9, 2};
    std::sort(v.begin(), v.end());              // classic
    std::ranges::sort(v, std::greater{});       // ranges: largest first
    auto it = std::ranges::find(v, 8);
    std::println("{} found at {}", *it, it - v.begin());
}
```

The ranges form is shorter, checks its arguments with concepts, and takes a *projection*: `std::ranges::sort(people, {}, &Person::age)` sorts by a member.

## Searching and counting

| Algorithm | Returns |
|---|---|
| `find(r, x)`, `find_if(r, pred)`, `find_if_not` | The first element equal to `x`, or for which `pred` is true; `end` if none |
| `count(r, x)`, `count_if(r, pred)` | How many |
| `all_of`, `any_of`, `none_of` | Whether `pred` holds for all, any, none |
| `contains(r, x)` | Whether `x` is present (ranges, C++23) |
| `search(r, sub)` | Where a sub-sequence starts |
| `adjacent_find(r)` | The first two equal neighbours |
| `mismatch(a, b)`, `equal(a, b)` | Where two ranges first differ; whether they are equal |
| `min_element`, `max_element`, `minmax_element` | The smallest, largest, both |
| `std::min(a, b)`, `std::max`, `std::clamp(x, lo, hi)` | Of values |

## Sorting and sorted ranges

| Algorithm | Does |
|---|---|
| `sort(r)`, `sort(r, cmp)` | Sorts, by `<` or by `cmp` |
| `stable_sort` | Sorts, keeping equal elements in their order |
| `partial_sort(r, mid)` | Places the smallest elements, sorted, before `mid` |
| `nth_element(r, nth)` | Places the element that belongs at `nth` there, with smaller elements before and larger after |
| `is_sorted(r)` | Whether it is sorted |
| `binary_search(r, x)` | Whether a sorted range holds `x` |
| `lower_bound(r, x)`, `upper_bound`, `equal_range` | Where `x` is, or would go, in a sorted range |
| `merge(a, b, out)` | Merges two sorted ranges |
| `unique(r)` | Removes neighbours that are equal (after a sort, every repeat): returns the new end, to `erase` from |

## Changing ranges

| Algorithm | Does |
|---|---|
| `copy(r, out)`, `copy_if(r, out, pred)`, `copy_n` | Copies |
| `move(r, out)` | Moves the elements |
| `fill(r, x)`, `fill_n` | Sets every element |
| `generate(r, f)` | Sets each to `f()` |
| `transform(r, out, f)` | Writes `f(x)` for each `x` |
| `replace(r, a, b)`, `replace_if` | Replaces |
| `remove(r, x)`, `remove_if(r, pred)` | Moves the elements to keep to the front, and returns the new end; then `erase` the rest. `std::erase(v, x)` and `std::erase_if(v, pred)` do both |
| `reverse(r)`, `rotate(r, mid)` | Reverses; rotates so that `mid` comes first |
| `shuffle(r, gen)` | Shuffles, with a generator from `<random>` |
| `swap(a, b)`, `iter_swap` | Swaps |

An algorithm that writes to `out` writes as many elements as it produces, and does not make room for them. Give it a container with enough room, or `std::back_inserter(v)`, which appends.

## Numbers

`<numeric>` provides these:

| Algorithm | Returns |
|---|---|
| `accumulate(first, last, init)`, `reduce` | The sum, or another fold with an operation |
| `ranges::fold_left(r, init, op)` | A fold, ranges form (C++23) |
| `inner_product(a, b, init)` | The sum of products |
| `partial_sum`, `inclusive_scan`, `exclusive_scan` | Running totals |
| `adjacent_difference` | Differences of neighbours |
| `iota(first, last, start)` | `start`, `start + 1`, ... |
| `std::gcd(a, b)`, `std::lcm(a, b)` | Greatest common divisor, least common multiple |

```cpp
#include <numeric>
#include <print>
#include <vector>

int main()
{
    std::vector<int> v(10);
    std::iota(v.begin(), v.end(), 1);           // 1 to 10
    std::println("sum {}, product {}", std::accumulate(v.begin(), v.end(), 0),
                 std::accumulate(v.begin(), v.end(), 1L, [](long a, int b) { return a * b; }));
}
```

## Views

A *view* is a lazy range. It does no work until it is traversed, and it copies nothing. Views are joined with `|`:

```cpp
#include <map>
#include <print>
#include <ranges>
#include <string>
#include <vector>

int main()
{
    std::vector<int> v{1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    auto even_squares = v | std::views::filter([](int x) { return x % 2 == 0; })
                          | std::views::transform([](int x) { return x * x; });
    std::println("{}", even_squares);           // [4, 16, 36, 64, 100]

    for (auto [i, x] : std::views::zip(std::views::iota(0), v | std::views::take(3)))
        std::println("{}: {}", i, x);       // an index beside each element

    std::vector<std::string> teas{"Green", "Black"};
    std::vector<int> mins{3, 4};
    for (auto [t, m] : std::views::zip(teas, mins)) std::println("{} {}", t, m);

    auto squares = std::views::iota(1, 6) | std::views::transform([](int x) { return x * x; })
                 | std::ranges::to<std::vector>();
    std::map<std::string, int> brew{{"Green", 3}, {"Black", 4}};
    std::println("{} {}", squares, brew | std::views::keys);
}
```

| View | Produces |
|---|---|
| `views::filter(pred)` | The elements for which `pred` is true |
| `views::transform(f)` | `f(x)` for each |
| `views::take(n)`, `views::drop(n)` | The first `n`; all but the first `n` |
| `views::take_while(pred)`, `views::drop_while(pred)` | While `pred` holds; from where it stops holding |
| `views::reverse` | Backwards |
| `views::iota(a, b)`, `views::iota(a)` | `a` to `b - 1`; `a` upwards for ever |
| `views::keys`, `views::values`, `views::elements<n>` | The parts of pairs and tuples |
| `views::split(delim)`, `views::join`, `views::join_with(delim)` | Splitting and joining |
| `views::zip(a, b, ...)` | Tuples of the elements of several ranges side by side (C++23). `views::zip(views::iota(0), r)` numbers a range's elements |
| `views::adjacent<n>` | Tuples of `n` neighbours (C++23) |
| `views::chunk_by(pred)` | Runs of neighbours for which `pred` holds (C++23) |
| `views::repeat(x)`, `views::repeat(x, n)` | `x` for ever, or `n` times (C++23) |
| `views::as_rvalue` | The elements as rvalues, to be moved from (C++23) |
| `ranges::to<C>()` | Collects a view into a container (C++23) |

libc++ 22 does not yet have C++23's `views::enumerate`, `views::chunk`, `views::slide`, `views::stride`, `views::cartesian_product` or `views::as_const`.

A view of a container refers to it, and must not outlive it.

## See also

- [C++ containers](08-cpp-containers.md)
- [C++ utilities](10-cpp-utilities.md#function-objects)
