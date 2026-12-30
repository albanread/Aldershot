# Vectors and numeric arrays

These classes do arithmetic on many numbers at once. The vector values `Float64x2`, `Float32x4` and `Int32x4` hold two or four numbers in 16 bytes. Their arithmetic is lane by lane, and the compiler turns it into single vector instructions where the processor has them. `FloatArray` is an array of `Double`s with bulk operations written in Rust. These four classes are in `!Smalltalk`'s world. `NativeFloatArray`, `NativeMatrix`, `FftSetup` and `Accel`, which keep their numbers outside the Smalltalk heap and call Accelerate's functions, are in MACVM's world on macOS only.

```smalltalk
| v fa |
v := (Float64x2 x: 1.5 y: 2.5) + (Float64x2 splat: 1.0).
v printString.                      "the lanes 2.5 and 3.5"
v hsum.                             "6.0"
fa := FloatArray from: #(1 2 3 4).
(fa dot: fa).                       "30.0"
(fa scale: 0.5) sum                 "5.0"
```

## Vector values

### Float64x2

- Superclass: `Object`.
- Defined in: `38_simd.mst`.

Two `Double` lanes. A value cannot be changed, so each operation answers a new one.

Class side of `Float64x2`:

| Message | What it does |
|---|---|
| `splat: v` | Answers the vector with the number in both lanes. |
| `x: a y: b` | Answers the vector of two numbers. Primitive 127. |

Instance side of `Float64x2`:

| Message | What it does |
|---|---|
| `* other` | Multiplies lane by lane. |
| `+ other` | Adds lane by lane. |
| `- other` | Subtracts lane by lane. |
| `/ other` | Divides lane by lane. |
| `at: i` | Answers lane 1 or 2 as a `Double`. |
| `hsum` | Answers the sum of the two lanes. |
| `printOn: aStream` | Writes `Float64x2(` and the lanes. |
| `printString` | Answers the printed form. |
| `x` | Answers lane 1. |
| `y` | Answers lane 2. |

### Float32x4

- Superclass: `Object`.
- Defined in: `38_simd.mst`.

Four single-precision lanes. Each lane rounds as a single-precision operation would, and `at:` answers the lane widened exactly to a `Double`.

Class side of `Float32x4`:

| Message | What it does |
|---|---|
| `splat: v` | Answers the vector with the number in all four lanes. |
| `x: a y: b z: c w: d` | Answers the vector of four single-precision numbers. Primitive 134. |

Instance side of `Float32x4`:

| Message | What it does |
|---|---|
| `* other` | Multiplies lane by lane. |
| `+ other` | Adds lane by lane. |
| `- other` | Subtracts lane by lane. |
| `/ other` | Divides lane by lane. |
| `at: i` | Answers lane 1 to 4 as a `Double`. |
| `hsum` | Answers the sum of the four lanes, from left to right. |
| `printOn: aStream` | Writes `Float32x4(` and the lanes. |
| `printString` | Answers the printed form. |
| `w` | Answers lane 4. |
| `x` | Answers lane 1. |
| `y` | Answers lane 2. |
| `z` | Answers lane 3. |

### Int32x4

- Superclass: `Object`.
- Defined in: `38_simd.mst`.

Four signed 32-bit integer lanes. A lane that overflows wraps round instead of becoming a `LargeInteger`. There is no division.

Class side of `Int32x4`:

| Message | What it does |
|---|---|
| `splat: v` | Answers the vector with the integer in all four lanes. |
| `x: a y: b z: c w: d` | Answers the vector of four 32-bit integers. Primitive 148. |

Instance side of `Int32x4`:

| Message | What it does |
|---|---|
| `* other` | Multiplies lane by lane, and a lane that overflows wraps round. |
| `+ other` | Adds lane by lane, and a lane that overflows wraps round. |
| `- other` | Subtracts lane by lane, and a lane that overflows wraps round. |
| `at: i` | Answers lane 1 to 4. |
| `hsum` | Answers the exact sum of the four lanes. |
| `printOn: aStream` | Writes `Int32x4(` and the lanes. |
| `printString` | Answers the printed form. |
| `w` | Answers lane 4. |
| `x` | Answers lane 1. |
| `y` | Answers lane 2. |
| `z` | Answers lane 3. |

## Arrays of numbers

### FloatArray

- Superclass: `ArrayedCollection`.
- Defined in: `39_floatarray.mst`, and on macOS also `61a_accelerate.mst`.

A fixed-size array of `Double`s, indexed from 1. Its sum and dot product add in pairs, which can differ in the last bits from adding from left to right, whereas `sequentialSum` adds from left to right.

Class side of `FloatArray`:

| Message | What it does |
|---|---|
| `from: aCollection` | Answers an array of the numbers in the collection. |
| `new: n` | Answers an array of n zeros. Primitive 141. |

Instance side of `FloatArray`:

| Message | What it does |
|---|---|
| `+@ other` | Answers a new array of the sums of two arrays of the same size. Primitive 145. |
| `asNative` | Answers a `NativeFloatArray` with the same numbers. It is on macOS only. |
| `at: i` | Answers element n as a `Double`. Primitive 142. |
| `at: i put: aDouble` | Stores a number at element n. Primitive 143. |
| `do: aBlock` | Evaluates the block with each element. |
| `dot: other` | Answers the dot product with another array of the same size. Primitive 147. |
| `isEmpty` | Answers true when the size is 0. |
| `max` | Answers the greatest element. An empty array signals an `Error`. Primitive 155. |
| `min` | Answers the least element. An empty array signals an `Error`. Primitive 156. |
| `printOn: aStream` | Writes `FloatArray(` and the elements. |
| `printString` | Answers the printed form. |
| `scale: aNumber` | Answers a new array of each element multiplied by the number. Primitive 154. |
| `sequentialSum` | Answers the sum, added from left to right. |
| `size` | Answers the number of elements. Primitive 144. |
| `sum` | Answers the sum, added in pairs, so the last bits can differ from `sequentialSum`. Primitive 146. |

### NativeFloatArray

- Superclass: `Object`.
- Instance variables: `addr`, `lanes`, `alien`.
- Defined in: `61a_accelerate.mst`, on macOS only.

An array of `Double`s in memory the garbage collector does not move. There are no finalisers, so an array lives until it is sent `free`. However, `NativeFloatArray lanes: n do: [ :a | ... ]` frees it when the block ends.

Class side of `NativeFloatArray`: `from:`, `fromFloatArray:`, `lanes:`, `lanes:do:`.

Instance side of `NativeFloatArray`: `absInto:`, `add:into:`, `address`, `asFloatArray`, `at:`, `at:put:`, `checkPeer:`, `clear`, `cosInto:`, `divideBy:into:`, `do:`, `dot:`, `expInto:`, `fill:`, `free`, `isFreed`, `live`, `logInto:`, `max`, `mean`, `min`, `multiply:into:`, `negInto:`, `powWith:into:`, `printOn:`, `rampFrom:step:`, `scaleBy:`, `setAddr:lanes:`, `sinInto:`, `size`, `sqrtInto:`, `stageCount`, `subtract:into:`, `sum`.

### NativeMatrix

- Superclass: `Object`.
- Instance variables: `rows`, `cols`, `data`.
- Defined in: `61a_accelerate.mst`, on macOS only.

A dense matrix of `Double`s, row by row, in a `NativeFloatArray`. `mm:into:` multiplies two matrices through `cblas_dgemm`.

Class side of `NativeMatrix`: `rows:columns:`, `rows:columns:do:`, `rows:columns:from:`.

Instance side of `NativeMatrix`: `at:at:`, `at:at:put:`, `columns`, `data`, `free`, `isFreed`, `mm:into:`, `mm:into:scaledBy:plus:`, `printOn:`, `rows`, `setRows:columns:data:`.

### FftSetup

- Superclass: `Object`.
- Instance variables: `setup`, `log2n`, `points`, `struct`.
- Defined in: `61a_accelerate.mst`, on macOS only.

A plan for fast Fourier transforms of up to 2 raised to n points, used on two `NativeFloatArray`s holding the real and imaginary parts. The transforms work in place and are not scaled.

Class side of `FftSetup`: `log2n:`.

Instance side of `FftSetup`: `forwardReal:imag:`, `free`, `inverseReal:imag:`, `isFreed`, `log2n`, `setSetup:log2n:`, `size`, `transformReal:imag:direction:`.

### Accel

- Superclass: `Object`.
- Class variables: `Loaded`, `Scratch`.
- Defined in: `61a_accelerate.mst`, on macOS only.

The raw bindings to the Accelerate functions that the classes above use.

Class side of `Accel`: `createFftSetupLog2n:radix:`, `destroyFftSetup:`, `dgemmOrder:transA:transB:m:n:k:alpha:a:lda:b:ldb:beta:c:ldc:`, `dlopenPath:mode:`, `dotprD:s:b:s2:resultPtr:n:`, `ensureLoaded`, `fftZipD:split:stride:log2n:direction:`, `maxvD:s:resultPtr:n:`, `meanvD:s:resultPtr:n:`, `minvD:s:resultPtr:n:`, `mmulD:s:b:s2:c:s3:m:n:p:`, `scratch`, `scratchAlien`, `sveD:s:resultPtr:n:`, `vabsD:s:c:s2:n:`, `vaddD:s:b:s2:c:s3:n:`, `vclrD:s:n:`, `vdivD:s:a:s2:c:s3:n:`, `vfillDPtr:c:s:n:`, `vmulD:s:b:s2:c:s3:n:`, `vnegD:s:c:s2:n:`, `vrampDStartPtr:stepPtr:c:s:n:`, `vsmulD:s:scalarPtr:c:s2:n:`, `vsubD:s:a:s2:c:s3:n:`, `vvcosY:x:nPtr:`, `vvexpY:x:nPtr:`, `vvlogY:x:nPtr:`, `vvpowZ:y:x:nPtr:`, `vvsinY:x:nPtr:`, `vvsqrtY:x:nPtr:`.
