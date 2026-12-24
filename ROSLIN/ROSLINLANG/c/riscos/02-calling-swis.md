# Calling SWIs

A SWI is a call of RISC OS. It has a name and a number, takes up to ten registers, R0 to R9, and returns registers or an error. A C program on RISC OS calls SWIs through its C library's `_swix()` and `_swi()`. A C or C++ program on ROSLIN calls them the same way, through `swis.h` and `kernel.h`, and libriscos's SWI layer answers them inside the program. This chapter describes the calls, the masks that specify which registers are passed and returned, errors, and the one rule that differs from RISC OS, which is that an address in a block must fit in 32 bits.

## The headers

```c
#include "kernel.h"     /* _kernel_oserror, _kernel_swi */
#include "swis.h"       /* _swix, _swi, the masks, the SWI numbers */
```

Both are in `/roslin/sdk/roslin/include/riscosc`, which `*CC`, `*C++` and `!Code` put on the include path. A program that includes either is a desktop program, linked with `libroslin.a`, which contains the SWI layer.

## _swix

```c
_kernel_oserror *_swix(int swi_no, unsigned int mask, ...);
```

`_swix` calls the SWI `swi_no`. The mask specifies which registers are passed and which are returned. The arguments that follow are the input registers' values, in register order, then a pointer for each output register, in register order. It returns `NULL` on success, or a pointer to the error.

```c
#include <stdio.h>

#include "kernel.h"
#include "swis.h"

int main(void)
{
    unsigned now;
    _kernel_oserror *e = _swix(OS_ReadMonotonicTime, _OUT(0), &now);
    if (e) {
        fprintf(stderr, "%s (&%X)\n", e->errmess, (unsigned)e->errnum);
        return 1;
    }
    printf("%u centiseconds since the machine started\n", now);

    int length = 0, type = 0;
    e = _swix(OS_File, _INR(0, 1) | _OUT(4) | _OUT(6), 23, "/roslin/sdk/README", &length, &type);
    if (e) fprintf(stderr, "%s\n", e->errmess);
    else printf("README: %d bytes, type &%03X\n", length, (unsigned)type);
    return 0;
}
```

The second call is OS_File 23, which reads a file's catalogue information. R0 is 23 and R1 is the name, and R4 returns the length and R6 the type.

### The mask

| Macro | Meaning |
|---|---|
| `_IN(i)` | Register Ri is an input, taken from the next argument |
| `_INR(i, j)` | Registers Ri to Rj are inputs |
| `_OUT(i)` | Register Ri is an output, written through the next pointer argument |
| `_OUTR(i, j)` | Registers Ri to Rj are outputs |
| `_OUT(_FLAGS)` | The flags are an output: an `int`, which is `_C` if the SWI set the carry and 0 otherwise |
| `_RETURN(i)` | For `_swi`: the register it returns |
| `_RETURN(_FLAGS)` | For `_swi`: return the flags |
| `_BLOCK(i)` | Not supported on ROSLIN |

The masks are joined with `|`. Inputs come first in the argument list, in register order, then the outputs, in register order, whatever order the macros are written in. A `NULL` output pointer is skipped.

The flag bits are `_N`, `_Z`, `_C` and `_V`, the ARM's bits 31 to 28. On ROSLIN only `_C` is ever set.

### Registers are typed

On RISC OS a register is 32 bits, and a pointer is a number. On ROSLIN a program is 64-bit, and each SWI has a *signature* that says, for each register, whether it is an integer or a pointer. An input that is a pointer is passed whole, and an integer is passed as an `int`. An output that is a pointer is written as a `void *` through its argument, and any other output as an `int`. An output argument must therefore point at a variable of the right size, an `int` for a number or a pointer variable for an address:

```c
#include "kernel.h"
#include "swis.h"

static const char *read_name(int handle)
{
    const char *name = 0;
    int unused;
    _swix(Declaritive_Get, _INR(0, 2) | _OUTR(0, 1), handle, "", "title", &name, &unused);
    return name;
}
```

## _swi

```c
int _swi(int swi_no, unsigned int mask, ...);
```

`_swi` is `_swix` without the error. It returns the register that `_RETURN(i)` names (R0 if none). If the SWI fails, the error is passed to the program's error handler, which reports it in an error box, and the program ends, as with RISC OS's C library. Use `_swix` unless a failure should end the program.

## SWI numbers

`swis.h` defines the numbers of the SWIs ROSLIN answers that programs use most: `OS_WriteC`, `OS_Write0`, `OS_NewLine`, `OS_Plot`, `OS_File`, `OS_GBPB`, `OS_Find`, `OS_FSControl`, `OS_ReadMonotonicTime`, `ColourTrans_SetGCOL`, the Wimp's (`Wimp_Initialise` to `Wimp_ReportError`), Declaritive's, Hourglass's, and the network's (`Socket_`, `Resolver_`, `URL_`, `HTTP_`, `AcornSSL_`). `XOS_Bit` is &20000.

A SWI that `swis.h` does not name is called by its number, defined by the program as RISC OS's manuals give it:

```c
#define OS_Byte 0x06
#define OS_Word 0x07
```

or found by its name when the program runs:

```c
#include "swis.h"

int swi_by_name(const char *name)
{
    return swix_number(name);           /* -1 if ROSLIN has no SWI of that name */
}
```

The SWIs manual in `!Manuals` has a page for every SWI ROSLIN answers, with its number, its registers, and whether it is answered whole or in part.

## Errors

```c
typedef struct _kernel_oserror {
    int errnum;
    char errmess[252];
} _kernel_oserror;
```

An error is a RISC OS error number and message. The block that `_swix` returns belongs to the SWI layer and is valid until the next SWI, so copy what is needed. `_kernel_last_oserror()` returns the last error.

A desktop program shows an error to the user with Wimp_ReportError:

```c
#include "kernel.h"
#include "swis.h"

/* Shows a SWI's error in an error box with OK. */
void report(const _kernel_oserror *e)
{
    _swix(Wimp_ReportError, _INR(0, 2), e, 1, "Tea");
}
```

A SWI that ROSLIN does not know fails with `SWI &<number> not known` (&1E6), as RISC OS answers a SWI whose module is not loaded. A SWI that ROSLIN answers in part fails, for the part it does not do, with an error that reads `... is not on ROSLIN`. Both are recorded in the program's SWI log. See [debugging](../guide/06-debugging.md#the-log-of-missing-swis).

## 32-bit words in blocks

Many SWIs take a *block*, which is an area of memory laid out as 32-bit words, such as a window definition for Wimp_CreateWindow or the 256 bytes that Wimp_Poll fills. On ROSLIN a block keeps RISC OS's layout, word for word, so its words are 32 bits whatever the program's pointers are. When a block holds an address (a window's indirected title, a menu's submenu, an icon's text), the address is written into a 32-bit word, and must fit there.

A static program's code and static data are loaded low, well below 4 GB. Its stack and the memory that `malloc` returns are not. Therefore:

- declare a block, and everything a block points at, `static`, or at file scope;
- never put the address of a local variable, or of memory from `malloc`, into a block.

The C samples `Reversi` and `Meteors` follow this rule, and check each address they store in a block:

```c
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* An address as a block's word: it must be below 2 GB */
static int32_t low(const void *p)
{
    uintptr_t a = (uintptr_t)p;
    if (a >> 31) {
        fprintf(stderr, "a block's address is above 2 GB (%p)\n", p);
        exit(1);
    }
    return (int32_t)a;
}
```

A block's other words are plain numbers and need no special care. A pointer passed in a register, such as the block's own address in R1, is passed whole and may be anywhere.

Declaritive and `riscos_wimp.h` have no such rule: their calls take C structures and pointers. RISC_OSLib's programs avoid it differently, by running with every address below 2 GB. See [RISC_OSLib](09-risc-oslib.md).

### Declaring a block

Lay a block out as a structure of fixed-width integers, so that its size and offsets are RISC OS's:

```c
#include <stdint.h>

#include "kernel.h"
#include "swis.h"

/* Wimp_CreateIcon's block, for an icon on the icon bar */
static struct {
    int32_t window;                     /* -1: the right of the icon bar */
    int32_t box[4];                     /* x0, y0, x1, y1 */
    uint32_t flags;
    char name[12];                      /* a sprite's name */
} bar = {-1, {0, 0, 68, 68}, 0x0000301Au, "!tea"};

int add_icon(void)
{
    int handle = 0;
    _swix(Wimp_CreateIcon, _IN(1) | _OUT(0), &bar, &handle);
    return handle;
}
```

A poll block is 256 bytes. Declare it as `static int32_t poll[64];` and read its words by index, which is the byte offset in RISC OS's manuals divided by four.

## _kernel_swi

```c
typedef struct { int r[10]; } _kernel_swi_regs;
_kernel_oserror *_kernel_swi(int no, _kernel_swi_regs *in, _kernel_swi_regs *out);
```

RISC OS's lower-level call takes the registers in an array of `int`s. A pointer does not fit in an `int` in a 64-bit program, so `_kernel_swi` can pass an address only in a program whose addresses are all below 2 GB, that is, one linked with `lowmem.o`, as RISC_OSLib's are. Elsewhere, use `_swix`, whose registers are typed.

`kernel.h` also has RISC OS's veneers over single SWIs: `_kernel_osbyte`, `_kernel_osword`, `_kernel_osfile`, `_kernel_osgbpb`, `_kernel_osfind`, `_kernel_osargs`, `_kernel_osbget`, `_kernel_osbput`, `_kernel_oscli` and `_kernel_getenv`, which reads a system variable.

## Output

`OS_WriteC`, `OS_Write0` and the other VDU SWIs write to the program's standard output, as VDU codes. In a task window this appears as text, and in `!GraphTask` it is drawn. A program that mixes `printf` and `OS_Write0` should call `fflush(stdout)` before each SWI, so that the two arrive in order.

## Threads

The SWI layer and the rest of libriscos expect one thread to call them. A program with several threads must call SWIs, and the Wimp, from one thread only.

## See also

- [A Wimp task on SWIs](06-a-wimp-task-on-swis.md)
- [How a program reaches RISC OS](01-how-a-program-reaches-riscos.md)
- [Debugging](../guide/06-debugging.md#tracing-swis)
