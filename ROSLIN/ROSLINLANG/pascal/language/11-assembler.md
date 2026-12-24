# The assembler

A program can contain processor instructions. ROSLIN runs on two kinds of processor, Arm (AArch64) and Intel (x86-64), and each has its own instructions. A program that is to run on both needs both sets, and [a directive](10-directives.md#leaving-parts-out) to choose between them.

This chapter explains how instructions and Pascal work together. The processor's own manual describes what the instructions do.

## asm

```
asm
  INSTRUCTION
  INSTRUCTION; INSTRUCTION
end
```

It is a statement. Unlike elsewhere in Pascal, the end of a line ends an instruction. A semicolon also ends one, so it does not begin a comment. Comments are written as in Pascal.

```pascal asm
program Seven;
var n: LongInt;
begin
  n := 6;
  asm
  {$IFDEF CPUARM64}
    ldr w9, n           { the variable n }
    add w9, w9, #1
    str w9, n
  {$ELSE}
    mov eax, n
    add eax, 1
    mov n, eax
  {$ENDIF}
  end;
  Writeln(n)
end.
```

```text
7
```

Intel's instructions are written in Intel's syntax, with the destination first. Where no register gives the size, write it, as in `mov word ptr n, 5`.

## Pascal's names

| Written | Is |
|---|---|
| `n`, `p.x` | the variable or the field, in memory |
| `a+8` | 8 bytes after the beginning of `a` |
| `@n` | the address of the variable, in a register |
| `@Show` | the address of a procedure, in a register |
| `@result` | the location of the function's result, in memory |
| `#Size*4` | a constant. `#` is dropped on Intel |

The assembler does not know the types, so the register determines how many bytes are moved. For an `Integer`, with its 16 bits, that means `ldrsh` and `strh` on Arm.

A `var` parameter is held in memory as the address of the variable, with 64 bits. Load that first.

## assembler

`assembler` makes a procedure or a function that consists entirely of instructions.

```pascal asm
program AddThem;

function Add(x, y: LongInt): LongInt; assembler;
asm
{$IFDEF CPUARM64}
  ldr w0, x
  ldr w1, y
  add w0, w0, w1
  str w0, @result
{$ELSE}
  mov eax, x
  add eax, y
  mov @result, eax
{$ENDIF}
end;

procedure Double2(var n: LongInt); assembler;
asm
{$IFDEF CPUARM64}
  ldr x9, n             { the address }
  ldr w10, [x9]
  add w10, w10, w10
  str w10, [x9]
{$ELSE}
  mov rax, qword ptr n
  shl dword ptr [rax], 1
{$ENDIF}
end;

var k: LongInt;
begin
  k := Add(20, 1);
  Double2(k);
  Writeln(k)
end.
```

```text
42
```

In such a procedure, a string, array, record or set is not copied. Its name is the address of the caller's, as with `var`.

## Labels

`@NAME:` is a label, and is known only in this `asm`.

```pascal asm
program SumTo2;

function SumTo(n: LongInt): LongInt; assembler;
asm
{$IFDEF CPUARM64}
  ldr w1, n
  mov w0, #0
@next:
  cbz w1, @done
  add w0, w0, w1
  sub w1, w1, #1
  b @next
@done:
  str w0, @result
{$ELSE}
  mov ecx, n
  xor eax, eax
@next:
  test ecx, ecx
  jz @done
  add eax, ecx
  dec ecx
  jmp @next
@done:
  mov @result, eax
{$ENDIF}
end;

begin
  Writeln(SumTo(100))
end.
```

```text
5050
```

A label that was declared with `label` cannot be used in an `asm`.

## Numbers in the code

`DC.B`, `DC.W`, `DC.L` and `DC.Q` place numbers of 1, 2, 4 and 8 bytes in the code. `DC.B` also accepts strings. Jump around them, otherwise the processor treats them as instructions.

## Registers

| | Arm | Intel |
|---|---|---|
| use freely | `x0` to `x17`, `v0` to `v7`, `v16` to `v31` | `rax`, `rcx`, `rdx`, `rsi`, `rdi`, `r8` to `r11`, `xmm0` to `xmm15` |
| saved for you when you use them | `x19` to `x28`, `v8` to `v15` (their low halves) | `rbx`, `r12` to `r15` |
| leave unchanged | `sp`, `x29` | `rsp`, `rbp` |

No register keeps its value from one `asm` to the next.

## Calling a procedure

`blr @NAME` on Arm, and `call @NAME` on Intel, call a procedure of the program or a unit. A procedure declared inside another cannot be called in this way.

Numbers and addresses are passed to it in `x0` to `x7`, or in `rdi`, `rsi`, `rdx`, `rcx`, `r8` and `r9`. Reals are passed in `d0` to `d7`, or `xmm0` to `xmm7`. The result is returned in `x0` or `d0`, or in `rax` or `xmm0`. After a call, the registers in the first row above do not keep their values.

## Mistakes

An invalid instruction is reported as an error at its line, and F9 reports it too.

```pascal wrong aarch64
program Wrong;
begin
  asm
    frobnicate
  end
end.
```

```text
4:5: error: asm: unrecognized instruction mnemonic
```

That is Arm's message. On Intel it is `asm: invalid instruction mnemonic 'frobnicate'`.

A valid instruction that does the wrong thing is not detected. It can corrupt the program's memory, or stop the program with no message.
