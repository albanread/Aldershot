# Memory and data space

Forth addresses are byte addresses, one cell wide. A program reads and writes memory through them: the data space that the Forth manages, blocks from `allocate` and any other memory that a SWI returns. Every address that belongs to the Forth, whether in data space, on its stacks or from `allocate`, and every execution token, is below 2 GB. It therefore fits a RISC OS register and a 32-bit field of a Wimp block, and can be passed to a SWI unchanged.

An address given to a fetch or a store must point to memory that the process owns. A bad address stops the running code with a fault, as [Errors and exceptions](../language/07-exceptions-and-errors.md#faults) describes.

## Fetch and store

### @ (fetch)

```forth
@ ( addr -- x )
```

Fetches the cell at `addr`.

```forth
variable v  42 v !  v @ .   \ prints 42
```

See also: [`!`](#-store), [`c@`](#c), [`2@`](#2).

### ! (store)

```forth
! ( x addr -- )
```

Stores `x` in the cell at `addr`.

```forth
variable x
42 x !  x @ .    \ prints 42
```

See also: [`@`](#-fetch), [`+!`](02-arithmetic.md#-plus-store).

### c@

```forth
c@ ( addr -- c )
```

Fetches the byte at `addr`, extended with zeros to a cell.

```forth
s" ABC" drop c@ .   \ prints 65
```

See also: [`c!`](#c-1), [`sb@`](#sb).

### c!

```forth
c! ( c addr -- )
```

Stores the low 8 bits of `c` at `addr`.

```forth
create buf 4 allot
65 buf c!  buf c@ emit    \ prints A
```

See also: [`c@`](#c).

### b@

```forth
b@ ( addr -- b )
```

Fetches the byte at `addr`, extended with zeros. It is the same as `c@`.

```forth
create buf 200 c,
buf b@ .    \ prints 200
```

See also: [`sb@`](#sb), [`b!`](#b-1).

### sb@

```forth
sb@ ( addr -- n )
```

Fetches the byte at `addr` as a signed number from -128 to 127.

```forth
create b 255 c,  b sb@ .   \ prints -1
```

See also: [`b@`](#b).

### b!

```forth
b! ( b addr -- )
```

Stores the low 8 bits of `b` at `addr`. It is the same as `c!`.

```forth
create buf 0 c,
300 buf b!  buf b@ .    \ prints 44
```

See also: [`b@`](#b).

### w@

```forth
w@ ( addr -- u )
```

Fetches the 16-bit value at `addr`, extended with zeros.

```forth
create buf 2 allot
$1234 buf w!  buf w@ hex . decimal    \ prints 1234
```

See also: [`sw@`](#sw), [`w!`](#w-1).

### sw@

```forth
sw@ ( addr -- n )
```

Fetches the 16-bit value at `addr` as a signed number.

```forth
create buf 2 allot
-2 buf w!  buf w@ .  buf sw@ .    \ prints 65534 -2
```

See also: [`w@`](#w).

### w!

```forth
w! ( u addr -- )
```

Stores the low 16 bits of `u` at `addr`.

```forth
create buf 2 allot
70000 buf w!  buf w@ .    \ prints 4464
```

See also: [`w@`](#w).

### L@

```forth
L@ ( addr -- u )
```

Fetches the 32-bit value at `addr`, extended with zeros. RISC OS structures are made of 32-bit words, so this is the word for reading them. A Forth address stored there with `L!` is read back intact.

```forth
create blk 8 allot  -1 blk L!  blk L@ .   \ prints 4294967295
```

See also: [`L!`](#l-1), [`32>s`](../riscos/01-swi-calls.md#32s).

### sl@

```forth
sl@ ( addr -- n )
```

Fetches the 32-bit value at `addr` as a signed number.

```forth
create buf 8 allot
-5 buf L!  buf L@ .  buf sl@ .    \ prints 4294967291 -5
```

See also: [`L@`](#l), [`sw@`](#sw), [`32>s`](../riscos/01-swi-calls.md#32s).

### L!

```forth
L! ( u addr -- )
```

Stores the low 32 bits of `u` at `addr`. The four bytes after them are not changed.

```forth
create buf 8 allot
-1 buf !  0 buf L!  buf L@ .  buf 4 + L@ .    \ prints 0 4294967295
```

See also: [`L@`](#l).

### q@

```forth
q@ ( addr -- x )
```

Fetches the 64-bit value at `addr`. A cell is 64 bits, so this is the same as `@`.

```forth
variable x  -1 x !
x q@ .    \ prints -1
```

See also: [`q!`](#q-1).

### q!

```forth
q! ( x addr -- )
```

Stores a 64-bit value at `addr`. It is the same as `!`.

```forth
variable x
123 x q!  x @ .    \ prints 123
```

See also: [`q@`](#q).

### 2@

```forth
2@ ( addr -- x1 x2 )
```

Fetches a pair of cells. `x2` is the cell at `addr` and `x1` is the cell after it.

```forth
2variable pair  3 4 pair 2!
pair 2@ . .    \ prints 4 3
```

See also: [`2!`](#2-1).

### 2!

```forth
2! ( x1 x2 addr -- )
```

Stores a pair of cells, with `x2` at `addr` and `x1` in the next cell. A double number stored with `2!` keeps its high cell at `addr`.

```forth
create pair 2 cells allot
1 2 pair 2!  pair 2@ . .   \ prints 2 1
```

See also: [`2@`](#2), [`d+!`](02-arithmetic.md#d-1).

### exchange

```forth
exchange ( addr1 addr2 -- )
```

Swaps the cells at two addresses.

```forth
variable a  variable b  1 a !  2 b !
a b exchange  a @ . b @ .    \ prints 2 1
```

See also: [`!`](#-store).

## Address arithmetic

### cells

```forth
cells ( n -- n*8 )
```

Returns the size of `n` cells in bytes. A cell is 8 bytes.

```forth
10 cells .   \ prints 80
```

See also: [`cell`](#cell), [`cell+`](#cell-1).

### cell

```forth
cell ( -- 8 )
```

The size of a cell in bytes, as a constant.

```forth
cell .    \ prints 8
```

See also: [`cells`](#cells).

### cell+

```forth
cell+ ( addr -- addr+8 )
```

Adds the size of one cell.

```forth
create two 2 cells allot
two cell+ two - .    \ prints 8
```

See also: [`cell-`](#cell-), [`cells+`](#cells-1).

### cell-

```forth
cell- ( addr -- addr-8 )
```

Subtracts the size of one cell.

```forth
create two 2 cells allot
two cell+ cell- two = .    \ prints -1
```

See also: [`cell+`](#cell-1).

### cells+

```forth
cells+ ( addr n -- addr' )
```

Adds `n` cells to an address. It is the same as `cells +`.

```forth
create table 10 cells allot
7 table 3 cells+ !   \ stores 7 in item 3
\ prints nothing
```

See also: [`+cells`](#cells-2), [`cells-`](#cells-).

### +cells

```forth
+cells ( n addr -- addr' )
```

Adds `n` cells to an address, with the operands in the opposite order to `cells+`.

```forth
create row 4 cells allot
3 row +cells row - .    \ prints 24
```

See also: [`cells+`](#cells-1).

### cells-

```forth
cells- ( addr n -- addr' )
```

Subtracts `n` cells from an address.

```forth
create row 4 cells allot
row 4 cells + 2 cells- row - .    \ prints 16
```

See also: [`cells+`](#cells-1).

### chars

```forth
chars ( n -- n )
```

Returns the size of `n` characters in bytes. A character is one byte, so `chars` changes nothing. It is kept for programs written for other Forths.

```forth
10 chars .    \ prints 10
```

See also: [`char+`](#char).

### char+

```forth
char+ ( addr -- addr+1 )
```

Adds the size of one character.

```forth
pad char+ pad - .    \ prints 1
```

See also: [`char-`](#char-).

### char-

```forth
char- ( addr -- addr-1 )
```

Subtracts the size of one character.

```forth
pad char- pad - .    \ prints -1
```

See also: [`char+`](#char).

### aligned

```forth
aligned ( addr -- a-addr )
```

Rounds an address up to the next multiple of 8.

```forth
13 aligned .   \ prints 16
```

See also: [`-aligned`](#-aligned), [`naligned`](#naligned).

### -aligned

```forth
-aligned ( addr -- a-addr )
```

Rounds an address down to a multiple of 8.

```forth
13 -aligned .  16 -aligned .    \ prints 8 16
```

See also: [`aligned`](#aligned).

### naligned

```forth
naligned ( addr n -- a-addr )
```

Rounds an address up to the next multiple of `n`, which must be a power of two.

```forth
13 4 naligned .   \ prints 16
```

See also: [`aligned`](#aligned).

### floats

```forth
floats ( n -- n*8 )
```

Returns the size of `n` floating-point numbers in bytes. A float takes one cell.

```forth
3 floats .    \ prints 24
```

See also: [`float+`](#float).

### float+

```forth
float+ ( addr -- addr+8 )
```

Adds the size of one floating-point number.

```forth
pad float+ pad - .    \ prints 8
```

See also: [`floats`](#floats).

### faligned

```forth
faligned ( addr -- a-addr )
```

Rounds an address up to the alignment of a float, which is 8 bytes. It is the same as `aligned`.

```forth
13 faligned .    \ prints 16
```

See also: [`falign`](#falign).

### falign

```forth
falign ( -- )
```

Moves `here` up to the alignment of a float, which is 8 bytes. It is the same as `align`.

```forth
falign here 8 mod .    \ prints 0
```

See also: [`faligned`](#faligned), [`align`](#align).

### bounds

```forth
bounds ( addr u -- addr+u addr )
```

Converts an address and a length to the limit and the start that a `do` loop over the bytes needs.

```forth
: .bytes ( addr u -- ) bounds ?do i c@ . loop ;
s" AB" .bytes   \ prints 65 66
```

See also: [`?do`](../language/04-control-structures.md#do-1).

## Blocks of memory

### fill

```forth
fill ( addr u c -- )
```

Stores the byte `c` in each of `u` bytes from `addr`.

```forth
create row 10 allot  row 10 [char] - fill  row 10 type   \ prints ----------
```

See also: [`blank`](#blank), [`erase`](#erase).

### erase

```forth
erase ( addr u -- )
```

Fills `u` bytes from `addr` with zeros.

```forth
create buf 8 allot
buf 8 erase  buf @ .    \ prints 0
```

See also: [`fill`](#fill), [`blank`](#blank).

### blank

```forth
blank ( addr u -- )
```

Fills `u` bytes from `addr` with spaces.

```forth
create buf 5 allot
buf 5 blank  [char] | emit buf 5 type [char] | emit    \ prints |     |
```

See also: [`fill`](#fill).

### move

```forth
move ( from to u -- )
```

Copies `u` bytes from `from` to `to`. It copies correctly when the two areas overlap.

```forth
create a 5 allot  create b 5 allot
s" hello" a swap move  a b 5 move  b 5 type    \ prints hello
```

See also: [`cmove`](#cmove), [`cmove>`](#cmove-1).

### cmove

```forth
cmove ( from to u -- )
```

Copies `u` bytes from `from` to `to`, starting with the lowest address. When `to` overlaps the end of `from`, the copy spreads the first bytes through the area.

```forth
create buf 10 allot
s" abc" buf swap cmove  buf 3 type    \ prints abc
```

See also: [`move`](#move), [`cmove>`](#cmove-1).

### cmove>

```forth
cmove> ( from to u -- )
```

Copies `u` bytes from `from` to `to`, starting with the highest address. Use it to move bytes up within one buffer.

```forth
create buf 10 allot
s" abcde" buf swap cmove
buf buf 1+ 4 cmove>  buf 5 type    \ prints aabcd
```

See also: [`move`](#move), [`cmove`](#cmove).

## Data space

Data space is the memory in which `variable`, `create`, `allot`, `,` and string literals keep their data. The data-space pointer, returned by `here`, marks the next free byte. Data space is 22 MB in size. String literals are kept at its far end, away from `here`. See [Limits](../appendix/02-limits.md).

### here

```forth
here ( -- addr )
```

Returns the address of the next free byte of data space.

```forth
here 10 allot here swap - .   \ prints 10
```

See also: [`allot`](#allot), [`unused`](#unused).

### allot

```forth
allot ( n -- )
```

Reserves `n` bytes of data space by moving `here` forward. A negative `n` releases bytes. `allot` does not align, so follow an odd-sized `allot` with `align` when cells come next. `create` aligns automatically.

```forth
create buffer 256 allot    \ prints nothing
```

Errors: reserving more space than remains throws -8, `dictionary overflow`.

See also: [`here`](#here), [`create`](../language/05-defining-words.md#create), [`align`](#align), [`buffer:`](../language/05-defining-words.md#buffer).

### , (comma)

```forth
, ( x -- )
```

Stores `x` at `here` and advances `here` by one cell.

```forth
create primes 2 , 3 , 5 , 7 ,
primes 2 cells + @ .   \ prints 5
```

See also: [`c,`](#c-2), [`allot`](#allot).

### c,

```forth
c, ( c -- )
```

Stores the byte `c` at `here` and advances `here` by one byte.

```forth
create greeting  72 c, 105 c,
greeting 2 type    \ prints Hi
```

See also: [`,`](#-comma).

### w,

```forth
w, ( x -- )
```

Stores the low 16 bits of `x` at `here` and advances `here` by 2 bytes.

```forth
create ports 8080 w, 443 w,
ports 2 + w@ .    \ prints 443
```

See also: [`c,`](#c-2), [`L,`](#l-2), [`w@`](#w).

### L,

```forth
L, ( x -- )
```

Stores the low 32 bits of `x` at `here` and advances `here` by 4 bytes. Use it to lay out a block for a SWI.

```forth
create box  0 L, 0 L, 640 L, 480 L,
box 8 + L@ .    \ prints 640
```

See also: [`w,`](#w-2), [`,`](#-comma), [`L@`](#l).

### 2,

```forth
2, ( x1 x2 -- )
```

Stores a pair of cells at `here`, as `2!` lays them out.

```forth
create corner  640 480 2,
corner 2@ . .    \ prints 480 640
```

See also: [`,`](#-comma).

### align

```forth
align ( -- )
```

Moves `here` up to a multiple of 8, the alignment of a cell. `create` and the words built on it do this automatically.

```forth
create rec  1 c,  align  42 ,
rec cell+ @ .    \ prints 42
```

See also: [`aligned`](#aligned), [`allot`](#allot).

### unused

```forth
unused ( -- u )
```

Returns the number of bytes of data space that are still free.

```forth
unused 0> .    \ prints -1
```

See also: [`here`](#here).

### pad

```forth
pad ( -- addr )
```

Returns the address of a scratch buffer of 3072 bytes, for a program's short-lived text. It is always at the same address, and no Forth word writes to it.

```forth
: note ( -- ) s" scratch" pad swap move  pad 7 type ;
note    \ prints scratch
```

See also: [`here`](#here).

## Allocated memory

The memory-allocation words take blocks from a separate heap, outside data space. The heap is 256 MB in all and, like every other address of the Forth, its blocks are below 2 GB, so they can be passed to a SWI. Managed strings and vectors come from the same heap, as [Managed strings and vectors](12-managed-data.md) describes. An `ior` (input/output result) is 0 for success and a negative error code otherwise.

### allocate

```forth
allocate ( u -- addr ior )
```

Allocates `u` bytes, at an address that is a multiple of 16. The bytes are not cleared.

| Result | Meaning |
|---|---|
| `addr` | The block's address, or 0 on failure |
| `ior` | 0, or -59 when no memory is left |

```forth
1000 allocate throw value buf
buf 1000 0 fill
buf free throw    \ prints nothing
```

See also: [`free`](#free), [`resize`](#resize).

### free

```forth
free ( addr -- ior )
```

Releases a block from `allocate` or `resize`. The `ior` is 0, or -60 when `addr` is not the address of a block in use. Freeing a block twice, or freeing another address, is therefore harmless.

```forth
100 allocate throw  dup free .  free .    \ prints 0 -60
```

See also: [`allocate`](#allocate).

### resize

```forth
resize ( addr u -- addr' ior )
```

Changes the size of a block to `u` bytes and returns its new address. The contents are kept up to the smaller of the two sizes. On failure `addr'` is the old address, the old block is unchanged, and `ior` is -61. It fails when no memory is left, or when `addr` is not the address of a block in use.

```forth
16 allocate throw  1000 resize . free drop    \ prints 0
```

See also: [`allocate`](#allocate), [`free`](#free).
