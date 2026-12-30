# riscos.swi

`riscos.swi` calls any SWI by number or by name, and handles the memory that SWIs read and write: registers, blocks, words, bytes and strings. Every other hand-written module of the riscos package is built on it. A program uses it directly for a SWI that the package has no function for.

On ROSLIN this module is ROSLIN's own, `apps/mojo/riscos/swi.mojo`, in place of BOX's. It has the same names and meanings, for a program that is a 64-bit Linux process. The differences from BOX are listed at the [end of this chapter](#differences-from-box).

```mojo
from riscos.swi import Regs, swi


def main() raises:
    var r = Regs()
    swi(0x42, r)                    # OS_ReadMonotonicTime
    print("running for", r[0] // 100, "seconds")
```

## Names

`riscos.swi` defines three names for pointer types:

| Name | Is | Use |
|---|---|---|
| `Ptr` | `UnsafePointer[UInt8, MutUntrackedOrigin]` | A byte pointer: the package's way of naming an address |
| `WordPtr` | `UnsafePointer[Int32, MutUntrackedOrigin]` | A pointer to 32-bit words |
| `RegPtr` | `UnsafePointer[Int, MutUntrackedOrigin]` | A pointer to registers, 64 bits each on ROSLIN |

Most functions take and return addresses as `Int`, which can hold 0, whereas a `Ptr` cannot be null.

## Memory and strings

### alloc

```
alloc(size: Int) -> Ptr
```

Claims `size` bytes from the heap, zeroed and aligned to 16 bytes. On ROSLIN this is `posix_memalign` in `mojo_os.c`, and the memory is below 2 GB. The memory belongs to the program until it calls `free`. A size of 0 or less claims 1 byte.

```mojo
from riscos.swi import alloc, free, addr, poke, peek


def main():
    var p = alloc(16)
    poke(addr(p), 0x12345678)
    print(hex(peek(addr(p))))
    free(p)
```

See also: [free](#free), [Buffer](#buffer).

### free

```
free(p: Ptr) -> None
```

Releases a block that `alloc` claimed.

See also: [alloc](#alloc), [addr](#addr).

### addr

```
addr(p: Ptr) -> Int
```

The address of a pointer, as a register holds it.

See also: [free](#free), [ptr](#ptr).

### ptr

```
ptr(address: Int) -> Ptr
```

A byte pointer to an address. The address must not be 0.

See also: [addr](#addr), [words](#words).

### words

```
words(address: Int) -> WordPtr
```

A pointer to 32-bit words at an address, so that `words(a)[i]` reads or writes word `i`.

See also: [ptr](#ptr), [peek](#peek).

### peek

```
peek(address: Int) -> Int
```

The 32-bit word at an address, signed: BBC BASIC's `!address`.

See also: [words](#words), [poke](#poke).

### poke

```
poke(address: Int, value: Int) -> None
```

Writes the low 32 bits of `value` as a word at an address: BASIC's `!address = value`.

See also: [peek](#peek), [peek_byte](#peek_byte).

### peek_byte

```
peek_byte(address: Int) -> Int
```

The byte at an address, 0 to 255: BASIC's `?address`.

See also: [poke](#poke), [poke_byte](#poke_byte).

### poke_byte

```
poke_byte(address: Int, value: Int) -> None
```

Writes the low 8 bits of `value` at an address: BASIC's `?address = value`.

See also: [peek_byte](#peek_byte), [put_string](#put_string).

### put_string

```
put_string(address: Int, s: String) -> None
```

Writes a string's bytes at an address, then a zero byte: BASIC's `$address = s`. The memory must have room for the string's `byte_length()` plus one.

See also: [poke_byte](#poke_byte), [get_string](#get_string).

### get_string

```
get_string(address: Int, limit: Int = 4096) -> String
```

The string at an address, up to the first control character (a byte below 32) or `limit` bytes, whichever comes first: BASIC's `$address`. RISC OS ends strings with any control character, usually 0, 10 or 13, and this follows that rule. An address of 0 returns `""`.

See also: [put_string](#put_string), [string_at](#string_at).

### string_at

```
string_at(address: Int, length: Int) -> String
```

The `length` bytes at an address as a string, including control characters.

See also: [get_string](#get_string), [copy_string](#copy_string).

### copy_string

```
copy_string(s: String) -> Ptr
```

A copy of a string in memory from `alloc`, with a zero byte after it, ready to pass to a SWI. The caller must `free` the copy. [`Regs.set_string`](#regsset_string) does this and frees the copy itself.

```mojo
from riscos.swi import copy_string, get_string, string_at, free, addr


def main():
    var p = copy_string("Hello\rWorld")
    print(get_string(addr(p)))            # Hello: stops at the CR
    print(string_at(addr(p), 11).byte_length())
    free(p)
```

See also: [string_at](#string_at).

## Regs

### Regs

```
Regs()
Regs(r0, r1, ...)
```

The registers R0 to R9 for a SWI's input and output. On ROSLIN each register is 64 bits, an `Int`, so a whole pointer fits in one. `Regs()` creates ten registers, all 0. `Regs(a, b, c)` sets R0, R1 and R2 from its arguments and the rest to 0. Values beyond the tenth are ignored.

A `Regs` holds its registers in memory from `alloc`, and frees them when it is destroyed, together with the copies of any strings given to `set_string`.

```mojo
from riscos.swi import Regs, swi


def main() raises:
    var r = Regs(-1, 11)            # R0 = -1 (this mode), R1 = 11 (XWindLimit)
    swi(0x35, r)                    # OS_ReadModeVariable
    print("screen width", r[2] + 1, "pixels")
```

#### `Regs.__getitem__`

```
r[i] -> Int
```

Register `i`: a 32-bit value, signed, or a pointer.

See also: [`Regs.__setitem__`](#regs__setitem__).

#### `Regs.__setitem__`

```
r[i] = value
```

Sets register `i`.

See also: [`Regs.__getitem__`](#regs__getitem__), [Regs.unsigned](#regsunsigned).

#### Regs.unsigned

```
r.unsigned(i: Int) -> Int
```

Register `i` as an unsigned 32-bit value. A value from -&80000000 to -1 is read as &80000000 to &FFFFFFFF, and any other value is returned unchanged. Use it for a register that holds a size or a count that may exceed 2 GB.

See also: [`Regs.__setitem__`](#regs__setitem__), [Regs.set_string](#regsset_string).

#### Regs.set_string

```
r.set_string(i: Int, s: String) -> None
```

Points register `i` at a copy of `s` with a zero after it. The copy lasts as long as the `Regs`, so it still exists when the SWI uses it.

See also: [Regs.unsigned](#regsunsigned), [Regs.string](#regsstring).

#### Regs.string

```
r.string(i: Int) -> String
```

The control-terminated string that register `i` points at.

See also: [Regs.set_string](#regsset_string), [Regs.block](#regsblock).

#### Regs.block

```
r.block() -> RegPtr
```

A pointer to the ten registers themselves, R0 first, as 64-bit `Int`s.

See also: [Regs.string](#regsstring).

## Buffer

### Buffer

```
Buffer(size: Int)
```

A block of `size` bytes, zeroed, for a SWI to fill or to read. Use `addr()` to pass its address in a register. Four more bytes than requested are claimed, so that a zero can always follow a string at its end.

A Buffer's memory is not freed as soon as the Buffer is destroyed. A value's life in Mojo ends at its last use, and a Buffer's last use is often `addr()`, before the SWI that writes into it is called. Therefore, when a Buffer is destroyed, its memory joins a ring of 32 (`rmj_free_later` in `mojo_os.c`), and is freed when 32 more Buffers have been destroyed.

```mojo
from riscos.swi import Buffer, Regs, swi_x


def main():
    var buf = Buffer(64)
    var r = Regs(0x42, buf.addr(), 64)       # OS_SWINumberToString
    if swi_x(0x38, r) == 0:
        print(buf.string())                  # OS_ReadMonotonicTime
```

#### Buffer.addr

```
b.addr() -> Int
```

The buffer's address, for a register.

See also: [Buffer.string](#bufferstring).

#### Buffer.string

```
b.string(offset: Int = 0) -> String
```

The control-terminated string at an offset in the buffer, which stops at the buffer's end.

See also: [Buffer.addr](#bufferaddr), [Buffer.set_string](#bufferset_string).

#### Buffer.set_string

```
b.set_string(offset: Int, s: String) -> None
```

Writes a string at an offset, with a zero after it.

See also: [Buffer.string](#bufferstring), [Buffer.word](#bufferword).

#### Buffer.word

```
b.word(offset: Int) -> Int
```

The 32-bit word at a byte offset, signed: BASIC's `buf%!offset`. The offset should be a multiple of 4.

See also: [Buffer.set_string](#bufferset_string), [Buffer.set_word](#bufferset_word).

#### Buffer.set_word

```
b.set_word(offset: Int, value: Int) -> None
```

Writes a word at a byte offset: `buf%!offset = value`.

See also: [Buffer.word](#bufferword), [Buffer.byte](#bufferbyte).

#### Buffer.byte

```
b.byte(offset: Int) -> Int
```

The byte at an offset: `buf%?offset`.

See also: [Buffer.set_word](#bufferset_word), [Buffer.set_byte](#bufferset_byte).

#### Buffer.set_byte

```
b.set_byte(offset: Int, value: Int) -> None
```

Writes a byte at an offset: `buf%?offset = value`.

See also: [Buffer.byte](#bufferbyte).

## Calling SWIs

### swi

```
swi(number: Int, mut regs: Regs) raises -> None
```

Calls a SWI by number with R0 to R9 from `regs`, and stores the registers it returns in `regs`. If the SWI returns an error, a Mojo `Error` is raised with the RISC OS error's text. The X bit (&20000) may be set in the number or not, because ROSLIN clears it.

| Argument | Meaning |
|---|---|
| `number` | The SWI's number |
| `regs` | The registers, in and out |

Errors: the SWI's own, and `SWI &n is not known on ROSLIN` (number &1E6) for a SWI that ROSLIN does not provide. See [SWIs on ROSLIN](12-swis-on-roslin.md).

See also: [swi_x](#swi_x), [call](#call).

### swi_x

```
swi_x(number: Int, mut regs: Regs) -> Int
```

Calls a SWI as `swi` does, but returns the address of the RISC OS error block if there was an error, or 0. Nothing is raised. Use it where an error is expected or does not matter. The error's text is `get_string(e + 4)`.

```mojo
from riscos.swi import Regs, swi_x, get_string


def main():
    var r = Regs()
    r.set_string(1, "NoSuchSWI")
    var e = swi_x(0x39, r)                   # OS_SWINumberFromString
    if e != 0:
        print("error:", get_string(e + 4))   # SWI name not known
```

See also: [swi](#swi), [swi_fast](#swi_fast).

### swi_fast

```
swi_fast(number: Int, r0: Int = 0, r1: Int = 0, r2: Int = 0, r3: Int = 0, r4: Int = 0) -> Int
```

Calls a SWI with R0 to R4 given as arguments and no results wanted. It returns the error block's address, or 0. It creates no `Regs`, so it is the quickest call, and [riscos.vdu](05-vdu-graphics.md) draws with it.

```mojo
from riscos.swi import swi_fast


def main():
    _ = swi_fast(0x100 + 7)          # OS_WriteI + 7: the bell
```

See also: [swi_x](#swi_x), [call](#call).

### call

```
call(number: Int, *args: Int) raises -> Regs
call(name: String, *args: Int) raises -> Regs
```

Calls a SWI by number or by name, with R0 upwards from the arguments, and returns the registers after the call. Errors are raised as for `swi`. A name is looked up with OS_SWINumberFromString each time, so it must be one that [`number_of`](#number_of) knows.

```mojo
from riscos.swi import call


def main() raises:
    var r = call("OS_ReadMonotonicTime")
    print(r[0])
    var m = call(0x35, -1, 9)        # OS_ReadModeVariable: Log2BPP
    print(1 << m[2], "bits a pixel")
```

See also: [swi_fast](#swi_fast), [number_of](#number_of).

### number_of

```
number_of(name: String) raises -> Int
```

A SWI's number from its name (OS_SWINumberFromString). An `X` in front of the name gives the number with the X bit set. It knows the SWIs that `mojo_os.c` and `mojo_swis.c` answer, as [SWIs on ROSLIN](12-swis-on-roslin.md) marks them, and raises `SWI name not known` for any other name. Call the other SWIs by number.

See also: [call](#call), [name_of](#name_of).

### name_of

```
name_of(number: Int) -> String
```

A SWI's name from its number (OS_SWINumberToString), with `X` in front when the X bit is set. It knows the same SWIs as `number_of`, and returns `User` for any other number. The function returns `""` if the call fails.

```mojo
from riscos.swi import number_of, name_of


def main() raises:
    print(hex(number_of("Wimp_Poll")), name_of(0x400C7), name_of(0x20042))
```

See also: [number_of](#number_of).

## State after a call

### carry_set

```
carry_set() -> Bool
```

Whether the last SWI called through this module set the processor's C flag. Some SWIs report a result this way: OS_BGet sets C at the end of a file, and OS_ReadC sets it when Escape was pressed. On ROSLIN the flag is bit 1 of `rmj_swi_flags()`, which `mojo_os.c` keeps for each call. OS_ReadModeVariable sets it for a variable it does not know.

See also: [last_error_number](#last_error_number).

### last_error_number

```
last_error_number() -> Int
```

The number of the error that the last SWI called through this module returned, or 0 if it returned none.

See also: [carry_set](#carry_set), [generate_error](#generate_error).

### generate_error

```
generate_error(message: String, number: Int = 0) raises -> None
```

Raises a Mojo `Error` with the given text, and records `number` for `last_error_number`. No SWI is called.

```mojo
from riscos.swi import Regs, swi, last_error_number


def main():
    var r = Regs(0x4D2C0)
    try:
        swi(0x4D2C0, r)
    except e:
        print(e, "number", hex(last_error_number()))
```

See also: [last_error_number](#last_error_number).

## Differences from BOX

The module keeps BOX's names and meanings. These things differ, because a ROSLIN program is a 64-bit Linux process:

- A register is 64 bits, an `Int`, so a pointer fits in one. `Regs.block()` returns the ten registers as `Int`s, not 32-bit words.
- `alloc` uses `posix_memalign`. The program is linked 32-bit clean, so its heap is below 2 GB, as is every address in the program.
- The SWIs are those that ROSLIN's `mojo_os.c` and `mojo_swis.c` answer, and those of the RISC OS C libraries linked into the program. Any other SWI returns the error `SWI &n is not known on ROSLIN`. See [SWIs on ROSLIN](12-swis-on-roslin.md).
- A word in a block (`Buffer.word`, `peek`) is still 32 bits, as RISC OS's are.
- After a call, a register whose value is from &80000000 to &FFFFFFFF is sign-extended, so it reads as a negative `Int`. Use [`Regs.unsigned`](#regsunsigned) for an unsigned reading.

## See also

- [The riscos package](01-the-riscos-package.md)
- [SWIs on ROSLIN](12-swis-on-roslin.md)
- [Memory and pointers](../library/05-memory-and-pointers.md)
