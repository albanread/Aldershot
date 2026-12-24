# Calling RISC OS and C

## RISC OS commands

### os-cli

`os-cli(COMMAND)` runs a command, as if it had been typed after a star. It returns `#f`, or the message if there was an error. It is in the library `riscos`, which `declaritive` includes.

```dylan window
Module: typer

define library typer
  use dylan;
  use riscos;
end library;

define function main () => ()
  let trouble = os-cli("SetType Letter FFF");
  if (trouble) format-out("It did not work: %s\n", trouble) end;
end function main;
```

```text
*SetType Letter FFF
```

## Functions written in C

### define c-function

```
define c-function NAME (PARAMETER :: C-TYPE, ...) => (RESULT :: C-TYPE)
  c-name: "NAME-IN-C"; library: "LIBRARY";
end;
```

Creates a Dylan function that calls a C function. The functions that can be named are those of the C library, of libriscos (which provides RISC OS's calls) and of Declaritive. `library:` is for people to read.

| Type | In Dylan |
|---|---|
| `<c-int>`, `<c-uint>` | an integer, of 32 bits |
| `<c-pointer>` | an integer, the address |
| `<c-string>` | a string, which is copied on the way in and on the way out |
| `<c-double>`, `<c-float>` | a float |

```dylan
define c-function c-power (x :: <c-double>, y :: <c-double>) => (r :: <c-double>)
  c-name: "pow"; library: "c";
end;

define c-function c-length (s :: <c-string>) => (n :: <c-int>)
  c-name: "strlen"; library: "c";
end;

c-power(2, 0.5)             // => 1.4142135623730951
c-length("seven")           // => 5
```

A name that does not exist is detected only when the function is called, and is then a `<c-ffi-error>`.

The functions of libriscos are described in the C manual: see [libriscos](../../c/README.md). Those that take a structure need memory for it.

## Memory for C

The collector moves Dylan's objects, so C must not keep a reference to one. Memory that C may keep, or write to, is provided by these functions of the library `riscos`:

| Function | |
|---|---|
| `c-alloc(N)` | N bytes, all 0. It returns the address |
| `c-free(P)` | frees them |
| `c-int-at(P, OFFSET)` | the integer of 32 bits there. It can be set |
| `c-byte-at(P, OFFSET)` | the byte. It can be set |
| `c-double-at(P, OFFSET)` | the float of 64 bits. It can be set |
| `c-string-at(P, OFFSET)` | a copy of the string that begins there |
| `c-put-string(S, P, OFFSET, MAX)` | writes a string there, of at most MAX bytes with the 0 at its end |

```dylan window
Module: memory

define library memory
  use dylan;
  use riscos;
end library;

define function main () => ()
  let p = c-alloc(16);
  c-int-at(p, 0) := 1234;
  c-put-string("tea", p, 4, 12);
  format-out("%d %s\n", c-int-at(p, 0), c-string-at(p, 4));
  c-free(p);
end function main;
```

```text
1234 tea
```

## SWIs

`*Commands` and the functions of libriscos do most of what SWIs are for. A SWI that takes and returns only numbers can be called through `_kernel_swi`, which takes the number of the SWI and the address of ten registers of 32 bits, twice. A SWI that takes a pointer cannot be called in this way, because an address has 64 bits.

```
define c-function kernel-swi (n :: <c-int>, in :: <c-pointer>, out :: <c-pointer>) => (error :: <c-pointer>)
  c-name: "_kernel_swi"; library: "libriscos";
end;
```

## Dylan functions called by C

`make-c-callback(F, "(<c-pointer>, <c-pointer>) => (<c-int>)")` returns the address of a C function that calls F. The text gives its parameter and result types. `free-c-callback(P)` frees it, and there can be 32 at a time. `c-sort!`, in the library `riscos`, sorts C memory in this way.

An error or an exit out of such a function waits until C has returned, and continues then.
