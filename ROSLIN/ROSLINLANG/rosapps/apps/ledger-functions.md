# The functions of !Ledger

Every function that a formula can use, in groups. Each has its form, what it does, what goes in its brackets, and an example. An argument in square brackets can be left out, and `...` means that there can be more of the same.

You need not learn them. Type `=` and the first letters of a name, and !Ledger lists the functions that begin so. While you fill in the brackets it shows the form under the entry box, and F1 opens this page at the function. [!Ledger's own chapter](ledger.md#writing-a-formula) says how.

Most of the examples are about this small table:

| | A | B | C | D | E |
| --- | --- | --- | --- | --- | --- |
| 1 | Item | Shop | Cost | Date | Number |
| 2 | Bread | Baker | 1.80 | 5 January 2026 | 2 |
| 3 | Cheese | Dairy | 4.25 | 6 January 2026 | 1 |
| 4 | Milk | Dairy | 1.35 | 8 January 2026 | 3 |
| 5 | Apples | Grocer | 2.60 | 12 January 2026 | 2 |
| 6 | Tea | Grocer | 3.10 | 13 January 2026 | 1 |

Cell F2 has the formula `=C2*E2`.

- [Maths functions](#maths-functions): 79 functions
- [Logic functions](#logic-functions): 14 functions
- [Look up functions](#look-up-functions): 19 functions
- [Text functions](#text-functions): 53 functions
- [Dates functions](#dates-functions): 25 functions
- [Money functions](#money-functions): 56 functions
- [Statistics functions](#statistics-functions): 110 functions
- [Lists functions](#lists-functions): 24 functions
- [Information functions](#information-functions): 21 functions
- [Database functions](#database-functions): 12 functions
- [Engineering functions](#engineering-functions): 54 functions
- [Data cubes](#data-cubes): 7 functions
- [Older names](#older-names): 40 functions

## Maths functions

Totals, rounding, powers, angles and the rest of arithmetic.

### ABS

`ABS(number)`

The number without its sign: -5 becomes 5.

- *number*: a number, or a cell that has one

```text
=ABS(-5)
```

### ACOS

`ACOS(number)`

The angle, in radians, that has this cosine.

- *number*: a cosine, from -1 to 1

```text
=ACOS(0.5)
```

### ACOSH

`ACOSH(number)`

The inverse hyperbolic cosine.

- *number*: a number, 1 or more

```text
=ACOSH(2)
```

### ACOT

`ACOT(number)`

The angle, in radians, that has this cotangent.

- *number*: a number, or a cell that has one

```text
=ACOT(1)
```

### ACOTH

`ACOTH(number)`

The inverse hyperbolic cotangent.

- *number*: a number above 1 or below -1

```text
=ACOTH(2)
```

### AGGREGATE

`AGGREGATE(which, leave out, range, [more]...)`

A total, average or other summary that can pass over errors and hidden rows.

- *which*: 1 averages, 2 counts, 4 is the largest, 5 the smallest, 9 adds up, 14 is the nth largest
- *leave out*: 5 passes over hidden rows, 6 errors, 7 both
- *range*: the cells to look at, such as B2:B6
- *more* (can be left out): another number, cell or range to take in too

```text
=AGGREGATE(9,6,C2:C6)
```

### ASIN

`ASIN(number)`

The angle, in radians, that has this sine.

- *number*: a sine, from -1 to 1

```text
=ASIN(0.5)
```

### ASINH

`ASINH(number)`

The inverse hyperbolic sine.

- *number*: a number, or a cell that has one

```text
=ASINH(1)
```

### ATAN

`ATAN(number)`

The angle, in radians, that has this tangent.

- *number*: a number, or a cell that has one

```text
=ATAN(1)
```

### ATAN2

`ATAN2(across, up)`

The angle, in radians, of the line from the origin to a point.

- *across*: how far across the point is
- *up*: how far up it is

```text
=ATAN2(1,1)
```

### ATANH

`ATANH(number)`

The inverse hyperbolic tangent.

- *number*: a number between -1 and 1

```text
=ATANH(0.5)
```

### BASE

`BASE(number, base, [digits])`

A whole number written in another base, as text.

- *number*: a number, or a cell that has one
- *base*: 2 for binary, 16 for hexadecimal, up to 36
- *digits* (can be left out): how many digits to show at least

```text
=BASE(255,16)
```

### CEILING

`CEILING(number, step)`

The number rounded up to a multiple of the step.

- *number*: a number, or a cell that has one
- *step*: what it must be a multiple of

```text
=CEILING(2.35,0.5)
```

### CEILING.MATH

`CEILING.MATH(number, [step], [mode])`

The number rounded up to a multiple of the step, 1 if you give none.

- *number*: a number, or a cell that has one
- *step* (can be left out): what it must be a multiple of
- *mode* (can be left out): 1 rounds a minus number away from nought

```text
=CEILING.MATH(6.7)
```

### CEILING.PRECISE

`CEILING.PRECISE(number, [step])`

The number rounded up to a multiple of the step, whatever their signs.

- *number*: a number, or a cell that has one
- *step* (can be left out): what it must be a multiple of

```text
=CEILING.PRECISE(-4.3,2)
```

### COMBIN

`COMBIN(things, chosen)`

How many ways there are to choose some of them, in any order.

- *things*: how many there are
- *chosen*: how many are taken

```text
=COMBIN(8,2)
```

### COMBINA

`COMBINA(things, chosen)`

The same, when a thing may be chosen more than once.

- *things*: how many there are
- *chosen*: how many are taken

```text
=COMBINA(4,3)
```

### COS

`COS(angle)`

The cosine of an angle.

- *angle*: an angle in radians; RADIANS turns degrees into them

```text
=COS(RADIANS(60))
```

### COSH

`COSH(number)`

The hyperbolic cosine.

- *number*: a number, or a cell that has one

```text
=COSH(1)
```

### COT

`COT(angle)`

The cotangent of an angle.

- *angle*: an angle in radians; RADIANS turns degrees into them

```text
=COT(RADIANS(45))
```

### COTH

`COTH(number)`

The hyperbolic cotangent.

- *number*: a number, or a cell that has one

```text
=COTH(2)
```

### CSC

`CSC(angle)`

The cosecant of an angle.

- *angle*: an angle in radians; RADIANS turns degrees into them

```text
=CSC(RADIANS(30))
```

### CSCH

`CSCH(number)`

The hyperbolic cosecant.

- *number*: a number, or a cell that has one

```text
=CSCH(1.5)
```

### DECIMAL

`DECIMAL(text, base)`

An ordinary number from one written in another base.

- *text*: the number in quotes
- *base*: 2 for binary, 16 for hexadecimal, up to 36

```text
=DECIMAL("FF",16)
```

### DEGREES

`DEGREES(angle)`

An angle in degrees, from one in radians.

- *angle*: an angle in radians

```text
=DEGREES(PI())
```

### EVEN

`EVEN(number)`

The number rounded away from nought to an even one.

- *number*: a number, or a cell that has one

```text
=EVEN(1.5)
```

### EXP

`EXP(number)`

e to the power of the number.

- *number*: a number, or a cell that has one

```text
=EXP(1)
```

### FACT

`FACT(number)`

The number multiplied by every whole number below it.

- *number*: a number, or a cell that has one

```text
=FACT(5)
```

### FACTDOUBLE

`FACTDOUBLE(number)`

The number multiplied by every second whole number below it.

- *number*: a number, or a cell that has one

```text
=FACTDOUBLE(7)
```

### FLOOR

`FLOOR(number, step)`

The number rounded down to a multiple of the step.

- *number*: a number, or a cell that has one
- *step*: what it must be a multiple of

```text
=FLOOR(3.7,2)
```

### FLOOR.MATH

`FLOOR.MATH(number, [step], [mode])`

The number rounded down to a multiple of the step, 1 if you give none.

- *number*: a number, or a cell that has one
- *step* (can be left out): what it must be a multiple of
- *mode* (can be left out): 1 rounds a minus number towards nought

```text
=FLOOR.MATH(24.3,5)
```

### FLOOR.PRECISE

`FLOOR.PRECISE(number, [step])`

The number rounded down to a multiple of the step, whatever their signs.

- *number*: a number, or a cell that has one
- *step* (can be left out): what it must be a multiple of

```text
=FLOOR.PRECISE(-3.2,1)
```

### GCD

`GCD(numbers, [more]...)`

The largest whole number that divides them all.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=GCD(24,36)
```

### INT

`INT(number)`

The whole number below: 4.9 becomes 4, and -4.1 becomes -5.

- *number*: a number, or a cell that has one

```text
=INT(4.9)
```

### ISO.CEILING

`ISO.CEILING(number, [step])`

The number rounded up to a multiple of the step, whatever their signs.

- *number*: a number, or a cell that has one
- *step* (can be left out): what it must be a multiple of

```text
=ISO.CEILING(4.3)
```

### LCM

`LCM(numbers, [more]...)`

The smallest whole number that they all divide.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=LCM(5,6)
```

### LN

`LN(number)`

The natural logarithm.

- *number*: a number, or a cell that has one

```text
=LN(10)
```

### LOG

`LOG(number, [base])`

The logarithm, to base 10 unless you give another.

- *number*: a number, or a cell that has one
- *base* (can be left out): the base, 10 if you leave it out

```text
=LOG(8,2)
```

### LOG10

`LOG10(number)`

The logarithm to base 10.

- *number*: a number, or a cell that has one

```text
=LOG10(1000)
```

### MDETERM

`MDETERM(matrix)`

The determinant of a square block of numbers.

- *matrix*: a range with as many rows as columns

```text
=MDETERM({3,6;1,1})
```

### MINVERSE

`MINVERSE(matrix)`

The inverse of a square block of numbers.

- *matrix*: a range with as many rows as columns

```text
=INDEX(MINVERSE({4,-1;2,0}),1,2)
```

### MMULT

`MMULT(matrix, second)`

Two blocks of numbers multiplied as matrices.

- *matrix*: a block of numbers
- *second*: another, with as many rows as the first has columns

```text
=SUM(MMULT({1,3;7,2},{2,0;0,2}))
```

### MOD

`MOD(number, divisor)`

What is left over after dividing.

- *number*: a number, or a cell that has one
- *divisor*: the number to divide by

```text
=MOD(10,3)
```

### MROUND

`MROUND(number, step)`

The number rounded to the nearest multiple of the step.

- *number*: a number, or a cell that has one
- *step*: what it must be a multiple of

```text
=MROUND(2.38,0.05)
```

### MULTINOMIAL

`MULTINOMIAL(numbers, [more]...)`

How many ways there are to share things out in groups of these sizes.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MULTINOMIAL(2,3,4)
```

### MUNIT

`MUNIT(size)`

A square block with 1 down its diagonal and 0 elsewhere.

- *size*: how many rows and columns

```text
=SUM(MUNIT(3))
```

### ODD

`ODD(number)`

The number rounded away from nought to an odd one.

- *number*: a number, or a cell that has one

```text
=ODD(1.5)
```

### PERCENTOF

`PERCENTOF(part, whole)`

How much of a whole one part of it is, as a fraction.

- *part*: the numbers of the part
- *whole*: all the numbers

```text
=PERCENTOF(C2:C3,C2:C6)
```

### PI

`PI()`

Pi, 3.14159265358979.

```text
=PI()
```

### POWER

`POWER(number, power)`

The number raised to a power, as ^ does.

- *number*: a number, or a cell that has one
- *power*: the power to raise it to

```text
=POWER(5,2)
```

### PRODUCT

`PRODUCT(numbers, [more]...)`

The numbers multiplied together.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=PRODUCT(E2:E6)
```

### QUOTIENT

`QUOTIENT(number, divisor)`

How many whole times one number goes into another.

- *number*: a number, or a cell that has one
- *divisor*: the number to divide by

```text
=QUOTIENT(10,3)
```

### RADIANS

`RADIANS(degrees)`

An angle in radians, from one in degrees.

- *degrees*: an angle in degrees

```text
=RADIANS(180)
```

### RAND

`RAND()`

A random number from 0 up to 1, a new one at every change.

```text
=RAND()
```

### RANDARRAY

`RANDARRAY([rows], [columns], [lowest], [highest], [whole])`

A block of random numbers.

- *rows* (can be left out): how many rows
- *columns* (can be left out): how many columns
- *lowest* (can be left out): the least they can be
- *highest* (can be left out): the most they can be
- *whole* (can be left out): TRUE for whole numbers only

```text
=ROWS(RANDARRAY(5,2))
```

### RANDBETWEEN

`RANDBETWEEN(lowest, highest)`

A random whole number between two others.

- *lowest*: the least it can be
- *highest*: the most it can be

```text
=RANDBETWEEN(1,6)
```

### ROUND

`ROUND(number, places)`

The number rounded to so many places.

- *number*: a number, or a cell that has one
- *places*: how many places after the point; -2 rounds to hundreds

```text
=ROUND(2.345,2)
```

### ROUNDDOWN

`ROUNDDOWN(number, places)`

The number rounded towards nought.

- *number*: a number, or a cell that has one
- *places*: how many places after the point; -2 rounds to hundreds

```text
=ROUNDDOWN(2.349,2)
```

### ROUNDUP

`ROUNDUP(number, places)`

The number rounded away from nought.

- *number*: a number, or a cell that has one
- *places*: how many places after the point; -2 rounds to hundreds

```text
=ROUNDUP(2.341,2)
```

### SEC

`SEC(angle)`

The secant of an angle.

- *angle*: an angle in radians; RADIANS turns degrees into them

```text
=SEC(RADIANS(60))
```

### SECH

`SECH(number)`

The hyperbolic secant.

- *number*: a number, or a cell that has one

```text
=SECH(1)
```

### SERIESSUM

`SERIESSUM(x, power, step, factors)`

A power series added up.

- *x*: the value to work it out for
- *power*: the first power of x
- *step*: how much the power goes up each time
- *factors*: what each power is multiplied by

```text
=SERIESSUM(2,0,1,{1,1,1})
```

### SIGN

`SIGN(number)`

1 for a number above nought, -1 below, and 0 for nought.

- *number*: a number, or a cell that has one

```text
=SIGN(-5)
```

### SIN

`SIN(angle)`

The sine of an angle.

- *angle*: an angle in radians; RADIANS turns degrees into them

```text
=SIN(RADIANS(30))
```

### SINH

`SINH(number)`

The hyperbolic sine.

- *number*: a number, or a cell that has one

```text
=SINH(1)
```

### SQRT

`SQRT(number)`

The square root.

- *number*: a number, or a cell that has one

```text
=SQRT(16)
```

### SQRTPI

`SQRTPI(number)`

The square root of the number times pi.

- *number*: a number, or a cell that has one

```text
=SQRTPI(1)
```

### SUBTOTAL

`SUBTOTAL(which, range, [more]...)`

A total, average or count that passes over rows a filter hides.

- *which*: 1 averages, 2 counts, 3 counts anything, 4 is the largest, 5 the smallest, 9 adds up; with 100 added it leaves out rows hidden by hand too
- *range*: the cells to look at, such as B2:B6
- *more* (can be left out): another number, cell or range to take in too

```text
=SUBTOTAL(9,C2:C6)
```

### SUM

`SUM(numbers, [more]...)`

Adds up the numbers.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=SUM(C2:C6)
```

### SUMIF

`SUMIF(range, test, [add up])`

Adds up the cells that pass a test.

- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"
- *add up* (can be left out): the cells to add up, if they are not the ones tested

```text
=SUMIF(B2:B6,"Dairy",C2:C6)
```

### SUMIFS

`SUMIFS(add up, range, test, [range, test]...)`

Adds up the cells that pass every one of several tests.

- *add up*: the cells to add up
- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"
- *range* (can be left out): the cells to look at, such as B2:B6
- *test* (can be left out): what a cell must be: a value, or a comparison in quotes such as ">2"

```text
=SUMIFS(C2:C6,B2:B6,"Dairy",E2:E6,">1")
```

### SUMPRODUCT

`SUMPRODUCT(list, [more]...)`

Multiplies lists together, cell by cell, and adds up the answers.

- *list*: a range or a list of values
- *more* (can be left out): another list, the same size

```text
=SUMPRODUCT(C2:C6,E2:E6)
```

### SUMSQ

`SUMSQ(numbers, [more]...)`

Adds up the squares of the numbers.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=SUMSQ(3,4)
```

### SUMX2MY2

`SUMX2MY2(list, second)`

The squares of one list less those of another, added up.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=SUMX2MY2({2,3},{1,2})
```

### SUMX2PY2

`SUMX2PY2(list, second)`

The squares of both lists, added up.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=SUMX2PY2({2,3},{1,2})
```

### SUMXMY2

`SUMXMY2(list, second)`

The squares of the differences between two lists, added up.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=SUMXMY2({2,3},{1,5})
```

### TAN

`TAN(angle)`

The tangent of an angle.

- *angle*: an angle in radians; RADIANS turns degrees into them

```text
=TAN(RADIANS(45))
```

### TANH

`TANH(number)`

The hyperbolic tangent.

- *number*: a number, or a cell that has one

```text
=TANH(0.5)
```

### TRUNC

`TRUNC(number, [places])`

The number cut off, not rounded.

- *number*: a number, or a cell that has one
- *places* (can be left out): how many figures after the point; 0 for none

```text
=TRUNC(8.9)
```

## Logic functions

Choosing between answers, and testing whether things are true.

### AND

`AND(true or false, [more]...)`

TRUE if every one of them is true.

- *true or false*: a comparison such as C2>5, or a cell that is TRUE or FALSE
- *more* (can be left out): another comparison

```text
=AND(C2>1,C3>1)
```

### FALSE

`FALSE()`

The value FALSE.

```text
=FALSE()
```

### IF

`IF(test, if true, [if false])`

One value if the test is true, and another if it is not.

- *test*: a comparison, such as C2>1
- *if true*: what to give when it is true
- *if false* (can be left out): what to give when it is not

```text
=IF(C2>1,"dear","cheap")
```

### IFERROR

`IFERROR(value, instead)`

The value, or something else if it is an error.

- *value*: a sum that may go wrong
- *instead*: what to give if it does

```text
=IFERROR(1/0,"none")
```

### IFNA

`IFNA(value, instead)`

The value, or something else if it is #N/A.

- *value*: a sum that may give #N/A
- *instead*: what to give if it does

```text
=IFNA(NA(),"not there")
```

### IFS

`IFS(test, value, [test, value]...)`

The value that goes with the first test that is true.

- *test*: a comparison; TRUE as the last one catches all the rest
- *value*: what to give when it is true
- *test* (can be left out): a comparison; TRUE as the last one catches all the rest
- *value* (can be left out): what to give when it is true

```text
=IFS(C2>5,"dear",C2>1,"fair",TRUE,"cheap")
```

### ISOMITTED

`ISOMITTED(name)`

In a LAMBDA, TRUE if the caller left this one out.

- *name*: one of the LAMBDA's own names

```text
=LAMBDA(a,b,IF(ISOMITTED(b),a,a+b))(3,)
```

### LAMBDA

`LAMBDA(name or sum, [more]...)`

A function of your own: its names, then the sum that uses them.

- *name or sum*: a name for what it is given
- *more* (can be left out): another name; the last is the sum itself

```text
=LAMBDA(price,price*1.2)(10)
```

### LET

`LET(name, value, [name or sum]...)`

Gives a name to a value, for use in the sum at the end.

- *name*: a name for the value
- *value*: what the name stands for
- *name or sum* (can be left out): another name and its value, or last of all the sum

```text
=LET(total,SUM(C2:C6),total*1.2)
```

### NOT

`NOT(true or false)`

TRUE becomes FALSE, and FALSE becomes TRUE.

- *true or false*: a comparison such as C2>5, or a cell that is TRUE or FALSE

```text
=NOT(C2>5)
```

### OR

`OR(true or false, [more]...)`

TRUE if any one of them is true.

- *true or false*: a comparison such as C2>5, or a cell that is TRUE or FALSE
- *more* (can be left out): another comparison

```text
=OR(C2>5,C5>5)
```

### SWITCH

`SWITCH(value, match, result, [match or result]...)`

Compares a value with others, and gives what goes with the one it equals.

- *value*: any value: a number, text or a cell
- *match*: a value it may be
- *result*: what to give if it is
- *match or result* (can be left out): another match and its result; one left at the end is for all the rest

```text
=SWITCH(B2,"Dairy","cold","Baker","dry","other")
```

### TRUE

`TRUE()`

The value TRUE.

```text
=TRUE()
```

### XOR

`XOR(true or false, [more]...)`

TRUE if an odd number of them are true.

- *true or false*: a comparison such as C2>5, or a cell that is TRUE or FALSE
- *more* (can be left out): another comparison

```text
=XOR(C2>1,C3>1)
```

## Look up functions

Finding a value in a table, and cells by where they are.

### ADDRESS

`ADDRESS(row, column, [kind], [letters], [sheet])`

A cell's address as text, from its row and column.

- *row*: the row's number
- *column*: the column's number: B is 2
- *kind* (can be left out): 1 for $B$3, 2 for B$3, 3 for $B3, 4 for B3
- *letters* (can be left out): FALSE writes it as R3C2
- *sheet* (can be left out): the name of a sheet to put before it

```text
=ADDRESS(3,2)
```

### AREAS

`AREAS(range)`

How many separate ranges there are in it.

- *range*: one range, or several in a bracket of their own

```text
=AREAS((A1:B2,D4))
```

### CHOOSE

`CHOOSE(which, value, [more]...)`

One of the values, by its number in the list.

- *which*: 1 for the first value, 2 for the second
- *value*: any value: a number, text or a cell
- *more* (can be left out): the next value

```text
=CHOOSE(2,"red","green","blue")
```

### COLUMN

`COLUMN([cell])`

A cell's column as a number: C is 3.

- *cell* (can be left out): the cell; the one with the formula if you leave it out

```text
=COLUMN(C5)
```

### COLUMNS

`COLUMNS(range)`

How many columns a range has.

- *range*: the cells to look at, such as B2:B6

```text
=COLUMNS(A1:E6)
```

### HLOOKUP

`HLOOKUP(find, table, row, [near])`

Finds a value along a table's top row, and gives what is below it.

- *find*: the value to look for in the top row
- *table*: the whole table
- *row*: which of its rows to give, from 1
- *near* (can be left out): FALSE for just that value, TRUE or nothing for the nearest below it

```text
=HLOOKUP("Cost",A1:E6,3,FALSE)
```

### HYPERLINK

`HYPERLINK(address, [words])`

A link to click on.

- *address*: where it goes
- *words* (can be left out): what the cell shows

```text
=HYPERLINK("https://www.riscosopen.org","RISC OS")
```

### INDEX

`INDEX(range, row, [column], [area])`

The cell at a row and column of a range.

- *range*: the cells to look at, such as B2:B6
- *row*: which row of the range, from 1; 0 for them all
- *column* (can be left out): which column of the range, from 1
- *area* (can be left out): which range, when there are several in brackets

```text
=INDEX(A2:C6,3,1)
```

### INDIRECT

`INDIRECT(address, [letters])`

The cell that a text names.

- *address*: an address as text, such as "C2"
- *letters* (can be left out): FALSE if it is written as R2C3

```text
=INDIRECT("C"&2)
```

### LOOKUP

`LOOKUP(find, look in, [give])`

Finds a value in a sorted list, and gives what goes with it.

- *find*: the value to look for
- *look in*: the list, sorted upwards
- *give* (can be left out): a list as long, with the answers

```text
=LOOKUP(3,{1,2,3,4},{"a","b","c","d"})
```

### MATCH

`MATCH(find, look in, [kind])`

Where a value is in a list, counted from 1.

- *find*: the value to look for
- *look in*: one row or one column
- *kind* (can be left out): 0 for just that value, 1 or nothing for the nearest below in a sorted list, -1 for the nearest above

```text
=MATCH("Cheese",A2:A6,0)
```

### OFFSET

`OFFSET(cell, down, across, [height], [width])`

The cells so far down and across from another.

- *cell*: where to count from
- *down*: how many rows down; a minus number goes up
- *across*: how many columns across; a minus number goes left
- *height* (can be left out): how many rows to take
- *width* (can be left out): how many columns to take

```text
=SUM(OFFSET(C1,1,0,5,1))
```

### ROW

`ROW([cell])`

A cell's row number.

- *cell* (can be left out): the cell; the one with the formula if you leave it out

```text
=ROW(C5)
```

### ROWS

`ROWS(range)`

How many rows a range has.

- *range*: the cells to look at, such as B2:B6

```text
=ROWS(A1:E6)
```

### TRANSPOSE

`TRANSPOSE(range)`

The range turned round: its rows become columns.

- *range*: the cells to look at, such as B2:B6

```text
=COLUMNS(TRANSPOSE(A2:A6))
```

### TRIMRANGE

`TRIMRANGE(range, [rows], [columns])`

The range without the empty rows and columns round its edge.

- *range*: the cells to look at, such as B2:B6
- *rows* (can be left out): 0 none, 1 at the top, 2 at the foot, 3 both
- *columns* (can be left out): 0 none, 1 at the left, 2 at the right, 3 both

```text
=ROWS(TRIMRANGE(A1:A20))
```

### VLOOKUP

`VLOOKUP(find, table, column, [near])`

Finds a value in a table's first column, and gives what is beside it.

- *find*: the value to look for in the first column
- *table*: the whole table
- *column*: which of its columns to give, from 1
- *near* (can be left out): FALSE for just that value, TRUE or nothing for the nearest below it

```text
=VLOOKUP("Cheese",A2:C6,3,FALSE)
```

### XLOOKUP

`XLOOKUP(find, look in, give, [if none], [kind], [direction])`

Finds a value in one column, and gives what is beside it in another.

- *find*: the value to look for
- *look in*: the column to look in
- *give*: the column with the answers, just as tall
- *if none* (can be left out): what to give when nothing is found
- *kind* (can be left out): 0 for just that value, -1 or the next below, 1 or the next above, 2 with * and ?
- *direction* (can be left out): 1 from the first, -1 from the last

```text
=XLOOKUP("Cheese",A2:A6,C2:C6,"none")
```

### XMATCH

`XMATCH(find, look in, [kind], [direction])`

Where a value is in a list, counted from 1.

- *find*: the value to look for
- *look in*: one row or one column
- *kind* (can be left out): 0 for just that value, -1 or the next below, 1 or the next above, 2 with * and ?
- *direction* (can be left out): 1 from the first, -1 from the last

```text
=XMATCH("Cheese",A2:A6)
```

## Text functions

Joining, cutting, changing and making text.

### ARABIC

`ARABIC(text)`

The number that a Roman numeral stands for.

- *text*: a Roman numeral in quotes

```text
=ARABIC("MCMXCIX")
```

### ARRAYTOTEXT

`ARRAYTOTEXT(list, [style])`

All the values of a range as one text.

- *list*: a range or a list of values
- *style* (can be left out): 0 is plain, 1 has brackets and quotes

```text
=ARRAYTOTEXT(A2:A4)
```

### ASC

`ASC(text)`

Wide East Asian letters made the ordinary width.

- *text*: some text in quotes, or a cell that has text

```text
=ASC("ABC")
```

### BAHTTEXT

`BAHTTEXT(number)`

A sum of money written out in Thai words.

- *number*: a number, or a cell that has one

```text
=BAHTTEXT(5)
```

### CHAR

`CHAR(code)`

The character with this code.

- *code*: a number from 1 to 255: 10 is a new line

```text
=CHAR(65)
```

### CLEAN

`CLEAN(text)`

The text without characters that cannot be printed.

- *text*: some text in quotes, or a cell that has text

```text
=CLEAN("Bread"&CHAR(7))
```

### CODE

`CODE(text)`

The code of the text's first character.

- *text*: some text in quotes, or a cell that has text

```text
=CODE("A")
```

### CONCAT

`CONCAT(text, [more]...)`

All the pieces joined into one text. It takes ranges too.

- *text*: some text in quotes, or a cell that has text
- *more* (can be left out): another piece of text, or a range

```text
=CONCAT(A2," from the ",B2)
```

### DBCS

`DBCS(text)`

Ordinary letters made the wide East Asian width.

- *text*: some text in quotes, or a cell that has text

```text
=DBCS("ABC")
```

### DOLLAR

`DOLLAR(number, [places])`

A number as text, written as dollars.

- *number*: a number, or a cell that has one
- *places* (can be left out): how many figures after the point; 0 for none

```text
=DOLLAR(1234.567,2)
```

### ENCODEURL

`ENCODEURL(text)`

The text made fit to go in a web address.

- *text*: some text in quotes, or a cell that has text

```text
=ENCODEURL("fish & chips")
```

### EXACT

`EXACT(text, second)`

TRUE if two texts are just the same, capitals too.

- *text*: some text in quotes, or a cell that has text
- *second*: the text to compare it with

```text
=EXACT("Bread","bread")
```

### FILTERXML

`FILTERXML(xml, path)`

A piece of an XML text, by its XPath. !Ledger cannot read XML, so it gives an error.

- *xml*: the XML as text
- *path*: the XPath of the piece

```text
=FILTERXML("<a><b>7</b></a>","//b")
```

### FIND

`FIND(find, text, [start at])`

Where one text is in another. Capitals matter.

- *find*: the text to look for
- *text*: the text to look in
- *start at* (can be left out): the place to begin, counted from 1

```text
=FIND("e","Cheese")
```

### FINDB

`FINDB(find, text, [start at])`

The same as FIND, counted in bytes.

- *find*: the text to look for
- *text*: the text to look in
- *start at* (can be left out): the place to begin, counted from 1

```text
=FINDB("e","Cheese")
```

### FIXED

`FIXED(number, [places], [no commas])`

A number as text, with so many places.

- *number*: a number, or a cell that has one
- *places* (can be left out): how many figures after the point; 0 for none
- *no commas* (can be left out): TRUE leaves out the commas between thousands

```text
=FIXED(1234.567,1)
```

### JIS

`JIS(text)`

Ordinary letters made the wide East Asian width.

- *text*: some text in quotes, or a cell that has text

```text
=JIS("ABC")
```

### LEFT

`LEFT(text, [characters])`

The first characters of a text.

- *text*: some text in quotes, or a cell that has text
- *characters* (can be left out): how many, 1 if you leave it out

```text
=LEFT(A2,3)
```

### LEFTB

`LEFTB(text, [bytes])`

The same as LEFT, counted in bytes.

- *text*: some text in quotes, or a cell that has text
- *bytes* (can be left out): how many bytes

```text
=LEFTB(A2,3)
```

### LEN

`LEN(text)`

How many characters a text has.

- *text*: some text in quotes, or a cell that has text

```text
=LEN(A2)
```

### LENB

`LENB(text)`

How many bytes a text has.

- *text*: some text in quotes, or a cell that has text

```text
=LENB(A2)
```

### LOWER

`LOWER(text)`

The text in small letters.

- *text*: some text in quotes, or a cell that has text

```text
=LOWER("Bread")
```

### MID

`MID(text, start at, characters)`

Characters from the middle of a text.

- *text*: some text in quotes, or a cell that has text
- *start at*: the place to begin, counted from 1
- *characters*: how many characters

```text
=MID("Cheddar",4,3)
```

### MIDB

`MIDB(text, start at, bytes)`

The same as MID, counted in bytes.

- *text*: some text in quotes, or a cell that has text
- *start at*: the place to begin, counted from 1
- *bytes*: how many bytes

```text
=MIDB("Cheddar",4,3)
```

### NUMBERVALUE

`NUMBERVALUE(text, [point], [thousands])`

The number that some text says, with the marks you name.

- *text*: some text in quotes, or a cell that has text
- *point* (can be left out): the mark before the decimal places
- *thousands* (can be left out): the mark between thousands

```text
=NUMBERVALUE("2.500,27",",",".")
```

### PHONETIC

`PHONETIC(cell)`

The reading marks of Japanese text, or the text itself.

- *cell*: a cell with text

```text
=PHONETIC(A2)
```

### PROPER

`PROPER(text)`

The text with a capital at the start of each word.

- *text*: some text in quotes, or a cell that has text

```text
=PROPER("brown bread")
```

### REGEXEXTRACT

`REGEXEXTRACT(text, pattern, [which], [case])`

The part of a text that a pattern matches.

- *text*: some text in quotes, or a cell that has text
- *pattern*: a regular expression, such as "[0-9]+"
- *which* (can be left out): 0 the first match, 1 all of them, 2 the groups of the first
- *case* (can be left out): 0 if capitals matter, 1 if they do not

```text
=REGEXEXTRACT("Room 101","[0-9]+")
```

### REGEXREPLACE

`REGEXREPLACE(text, pattern, new, [which], [case])`

A text with what a pattern matches replaced.

- *text*: some text in quotes, or a cell that has text
- *pattern*: a regular expression, such as "[0-9]+"
- *new*: what goes in its place
- *which* (can be left out): which match to replace, 0 for them all
- *case* (can be left out): 0 if capitals matter, 1 if they do not

```text
=REGEXREPLACE("Room 101","[0-9]+","5")
```

### REGEXTEST

`REGEXTEST(text, pattern, [case])`

TRUE if a pattern matches any of the text.

- *text*: some text in quotes, or a cell that has text
- *pattern*: a regular expression, such as "[0-9]+"
- *case* (can be left out): 0 if capitals matter, 1 if they do not

```text
=REGEXTEST("Room 101","[0-9]+")
```

### REPLACE

`REPLACE(text, start at, characters, new)`

A text with some of its characters, by their place, replaced.

- *text*: some text in quotes, or a cell that has text
- *start at*: the place to begin, counted from 1
- *characters*: how many characters
- *new*: what goes in their place

```text
=REPLACE("Brown bread",1,5,"White")
```

### REPLACEB

`REPLACEB(text, start at, bytes, new)`

The same as REPLACE, counted in bytes.

- *text*: some text in quotes, or a cell that has text
- *start at*: the place to begin, counted from 1
- *bytes*: how many bytes
- *new*: what goes in their place

```text
=REPLACEB("Brown bread",1,5,"White")
```

### REPT

`REPT(text, times)`

The text over and over again.

- *text*: some text in quotes, or a cell that has text
- *times*: how many times

```text
=REPT("*",E2)
```

### RIGHT

`RIGHT(text, [characters])`

The last characters of a text.

- *text*: some text in quotes, or a cell that has text
- *characters* (can be left out): how many, 1 if you leave it out

```text
=RIGHT(A2,3)
```

### RIGHTB

`RIGHTB(text, [bytes])`

The same as RIGHT, counted in bytes.

- *text*: some text in quotes, or a cell that has text
- *bytes* (can be left out): how many bytes

```text
=RIGHTB(A2,3)
```

### ROMAN

`ROMAN(number, [form])`

A number as a Roman numeral.

- *number*: a number, or a cell that has one
- *form* (can be left out): 0 is the usual way, up to 4 for shorter ones

```text
=ROMAN(2026)
```

### SEARCH

`SEARCH(find, text, [start at])`

Where one text is in another. Capitals do not matter, and * and ? stand for others.

- *find*: the text to look for
- *text*: the text to look in
- *start at* (can be left out): the place to begin, counted from 1

```text
=SEARCH("CH","Cheese")
```

### SEARCHB

`SEARCHB(find, text, [start at])`

The same as SEARCH, counted in bytes.

- *find*: the text to look for
- *text*: the text to look in
- *start at* (can be left out): the place to begin, counted from 1

```text
=SEARCHB("CH","Cheese")
```

### SUBSTITUTE

`SUBSTITUTE(text, old, new, [which])`

A text with one piece of it changed for another.

- *text*: some text in quotes, or a cell that has text
- *old*: the piece to change
- *new*: what goes in its place
- *which* (can be left out): which one to change; all of them if you leave it out

```text
=SUBSTITUTE("brown bread","brown","white")
```

### T

`T(value)`

The value if it is text, else nothing.

- *value*: any value: a number, text or a cell

```text
=T(A2)
```

### TEXT

`TEXT(value, format)`

A number or a date as text, written the way you say.

- *value*: a number, a date or a cell
- *format*: how to write it, such as "0.00", "#,##0" or "d mmmm yyyy"

```text
=TEXT(C5,"0.00")
```

### TEXTAFTER

`TEXTAFTER(text, divider, [which], [case], [end too], [if none])`

What comes after a mark in a text.

- *text*: some text in quotes, or a cell that has text
- *divider*: the text that parts the pieces, such as "," or " "
- *which* (can be left out): which of the marks, 1 if you leave it out; -1 is the last
- *case* (can be left out): 0 if capitals matter, 1 if they do not
- *end too* (can be left out): 1 takes the end of the text as a mark
- *if none* (can be left out): what to give when nothing is found

```text
=TEXTAFTER("Baker Street"," ")
```

### TEXTBEFORE

`TEXTBEFORE(text, divider, [which], [case], [end too], [if none])`

What comes before a mark in a text.

- *text*: some text in quotes, or a cell that has text
- *divider*: the text that parts the pieces, such as "," or " "
- *which* (can be left out): which of the marks, 1 if you leave it out; -1 is the last
- *case* (can be left out): 0 if capitals matter, 1 if they do not
- *end too* (can be left out): 1 takes the end of the text as a mark
- *if none* (can be left out): what to give when nothing is found

```text
=TEXTBEFORE("Baker Street"," ")
```

### TEXTJOIN

`TEXTJOIN(divider, skip empty, text, [more]...)`

Pieces of text joined, with a mark between them.

- *divider*: what goes between them, such as ", "
- *skip empty*: TRUE leaves empty cells out
- *text*: the first piece, or a range
- *more* (can be left out): another piece or range

```text
=TEXTJOIN(", ",TRUE,A2:A4)
```

### TEXTSPLIT

`TEXTSPLIT(text, divider, [row divider], [skip empty], [case], [fill])`

A text cut into cells at each mark.

- *text*: some text in quotes, or a cell that has text
- *divider*: the mark between columns
- *row divider* (can be left out): the mark between rows
- *skip empty* (can be left out): TRUE leaves empty pieces out
- *case* (can be left out): 0 if capitals matter, 1 if they do not
- *fill* (can be left out): what goes in cells with nothing

```text
=INDEX(TEXTSPLIT("a,b,c",","),2)
```

### TRIM

`TRIM(text)`

The text without spaces at its ends, and one between words.

- *text*: some text in quotes, or a cell that has text

```text
=TRIM("  brown   bread ")
```

### UNICHAR

`UNICHAR(code)`

The character with this Unicode number.

- *code*: the character's number

```text
=UNICHAR(163)
```

### UNICODE

`UNICODE(text)`

The Unicode number of the text's first character.

- *text*: some text in quotes, or a cell that has text

```text
=UNICODE("A")
```

### UPPER

`UPPER(text)`

The text in capitals.

- *text*: some text in quotes, or a cell that has text

```text
=UPPER("Bread")
```

### USDOLLAR

`USDOLLAR(number, [places])`

A number as text, written as American dollars.

- *number*: a number, or a cell that has one
- *places* (can be left out): how many figures after the point; 0 for none

```text
=USDOLLAR(1234.567,2)
```

### VALUE

`VALUE(text)`

The number that some text says.

- *text*: a number, date or time in quotes

```text
=VALUE("12.50")
```

### VALUETOTEXT

`VALUETOTEXT(value, [style])`

Any value as text.

- *value*: any value: a number, text or a cell
- *style* (can be left out): 0 is plain, 1 puts quotes round text

```text
=VALUETOTEXT(C5)
```

### WEBSERVICE

`WEBSERVICE(address)`

What a web address answers. !Ledger does not go on the network, so it gives an error.

- *address*: a web address in quotes

```text
=WEBSERVICE("https://www.example.com")
```

## Dates functions

Dates and times, and the days between them.

### DATE

`DATE(year, month, day)`

The date with this year, month and day.

- *year*: the year in full, such as 2026
- *month*: 1 to 12; 13 is January of the next year
- *day*: the day of the month; 0 is the last day of the month before

```text
=DATE(2026,12,25)
```

### DATEDIF

`DATEDIF(start, end, unit)`

How long it is between two dates, in whole days, months or years.

- *start*: the first date
- *end*: the last date
- *unit*: "d" for days, "m" for months, "y" for years

```text
=DATEDIF(D2,D6,"d")
```

### DATEVALUE

`DATEVALUE(text)`

The date that some text says.

- *text*: a date in quotes

```text
=DATEVALUE("2026-12-25")
```

### DAY

`DAY(date)`

The day of the month, 1 to 31.

- *date*: a date, such as a cell with one or DATE(2026,1,5)

```text
=DAY(D2)
```

### DAYS

`DAYS(end, start)`

How many days there are between two dates.

- *end*: the last date
- *start*: the first date

```text
=DAYS(D6,D2)
```

### DAYS360

`DAYS360(start, end, [european])`

The days between two dates, with every month taken as 30 days.

- *start*: the first date
- *end*: the last date
- *european* (can be left out): TRUE counts the European way

```text
=DAYS360(D2,D6)
```

### EDATE

`EDATE(start, months)`

The same day, so many months later.

- *start*: the first date
- *months*: how many months on; a minus number goes back

```text
=EDATE(D2,1)
```

### EOMONTH

`EOMONTH(start, months)`

The last day of the month, so many months later.

- *start*: the first date
- *months*: how many months on; 0 is this month

```text
=EOMONTH(D2,0)
```

### HOUR

`HOUR(time)`

The hour of a time, 0 to 23.

- *time*: a time, or a cell with one

```text
=HOUR("14:35")
```

### ISOWEEKNUM

`ISOWEEKNUM(date)`

The week of the year as most of Europe counts it.

- *date*: a date, such as a cell with one or DATE(2026,1,5)

```text
=ISOWEEKNUM(D2)
```

### MINUTE

`MINUTE(time)`

The minutes of a time, 0 to 59.

- *time*: a time, or a cell with one

```text
=MINUTE("14:35")
```

### MONTH

`MONTH(date)`

The month, 1 to 12.

- *date*: a date, such as a cell with one or DATE(2026,1,5)

```text
=MONTH(D6)
```

### NETWORKDAYS

`NETWORKDAYS(start, end, [holidays])`

The working days from one date to another, both counted.

- *start*: the first date
- *end*: the last date
- *holidays* (can be left out): a range of dates that are not working days

```text
=NETWORKDAYS(D2,D6)
```

### NETWORKDAYS.INTL

`NETWORKDAYS.INTL(start, end, [weekend], [holidays])`

The working days between two dates, with the weekend you say.

- *start*: the first date
- *end*: the last date
- *weekend* (can be left out): which days are the weekend: 1 is Saturday and Sunday, 2 Sunday and Monday, 7 Friday and Saturday
- *holidays* (can be left out): a range of dates that are not working days

```text
=NETWORKDAYS.INTL(D2,D6,7)
```

### NOW

`NOW()`

The date and the time now.

```text
=NOW()
```

### SECOND

`SECOND(time)`

The seconds of a time, 0 to 59.

- *time*: a time, or a cell with one

```text
=SECOND("14:35:20")
```

### TIME

`TIME(hour, minute, second)`

The time of day with this hour, minute and second.

- *hour*: 0 to 23
- *minute*: 0 to 59
- *second*: 0 to 59

```text
=TIME(14,35,0)
```

### TIMEVALUE

`TIMEVALUE(text)`

The time that some text says.

- *text*: a time in quotes

```text
=TIMEVALUE("14:35")
```

### TODAY

`TODAY()`

Today's date.

```text
=TODAY()
```

### WEEKDAY

`WEEKDAY(date, [kind])`

The day of the week as a number, Sunday being 1.

- *date*: a date, such as a cell with one or DATE(2026,1,5)
- *kind* (can be left out): 1 or nothing makes Sunday 1, 2 makes Monday 1

```text
=WEEKDAY(D2)
```

### WEEKNUM

`WEEKNUM(date, [kind])`

The week of the year.

- *date*: a date, such as a cell with one or DATE(2026,1,5)
- *kind* (can be left out): 1 or nothing begins weeks on Sunday, 2 on Monday

```text
=WEEKNUM(D2)
```

### WORKDAY

`WORKDAY(start, days, [holidays])`

The date so many working days later.

- *start*: the first date
- *days*: how many working days on; a minus number goes back
- *holidays* (can be left out): a range of dates that are not working days

```text
=WORKDAY(D2,10)
```

### WORKDAY.INTL

`WORKDAY.INTL(start, days, [weekend], [holidays])`

The date so many working days later, with the weekend you say.

- *start*: the first date
- *days*: how many working days on; a minus number goes back
- *weekend* (can be left out): which days are the weekend: 1 is Saturday and Sunday, 2 Sunday and Monday, 7 Friday and Saturday
- *holidays* (can be left out): a range of dates that are not working days

```text
=WORKDAY.INTL(D2,10,7)
```

### YEAR

`YEAR(date)`

The year.

- *date*: a date, such as a cell with one or DATE(2026,1,5)

```text
=YEAR(D2)
```

### YEARFRAC

`YEARFRAC(start, end, [day count])`

The time between two dates as part of a year.

- *start*: the first date
- *end*: the last date
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=YEARFRAC(D2,D6)
```

## Money functions

Loans, savings, investments and what things lose in value.

### ACCRINT

`ACCRINT(issued, first, bought, coupon, face, frequency, [day count], [from issue])`

The interest a security has earned so far, when it pays interest regularly.

- *issued*: the date the security was issued
- *first*: the date of its first interest
- *bought*: the date the security is bought
- *coupon*: the interest it pays in a year, such as 5%
- *face*: its face value
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month
- *from issue* (can be left out): TRUE or nothing counts from the date of issue

```text
=ACCRINT(DATE(2026,1,1),DATE(2026,7,1),DATE(2026,4,1),6%,1000,2)
```

### ACCRINTM

`ACCRINTM(issued, matures, coupon, [face], [day count])`

The interest a security has earned, when it is all paid at the end.

- *issued*: the date the security was issued
- *matures*: the date the security is paid back
- *coupon*: the interest it pays in a year, such as 5%
- *face* (can be left out): its face value, 1000 if you leave it out
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=ACCRINTM(DATE(2026,1,1),DATE(2026,7,1),6%,1000)
```

### AMORDEGRC

`AMORDEGRC(cost, bought, first end, scrap, period, rate, [day count])`

What an asset loses in a period by the French falling method.

- *cost*: what it cost when new
- *bought*: the date it was bought
- *first end*: the date the first period ends
- *scrap*: what it is worth at the end of its life
- *period*: which period to work out: 0 is the part from the date bought to the first end
- *rate*: how much it loses in a year, such as 15%
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=AMORDEGRC(2400,DATE(2026,8,19),DATE(2026,12,31),300,1,15%,1)
```

### AMORLINC

`AMORLINC(cost, bought, first end, scrap, period, rate, [day count])`

What an asset loses in a period by the French straight method.

- *cost*: what it cost when new
- *bought*: the date it was bought
- *first end*: the date the first period ends
- *scrap*: what it is worth at the end of its life
- *period*: which period to work out: 0 is the part from the date bought to the first end
- *rate*: how much it loses in a year, such as 15%
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=AMORLINC(2400,DATE(2026,8,19),DATE(2026,12,31),300,1,15%,1)
```

### COUPDAYBS

`COUPDAYBS(bought, matures, frequency, [day count])`

The days from the last interest to the day it was bought.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=COUPDAYBS(DATE(2026,1,25),DATE(2027,11,15),2,1)
```

### COUPDAYS

`COUPDAYS(bought, matures, frequency, [day count])`

The days in the interest period it was bought in.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=COUPDAYS(DATE(2026,1,25),DATE(2027,11,15),2,1)
```

### COUPDAYSNC

`COUPDAYSNC(bought, matures, frequency, [day count])`

The days from when it was bought to the next interest.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=COUPDAYSNC(DATE(2026,1,25),DATE(2027,11,15),2,1)
```

### COUPNCD

`COUPNCD(bought, matures, frequency, [day count])`

The date of the next interest after it was bought.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=COUPNCD(DATE(2026,1,25),DATE(2027,11,15),2,1)
```

### COUPNUM

`COUPNUM(bought, matures, frequency, [day count])`

How many times it will still pay interest.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=COUPNUM(DATE(2026,1,25),DATE(2027,11,15),2,1)
```

### COUPPCD

`COUPPCD(bought, matures, frequency, [day count])`

The date of the last interest before it was bought.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=COUPPCD(DATE(2026,1,25),DATE(2027,11,15),2,1)
```

### CUMIPMT

`CUMIPMT(rate, periods, present, first, last, when)`

The interest paid on a loan between two payments.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *periods*: how many payments there are in all
- *present*: what it is worth now: the sum lent or put by
- *first*: the first payment to count
- *last*: the last payment to count
- *when*: 1 if you pay at the start of each period, 0 or nothing at the end

```text
=CUMIPMT(9%/12,360,125000,13,24,0)
```

### CUMPRINC

`CUMPRINC(rate, periods, present, first, last, when)`

How much of a loan is paid off between two payments.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *periods*: how many payments there are in all
- *present*: what it is worth now: the sum lent or put by
- *first*: the first payment to count
- *last*: the last payment to count
- *when*: 1 if you pay at the start of each period, 0 or nothing at the end

```text
=CUMPRINC(9%/12,360,125000,13,24,0)
```

### DB

`DB(cost, scrap, life, period, [months])`

What a thing loses in one period, a fixed share of what is left.

- *cost*: what it cost when new
- *scrap*: what it is worth at the end of its life
- *life*: how many periods it is used for
- *period*: which period to work out, counted from 1
- *months* (can be left out): how many months the first year has

```text
=DB(1000,100,5,1)
```

### DDB

`DDB(cost, scrap, life, period, [factor])`

What a thing loses in one period, at twice the even rate.

- *cost*: what it cost when new
- *scrap*: what it is worth at the end of its life
- *life*: how many periods it is used for
- *period*: which period to work out, counted from 1
- *factor* (can be left out): how many times the even rate, 2 if you leave it out

```text
=DDB(2400,300,10,1)
```

### DISC

`DISC(bought, matures, price, repaid, [day count])`

The discount rate of a security.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *price*: the price for each 100 of its face value
- *repaid*: what is paid back for each 100 of its face value
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=DISC(DATE(2026,1,25),DATE(2026,6,15),97.975,100,1)
```

### DOLLARDE

`DOLLARDE(price, parts)`

A price in fractions as a decimal one: 1.02 in sixteenths is 1.125.

- *price*: the price, its fraction after the point
- *parts*: how many parts make a whole, such as 16 or 32

```text
=DOLLARDE(1.02,16)
```

### DOLLARFR

`DOLLARFR(price, parts)`

A decimal price as one in fractions.

- *price*: the price as a decimal
- *parts*: how many parts make a whole, such as 16 or 32

```text
=DOLLARFR(1.125,16)
```

### DURATION

`DURATION(bought, matures, coupon, yield, frequency, [day count])`

How long, on average, a security takes to pay its money back, in years.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *coupon*: the interest it pays in a year, such as 5%
- *yield*: what it yields in a year, such as 6%
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=DURATION(DATE(2026,7,1),DATE(2048,1,1),8%,9%,2,1)
```

### EFFECT

`EFFECT(rate, times)`

The interest you really get in a year, once interest earns interest.

- *rate*: the year's rate as it is quoted
- *times*: how many times a year it is added

```text
=EFFECT(5.25%,4)
```

### EUROCONVERT

`EUROCONVERT(number, from, to, [full], [figures])`

A sum in an old European currency turned into the euro, or back.

- *number*: a number, or a cell that has one
- *from*: a currency's code, such as "DEM"
- *to*: the code wanted, such as "EUR"
- *full* (can be left out): TRUE does not round
- *figures* (can be left out): how many figures the step through the euro keeps

```text
=EUROCONVERT(1,"DEM","EUR")
```

### FV

`FV(rate, periods, payment, [present], [when])`

What regular savings will have grown to.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *periods*: how many payments there are in all
- *payment*: what is paid each period; money you pay out is a minus number
- *present* (can be left out): what is there to begin with, as a minus number
- *when* (can be left out): 1 if you pay at the start of each period, 0 or nothing at the end

```text
=FV(6%/12,12,-100)
```

### FVSCHEDULE

`FVSCHEDULE(sum, rates)`

What a sum grows to when the interest changes each year.

- *sum*: what you begin with
- *rates*: each year's interest in turn

```text
=FVSCHEDULE(1000,{0.05,0.04,0.06})
```

### INTRATE

`INTRATE(bought, matures, paid, repaid, [day count])`

The interest rate of a security that is paid all at the end.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *paid*: what was paid for it
- *repaid*: what will be paid back
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=INTRATE(DATE(2026,2,15),DATE(2026,5,15),1000000,1014420,2)
```

### IPMT

`IPMT(rate, period, periods, present, [future], [when])`

How much of one payment is interest.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *period*: which payment, counted from 1
- *periods*: how many payments there are in all
- *present*: what it is worth now: the sum lent or put by
- *future* (can be left out): what is to be left after the last payment; 0 if you leave it out
- *when* (can be left out): 1 if you pay at the start of each period, 0 or nothing at the end

```text
=IPMT(10%/12,1,36,8000)
```

### IRR

`IRR(payments, [guess])`

The rate of return of a string of yearly payments.

- *payments*: the sums in order, what you pay out as minus numbers
- *guess* (can be left out): a first guess at the answer, 10% if you leave it out

```text
=IRR({-70000,12000,15000,18000,21000,26000})
```

### ISPMT

`ISPMT(rate, period, periods, present)`

The interest in one period of a loan paid off in equal parts.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *period*: which period, counted from 0
- *periods*: how many payments there are in all
- *present*: what it is worth now: the sum lent or put by

```text
=ISPMT(10%/12,1,36,8000)
```

### MDURATION

`MDURATION(bought, matures, coupon, yield, frequency, [day count])`

How much a security's price moves when its yield does.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *coupon*: the interest it pays in a year, such as 5%
- *yield*: what it yields in a year, such as 6%
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=MDURATION(DATE(2026,1,1),DATE(2034,1,1),8%,9%,2,1)
```

### MIRR

`MIRR(payments, cost of money, earned)`

The rate of return, when what comes in is invested again.

- *payments*: the sums in order, what you pay out as minus numbers
- *cost of money*: the rate you pay on what you borrow
- *earned*: the rate you earn on what comes in

```text
=MIRR({-120000,39000,30000,21000,37000,46000},10%,12%)
```

### NOMINAL

`NOMINAL(rate, times)`

The year's rate to quote, from the interest you really get.

- *rate*: the interest you really get in a year
- *times*: how many times a year it is added

```text
=NOMINAL(5.3543%,4)
```

### NPER

`NPER(rate, payment, present, [future], [when])`

How many payments it takes to pay a loan off.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *payment*: what is paid each period; money you pay out is a minus number
- *present*: what it is worth now: the sum lent or put by
- *future* (can be left out): what is to be left after the last payment; 0 if you leave it out
- *when* (can be left out): 1 if you pay at the start of each period, 0 or nothing at the end

```text
=NPER(12%/12,-100,1000)
```

### NPV

`NPV(rate, payment, [more]...)`

What payments to come are worth today.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *payment*: the sum at the end of the first year
- *more* (can be left out): the next year's sum

```text
=NPV(10%,-10000,3000,4200,6800)
```

### ODDFPRICE

`ODDFPRICE(bought, matures, issued, first, coupon, yield, repaid, frequency, [day count])`

The price of a security whose first interest period is a different length.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *issued*: the date the security was issued
- *first*: the date of its first interest
- *coupon*: the interest it pays in a year, such as 5%
- *yield*: what it yields in a year, such as 6%
- *repaid*: what is paid back for each 100 of its face value
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=ODDFPRICE(DATE(2008,11,11),DATE(2021,3,1),DATE(2008,10,15),DATE(2009,3,
  1),7.85%,6.25%,100,2,1)
```

### ODDFYIELD

`ODDFYIELD(bought, matures, issued, first, coupon, price, repaid, frequency, [day count])`

The yield of a security whose first interest period is a different length.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *issued*: the date the security was issued
- *first*: the date of its first interest
- *coupon*: the interest it pays in a year, such as 5%
- *price*: the price for each 100 of its face value
- *repaid*: what is paid back for each 100 of its face value
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=ODDFYIELD(DATE(2008,11,11),DATE(2021,3,1),DATE(2008,10,15),DATE(2009,3,
  1),5.75%,84.5,100,2,0)
```

### ODDLPRICE

`ODDLPRICE(bought, matures, last, coupon, yield, repaid, frequency, [day count])`

The price of a security whose last interest period is a different length.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *last*: the date of its last interest before it matures
- *coupon*: the interest it pays in a year, such as 5%
- *yield*: what it yields in a year, such as 6%
- *repaid*: what is paid back for each 100 of its face value
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=ODDLPRICE(DATE(2008,2,7),DATE(2008,6,15),DATE(2007,10,15),3.75%,4.05%,
  100,2,0)
```

### ODDLYIELD

`ODDLYIELD(bought, matures, last, coupon, price, repaid, frequency, [day count])`

The yield of a security whose last interest period is a different length.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *last*: the date of its last interest before it matures
- *coupon*: the interest it pays in a year, such as 5%
- *price*: the price for each 100 of its face value
- *repaid*: what is paid back for each 100 of its face value
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=ODDLYIELD(DATE(2008,4,20),DATE(2008,6,15),DATE(2007,12,24),3.75%,99.875,
  100,2,0)
```

### PDURATION

`PDURATION(rate, present, future)`

How many periods a sum takes to grow to another.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *present*: what it is worth now: the sum lent or put by
- *future*: what it is to grow to

```text
=PDURATION(2.5%,2000,2200)
```

### PMT

`PMT(rate, periods, present, [future], [when])`

The regular payment that pays off a loan.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *periods*: how many payments there are in all
- *present*: what it is worth now: the sum lent or put by
- *future* (can be left out): what is to be left after the last payment; 0 if you leave it out
- *when* (can be left out): 1 if you pay at the start of each period, 0 or nothing at the end

```text
=PMT(6%/12,24,5000)
```

### PPMT

`PPMT(rate, period, periods, present, [future], [when])`

How much of one payment goes to pay off the loan.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *period*: which payment, counted from 1
- *periods*: how many payments there are in all
- *present*: what it is worth now: the sum lent or put by
- *future* (can be left out): what is to be left after the last payment; 0 if you leave it out
- *when* (can be left out): 1 if you pay at the start of each period, 0 or nothing at the end

```text
=PPMT(10%/12,1,24,2000)
```

### PRICE

`PRICE(bought, matures, coupon, yield, repaid, frequency, [day count])`

The price of a security that pays interest regularly.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *coupon*: the interest it pays in a year, such as 5%
- *yield*: what it yields in a year, such as 6%
- *repaid*: what is paid back for each 100 of its face value
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=PRICE(DATE(2026,2,15),DATE(2035,11,15),5.75%,6.5%,100,2,0)
```

### PRICEDISC

`PRICEDISC(bought, matures, discount, repaid, [day count])`

The price of a security sold at a discount.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *discount*: its discount rate
- *repaid*: what is paid back for each 100 of its face value
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=PRICEDISC(DATE(2026,2,16),DATE(2026,3,1),5.25%,100,2)
```

### PRICEMAT

`PRICEMAT(bought, matures, issued, coupon, yield, [day count])`

The price of a security that pays its interest at the end.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *issued*: the date the security was issued
- *coupon*: the interest it pays in a year, such as 5%
- *yield*: what it yields in a year, such as 6%
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=PRICEMAT(DATE(2026,2,15),DATE(2026,4,13),DATE(2025,11,11),6.1%,6.1%,0)
```

### PV

`PV(rate, periods, payment, [future], [when])`

What regular payments are worth today.

- *rate*: the interest for one period: a year's rate of 6% paid monthly is 6%/12
- *periods*: how many payments there are in all
- *payment*: what is paid each period; money you pay out is a minus number
- *future* (can be left out): what is to be left after the last payment; 0 if you leave it out
- *when* (can be left out): 1 if you pay at the start of each period, 0 or nothing at the end

```text
=PV(6%/12,24,-200)
```

### RATE

`RATE(periods, payment, present, [future], [when], [guess])`

The interest a loan charges in each period.

- *periods*: how many payments there are in all
- *payment*: what is paid each period; money you pay out is a minus number
- *present*: what it is worth now: the sum lent or put by
- *future* (can be left out): what is to be left after the last payment; 0 if you leave it out
- *when* (can be left out): 1 if you pay at the start of each period, 0 or nothing at the end
- *guess* (can be left out): a first guess at the answer, 10% if you leave it out

```text
=RATE(48,-200,8000)
```

### RECEIVED

`RECEIVED(bought, matures, paid, discount, [day count])`

What is paid back in the end for what you put in.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *paid*: what was paid for it
- *discount*: its discount rate
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=RECEIVED(DATE(2026,2,15),DATE(2026,5,15),1000000,5.75%,2)
```

### RRI

`RRI(periods, present, future)`

The steady rate at which a sum grew to another.

- *periods*: how many payments there are in all
- *present*: what it is worth now: the sum lent or put by
- *future*: what it grew to

```text
=RRI(96,10000,11000)
```

### SLN

`SLN(cost, scrap, life)`

What a thing loses each period, the same every time.

- *cost*: what it cost when new
- *scrap*: what it is worth at the end of its life
- *life*: how many periods it is used for

```text
=SLN(3000,750,10)
```

### SYD

`SYD(cost, scrap, life, period)`

What a thing loses in one period, less each time.

- *cost*: what it cost when new
- *scrap*: what it is worth at the end of its life
- *life*: how many periods it is used for
- *period*: which period to work out, counted from 1

```text
=SYD(30000,7500,10,1)
```

### TBILLEQ

`TBILLEQ(bought, matures, discount)`

A Treasury bill's yield, to compare with a bond's.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *discount*: its discount rate

```text
=TBILLEQ(DATE(2026,3,31),DATE(2026,6,1),9.14%)
```

### TBILLPRICE

`TBILLPRICE(bought, matures, discount)`

A Treasury bill's price.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *discount*: its discount rate

```text
=TBILLPRICE(DATE(2026,3,31),DATE(2026,6,1),9%)
```

### TBILLYIELD

`TBILLYIELD(bought, matures, price)`

A Treasury bill's yield.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *price*: the price for each 100 of its face value

```text
=TBILLYIELD(DATE(2026,3,31),DATE(2026,6,1),98.45)
```

### VDB

`VDB(cost, scrap, life, from, to, [factor], [no change])`

What a thing loses between two times, at a falling rate.

- *cost*: what it cost when new
- *scrap*: what it is worth at the end of its life
- *life*: how many periods it is used for
- *from*: the time to begin, 0 when new
- *to*: the time to stop
- *factor* (can be left out): how many times the even rate, 2 if you leave it out
- *no change* (can be left out): TRUE never changes to the even rate

```text
=VDB(2400,300,10,0,1)
```

### XIRR

`XIRR(payments, dates, [guess])`

The rate of return of payments on any dates.

- *payments*: the sums, what you pay out as minus numbers
- *dates*: the date of each
- *guess* (can be left out): a first guess at the answer, 10% if you leave it out

```text
=XIRR({-100,60,60},{46023,46204,46388})
```

### XNPV

`XNPV(rate, payments, dates)`

What payments on any dates are worth today.

- *rate*: the interest for a year
- *payments*: the sums, what you pay out as minus numbers
- *dates*: the date of each

```text
=XNPV(9%,{-1000,600,600},{46023,46204,46388})
```

### YIELD

`YIELD(bought, matures, coupon, price, repaid, frequency, [day count])`

The yield of a security that pays interest regularly.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *coupon*: the interest it pays in a year, such as 5%
- *price*: the price for each 100 of its face value
- *repaid*: what is paid back for each 100 of its face value
- *frequency*: how many times a year it pays interest: 1, 2 or 4
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=YIELD(DATE(2026,2,15),DATE(2034,11,15),5.75%,95.04,100,2,0)
```

### YIELDDISC

`YIELDDISC(bought, matures, price, repaid, [day count])`

The yearly yield of a security sold at a discount.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *price*: the price for each 100 of its face value
- *repaid*: what is paid back for each 100 of its face value
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=YIELDDISC(DATE(2026,2,16),DATE(2026,3,1),99.795,100,2)
```

### YIELDMAT

`YIELDMAT(bought, matures, issued, coupon, price, [day count])`

The yearly yield of a security that pays its interest at the end.

- *bought*: the date the security is bought
- *matures*: the date the security is paid back
- *issued*: the date the security was issued
- *coupon*: the interest it pays in a year, such as 5%
- *price*: the price for each 100 of its face value
- *day count* (can be left out): how days are counted: 0 is a 30-day month and a 360-day year, 1 the real days, 2 and 3 real days in a year of 360 or 365, 4 the European 30-day month

```text
=YIELDMAT(DATE(2026,3,15),DATE(2026,11,3),DATE(2025,11,8),6.25%,100.0123,
  0)
```

## Statistics functions

Averages, counts, spreads, tests and distributions.

### AVEDEV

`AVEDEV(numbers, [more]...)`

How far the numbers are from their average, on average.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=AVEDEV(C2:C6)
```

### AVERAGE

`AVERAGE(numbers, [more]...)`

The average of the numbers. Empty cells and text are not counted.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=AVERAGE(C2:C6)
```

### AVERAGEA

`AVERAGEA(values, [more]...)`

The average, with text and FALSE counted as 0 and TRUE as 1.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=AVERAGEA(C2:C6)
```

### AVERAGEIF

`AVERAGEIF(range, test, [average])`

The average of the cells that pass a test.

- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"
- *average* (can be left out): the cells to average, if they are not the ones tested

```text
=AVERAGEIF(B2:B6,"Dairy",C2:C6)
```

### AVERAGEIFS

`AVERAGEIFS(average, range, test, [range, test]...)`

The average of the cells that pass every one of several tests.

- *average*: the cells to average
- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"
- *range* (can be left out): the cells to look at, such as B2:B6
- *test* (can be left out): what a cell must be: a value, or a comparison in quotes such as ">2"

```text
=AVERAGEIFS(C2:C6,B2:B6,"Dairy",E2:E6,">1")
```

### BETA.DIST

`BETA.DIST(x, alpha, beta, cumulative, [lowest], [highest])`

The beta distribution.

- *x*: the value to work it out for
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here
- *lowest* (can be left out): the least that x can be, 0 if you leave it out
- *highest* (can be left out): the most that x can be, 1 if you leave it out

```text
=BETA.DIST(0.4,2,3,TRUE)
```

### BETA.INV

`BETA.INV(chance, alpha, beta, [lowest], [highest])`

The value that a beta distribution stays below with this chance.

- *chance*: a probability from 0 to 1
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *lowest* (can be left out): the least it can be, 0 if you leave it out
- *highest* (can be left out): the most it can be, 1 if you leave it out

```text
=BETA.INV(0.5,2,3)
```

### BINOM.DIST

`BINOM.DIST(successes, trials, chance, cumulative)`

The chance of so many successes in so many tries.

- *successes*: how many go well
- *trials*: how many tries
- *chance*: the chance that one goes well
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=BINOM.DIST(6,10,0.5,FALSE)
```

### BINOM.DIST.RANGE

`BINOM.DIST.RANGE(trials, chance, successes, [up to])`

The chance that the successes are so many, or between two numbers.

- *trials*: how many tries
- *chance*: the chance that one goes well
- *successes*: how many go well, or the fewest
- *up to* (can be left out): the most

```text
=BINOM.DIST.RANGE(60,0.75,45,50)
```

### BINOM.INV

`BINOM.INV(trials, chance, limit)`

The fewest successes whose chance adds up to the limit.

- *trials*: how many tries
- *chance*: the chance that one goes well
- *limit*: a probability from 0 to 1

```text
=BINOM.INV(100,0.5,0.75)
```

### CHISQ.DIST

`CHISQ.DIST(x, freedom, cumulative)`

The chi-squared distribution.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=CHISQ.DIST(0.5,1,TRUE)
```

### CHISQ.DIST.RT

`CHISQ.DIST.RT(x, freedom)`

The chance that chi-squared is more than x.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more

```text
=CHISQ.DIST.RT(18.307,10)
```

### CHISQ.INV

`CHISQ.INV(chance, freedom)`

The value that chi-squared stays below with this chance.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more

```text
=CHISQ.INV(0.93,1)
```

### CHISQ.INV.RT

`CHISQ.INV.RT(chance, freedom)`

The value that chi-squared goes above with this chance.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more

```text
=CHISQ.INV.RT(0.05,10)
```

### CHISQ.TEST

`CHISQ.TEST(counted, expected)`

How likely it is that counts differ this much from what was expected by luck alone.

- *counted*: the counts you have
- *expected*: the counts you would expect

```text
=CHISQ.TEST({58,35},{45,48})
```

### CONFIDENCE.NORM

`CONFIDENCE.NORM(risk, deviation, size)`

How far a sample's average may be from the true one.

- *risk*: 0.05 for 95% certainty
- *deviation*: its standard deviation, more than 0
- *size*: how many were sampled

```text
=CONFIDENCE.NORM(0.05,2.5,50)
```

### CONFIDENCE.T

`CONFIDENCE.T(risk, deviation, size)`

The same by Student's t, for a small sample.

- *risk*: 0.05 for 95% certainty
- *deviation*: its standard deviation, more than 0
- *size*: how many were sampled

```text
=CONFIDENCE.T(0.05,1,50)
```

### CORREL

`CORREL(list, second)`

How closely two lists go together: 1 exactly, 0 not at all, -1 opposite.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=CORREL(C2:C6,E2:E6)
```

### COUNT

`COUNT(values, [more]...)`

How many of the cells have numbers in them.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): more cells to count

```text
=COUNT(C2:C6)
```

### COUNTA

`COUNTA(values, [more]...)`

How many of the cells have anything in them.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): more cells to count

```text
=COUNTA(A2:A6)
```

### COUNTBLANK

`COUNTBLANK(range)`

How many of the cells are empty.

- *range*: the cells to look at, such as B2:B6

```text
=COUNTBLANK(A1:A8)
```

### COUNTIF

`COUNTIF(range, test)`

How many of the cells pass a test.

- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"

```text
=COUNTIF(B2:B6,"Dairy")
```

### COUNTIFS

`COUNTIFS(range, test, [range, test]...)`

How many rows pass every one of several tests.

- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"
- *range* (can be left out): the cells to look at, such as B2:B6
- *test* (can be left out): what a cell must be: a value, or a comparison in quotes such as ">2"

```text
=COUNTIFS(B2:B6,"Dairy",C2:C6,">1")
```

### COVARIANCE.P

`COVARIANCE.P(list, second)`

How two whole lists vary together.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=COVARIANCE.P(C2:C6,E2:E6)
```

### COVARIANCE.S

`COVARIANCE.S(list, second)`

How two lists vary together, when they are samples of something larger.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=COVARIANCE.S(C2:C6,E2:E6)
```

### DEVSQ

`DEVSQ(numbers, [more]...)`

The squares of how far each number is from the average, added up.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=DEVSQ(C2:C6)
```

### EXPON.DIST

`EXPON.DIST(x, per unit, cumulative)`

The exponential distribution, for how long until something happens.

- *x*: the value to work it out for
- *per unit*: how many are expected in one unit of time
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=EXPON.DIST(0.2,10,TRUE)
```

### F.DIST

`F.DIST(x, freedom, freedom 2, cumulative)`

The F distribution.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more
- *freedom 2*: the degrees of freedom of the number below the line
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=F.DIST(15.2069,6,4,TRUE)
```

### F.DIST.RT

`F.DIST.RT(x, freedom, freedom 2)`

The chance that F is more than x.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more
- *freedom 2*: the degrees of freedom of the number below the line

```text
=F.DIST.RT(15.2069,6,4)
```

### F.INV

`F.INV(chance, freedom, freedom 2)`

The value that F stays below with this chance.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more
- *freedom 2*: the degrees of freedom of the number below the line

```text
=F.INV(0.01,6,4)
```

### F.INV.RT

`F.INV.RT(chance, freedom, freedom 2)`

The value that F goes above with this chance.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more
- *freedom 2*: the degrees of freedom of the number below the line

```text
=F.INV.RT(0.01,6,4)
```

### F.TEST

`F.TEST(list, second)`

How likely it is that two lists are spread equally wide.

- *list*: a range or a list of values
- *second*: another list

```text
=F.TEST({6,7,9,15,21},{20,28,31,38,40})
```

### FISHER

`FISHER(x)`

Fisher's transformation of a correlation.

- *x*: a correlation, between -1 and 1

```text
=FISHER(0.75)
```

### FISHERINV

`FISHERINV(y)`

The correlation that Fisher's transformation was made from.

- *y*: what FISHER gave

```text
=FISHERINV(0.972955)
```

### FORECAST.ETS

`FORECAST.ETS(date, values, dates, [season], [gaps], [same date])`

What comes next in figures that rise, fall and repeat with the seasons.

- *date*: the date to forecast
- *values*: the figures so far
- *dates*: the date of each
- *season* (can be left out): how many dates make a season, 1 for none
- *gaps* (can be left out): 1 or nothing fills in missing dates, 0 takes them as nought
- *same date* (can be left out): how to join figures of the same date, 1 for the average

```text
=FORECAST.ETS(7,{1,2,3,4,5,6},{1,2,3,4,5,6},1)
```

### FORECAST.ETS.CONFINT

`FORECAST.ETS.CONFINT(date, values, dates, [certainty], [season], [gaps], [same date])`

How far FORECAST.ETS may be out.

- *date*: the date to forecast
- *values*: the figures so far
- *dates*: the date of each
- *certainty* (can be left out): 0.95 for 95%
- *season* (can be left out): how many dates make a season, 1 for none
- *gaps* (can be left out): 1 or nothing fills in missing dates
- *same date* (can be left out): how to join figures of the same date

```text
=FORECAST.ETS.CONFINT(7,{1,2.2,2.9,4.1,5,6.2},{1,2,3,4,5,6},0.95,1)
```

### FORECAST.ETS.SEASONALITY

`FORECAST.ETS.SEASONALITY(values, dates, [gaps], [same date])`

How many dates make a season in the figures.

- *values*: the figures so far
- *dates*: the date of each
- *gaps* (can be left out): 1 or nothing fills in missing dates
- *same date* (can be left out): how to join figures of the same date

```text
=FORECAST.ETS.SEASONALITY({1,5,1,5,1,5,1,5},{1,2,3,4,5,6,7,8})
```

### FORECAST.ETS.STAT

`FORECAST.ETS.STAT(values, dates, which, [season], [gaps], [same date])`

One of the figures behind FORECAST.ETS.

- *values*: the figures so far
- *dates*: the date of each
- *which*: 1 to 3 the smoothing used, 4 to 7 how far out it is, 8 the step between dates
- *season* (can be left out): how many dates make a season, 1 for none
- *gaps* (can be left out): 1 or nothing fills in missing dates
- *same date* (can be left out): how to join figures of the same date

```text
=FORECAST.ETS.STAT({1,2.2,2.9,4.1,5,6.2},{1,2,3,4,5,6},8,1)
```

### FORECAST.LINEAR

`FORECAST.LINEAR(x, ys, xs)`

What a straight line through the figures gives for x.

- *x*: the value to work it out for
- *ys*: the values that follow, such as the costs
- *xs*: the values they depend on, such as the dates

```text
=FORECAST.LINEAR(6,C2:C6,E2:E6)
```

### FREQUENCY

`FREQUENCY(numbers, limits)`

How many of the numbers fall between each limit and the next.

- *numbers*: cells, or a range such as C2:C6
- *limits*: the top of each band

```text
=INDEX(FREQUENCY(C2:C6,{1,3,5}),2)
```

### GAMMA

`GAMMA(number)`

The gamma function.

- *number*: a number, or a cell that has one

```text
=GAMMA(2.5)
```

### GAMMA.DIST

`GAMMA.DIST(x, alpha, beta, cumulative)`

The gamma distribution.

- *x*: the value to work it out for
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=GAMMA.DIST(10,9,2,TRUE)
```

### GAMMA.INV

`GAMMA.INV(chance, alpha, beta)`

The value that a gamma distribution stays below with this chance.

- *chance*: a probability from 0 to 1
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0

```text
=GAMMA.INV(0.5,9,2)
```

### GAMMALN

`GAMMALN(x)`

The natural logarithm of the gamma function.

- *x*: the value to work it out for

```text
=GAMMALN(4)
```

### GAMMALN.PRECISE

`GAMMALN.PRECISE(x)`

The same as GAMMALN.

- *x*: the value to work it out for

```text
=GAMMALN.PRECISE(4)
```

### GAUSS

`GAUSS(z)`

The chance of being between the average and z deviations above it.

- *z*: how many standard deviations

```text
=GAUSS(2)
```

### GEOMEAN

`GEOMEAN(numbers, [more]...)`

The geometric mean, for rates of growth.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=GEOMEAN(C2:C6)
```

### GROWTH

`GROWTH(ys, [xs], [new xs], [constant])`

What a curve of steady growth through the figures gives.

- *ys*: the values that follow, such as the costs
- *xs* (can be left out): the values they depend on, such as the dates
- *new xs* (can be left out): the values to work the answer out for
- *constant* (can be left out): FALSE makes the line go through nought; TRUE or nothing does not

```text
=GROWTH({1,2,4,8},{1,2,3,4},5)
```

### HARMEAN

`HARMEAN(numbers, [more]...)`

The harmonic mean, for speeds and rates.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=HARMEAN(C2:C6)
```

### HYPGEOM.DIST

`HYPGEOM.DIST(found, sample, all good, all, cumulative)`

The chance of so many good ones in a sample that is not put back.

- *found*: how many good ones are in the sample
- *sample*: how many are taken
- *all good*: how many good ones there are
- *all*: how many there are altogether
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=HYPGEOM.DIST(1,4,8,20,FALSE)
```

### INTERCEPT

`INTERCEPT(ys, xs)`

Where a straight line through the figures crosses the axis.

- *ys*: the values that follow, such as the costs
- *xs*: the values they depend on, such as the dates

```text
=INTERCEPT(C2:C6,E2:E6)
```

### KURT

`KURT(numbers, [more]...)`

How heavy the ends of a set of numbers are, beside a normal curve.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=KURT(C2:C6)
```

### LARGE

`LARGE(numbers, rank)`

The nth largest of the numbers.

- *numbers*: cells, or a range such as C2:C6
- *rank*: 1 for the largest, 2 for the next

```text
=LARGE(C2:C6,2)
```

### LINEST

`LINEST(ys, [xs], [constant], [figures])`

The slope and height of the straight line that fits best.

- *ys*: the values that follow, such as the costs
- *xs* (can be left out): the values they depend on, such as the dates
- *constant* (can be left out): FALSE makes the line go through nought; TRUE or nothing does not
- *figures* (can be left out): TRUE to give figures on how good the fit is as well

```text
=INDEX(LINEST({1,9,5,7},{0,4,2,3}),1)
```

### LOGEST

`LOGEST(ys, [xs], [constant], [figures])`

The curve of steady growth that fits best.

- *ys*: the values that follow, such as the costs
- *xs* (can be left out): the values they depend on, such as the dates
- *constant* (can be left out): FALSE makes the line go through nought; TRUE or nothing does not
- *figures* (can be left out): TRUE to give figures on how good the fit is as well

```text
=INDEX(LOGEST({1,2,4,8},{1,2,3,4}),1)
```

### LOGNORM.DIST

`LOGNORM.DIST(x, mean, deviation, cumulative)`

The distribution of a number whose logarithm is normal.

- *x*: the value to work it out for
- *mean*: the average of the logarithm
- *deviation*: its standard deviation, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=LOGNORM.DIST(4,3.5,1.2,TRUE)
```

### LOGNORM.INV

`LOGNORM.INV(chance, mean, deviation)`

The value that such a number stays below with this chance.

- *chance*: a probability from 0 to 1
- *mean*: the average of the logarithm
- *deviation*: its standard deviation, more than 0

```text
=LOGNORM.INV(0.5,3.5,1.2)
```

### MAX

`MAX(numbers, [more]...)`

The largest of the numbers.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MAX(C2:C6)
```

### MAXA

`MAXA(values, [more]...)`

The largest, with text and FALSE counted as 0 and TRUE as 1.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MAXA(C2:C6)
```

### MAXIFS

`MAXIFS(largest of, range, test, [range, test]...)`

The largest number in the rows that pass every test.

- *largest of*: the numbers to choose from
- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"
- *range* (can be left out): the cells to look at, such as B2:B6
- *test* (can be left out): what a cell must be: a value, or a comparison in quotes such as ">2"

```text
=MAXIFS(C2:C6,B2:B6,"Dairy")
```

### MEDIAN

`MEDIAN(numbers, [more]...)`

The number in the middle when they are put in order.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MEDIAN(C2:C6)
```

### MIN

`MIN(numbers, [more]...)`

The smallest of the numbers.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MIN(C2:C6)
```

### MINA

`MINA(values, [more]...)`

The smallest, with text and FALSE counted as 0 and TRUE as 1.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MINA(C2:C6)
```

### MINIFS

`MINIFS(smallest of, range, test, [range, test]...)`

The smallest number in the rows that pass every test.

- *smallest of*: the numbers to choose from
- *range*: the cells to look at, such as B2:B6
- *test*: what a cell must be: a value, or a comparison in quotes such as ">2"
- *range* (can be left out): the cells to look at, such as B2:B6
- *test* (can be left out): what a cell must be: a value, or a comparison in quotes such as ">2"

```text
=MINIFS(C2:C6,B2:B6,"Dairy")
```

### MODE.MULT

`MODE.MULT(numbers, [more]...)`

The numbers that come up most often, when there are several.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MODE.MULT(E2:E6)
```

### MODE.SNGL

`MODE.SNGL(numbers, [more]...)`

The number that comes up most often.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MODE.SNGL(E2:E6)
```

### NEGBINOM.DIST

`NEGBINOM.DIST(failures, successes, chance, cumulative)`

The chance of so many failures before so many successes.

- *failures*: how many go badly
- *successes*: how many go well
- *chance*: the chance that one goes well
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=NEGBINOM.DIST(10,5,0.25,FALSE)
```

### NORM.DIST

`NORM.DIST(x, mean, deviation, cumulative)`

The normal distribution.

- *x*: the value to work it out for
- *mean*: the average of the distribution
- *deviation*: its standard deviation, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=NORM.DIST(42,40,1.5,TRUE)
```

### NORM.INV

`NORM.INV(chance, mean, deviation)`

The value that a normal distribution stays below with this chance.

- *chance*: a probability from 0 to 1
- *mean*: the average of the distribution
- *deviation*: its standard deviation, more than 0

```text
=NORM.INV(0.9,40,1.5)
```

### NORM.S.DIST

`NORM.S.DIST(z, cumulative)`

The normal distribution with average 0 and deviation 1.

- *z*: how many standard deviations from the average
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=NORM.S.DIST(1.33,TRUE)
```

### NORM.S.INV

`NORM.S.INV(chance)`

The number of deviations it stays below with this chance.

- *chance*: a probability from 0 to 1

```text
=NORM.S.INV(0.9)
```

### PEARSON

`PEARSON(list, second)`

How closely two lists go together, as CORREL gives it.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=PEARSON(C2:C6,E2:E6)
```

### PERCENTILE.EXC

`PERCENTILE.EXC(numbers, share)`

The value that this share of the numbers is below, with 0 and 1 left out.

- *numbers*: cells, or a range such as C2:C6
- *share*: 0.9 for the value that nine in ten are below

```text
=PERCENTILE.EXC(C2:C6,0.5)
```

### PERCENTILE.INC

`PERCENTILE.INC(numbers, share)`

The value that this share of the numbers is below.

- *numbers*: cells, or a range such as C2:C6
- *share*: 0.9 for the value that nine in ten are below

```text
=PERCENTILE.INC(C2:C6,0.9)
```

### PERCENTRANK.EXC

`PERCENTRANK.EXC(numbers, x, [significance])`

How far up the numbers x comes, with 0 and 1 left out.

- *numbers*: cells, or a range such as C2:C6
- *x*: the value to work it out for
- *significance* (can be left out): how many figures the answer has; 3 if you leave it out

```text
=PERCENTRANK.EXC(C2:C6,2.35)
```

### PERCENTRANK.INC

`PERCENTRANK.INC(numbers, x, [significance])`

How far up the numbers x comes, from 0 to 1.

- *numbers*: cells, or a range such as C2:C6
- *x*: the value to work it out for
- *significance* (can be left out): how many figures the answer has; 3 if you leave it out

```text
=PERCENTRANK.INC(C2:C6,2.35)
```

### PERMUT

`PERMUT(things, chosen)`

How many ways there are to choose some of them, when the order matters.

- *things*: how many there are
- *chosen*: how many are taken

```text
=PERMUT(10,3)
```

### PERMUTATIONA

`PERMUTATIONA(things, chosen)`

The same, when a thing may be chosen more than once.

- *things*: how many there are
- *chosen*: how many are taken

```text
=PERMUTATIONA(3,2)
```

### PHI

`PHI(x)`

The height of the normal curve at x.

- *x*: the value to work it out for

```text
=PHI(0.75)
```

### POISSON.DIST

`POISSON.DIST(x, mean, cumulative)`

The chance of so many events, when you know how many to expect.

- *x*: how many events
- *mean*: how many you expect
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=POISSON.DIST(2,5,TRUE)
```

### PROB

`PROB(xs, chances, lowest, [highest])`

The chance that a value is one of these, or between two.

- *xs*: the values there can be
- *chances*: the chance of each, adding up to 1
- *lowest*: the least it may be
- *highest* (can be left out): the most it may be

```text
=PROB({0,1,2,3},{0.2,0.3,0.1,0.4},1,3)
```

### QUARTILE.EXC

`QUARTILE.EXC(numbers, quarter)`

The value a quarter, half or three quarters of the way up, the ends left out.

- *numbers*: cells, or a range such as C2:C6
- *quarter*: 1 the lower quarter, 2 the middle, 3 the upper

```text
=QUARTILE.EXC(C2:C6,1)
```

### QUARTILE.INC

`QUARTILE.INC(numbers, quarter)`

The value a quarter, half or three quarters of the way up.

- *numbers*: cells, or a range such as C2:C6
- *quarter*: 0 the smallest, 1 the lower quarter, 2 the middle, 3 the upper, 4 the largest

```text
=QUARTILE.INC(C2:C6,1)
```

### RANK.AVG

`RANK.AVG(number, numbers, [order])`

Where a number comes in a list, with those that tie sharing the place.

- *number*: a number, or a cell that has one
- *numbers*: cells, or a range such as C2:C6
- *order* (can be left out): 0 or nothing counts from the largest, 1 from the smallest

```text
=RANK.AVG(E4,E2:E6)
```

### RANK.EQ

`RANK.EQ(number, numbers, [order])`

Where a number comes in a list: 1 is the largest.

- *number*: a number, or a cell that has one
- *numbers*: cells, or a range such as C2:C6
- *order* (can be left out): 0 or nothing counts from the largest, 1 from the smallest

```text
=RANK.EQ(C2,C2:C6)
```

### RSQ

`RSQ(ys, xs)`

How much of the change in one list the other explains, from 0 to 1.

- *ys*: the values that follow, such as the costs
- *xs*: the values they depend on, such as the dates

```text
=RSQ(C2:C6,E2:E6)
```

### SKEW

`SKEW(numbers, [more]...)`

How lopsided a sample is: above 0, the long end is upwards.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=SKEW(C2:C6)
```

### SKEW.P

`SKEW.P(numbers, [more]...)`

How lopsided the numbers are, taken as all there are.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=SKEW.P(C2:C6)
```

### SLOPE

`SLOPE(ys, xs)`

How steep the straight line through the figures is.

- *ys*: the values that follow, such as the costs
- *xs*: the values they depend on, such as the dates

```text
=SLOPE(C2:C6,E2:E6)
```

### SMALL

`SMALL(numbers, rank)`

The nth smallest of the numbers.

- *numbers*: cells, or a range such as C2:C6
- *rank*: 1 for the smallest, 2 for the next

```text
=SMALL(C2:C6,2)
```

### STANDARDIZE

`STANDARDIZE(x, mean, deviation)`

How many deviations x is from the average.

- *x*: the value to work it out for
- *mean*: the average of the distribution
- *deviation*: its standard deviation, more than 0

```text
=STANDARDIZE(42,40,1.5)
```

### STDEV.P

`STDEV.P(numbers, [more]...)`

How spread out the numbers are, taken as all there are.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=STDEV.P(C2:C6)
```

### STDEV.S

`STDEV.S(numbers, [more]...)`

How spread out the numbers are, taken as a sample of more.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=STDEV.S(C2:C6)
```

### STDEVA

`STDEVA(values, [more]...)`

The same as STDEV.S, with text counted as 0 and TRUE as 1.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=STDEVA(C2:C6)
```

### STDEVPA

`STDEVPA(values, [more]...)`

The same as STDEV.P, with text counted as 0 and TRUE as 1.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=STDEVPA(C2:C6)
```

### STEYX

`STEYX(ys, xs)`

How far the figures are from the straight line through them.

- *ys*: the values that follow, such as the costs
- *xs*: the values they depend on, such as the dates

```text
=STEYX(C2:C6,E2:E6)
```

### T.DIST

`T.DIST(x, freedom, cumulative)`

Student's t distribution.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=T.DIST(60,1,TRUE)
```

### T.DIST.2T

`T.DIST.2T(x, freedom)`

The chance that t is further from nought than x, either way.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more

```text
=T.DIST.2T(1.96,60)
```

### T.DIST.RT

`T.DIST.RT(x, freedom)`

The chance that t is more than x.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more

```text
=T.DIST.RT(1.96,60)
```

### T.INV

`T.INV(chance, freedom)`

The value that t stays below with this chance.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more

```text
=T.INV(0.75,2)
```

### T.INV.2T

`T.INV.2T(chance, freedom)`

The value that t is further from nought than, either way, with this chance.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more

```text
=T.INV.2T(0.0546,60)
```

### T.TEST

`T.TEST(list, second, tails, kind)`

How likely it is that two lists have the same average.

- *list*: a range or a list of values
- *second*: another list
- *tails*: 1 for one end of the curve, 2 for both
- *kind*: 1 for pairs, 2 for lists spread equally wide, 3 for others

```text
=T.TEST({3,4,5,8,9},{6,19,3,2,14},2,1)
```

### TREND

`TREND(ys, [xs], [new xs], [constant])`

What the straight line through the figures gives.

- *ys*: the values that follow, such as the costs
- *xs* (can be left out): the values they depend on, such as the dates
- *new xs* (can be left out): the values to work the answer out for
- *constant* (can be left out): FALSE makes the line go through nought; TRUE or nothing does not

```text
=TREND({1,2,3,4},{1,2,3,4},5)
```

### TRIMMEAN

`TRIMMEAN(numbers, share)`

The average with some of the largest and smallest left out.

- *numbers*: cells, or a range such as C2:C6
- *share*: how much to leave out: 0.4 is a fifth at each end

```text
=TRIMMEAN(C2:C6,0.4)
```

### VAR.P

`VAR.P(numbers, [more]...)`

The variance of the numbers, taken as all there are.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=VAR.P(C2:C6)
```

### VAR.S

`VAR.S(numbers, [more]...)`

The variance of the numbers, taken as a sample of more.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=VAR.S(C2:C6)
```

### VARA

`VARA(values, [more]...)`

The same as VAR.S, with text counted as 0 and TRUE as 1.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=VARA(C2:C6)
```

### VARPA

`VARPA(values, [more]...)`

The same as VAR.P, with text counted as 0 and TRUE as 1.

- *values*: the cells to look at, such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=VARPA(C2:C6)
```

### WEIBULL.DIST

`WEIBULL.DIST(x, alpha, beta, cumulative)`

The Weibull distribution, for how long things last.

- *x*: the value to work it out for
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=WEIBULL.DIST(105,20,100,TRUE)
```

### Z.TEST

`Z.TEST(numbers, x, [deviation])`

How likely it is that the true average is more than x.

- *numbers*: cells, or a range such as C2:C6
- *x*: the average to test
- *deviation* (can be left out): its standard deviation, more than 0

```text
=Z.TEST(C2:C6,2)
```

## Lists functions

Functions whose answer is a list or a table, and those that make one.

### BYCOL

`BYCOL(list, lambda)`

A LAMBDA worked out for each column in turn.

- *list*: a range or a list of values
- *lambda*: a LAMBDA with one name, which is the column

```text
=SUM(BYCOL(C2:C6,LAMBDA(c,MAX(c))))
```

### BYROW

`BYROW(list, lambda)`

A LAMBDA worked out for each row in turn.

- *list*: a range or a list of values
- *lambda*: a LAMBDA with one name, which is the row

```text
=SUM(BYROW(C2:C6,LAMBDA(r,MAX(r))))
```

### CHOOSECOLS

`CHOOSECOLS(list, column, [more]...)`

Only the columns you name, in the order you name them.

- *list*: a range or a list of values
- *column*: a column's number, from 1; -1 is the last
- *more* (can be left out): another column's number

```text
=INDEX(CHOOSECOLS(A2:C6,3,1),1,2)
```

### CHOOSEROWS

`CHOOSEROWS(list, row, [more]...)`

Only the rows you name, in the order you name them.

- *list*: a range or a list of values
- *row*: a row's number, from 1; -1 is the last
- *more* (can be left out): another row's number

```text
=CHOOSEROWS(A2:A6,-1)
```

### DROP

`DROP(list, rows, [columns])`

A list without its first rows, or its last with a minus number.

- *list*: a range or a list of values
- *rows*: how many rows to leave out
- *columns* (can be left out): how many columns to leave out

```text
=INDEX(DROP(A2:A6,2),1)
```

### EXPAND

`EXPAND(list, rows, [columns], [fill])`

A list made larger, its new cells filled.

- *list*: a range or a list of values
- *rows*: how many rows it is to have
- *columns* (can be left out): how many columns it is to have
- *fill* (can be left out): what goes in the new cells

```text
=ROWS(EXPAND(A2:A6,8,1,"-"))
```

### FILTER

`FILTER(list, keep, [if none])`

Only the rows that pass a test.

- *list*: a range or a list of values
- *keep*: a comparison over a range as tall as the list, such as B2:B6="Dairy"
- *if none* (can be left out): what to give when nothing is found

```text
=SUM(FILTER(C2:C6,B2:B6="Dairy"))
```

### GROUPBY

`GROUPBY(groups, values, function, [headings], [totals], [order], [keep], [related])`

A table of totals, one row for each different group.

- *groups*: the column that says which group a row is in
- *values*: the figures
- *function*: SUM, AVERAGE, COUNT or a LAMBDA, with no brackets
- *headings* (can be left out): whether the ranges have headings, 0 to 3
- *totals* (can be left out): 0 for no totals, 1 for one at the foot
- *order* (can be left out): the column to sort by, a minus number downwards
- *keep* (can be left out): which rows to take
- *related* (can be left out): 0 or 1, whether the groups are one inside another

```text
=INDEX(GROUPBY(B2:B6,C2:C6,SUM),1,2)
```

### HSTACK

`HSTACK(list, [more]...)`

Lists put side by side as one.

- *list*: a range or a list of values
- *more* (can be left out): another list, to go on the right

```text
=COLUMNS(HSTACK(A2:A6,C2:C6))
```

### MAKEARRAY

`MAKEARRAY(rows, columns, lambda)`

A list made by a LAMBDA from each row and column number.

- *rows*: how many rows
- *columns*: how many columns
- *lambda*: a LAMBDA with two names, the row and the column

```text
=SUM(MAKEARRAY(3,3,LAMBDA(r,c,r*c)))
```

### MAP

`MAP(list, lambda or list...)`

A LAMBDA worked out for every value of a list.

- *list*: a range or a list of values
- *lambda or list*: another list, or last of all the LAMBDA

```text
=SUM(MAP(C2:C6,LAMBDA(c,c*2)))
```

### PIVOTBY

`PIVOTBY(down, across, values, function, [headings], [row totals], [row order], [column totals], [column order], [keep], [share of])`

A table of totals, its groups down the side and across the top.

- *down*: the column whose groups go down the side
- *across*: the column whose groups go across the top
- *values*: the figures
- *function*: SUM, AVERAGE, COUNT or a LAMBDA, with no brackets
- *headings* (can be left out): whether the ranges have headings, 0 to 3
- *row totals* (can be left out): 0 for none, 1 for one
- *row order* (can be left out): the column to sort the rows by
- *column totals* (can be left out): 0 for none, 1 for one
- *column order* (can be left out): the row to sort the columns by
- *keep* (can be left out): which rows to take
- *share of* (can be left out): what PERCENTOF is a share of

```text
=ROWS(PIVOTBY(B2:B6,E2:E6,C2:C6,SUM))
```

### REDUCE

`REDUCE(begin, list, lambda)`

Goes through a list with a LAMBDA, keeping one running answer.

- *begin*: the answer to begin with
- *list*: a range or a list of values
- *lambda*: a LAMBDA with two names, the answer so far and the next value

```text
=REDUCE(0,C2:C6,LAMBDA(sum,c,sum+c))
```

### SCAN

`SCAN(begin, list, lambda)`

Goes through a list with a LAMBDA, and gives each running answer.

- *begin*: the answer to begin with
- *list*: a range or a list of values
- *lambda*: a LAMBDA with two names, the answer so far and the next value

```text
=MAX(SCAN(0,C2:C6,LAMBDA(sum,c,sum+c)))
```

### SEQUENCE

`SEQUENCE(rows, [columns], [first], [step])`

Numbers in order, down and across.

- *rows*: how many rows
- *columns* (can be left out): how many columns
- *first* (can be left out): the number to begin with, 1 if you leave it out
- *step* (can be left out): how much is added each time

```text
=SUM(SEQUENCE(10))
```

### SORT

`SORT(list, [by], [order], [across])`

The list in order.

- *list*: a range or a list of values
- *by* (can be left out): which of its columns to sort by, 1 if you leave it out
- *order* (can be left out): 1 upwards, -1 downwards
- *across* (can be left out): TRUE sorts the columns and not the rows

```text
=INDEX(SORT(A2:A6),1)
```

### SORTBY

`SORTBY(list, by, [order or by]...)`

The list in the order of another one.

- *list*: a range or a list of values
- *by*: a range as tall as the list
- *order or by* (can be left out): 1 upwards or -1 downwards, then perhaps another range

```text
=INDEX(SORTBY(A2:A6,C2:C6),1)
```

### TAKE

`TAKE(list, rows, [columns])`

The first rows of a list, or the last with a minus number.

- *list*: a range or a list of values
- *rows*: how many rows to keep
- *columns* (can be left out): how many columns to keep

```text
=INDEX(TAKE(A2:A6,-1),1)
```

### TOCOL

`TOCOL(list, [leave out], [down first])`

All the values of a range in one column.

- *list*: a range or a list of values
- *leave out* (can be left out): 1 leaves out empty cells, 2 errors, 3 both
- *down first* (can be left out): TRUE goes down each column before the next

```text
=ROWS(TOCOL(A2:C6))
```

### TOROW

`TOROW(list, [leave out], [down first])`

All the values of a range in one row.

- *list*: a range or a list of values
- *leave out* (can be left out): 1 leaves out empty cells, 2 errors, 3 both
- *down first* (can be left out): TRUE goes down each column before the next

```text
=COLUMNS(TOROW(A2:C6))
```

### UNIQUE

`UNIQUE(list, [across], [once only])`

The list with what is repeated left out.

- *list*: a range or a list of values
- *across* (can be left out): TRUE compares columns and not rows
- *once only* (can be left out): TRUE keeps only what comes up just once

```text
=ROWS(UNIQUE(B2:B6))
```

### VSTACK

`VSTACK(list, [more]...)`

Lists put one under another as one.

- *list*: a range or a list of values
- *more* (can be left out): another list, to go underneath

```text
=ROWS(VSTACK(A2:A6,A2:A3))
```

### WRAPCOLS

`WRAPCOLS(list, height, [fill])`

A list folded into columns.

- *list*: a range or a list of values
- *height*: how many values go in each column
- *fill* (can be left out): what goes in cells with nothing

```text
=COLUMNS(WRAPCOLS(A2:A6,2))
```

### WRAPROWS

`WRAPROWS(list, width, [fill])`

A list folded into rows.

- *list*: a range or a list of values
- *width*: how many values go in each row
- *fill* (can be left out): what goes in cells with nothing

```text
=ROWS(WRAPROWS(A2:A6,2))
```

## Information functions

What a cell or a value is.

### CELL

`CELL(what, [cell])`

Something about a cell: its address, row, format and so on.

- *what*: "address", "row", "col", "contents", "type", "width" or "format"
- *cell* (can be left out): the cell, or the one last changed

```text
=CELL("address",C5)
```

### ERROR.TYPE

`ERROR.TYPE(error)`

A number for the kind of error: 2 is #DIV/0!, 7 is #N/A.

- *error*: a cell that shows an error

```text
=ERROR.TYPE(NA())
```

### FORMULATEXT

`FORMULATEXT(cell)`

The formula in a cell, as text.

- *cell*: a cell with a formula

```text
=FORMULATEXT(F2)
```

### INFO

`INFO(what)`

Something about the program and the computer.

- *what*: "numfile", "recalc", "release" or "system"

```text
=INFO("numfile")
```

### ISBLANK

`ISBLANK(value)`

TRUE if the cell is empty.

- *value*: the cell to look at

```text
=ISBLANK(A9)
```

### ISERR

`ISERR(value)`

TRUE if it is any error but #N/A.

- *value*: any value: a number, text or a cell

```text
=ISERR(1/0)
```

### ISERROR

`ISERROR(value)`

TRUE if it is an error.

- *value*: any value: a number, text or a cell

```text
=ISERROR(1/0)
```

### ISEVEN

`ISEVEN(number)`

TRUE if the number is even.

- *number*: a number, or a cell that has one

```text
=ISEVEN(4)
```

### ISFORMULA

`ISFORMULA(cell)`

TRUE if the cell has a formula.

- *cell*: the cell to look at

```text
=ISFORMULA(F2)
```

### ISLOGICAL

`ISLOGICAL(value)`

TRUE if it is TRUE or FALSE.

- *value*: any value: a number, text or a cell

```text
=ISLOGICAL(C2>1)
```

### ISNA

`ISNA(value)`

TRUE if it is #N/A.

- *value*: any value: a number, text or a cell

```text
=ISNA(NA())
```

### ISNONTEXT

`ISNONTEXT(value)`

TRUE if it is anything but text.

- *value*: any value: a number, text or a cell

```text
=ISNONTEXT(C2)
```

### ISNUMBER

`ISNUMBER(value)`

TRUE if it is a number.

- *value*: any value: a number, text or a cell

```text
=ISNUMBER(C2)
```

### ISODD

`ISODD(number)`

TRUE if the number is odd.

- *number*: a number, or a cell that has one

```text
=ISODD(4)
```

### ISREF

`ISREF(value)`

TRUE if it is a cell or a range.

- *value*: any value: a number, text or a cell

```text
=ISREF(A1)
```

### ISTEXT

`ISTEXT(value)`

TRUE if it is text.

- *value*: any value: a number, text or a cell

```text
=ISTEXT(A2)
```

### N

`N(value)`

The value as a number: TRUE is 1, and text is 0.

- *value*: any value: a number, text or a cell

```text
=N(TRUE)
```

### NA

`NA()`

The error #N/A, for a figure that is not there yet.

```text
=NA()
```

### SHEET

`SHEET([sheet])`

The number of a sheet: 1 is the first.

- *sheet* (can be left out): a sheet's name in quotes, or a cell on it; this one if you leave it out

```text
=SHEET()
```

### SHEETS

`SHEETS([range])`

How many sheets there are.

- *range* (can be left out): a range over several sheets

```text
=SHEETS()
```

### TYPE

`TYPE(value)`

What kind of value it is: 1 a number, 2 text, 4 TRUE or FALSE, 16 an error, 64 a list.

- *value*: any value: a number, text or a cell

```text
=TYPE(A2)
```

## Database functions

Sums and counts of the rows of a table that meet conditions in cells of their own.

### DAVERAGE

`DAVERAGE(database, field, tests)`

The average of a column, for the rows that pass the tests.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DAVERAGE(A1:E6,"Cost",B1:B2)
```

### DCOUNT

`DCOUNT(database, [field], tests)`

How many rows that pass the tests have a number in the column.

- *database*: the whole table, with its headings
- *field* (can be left out): the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DCOUNT(A1:E6,"Cost",B1:B2)
```

### DCOUNTA

`DCOUNTA(database, [field], tests)`

How many rows that pass the tests have anything in the column.

- *database*: the whole table, with its headings
- *field* (can be left out): the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DCOUNTA(A1:E6,"Item",B1:B2)
```

### DGET

`DGET(database, field, tests)`

The one value in the column whose row passes the tests.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DGET(A1:E6,"Cost",A1:A2)
```

### DMAX

`DMAX(database, field, tests)`

The largest number in the column, of the rows that pass the tests.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DMAX(A1:E6,"Cost",B1:B2)
```

### DMIN

`DMIN(database, field, tests)`

The smallest number in the column, of the rows that pass the tests.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DMIN(A1:E6,"Cost",B1:B2)
```

### DPRODUCT

`DPRODUCT(database, field, tests)`

The numbers in the column multiplied together, for the rows that pass the tests.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DPRODUCT(A1:E6,"Number",B1:B2)
```

### DSTDEV

`DSTDEV(database, field, tests)`

The standard deviation of the rows that pass the tests, taken as a sample.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DSTDEV(A1:E6,"Cost",B1:B3)
```

### DSTDEVP

`DSTDEVP(database, field, tests)`

The standard deviation of the rows that pass the tests, taken as all there are.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DSTDEVP(A1:E6,"Cost",B1:B2)
```

### DSUM

`DSUM(database, field, tests)`

The total of a column, for the rows that pass the tests.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DSUM(A1:E6,"Cost",B1:B2)
```

### DVAR

`DVAR(database, field, tests)`

The variance of the rows that pass the tests, taken as a sample.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DVAR(A1:E6,"Cost",B1:B3)
```

### DVARP

`DVARP(database, field, tests)`

The variance of the rows that pass the tests, taken as all there are.

- *database*: the whole table, with its headings
- *field*: the column to use: its heading in quotes, or its number
- *tests*: cells with a heading and, under it, what to look for

```text
=DVARP(A1:E6,"Cost",B1:B2)
```

## Engineering functions

Units, number bases, complex numbers and Bessel functions.

### BESSELI

`BESSELI(x, order)`

The modified Bessel function In(x).

- *x*: the value to work it out for
- *order*: the function's order, a whole number

```text
=BESSELI(1.5,1)
```

### BESSELJ

`BESSELJ(x, order)`

The Bessel function Jn(x).

- *x*: the value to work it out for
- *order*: the function's order, a whole number

```text
=BESSELJ(1.9,2)
```

### BESSELK

`BESSELK(x, order)`

The modified Bessel function Kn(x).

- *x*: the value to work it out for
- *order*: the function's order, a whole number

```text
=BESSELK(1.5,1)
```

### BESSELY

`BESSELY(x, order)`

The Bessel function Yn(x).

- *x*: the value to work it out for
- *order*: the function's order, a whole number

```text
=BESSELY(2.5,1)
```

### BIN2DEC

`BIN2DEC(binary)`

A binary number as an ordinary one.

- *binary*: up to ten figures, each 0 or 1

```text
=BIN2DEC(1010)
```

### BIN2HEX

`BIN2HEX(binary, [digits])`

A binary number in hexadecimal.

- *binary*: up to ten figures, each 0 or 1
- *digits* (can be left out): how many digits to show at least

```text
=BIN2HEX(11111011)
```

### BIN2OCT

`BIN2OCT(binary, [digits])`

A binary number in octal.

- *binary*: up to ten figures, each 0 or 1
- *digits* (can be left out): how many digits to show at least

```text
=BIN2OCT(1001)
```

### BITAND

`BITAND(number, second)`

The bits that are set in both numbers.

- *number*: a number, or a cell that has one
- *second*: another whole number

```text
=BITAND(13,25)
```

### BITLSHIFT

`BITLSHIFT(number, bits)`

The number with its bits moved to the left: each place doubles it.

- *number*: a number, or a cell that has one
- *bits*: how many places to move

```text
=BITLSHIFT(4,2)
```

### BITOR

`BITOR(number, second)`

The bits that are set in either number.

- *number*: a number, or a cell that has one
- *second*: another whole number

```text
=BITOR(23,10)
```

### BITRSHIFT

`BITRSHIFT(number, bits)`

The number with its bits moved to the right: each place halves it.

- *number*: a number, or a cell that has one
- *bits*: how many places to move

```text
=BITRSHIFT(13,2)
```

### BITXOR

`BITXOR(number, second)`

The bits that are set in one number and not the other.

- *number*: a number, or a cell that has one
- *second*: another whole number

```text
=BITXOR(5,3)
```

### COMPLEX

`COMPLEX(real, imaginary, [letter])`

A complex number made from its two parts.

- *real*: its real part
- *imaginary*: its imaginary part
- *letter* (can be left out): "i" or "j"

```text
=COMPLEX(3,4)
```

### CONVERT

`CONVERT(number, from, to)`

A measure in another unit.

- *number*: a number, or a cell that has one
- *from*: its unit in quotes, such as "mi", "lbm", "C" or "gal"
- *to*: the unit wanted, such as "km", "kg", "F" or "l"

```text
=CONVERT(10,"mi","km")
```

### DEC2BIN

`DEC2BIN(number, [digits])`

A number in binary.

- *number*: a number, or a cell that has one
- *digits* (can be left out): how many digits to show at least

```text
=DEC2BIN(9,8)
```

### DEC2HEX

`DEC2HEX(number, [digits])`

A number in hexadecimal.

- *number*: a number, or a cell that has one
- *digits* (can be left out): how many digits to show at least

```text
=DEC2HEX(100,4)
```

### DEC2OCT

`DEC2OCT(number, [digits])`

A number in octal.

- *number*: a number, or a cell that has one
- *digits* (can be left out): how many digits to show at least

```text
=DEC2OCT(58)
```

### DELTA

`DELTA(number, [second])`

1 if two numbers are the same, else 0.

- *number*: a number, or a cell that has one
- *second* (can be left out): another number, 0 if you leave it out

```text
=DELTA(5,5)
```

### ERF

`ERF(from, [to])`

The error function, from nought to a number or between two.

- *from*: a number
- *to* (can be left out): another, to have what is between them

```text
=ERF(0.745)
```

### ERF.PRECISE

`ERF.PRECISE(x)`

The error function from nought to x.

- *x*: the value to work it out for

```text
=ERF.PRECISE(0.745)
```

### ERFC

`ERFC(x)`

What the error function leaves: 1 less ERF of x.

- *x*: the value to work it out for

```text
=ERFC(1)
```

### ERFC.PRECISE

`ERFC.PRECISE(x)`

The same as ERFC.

- *x*: the value to work it out for

```text
=ERFC.PRECISE(1)
```

### GESTEP

`GESTEP(number, [step])`

1 if the number is at least the step, else 0.

- *number*: a number, or a cell that has one
- *step* (can be left out): what to compare it with, 0 if you leave it out

```text
=GESTEP(5,4)
```

### HEX2BIN

`HEX2BIN(hex, [digits])`

A hexadecimal number in binary.

- *hex*: the number in quotes
- *digits* (can be left out): how many digits to show at least

```text
=HEX2BIN("F",8)
```

### HEX2DEC

`HEX2DEC(hex)`

A hexadecimal number as an ordinary one.

- *hex*: the number in quotes

```text
=HEX2DEC("FF")
```

### HEX2OCT

`HEX2OCT(hex, [digits])`

A hexadecimal number in octal.

- *hex*: the number in quotes
- *digits* (can be left out): how many digits to show at least

```text
=HEX2OCT("F",3)
```

### IMABS

`IMABS(complex)`

The size of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMABS("3+4i")
```

### IMAGINARY

`IMAGINARY(complex)`

The imaginary part of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMAGINARY("3+4i")
```

### IMARGUMENT

`IMARGUMENT(complex)`

The angle of a complex number, in radians.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMARGUMENT("3+4i")
```

### IMCONJUGATE

`IMCONJUGATE(complex)`

The complex number with its imaginary part's sign changed.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMCONJUGATE("3+4i")
```

### IMCOS

`IMCOS(complex)`

The cosine of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMCOS("1+i")
```

### IMCOSH

`IMCOSH(complex)`

The hyperbolic cosine of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMCOSH("4+3i")
```

### IMCOT

`IMCOT(complex)`

The cotangent of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMCOT("4+3i")
```

### IMCSC

`IMCSC(complex)`

The cosecant of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMCSC("4+3i")
```

### IMCSCH

`IMCSCH(complex)`

The hyperbolic cosecant of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMCSCH("4+3i")
```

### IMDIV

`IMDIV(complex, by)`

One complex number divided by another.

- *complex*: a complex number as text, such as "3+4i"
- *by*: the complex number to divide by

```text
=IMDIV("-238+240i","10+24i")
```

### IMEXP

`IMEXP(complex)`

e to the power of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMEXP("1+i")
```

### IMLN

`IMLN(complex)`

The natural logarithm of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMLN("3+4i")
```

### IMLOG10

`IMLOG10(complex)`

The logarithm to base 10 of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMLOG10("3+4i")
```

### IMLOG2

`IMLOG2(complex)`

The logarithm to base 2 of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMLOG2("3+4i")
```

### IMPOWER

`IMPOWER(complex, power)`

A complex number raised to a power.

- *complex*: a complex number as text, such as "3+4i"
- *power*: the power to raise it to

```text
=IMPOWER("2+3i",3)
```

### IMPRODUCT

`IMPRODUCT(complex, [more]...)`

Complex numbers multiplied together.

- *complex*: a complex number as text, such as "3+4i"
- *more* (can be left out): another complex number

```text
=IMPRODUCT("3+4i","5-3i")
```

### IMREAL

`IMREAL(complex)`

The real part of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMREAL("6-9i")
```

### IMSEC

`IMSEC(complex)`

The secant of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMSEC("4+3i")
```

### IMSECH

`IMSECH(complex)`

The hyperbolic secant of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMSECH("4+3i")
```

### IMSIN

`IMSIN(complex)`

The sine of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMSIN("4+3i")
```

### IMSINH

`IMSINH(complex)`

The hyperbolic sine of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMSINH("4+3i")
```

### IMSQRT

`IMSQRT(complex)`

The square root of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMSQRT("1+i")
```

### IMSUB

`IMSUB(complex, less)`

One complex number taken from another.

- *complex*: a complex number as text, such as "3+4i"
- *less*: the complex number to take away

```text
=IMSUB("13+4i","5+3i")
```

### IMSUM

`IMSUM(complex, [more]...)`

Complex numbers added up.

- *complex*: a complex number as text, such as "3+4i"
- *more* (can be left out): another complex number

```text
=IMSUM("3+4i","5-3i")
```

### IMTAN

`IMTAN(complex)`

The tangent of a complex number.

- *complex*: a complex number as text, such as "3+4i"

```text
=IMTAN("4+3i")
```

### OCT2BIN

`OCT2BIN(octal, [digits])`

An octal number in binary.

- *octal*: the number, in figures from 0 to 7
- *digits* (can be left out): how many digits to show at least

```text
=OCT2BIN(3,3)
```

### OCT2DEC

`OCT2DEC(octal)`

An octal number as an ordinary one.

- *octal*: the number, in figures from 0 to 7

```text
=OCT2DEC(54)
```

### OCT2HEX

`OCT2HEX(octal, [digits])`

An octal number in hexadecimal.

- *octal*: the number, in figures from 0 to 7
- *digits* (can be left out): how many digits to show at least

```text
=OCT2HEX(100,4)
```

## Data cubes

Figures from a data cube on a server. !Ledger has no connection to one: it keeps these formulas in a workbook that has them.

### CUBEKPIMEMBER

`CUBEKPIMEMBER(connection, name, part, [caption])`

A key figure of a data cube. !Ledger has no data cubes, so it gives an error.

- *connection*: the name of a connection to a data cube
- *name*: the key figure's name
- *part*: 1 its value, 2 its goal, 3 its state
- *caption* (can be left out): what the cell shows

```text
=CUBEKPIMEMBER("Sales","Profit",1)
```

### CUBEMEMBER

`CUBEMEMBER(connection, member, [caption])`

A member of a data cube. !Ledger has no data cubes, so it gives an error.

- *connection*: the name of a connection to a data cube
- *member*: the member's name in the cube
- *caption* (can be left out): what the cell shows

```text
=CUBEMEMBER("Sales","[Year].[2026]")
```

### CUBEMEMBERPROPERTY

`CUBEMEMBERPROPERTY(connection, member, property)`

A property of a data cube's member. !Ledger has no data cubes, so it gives an error.

- *connection*: the name of a connection to a data cube
- *member*: the member's name in the cube
- *property*: the property's name

```text
=CUBEMEMBERPROPERTY("Sales","[Year].[2026]","Name")
```

### CUBERANKEDMEMBER

`CUBERANKEDMEMBER(connection, set, rank, [caption])`

A data cube's nth member. !Ledger has no data cubes, so it gives an error.

- *connection*: the name of a connection to a data cube
- *set*: the set's name in the cube
- *rank*: which one: 1 is the first
- *caption* (can be left out): what the cell shows

```text
=CUBERANKEDMEMBER("Sales","[Year].Children",1)
```

### CUBESET

`CUBESET(connection, set, [caption], [sort order], [sort by])`

A set of a data cube's members. !Ledger has no data cubes, so it gives an error.

- *connection*: the name of a connection to a data cube
- *set*: the set's name in the cube
- *caption* (can be left out): what the cell shows
- *sort order* (can be left out): 0 as they are, 1 upwards, 2 downwards
- *sort by* (can be left out): what to sort them by

```text
=CUBESET("Sales","[Year].Children")
```

### CUBESETCOUNT

`CUBESETCOUNT(set)`

How many members a data cube's set has. !Ledger has no data cubes, so it gives an error.

- *set*: a cell with a CUBESET

```text
=CUBESETCOUNT(A1)
```

### CUBEVALUE

`CUBEVALUE(connection, [member]...)`

A figure from a data cube. !Ledger has no data cubes, so it gives an error.

- *connection*: the name of a connection to a data cube
- *member* (can be left out): a member's name in the cube

```text
=CUBEVALUE("Sales","[Year].[2026]")
```

## Older names

Names that older workbooks use. Each still works; the newer name is the better one for a new formula.

### BETADIST

`BETADIST(x, alpha, beta, [lowest], [highest])`

The older form of BETA.DIST: the chance of x or less.

- *x*: the value to work it out for
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *lowest* (can be left out): the least that x can be
- *highest* (can be left out): the most that x can be

```text
=BETADIST(0.4,2,3)
```

### BETAINV

`BETAINV(chance, alpha, beta, [lowest], [highest])`

The older name of BETA.INV.

- *chance*: a probability from 0 to 1
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *lowest* (can be left out): the least it can be
- *highest* (can be left out): the most it can be

```text
=BETAINV(0.5,2,3)
```

### BINOMDIST

`BINOMDIST(successes, trials, chance, cumulative)`

The older name of BINOM.DIST.

- *successes*: how many go well
- *trials*: how many tries
- *chance*: the chance that one goes well
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=BINOMDIST(6,10,0.5,FALSE)
```

### CHIDIST

`CHIDIST(x, freedom)`

The older name of CHISQ.DIST.RT.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more

```text
=CHIDIST(18.307,10)
```

### CHIINV

`CHIINV(chance, freedom)`

The older name of CHISQ.INV.RT.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more

```text
=CHIINV(0.05,10)
```

### CHITEST

`CHITEST(counted, expected)`

The older name of CHISQ.TEST.

- *counted*: the counts you have
- *expected*: the counts you would expect

```text
=CHITEST({58,35},{45,48})
```

### CONCATENATE

`CONCATENATE(text, [more]...)`

The older form of CONCAT, one cell at a time.

- *text*: some text in quotes, or a cell that has text
- *more* (can be left out): another piece of text

```text
=CONCATENATE(A2," ",B2)
```

### CONFIDENCE

`CONFIDENCE(risk, deviation, size)`

The older name of CONFIDENCE.NORM.

- *risk*: 0.05 for 95% certainty
- *deviation*: its standard deviation, more than 0
- *size*: how many were sampled

```text
=CONFIDENCE(0.05,2.5,50)
```

### COVAR

`COVAR(list, second)`

The older name of COVARIANCE.P.

- *list*: a range or a list of values
- *second*: another list, just as long

```text
=COVAR(C2:C6,E2:E6)
```

### CRITBINOM

`CRITBINOM(trials, chance, limit)`

The older name of BINOM.INV.

- *trials*: how many tries
- *chance*: the chance that one goes well
- *limit*: a probability from 0 to 1

```text
=CRITBINOM(100,0.5,0.75)
```

### EXPONDIST

`EXPONDIST(x, per unit, cumulative)`

The older name of EXPON.DIST.

- *x*: the value to work it out for
- *per unit*: how many are expected in one unit of time
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=EXPONDIST(0.2,10,TRUE)
```

### FDIST

`FDIST(x, freedom, freedom 2)`

The older name of F.DIST.RT.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more
- *freedom 2*: the degrees of freedom of the number below the line

```text
=FDIST(15.2069,6,4)
```

### FINV

`FINV(chance, freedom, freedom 2)`

The older name of F.INV.RT.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more
- *freedom 2*: the degrees of freedom of the number below the line

```text
=FINV(0.01,6,4)
```

### FORECAST

`FORECAST(x, ys, xs)`

The older name of FORECAST.LINEAR.

- *x*: the value to work it out for
- *ys*: the values that follow, such as the costs
- *xs*: the values they depend on, such as the dates

```text
=FORECAST(6,C2:C6,E2:E6)
```

### FTEST

`FTEST(list, second)`

The older name of F.TEST.

- *list*: a range or a list of values
- *second*: another list

```text
=FTEST({6,7,9,15,21},{20,28,31,38,40})
```

### GAMMADIST

`GAMMADIST(x, alpha, beta, cumulative)`

The older name of GAMMA.DIST.

- *x*: the value to work it out for
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=GAMMADIST(10,9,2,TRUE)
```

### GAMMAINV

`GAMMAINV(chance, alpha, beta)`

The older name of GAMMA.INV.

- *chance*: a probability from 0 to 1
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0

```text
=GAMMAINV(0.5,9,2)
```

### HYPGEOMDIST

`HYPGEOMDIST(found, sample, all good, all)`

The older form of HYPGEOM.DIST.

- *found*: how many good ones are in the sample
- *sample*: how many are taken
- *all good*: how many good ones there are
- *all*: how many there are altogether

```text
=HYPGEOMDIST(1,4,8,20)
```

### LOGINV

`LOGINV(chance, mean, deviation)`

The older name of LOGNORM.INV.

- *chance*: a probability from 0 to 1
- *mean*: the average of the logarithm
- *deviation*: its standard deviation, more than 0

```text
=LOGINV(0.5,3.5,1.2)
```

### LOGNORMDIST

`LOGNORMDIST(x, mean, deviation)`

The older form of LOGNORM.DIST.

- *x*: the value to work it out for
- *mean*: the average of the logarithm
- *deviation*: its standard deviation, more than 0

```text
=LOGNORMDIST(4,3.5,1.2)
```

### MODE

`MODE(numbers, [more]...)`

The older name of MODE.SNGL.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=MODE(E2:E6)
```

### NEGBINOMDIST

`NEGBINOMDIST(failures, successes, chance)`

The older form of NEGBINOM.DIST.

- *failures*: how many go badly
- *successes*: how many go well
- *chance*: the chance that one goes well

```text
=NEGBINOMDIST(10,5,0.25)
```

### NORMDIST

`NORMDIST(x, mean, deviation, cumulative)`

The older name of NORM.DIST.

- *x*: the value to work it out for
- *mean*: the average of the distribution
- *deviation*: its standard deviation, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=NORMDIST(42,40,1.5,TRUE)
```

### NORMINV

`NORMINV(chance, mean, deviation)`

The older name of NORM.INV.

- *chance*: a probability from 0 to 1
- *mean*: the average of the distribution
- *deviation*: its standard deviation, more than 0

```text
=NORMINV(0.9,40,1.5)
```

### NORMSDIST

`NORMSDIST(z)`

The older form of NORM.S.DIST.

- *z*: how many standard deviations from the average

```text
=NORMSDIST(1.33)
```

### NORMSINV

`NORMSINV(chance)`

The older name of NORM.S.INV.

- *chance*: a probability from 0 to 1

```text
=NORMSINV(0.9)
```

### PERCENTILE

`PERCENTILE(numbers, share)`

The older name of PERCENTILE.INC.

- *numbers*: cells, or a range such as C2:C6
- *share*: 0.9 for the value that nine in ten are below

```text
=PERCENTILE(C2:C6,0.9)
```

### PERCENTRANK

`PERCENTRANK(numbers, x, [significance])`

The older name of PERCENTRANK.INC.

- *numbers*: cells, or a range such as C2:C6
- *x*: the value to work it out for
- *significance* (can be left out): how many figures the answer has; 3 if you leave it out

```text
=PERCENTRANK(C2:C6,2.35)
```

### POISSON

`POISSON(x, mean, cumulative)`

The older name of POISSON.DIST.

- *x*: the value to work it out for
- *mean*: the average of the distribution
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=POISSON(2,5,TRUE)
```

### QUARTILE

`QUARTILE(numbers, quarter)`

The older name of QUARTILE.INC.

- *numbers*: cells, or a range such as C2:C6
- *quarter*: 1 the lower quarter, 2 the middle, 3 the upper

```text
=QUARTILE(C2:C6,1)
```

### RANK

`RANK(number, numbers, [order])`

The older name of RANK.EQ.

- *number*: a number, or a cell that has one
- *numbers*: cells, or a range such as C2:C6
- *order* (can be left out): 0 or nothing counts from the largest, 1 from the smallest

```text
=RANK(C2,C2:C6)
```

### STDEV

`STDEV(numbers, [more]...)`

The older name of STDEV.S.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=STDEV(C2:C6)
```

### STDEVP

`STDEVP(numbers, [more]...)`

The older name of STDEV.P.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=STDEVP(C2:C6)
```

### TDIST

`TDIST(x, freedom, tails)`

The older form of T.DIST.2T and T.DIST.RT.

- *x*: the value to work it out for
- *freedom*: its degrees of freedom, 1 or more
- *tails*: 1 for one end of the curve, 2 for both

```text
=TDIST(1.96,60,2)
```

### TINV

`TINV(chance, freedom)`

The older name of T.INV.2T.

- *chance*: a probability from 0 to 1
- *freedom*: its degrees of freedom, 1 or more

```text
=TINV(0.0546,60)
```

### TTEST

`TTEST(list, second, tails, kind)`

The older name of T.TEST.

- *list*: a range or a list of values
- *second*: another list
- *tails*: 1 for one end of the curve, 2 for both
- *kind*: 1 for pairs, 2 for lists spread equally wide, 3 for others

```text
=TTEST({3,4,5,8,9},{6,19,3,2,14},2,1)
```

### VAR

`VAR(numbers, [more]...)`

The older name of VAR.S.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=VAR(C2:C6)
```

### VARP

`VARP(numbers, [more]...)`

The older name of VAR.P.

- *numbers*: cells, or a range such as C2:C6
- *more* (can be left out): another number, cell or range to take in too

```text
=VARP(C2:C6)
```

### WEIBULL

`WEIBULL(x, alpha, beta, cumulative)`

The older name of WEIBULL.DIST.

- *x*: the value to work it out for
- *alpha*: the first figure for the curve's shape, more than 0
- *beta*: the second figure for the curve's shape, more than 0
- *cumulative*: TRUE for the chance of this much or less, FALSE for the curve's height just here

```text
=WEIBULL(105,20,100,TRUE)
```

### ZTEST

`ZTEST(numbers, x, [deviation])`

The older name of Z.TEST.

- *numbers*: cells, or a range such as C2:C6
- *x*: the average to test
- *deviation* (can be left out): its standard deviation, more than 0

```text
=ZTEST(C2:C6,2)
```
