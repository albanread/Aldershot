# Reserved features

The compiler that ROSLIN uses is shared with MacBCPL on macOS, where programs can send messages to Cocoa objects and procedures can be written in assembly language. ROSLIN has no Objective-C run-time system and no assembler in the compiler, so those features are absent. Their keywords remain reserved, and the parser still reads the constructs. This chapter describes, for each one, what happens on ROSLIN, so that you can recognise them in programs written for macOS and know which words you cannot use as names.

## Objective-C

### Objective-C messages

```bcpl
[receiver selector]
[receiver key: value other: value]
[receiver selector] AS Type
```

Square brackets that start an expression send an Objective-C message. On ROSLIN the compiler reports ``a message to a Mac object, `[object message]`, works only on the Mac``. ROSLIN's own [classes and objects](14-classes-and-objects.md) use a dot, as in `object.method()`.

## Assembly language

### ASM

```bcpl
LET name(params) = ASM { instructions }
LET name(params) BE ASM { instructions }
```

`ASM` gives a procedure a body in assembly language for the macOS compiler. On ROSLIN such a procedure is not built, and a call of it fails with `no such routine: name` at link time. The body is still read by the lexer, so it must be made of valid BCPL tokens with balanced braces. A missing closing brace is reported as ``unterminated ASM body — missing closing `}` ``.

## Reserved words without a meaning on ROSLIN

### TRUNC

`TRUNC(f)` parses as a call, but the run-time system has no `TRUNC`, so it fails with `no such routine: TRUNC`. Use [`FIX`](../library/03-arithmetic.md#fix), which truncates towards zero.

### ENTIER

`ENTIER(f)` parses as a call, but the run-time system has no `ENTIER`. To round down, use `FIX` and correct negative values:

```bcpl
LET floor(x AS FLOAT) = VALOF $(
    LET n = FIX(x)
    IF FLOAT(n) >. x DO n := n - 1
    RESULTIS n
$)
```

### TYPE

### TYPEOF

`TYPE(x)` and `TYPEOF(x)` parse as calls, but the run-time system has neither, so they fail with `no such routine`. The constants `TYPE_INT` to `TYPE_PAIR` that the compiler defines remain available. See [MANIFEST](03-declarations.md#manifest).

### DEFER

`DEFER` is reserved and has no grammar. Using it is reported as ``expected expression, got `DEFER` ``.

### POINTER

`POINTER TO` is a spelling of `^` inside an [`AS` annotation](02-values-and-types.md#as-annotations). It has no other use.

### IN

`IN` separates the names from the collection in [`FOREACH`](05-statements.md#foreach). It has no other use.

### FSTATIC

See [FSTATIC](03-declarations.md#fstatic).

## See also

- [Classes and objects](14-classes-and-objects.md)
- [Keywords and tokens](../appendix/04-keywords-and-tokens.md)
- [Differences](../appendix/03-differences.md)
- [Other run-time names](../library/08-other-runtime-names.md)
