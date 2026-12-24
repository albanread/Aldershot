# Limits

This appendix lists the sizes and limits of Scheme on ROSLIN. Most of Chez Scheme's limits are those of memory. Lists, strings, vectors and exact integers may be as large as memory allows.

## Numbers

| Limit | Value |
|---|---|
| Fixnum width | 61 bits |
| Largest fixnum | 1152921504606846975 |
| Smallest fixnum | -1152921504606846976 |
| Exact integers and ratios | Limited only by memory |
| Flonums | IEEE 754 double precision: about 15 to 17 significant digits, magnitudes up to about 1.8e308 |
| Characters | Unicode scalar values from 0 to #x10FFFF, without the surrogates #xD800 to #xDFFF |
| `random-seed` | 1 to 4294967295 |
| Radix of `number->string` and `string->number` | 2 to 36 for exact numbers; 2, 8, 10 or 16 for inexact ones |

## The engine and the IDE

| Limit | Value |
|---|---|
| A protocol line | 1024 bytes, sent in pieces of at most 900 bytes |
| An answer to `%box-ask` | Waited for 30 s |
| The Escape check | A timer interrupt every 20000 ticks of Scheme work |
| The REPL redraw while Scheme runs | At most ten times a second |
| Text size | 12 to 20 points |
| Tabs shown on the tab strip | 8; the rest are listed by the `»` button |
| The editor and REPL divider | 12 % to 90 % of the height; 62 % by default |
| Collector generations | 0 to `collect-maximum-generation`, which is 4 by default and at most 6 |
| Virtual registers | 16 |

## The modules

| Limit | Value |
|---|---|
| SWI registers | 10, R0 to R9, in and out |
| `riscos-var` buffer | 1024 bytes |
| Game pane | 640 by 360 pixels, colour numbers 0 to 255 |
| Game pane frame time | 1/60 s, 16666667 ns |
| Game pane text | Scale 1 to 8; at most 1024 characters a call |
| A GP stream call | 2047 bytes; anything longer is truncated |
| Cursor page size | 25 rows by default |
