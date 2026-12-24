# C++ classes

A class is a structure with functions. Its *members* are data and the functions that work on the data, and it controls who may access them. Classes give C++ its two great strengths over C: an object that manages its own resources, and types that behave like the language's own. This chapter describes classes, members and access, constructors and destructors, RAII, copying and moving, operators, inheritance and virtual functions.

## A class

```cpp
#include <cstdio>
#include <string>

class Timer {
public:
    explicit Timer(std::string tea, int minutes) : tea_(std::move(tea)), left_(minutes * 60) {}

    bool tick()                         // a second passes; true when it is done
    {
        if (left_ > 0) --left_;
        return left_ == 0;
    }
    int left() const { return left_; }  // const: it does not change the object
    const std::string &tea() const { return tea_; }

private:
    std::string tea_;
    int left_;
};

int main()
{
    Timer t("Green", 3);
    while (!t.tick()) {}
    std::printf("%s is ready, %d left\n", t.tea().c_str(), t.left());
}
```

- `public:` members may be used by anyone, but `private:` members only by the class's own functions. `class` starts private and `struct` starts public, but otherwise they are the same.
- A member function is called on an object, `t.tick()`, and refers to its members by name. Inside it, `this` points at the object.
- A member function marked `const` promises not to change the object, and is the only kind that can be called on a `const` object or through a `const` reference.
- Ending a member's name in `_` is a common convention, which distinguishes members from parameters.

A member function may be defined inside the class, as here, or declared there and defined outside, in a source file: `bool Timer::tick() { ... }`.

## Constructors

A *constructor* has the class's name and no return type, and prepares the object for use. Its *initialiser list*, after `:`, gives each member its initial value, in the order the members are declared. A member may also have a default value where it is declared: `int count_ = 0;`.

```cpp
#include <string>

struct Point {
    int x = 0, y = 0;
    Point() = default;                  // Point p;      x and y are 0
    Point(int x, int y) : x(x), y(y) {} // Point p(3, 4), or Point p{3, 4}
};
```

A constructor that can be called with one argument is also a silent conversion from that argument's type, so mark it `explicit` unless the conversion is wanted.

Objects may be initialised with braces, `Point p{3, 4};`, which does not narrow (`int x{2.5}` is an error) and works for every type, or with brackets. A structure with no constructors may be initialised member by member, `Point p{.x = 3, .y = 4};`.

## Destructors and RAII

A *destructor*, `~Name()`, runs when an object ends: when it goes out of scope, when its owner ends, or when it is deleted. It releases what the object holds. Together with the constructor, which acquires the resource, this is called RAII, "resource acquisition is initialisation". A resource is held by an object and released by its destructor, however the scope is left: by `return`, `break` or an exception.

```cpp
#include <cstdio>
#include <stdexcept>
#include <string>

class File {
public:
    File(const std::string &path, const char *mode) : f_(std::fopen(path.c_str(), mode))
    {
        if (!f_) throw std::runtime_error("cannot open " + path);
    }
    ~File() { if (f_) std::fclose(f_); }
    File(const File &) = delete;                // one owner: no copies
    File &operator=(const File &) = delete;
    std::FILE *get() const { return f_; }

private:
    std::FILE *f_;
};

void save(const std::string &path, const std::string &text)
{
    File f(path, "w");
    std::fputs(text.c_str(), f.get());
}                                               // the file is closed here, whatever happens
```

The standard library is built this way: `std::string`, `std::vector`, `std::unique_ptr`, `std::fstream`, `std::lock_guard`. A program that keeps its resources in such objects has no `free`, `fclose` or unlock to forget. The `cpp-gamepane` template's `Canvas` maps the game pane's memory in its constructor and unmaps it in its destructor.

## Copying and moving

An object is copied when it is initialised from another, passed by value or assigned. The compiler writes the copy for a class by copying each member, which is right when every member manages itself. A class that holds a resource directly, as `File` does, must define what a copy does, or forbid it with `= delete`.

*Moving* takes an object's contents rather than copying them, leaving the source empty but valid. It happens when the source is a temporary, or is marked with `std::move`:

```cpp
#include <string>
#include <utility>
#include <vector>

std::vector<std::string> make_list()
{
    std::vector<std::string> v;
    std::string line = "a long line of text";
    v.push_back(std::move(line));       // line's characters are moved into v; line is now empty
    return v;                           // returned without a copy
}
```

### The rule of zero, and of five

A class has five special members besides its constructors: the destructor, the copy constructor, copy assignment, the move constructor and move assignment.

- **The rule of zero.** Build classes from members that manage themselves (strings, containers, smart pointers), and declare none of the five, because the versions the compiler writes are correct.
- **The rule of five.** A class that manages a resource directly declares all five, or deletes those it does not support.

```cpp
class Buffer {
public:
    explicit Buffer(std::size_t n) : data_(new char[n]), size_(n) {}
    ~Buffer() { delete[] data_; }
    Buffer(const Buffer &) = delete;
    Buffer &operator=(const Buffer &) = delete;
    Buffer(Buffer &&o) noexcept : data_(o.data_), size_(o.size_) { o.data_ = nullptr, o.size_ = 0; }
    Buffer &operator=(Buffer &&o) noexcept
    {
        if (this != &o) {
            delete[] data_;
            data_ = o.data_, size_ = o.size_;
            o.data_ = nullptr, o.size_ = 0;
        }
        return *this;
    }

private:
    char *data_;
    std::size_t size_;
};
```

In practice `std::vector<char>` or `std::unique_ptr<char[]>` would do all this, by the rule of zero.

## Operators

A class may define what operators mean for its objects:

```cpp
#include <compare>

struct Vec {
    double x = 0, y = 0;
    Vec operator+(const Vec &o) const { return {x + o.x, y + o.y}; }
    Vec operator*(double k) const { return {x * k, y * k}; }
    Vec &operator+=(const Vec &o) { x += o.x, y += o.y; return *this; }
    auto operator<=>(const Vec &) const = default;     // ==, !=, <, <=, >, >= member by member
};
```

Give an operator only the meaning a reader expects. `operator()` makes objects callable, `operator[]` indexable, `operator<<` with a stream printable, and `operator bool` usable as a condition (mark it `explicit`).

## static members

A `static` data member is one variable for the whole class, not one for each object. A `static` member function has no `this`, and is called as `Timer::count()`. Declare a static data member `inline` to define it in the class: `inline static int made = 0;`.

## Inheritance

A class may be derived from another, and has the base's members as well as its own:

```cpp
#include <cmath>
#include <cstdio>
#include <memory>
#include <vector>

struct Shape {
    virtual ~Shape() = default;
    virtual double area() const = 0;            // pure: every shape must say
    virtual const char *name() const { return "shape"; }
};

struct Circle : Shape {
    double r;
    explicit Circle(double r) : r(r) {}
    double area() const override { return 3.14159265 * r * r; }
    const char *name() const override { return "circle"; }
};

struct Square : Shape {
    double side;
    explicit Square(double s) : side(s) {}
    double area() const override { return side * side; }
};

int main()
{
    std::vector<std::unique_ptr<Shape>> shapes;
    shapes.push_back(std::make_unique<Circle>(1.0));
    shapes.push_back(std::make_unique<Square>(2.0));
    for (const auto &s : shapes)
        std::printf("%s: %.2f\n", s->name(), s->area());
}
```

- A `virtual` function is chosen by the object's own class when called through a pointer or reference to the base. `override` states that a function overrides another, and the compiler checks this. `final` stops further overriding.
- `= 0` makes a function *pure*: the base has no definition of it, and no object of the base class can be created.
- A class meant to be derived from has a `virtual` destructor, so that deleting a derived object through a base pointer runs the right destructor.
- `protected:` members are for the class and its derived classes. `struct D : B` derives publicly, but `class D : public B` must say so explicitly.

Inheritance is for "is a kind of". For "has a", make the other class a member.

## Run-time type information

`dynamic_cast<Circle *>(s)` returns a pointer to a `Circle` if `s` points at one, and a null pointer otherwise. `typeid(*s).name()` names its type. Both work on ROSLIN (RTTI is on); `-fno-rtti` turns them off to save a little space.

## friend

A `friend` declaration in a class lets another function or class access its private members. It is mostly used for operators written outside the class, such as `operator<<` for printing.

## See also

- [C++ for C programmers](10-cpp-for-c-programmers.md)
- [C++ templates and concepts](12-cpp-templates.md)
- [C++ utilities](../library/10-cpp-utilities.md#smart-pointers)
