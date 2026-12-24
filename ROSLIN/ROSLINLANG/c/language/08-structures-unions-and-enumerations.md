# Structures, unions and enumerations

C's own types are built from its arithmetic types and pointers in three ways: a structure holds several members together, a union holds one of several at a time, and an enumeration names a set of integer constants. This chapter describes each, how a structure is laid out in memory, bit-fields, flexible array members, and how to lay out a structure to match a block that RISC OS or a file defines.

## Structures

```c
struct note {
    char text[200];
    int priority;
    struct note *next;                  /* a structure may point at its own kind */
};
```

`struct note` is the type's name, and its *tag* is `note`. A variable of this type is declared `struct note n;`, or, after `typedef struct note note;`, `note n;`. Members are accessed with `.` and, through a pointer, with `->`:

```c
#include <stdio.h>
#include <string.h>

struct note { char text[200]; int priority; struct note *next; };

int main(void)
{
    struct note first = {"Buy milk", 2, NULL};
    struct note second = {.text = "Ring home", .priority = 1, .next = &first};
    for (struct note *n = &second; n; n = n->next)
        printf("%d %s\n", n->priority, n->text);
    struct note copy = first;           /* structures are copied whole */
    strcpy(copy.text, "Buy bread");
    printf("%s, %s\n", first.text, copy.text);
    return 0;
}
```

Structures may be assigned, passed to functions and returned, all by copying. They cannot be compared with `==`, so compare their members instead.

A structure may be declared without its members, `struct window;`, so that pointers to it can be used while its contents stay private to one file. A library uses such an *incomplete* type to hide its data: the program holds a `struct window *` and calls the library's functions with it.

## Layout and padding

Members are laid out in the order they are declared, each at an offset that suits its alignment, so the compiler may insert unused *padding* bytes between them, and at the end to round the size up to the largest alignment:

```c
#include <stddef.h>
#include <stdio.h>

struct mixed {
    char tag;                           /* offset 0, then 7 bytes of padding */
    double value;                       /* offset 8 */
    int count;                          /* offset 16, then 4 bytes of padding */
};

int main(void)
{
    printf("size %zu, value at %zu, count at %zu\n",
           sizeof(struct mixed), offsetof(struct mixed, value), offsetof(struct mixed, count));
    return 0;
}
```

This prints `size 24, value at 8, count at 16`. Putting the members in order of size, largest first, wastes the least space. `offsetof` (from `stddef.h`) returns a member's offset.

### Matching a block that RISC OS defines

A RISC OS block, a file's header or a network message has a layout fixed outside the program. Declare it with fixed-width types (`int32_t`, `uint8_t`) in the block's order, so that the natural alignment gives the same offsets, and check its size when compiling:

```c
#include <stdint.h>

/* Wimp_GetWindowState's block: 36 bytes */
struct window_state {
    int32_t handle;
    int32_t vis[4];                     /* x0, y0, x1, y1 */
    int32_t scx, scy;
    int32_t behind;
    uint32_t flags;
};
_Static_assert(sizeof(struct window_state) == 36, "Wimp_GetWindowState's block");
```

Never make a pointer a member of such a structure, because on ROSLIN a pointer is 8 bytes, and the addresses in a RISC OS block are 4. Hold an address there as an `int32_t`, filled from a static object's address (see [Calling SWIs](../riscos/02-calling-swis.md#32-bit-words-in-blocks)).

A structure whose members must not be padded at all is declared `__attribute__((packed))`. Its members may then be misaligned, which is slower, and their addresses must not be taken as ordinary pointers.

## Bit-fields

A member may be given a width in bits, so that several small values share a word:

```c
struct icon_style {
    unsigned text : 1;
    unsigned sprite : 1;
    unsigned border : 1;
    unsigned centred : 1;
    unsigned colour : 4;
};
```

The compiler chooses the order of bit-fields within a word (on ROSLIN, from the lowest bit up), so to match a flags word that RISC OS defines, use an integer and masks (`flags & (1u << 3)`) rather than bit-fields.

## Flexible array members

A structure's last member may be an array with no size, whose length is chosen when the structure is allocated:

```c
#include <stdlib.h>
#include <string.h>

struct message {
    size_t length;
    char text[];                        /* as long as is allocated */
};

struct message *message_new(const char *s)
{
    size_t n = strlen(s);
    struct message *m = malloc(sizeof *m + n + 1);
    if (!m) return NULL;
    m->length = n;
    memcpy(m->text, s, n + 1);
    return m;
}
```

## Unions

A union's members share one place in memory, so it holds one of them at a time, and is as large as its largest member. A union is usually paired with a member that records which is held:

```c
#include <stdint.h>

enum kind { K_NUMBER, K_TEXT };

struct value {
    enum kind kind;
    union {
        double number;
        char text[32];
    } u;
};
```

Writing one member of a union and reading another reinterprets the bytes. C allows this, and it is the defined way to read a `float`'s bits as a `uint32_t` (C++ does not allow it, so use `memcpy` or `std::bit_cast` there). ROSLIN's `wimp_event` holds the details of each kind of event in a union, `e.u`, chosen by `e.reason`.

## Enumerations

```c
enum colour { RED, GREEN, BLUE };                        /* 0, 1, 2 */
enum reason { R_NULL = 0, R_REDRAW = 1, R_MESSAGE = 17, R_RECORDED };   /* R_RECORDED is 18 */
enum { CELL = 96, SIZE = 8 * CELL };                     /* constants with no type name */
```

An enumeration names integer constants. Each is one more than the one before, unless it is given a value. In C the constants are `int`s, and an `enum` variable can hold any integer. In C++ an `enum` is a distinct type, and `enum class` keeps its names inside it (`Colour::Red`) and does not convert to an integer without a cast. The compiler warns when a `switch` over an enumeration omits a value.

## Anonymous members

A structure or union inside a structure may have no name, and its members are then accessed as if they were the outer structure's (C11):

```c
struct shape {
    int kind;
    union {
        struct { int w, h; };           /* a rectangle */
        int r;                          /* a circle */
    };
};
/* struct shape s; s.w = 10; s.r = 5; */
```

## See also

- [Declarations and storage](03-declarations-and-storage.md#initialisers)
- [Pointers, arrays and memory](07-pointers-arrays-and-memory.md)
- [C++ classes](11-cpp-classes.md), which are structures with functions
