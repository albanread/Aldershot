# Other mathematics modules

This chapter describes the mathematics modules other than `math`: `cmath` for complex numbers, `decimal` and `fractions` for exact arithmetic, `random` for pseudo-random numbers, and `statistics`. [The math module](16-math-module.md) describes `math`.

## cmath

The `cmath` module provides the mathematical functions for complex numbers. It has the same names as `math` for `sqrt`, `exp`, `log`, `log10`, the trigonometric and hyperbolic functions, `isclose`, `isfinite`, `isinf` and `isnan`, and the constants `pi`, `e`, `tau`, `inf`, `infj`, `nan` and `nanj`. Its own functions are these:

#### cmath.phase

```python
cmath.phase(z, /)
```

Returns the argument of `z`, its angle from the positive real axis, from -π to π.

#### cmath.polar

```python
cmath.polar(z, /)
```

Returns `(r, phi)`, the magnitude and phase of `z`.

#### cmath.rect

```python
cmath.rect(r, phi, /)
```

Returns the complex number with magnitude `r` and phase `phi`.

```python
import cmath
print(cmath.sqrt(-1), cmath.polar(1j), cmath.rect(1, cmath.pi))
# 1j (1.0, 1.5707963267948966) (-1+1.2246467991473532e-16j)
```

#### cmath.sqrt

```python
cmath.sqrt(z, /)
```

Returns the square root of `z`. The square root of a negative real number is imaginary, whereas `math.sqrt()` would raise `ValueError`.

```python
import cmath
print(cmath.sqrt(-4))    # 2j
```

See also: [math.sqrt](16-math-module.md#mathsqrt)

#### cmath.exp

```python
cmath.exp(z, /)
```

Returns e raised to the power `z`.

```python
import cmath
print(cmath.exp(1j * cmath.pi))    # (-1+1.2246467991473532e-16j)
```

See also: [math.exp](16-math-module.md#mathexp)

#### cmath.log

```python
cmath.log(z, base=None, /)
```

Returns the natural logarithm of `z`, or its logarithm to `base`. The logarithm of a negative number is complex.

```python
import cmath
print(cmath.log(-1))    # 3.141592653589793j
```

See also: [math.log](16-math-module.md#mathlog)

#### cmath.log10

```python
cmath.log10(z, /)
```

Returns the logarithm of `z` to base 10.

```python
import cmath
print(cmath.log10(100))    # (2+0j)
```

See also: [math.log10](16-math-module.md#mathlog10)

#### cmath.sin

```python
cmath.sin(z, /)
```

Returns the sine of `z`, with `z` in radians.

```python
import cmath
print(cmath.sin(0))    # 0j
```

See also: [math.sin](16-math-module.md#mathsin)

#### cmath.cos

```python
cmath.cos(z, /)
```

Returns the cosine of `z`.

```python
import cmath
print(cmath.cos(0))    # (1-0j)
```

See also: [math.cos](16-math-module.md#mathcos)

#### cmath.tan

```python
cmath.tan(z, /)
```

Returns the tangent of `z`.

```python
import cmath
print(cmath.tan(0))    # 0j
```

See also: [math.tan](16-math-module.md#mathtan)

#### cmath.asin

```python
cmath.asin(z, /)
```

Returns the arc sine of `z`. Any complex number is accepted.

```python
import cmath
print(cmath.asin(2))
```

See also: [math.asin](16-math-module.md#mathasin)

#### cmath.acos

```python
cmath.acos(z, /)
```

Returns the arc cosine of `z`.

```python
import cmath
print(cmath.acos(2))
```

See also: [math.acos](16-math-module.md#mathacos)

#### cmath.atan

```python
cmath.atan(z, /)
```

Returns the arc tangent of `z`.

```python
import cmath
print(cmath.atan(1))    # (0.7853981633974483+0j)
```

See also: [math.atan](16-math-module.md#mathatan)

#### cmath.sinh

```python
cmath.sinh(z, /)
```

Returns the hyperbolic sine of `z`.

```python
import cmath
print(cmath.sinh(0))    # 0j
```

See also: [math.sinh](16-math-module.md#mathsinh)

#### cmath.cosh

```python
cmath.cosh(z, /)
```

Returns the hyperbolic cosine of `z`.

```python
import cmath
print(cmath.cosh(0))    # (1+0j)
```

See also: [math.cosh](16-math-module.md#mathcosh)

#### cmath.tanh

```python
cmath.tanh(z, /)
```

Returns the hyperbolic tangent of `z`.

```python
import cmath
print(cmath.tanh(0))    # 0j
```

See also: [math.tanh](16-math-module.md#mathtanh)

#### cmath.asinh

```python
cmath.asinh(z, /)
```

Returns the inverse hyperbolic sine of `z`.

```python
import cmath
print(cmath.asinh(0))    # 0j
```

See also: [math.asinh](16-math-module.md#mathasinh)

#### cmath.acosh

```python
cmath.acosh(z, /)
```

Returns the inverse hyperbolic cosine of `z`.

```python
import cmath
print(cmath.acosh(1))    # 0j
```

See also: [math.acosh](16-math-module.md#mathacosh)

#### cmath.atanh

```python
cmath.atanh(z, /)
```

Returns the inverse hyperbolic tangent of `z`.

```python
import cmath
print(cmath.atanh(0))    # 0j
```

See also: [math.atanh](16-math-module.md#mathatanh)

#### cmath.isclose

```python
cmath.isclose(a, b, *, rel_tol=1e-09, abs_tol=0.0)
```

Returns `True` if `a` and `b` are close, by the same rule as `math.isclose()`, applied to the distance between the two complex numbers.

```python
import cmath
print(cmath.isclose(cmath.exp(1j * cmath.pi), -1))    # True
```

See also: [math.isclose](16-math-module.md#mathisclose)

#### cmath.isfinite

```python
cmath.isfinite(z, /)
```

Returns `True` if both parts of `z` are finite.

```python
import cmath
print(cmath.isfinite(1 + 2j))    # True
```

See also: [math.isfinite](16-math-module.md#mathisfinite)

#### cmath.isinf

```python
cmath.isinf(z, /)
```

Returns `True` if either part of `z` is infinite.

```python
import cmath
print(cmath.isinf(complex('inf')))    # True
```

See also: [math.isinf](16-math-module.md#mathisinf)

#### cmath.isnan

```python
cmath.isnan(z, /)
```

Returns `True` if either part of `z` is not a number.

```python
import cmath
print(cmath.isnan(cmath.nanj))    # True
```

See also: [math.isnan](16-math-module.md#mathisnan)

#### cmath.pi

```python
cmath.pi
```

π, as a float, 3.141592653589793.

```python
import cmath
print(cmath.pi)
```

#### cmath.e

```python
cmath.e
```

e, as a float, 2.718281828459045.

```python
import cmath
print(cmath.e)
```

#### cmath.tau

```python
cmath.tau
```

2π, as a float, 6.283185307179586.

```python
import cmath
print(cmath.tau)
```

#### cmath.inf

```python
cmath.inf
```

Positive infinity, as a float.

```python
import cmath
print(cmath.inf)
```

#### cmath.infj

```python
cmath.infj
```

A complex number with a real part of 0 and an imaginary part of positive infinity.

```python
import cmath
print(cmath.infj)
```

#### cmath.nan

```python
cmath.nan
```

A float that is not a number.

```python
import cmath
print(cmath.nan)
```

#### cmath.nanj

```python
cmath.nanj
```

A complex number with a real part of 0 and an imaginary part that is not a number.

```python
import cmath
print(cmath.nanj)
```

## decimal

The `decimal` module provides decimal floating-point numbers, which store decimal fractions exactly and round as people expect. It is suitable for money.

#### decimal.Decimal

```python
decimal.Decimal(value="0", context=None)
```

Creates a decimal number from an integer, a string, a tuple or a float. Create it from a string to keep the exact decimal value, because a number created from a float takes the float's exact binary value.

```python
from decimal import Decimal, ROUND_HALF_UP
price = Decimal("2.675")
print(price * 3, Decimal(0.1))
print(price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))    # 2.68
```

A `Decimal` has the methods of a number. Its other methods include `quantize(exp, rounding=None)`, which rounds to the exponent of `exp`, `sqrt()`, `ln()`, `log10()`, `exp()`, `is_nan()`, `to_integral_value()`, `as_tuple()` and `normalize()`.

#### decimal.getcontext

```python
decimal.getcontext()
```

Returns the current context, which contains the precision (28 significant digits by default), the rounding mode and the conditions that raise exceptions.

```python
from decimal import Decimal, getcontext
getcontext().prec = 50
print(Decimal(1) / Decimal(7))
```

#### decimal.localcontext

```python
decimal.localcontext(ctx=None, **kwargs)
```

Returns a context manager that sets a context for the `with` block only.

```python
from decimal import Decimal, localcontext
with localcontext(prec=5):
    print(Decimal(2).sqrt())    # 1.4142
```

The rounding modes are `ROUND_HALF_EVEN` (the default), `ROUND_HALF_UP`, `ROUND_HALF_DOWN`, `ROUND_UP`, `ROUND_DOWN`, `ROUND_CEILING`, `ROUND_FLOOR` and `ROUND_05UP`. The exceptions include `decimal.InvalidOperation` and `decimal.DivisionByZero`.

#### decimal.Context

```python
decimal.Context(prec=None, rounding=None, Emin=None, Emax=None, capitals=None, clamp=None, flags=None, traps=None)
```

Creates a context, which contains the precision, the rounding mode, the range of exponents, and the conditions that are flagged or raise exceptions. Any argument that is omitted is taken from `DefaultContext`. A context's methods, such as `add()`, `divide()` and `sqrt()`, perform arithmetic under its rules.

```python
from decimal import Context, Decimal
ctx = Context(prec=3)
print(ctx.divide(Decimal(1), Decimal(3)))    # 0.333
```

#### decimal.setcontext

```python
decimal.setcontext(c, /)
```

Makes `c` the current context of the running thread or coroutine.

```python
from decimal import setcontext, BasicContext, Decimal
setcontext(BasicContext)
print(Decimal(2) / 3)    # 0.666666667
```

#### decimal.DefaultContext

```python
decimal.DefaultContext
```

The context from which new contexts take their values: 28 digits, `ROUND_HALF_EVEN`, and traps for `Overflow`, `InvalidOperation` and `DivisionByZero`.

```python
from decimal import DefaultContext
print(DefaultContext.prec)    # 28
```

#### decimal.BasicContext

```python
decimal.BasicContext
```

A context with 9 digits, `ROUND_HALF_UP`, and traps for every condition except `FloatOperation`, `Inexact`, `Rounded` and `Subnormal`.

```python
from decimal import BasicContext
print(BasicContext.prec)    # 9
```

#### decimal.ExtendedContext

```python
decimal.ExtendedContext
```

A context with 9 digits, `ROUND_HALF_EVEN`, and no traps, so that every condition produces a special value instead of an exception.

```python
from decimal import ExtendedContext, Decimal
print(ExtendedContext.divide(Decimal(1), Decimal(0)))    # Infinity
```

#### decimal.IEEEContext

```python
decimal.IEEEContext(bits, /)
```

Returns a context for the IEEE 754 decimal format of `bits` bits, which is a multiple of 32 such as 32, 64 or 128.

```python
from decimal import IEEEContext
print(IEEEContext(64).prec)    # 16
```

#### decimal.DecimalTuple

```python
decimal.DecimalTuple(sign, digits, exponent)
```

The named tuple that `Decimal.as_tuple()` returns.

```python
from decimal import Decimal
print(Decimal('-1.25').as_tuple())    # DecimalTuple(sign=1, digits=(1, 2, 5), exponent=-2)
```

#### decimal.ROUND_HALF_EVEN

```python
decimal.ROUND_HALF_EVEN
```

A rounding mode that rounds to the nearest value, and rounds a half to the even digit. It is the default.

```python
from decimal import Decimal, ROUND_HALF_EVEN
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_HALF_EVEN))
```

#### decimal.ROUND_HALF_UP

```python
decimal.ROUND_HALF_UP
```

A rounding mode that rounds to the nearest value, and rounds a half away from zero.

```python
from decimal import Decimal, ROUND_HALF_UP
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_HALF_UP))
```

#### decimal.ROUND_HALF_DOWN

```python
decimal.ROUND_HALF_DOWN
```

A rounding mode that rounds to the nearest value, and rounds a half towards zero.

```python
from decimal import Decimal, ROUND_HALF_DOWN
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_HALF_DOWN))
```

#### decimal.ROUND_UP

```python
decimal.ROUND_UP
```

A rounding mode that rounds away from zero.

```python
from decimal import Decimal, ROUND_UP
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_UP))
```

#### decimal.ROUND_DOWN

```python
decimal.ROUND_DOWN
```

A rounding mode that rounds towards zero.

```python
from decimal import Decimal, ROUND_DOWN
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_DOWN))
```

#### decimal.ROUND_CEILING

```python
decimal.ROUND_CEILING
```

A rounding mode that rounds towards positive infinity.

```python
from decimal import Decimal, ROUND_CEILING
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_CEILING))
```

#### decimal.ROUND_FLOOR

```python
decimal.ROUND_FLOOR
```

A rounding mode that rounds towards negative infinity.

```python
from decimal import Decimal, ROUND_FLOOR
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_FLOOR))
```

#### decimal.ROUND_05UP

```python
decimal.ROUND_05UP
```

A rounding mode that rounds away from zero if the last digit after rounding towards zero would be 0 or 5, and otherwise towards zero.

```python
from decimal import Decimal, ROUND_05UP
print(Decimal('2.5').quantize(Decimal('1'), rounding=ROUND_05UP))
```

#### decimal.DecimalException

```python
decimal.DecimalException
```

A condition, and the exception raised when its trap is set. It is the base class of the other decimal conditions, and derives from `ArithmeticError`.

```python
import decimal
print(issubclass(decimal.DecimalException, ArithmeticError))    # True
```

#### decimal.InvalidOperation

```python
decimal.InvalidOperation
```

A condition, and the exception raised when its trap is set. It signals an operation that has no sensible result, such as `Decimal('Infinity') - Decimal('Infinity')` or `Decimal('abc')`. It is trapped by default.

```python
import decimal
print(issubclass(decimal.InvalidOperation, ArithmeticError))    # True
```

#### decimal.DivisionByZero

```python
decimal.DivisionByZero
```

A condition, and the exception raised when its trap is set. It signals a finite number divided by zero. It is trapped by default, and also derives from `ZeroDivisionError`.

```python
import decimal
try:
    decimal.Decimal(1) / decimal.Decimal(0)
except decimal.DivisionByZero:
    print("no")
```

#### decimal.Overflow

```python
decimal.Overflow
```

A condition, and the exception raised when its trap is set. It signals a result whose exponent is too large for the context. It is trapped by default.

```python
import decimal
print(issubclass(decimal.Overflow, ArithmeticError))    # True
```

#### decimal.Underflow

```python
decimal.Underflow
```

A condition, and the exception raised when its trap is set. It signals a result that is too small to be represented and is rounded to zero.

```python
import decimal
print(issubclass(decimal.Underflow, ArithmeticError))    # True
```

#### decimal.Inexact

```python
decimal.Inexact
```

A condition, and the exception raised when its trap is set. It signals a result that rounding changed.

```python
import decimal
print(issubclass(decimal.Inexact, ArithmeticError))    # True
```

#### decimal.Rounded

```python
decimal.Rounded
```

A condition, and the exception raised when its trap is set. It signals a result that rounding shortened, whether or not its value changed.

```python
import decimal
print(issubclass(decimal.Rounded, ArithmeticError))    # True
```

#### decimal.Subnormal

```python
decimal.Subnormal
```

A condition, and the exception raised when its trap is set. It signals a result with an exponent below `Emin`.

```python
import decimal
print(issubclass(decimal.Subnormal, ArithmeticError))    # True
```

#### decimal.Clamped

```python
decimal.Clamped
```

A condition, and the exception raised when its trap is set. It signals an exponent that was changed to fit the context.

```python
import decimal
print(issubclass(decimal.Clamped, ArithmeticError))    # True
```

#### decimal.FloatOperation

```python
decimal.FloatOperation
```

A condition, and the exception raised when its trap is set. It signals a float mixed with a `Decimal` in a constructor or a comparison. It is not trapped by default.

```python
import decimal
print(issubclass(decimal.FloatOperation, ArithmeticError))    # True
```

#### decimal.ConversionSyntax

```python
decimal.ConversionSyntax
```

A condition, and the exception raised when its trap is set. It signals a string that is not a valid number. It is a kind of `InvalidOperation`.

```python
import decimal
print(issubclass(decimal.ConversionSyntax, ArithmeticError))    # True
```

#### decimal.DivisionImpossible

```python
decimal.DivisionImpossible
```

A condition, and the exception raised when its trap is set. It signals an integer division whose result has too many digits. It is a kind of `InvalidOperation`.

```python
import decimal
print(issubclass(decimal.DivisionImpossible, ArithmeticError))    # True
```

#### decimal.DivisionUndefined

```python
decimal.DivisionUndefined
```

A condition, and the exception raised when its trap is set. It signals zero divided by zero. It is a kind of `InvalidOperation`.

```python
import decimal
print(issubclass(decimal.DivisionUndefined, ArithmeticError))    # True
```

#### decimal.InvalidContext

```python
decimal.InvalidContext
```

A condition, and the exception raised when its trap is set. It signals a context that is not valid. It is a kind of `InvalidOperation`.

```python
import decimal
print(issubclass(decimal.InvalidContext, ArithmeticError))    # True
```

#### decimal.MAX_PREC

```python
decimal.MAX_PREC
```

The largest precision a context accepts: 999999999999999999 in this 64-bit build.

```python
import decimal
print(decimal.MAX_PREC)
```

#### decimal.MAX_EMAX

```python
decimal.MAX_EMAX
```

The largest `Emax` a context accepts: 999999999999999999.

```python
import decimal
print(decimal.MAX_EMAX)
```

#### decimal.MIN_EMIN

```python
decimal.MIN_EMIN
```

The smallest `Emin` a context accepts: -999999999999999999.

```python
import decimal
print(decimal.MIN_EMIN)
```

#### decimal.MIN_ETINY

```python
decimal.MIN_ETINY
```

The smallest exponent a result can have: `MIN_EMIN - MAX_PREC + 1`.

```python
import decimal
print(decimal.MIN_ETINY)
```

#### decimal.HAVE_THREADS

```python
decimal.HAVE_THREADS
```

`True`, which means that each thread has its own context.

```python
import decimal
print(decimal.HAVE_THREADS)
```

#### decimal.HAVE_CONTEXTVAR

```python
decimal.HAVE_CONTEXTVAR
```

`True`, which means that the context is kept in a context variable, so each coroutine can have its own.

```python
import decimal
print(decimal.HAVE_CONTEXTVAR)
```

#### decimal.IEEE_CONTEXT_MAX_BITS

```python
decimal.IEEE_CONTEXT_MAX_BITS
```

The largest number of bits that `IEEEContext()` accepts: 512 in this build.

```python
import decimal
print(decimal.IEEE_CONTEXT_MAX_BITS)
```

## fractions

#### fractions.Fraction

```python
fractions.Fraction(numerator=0, denominator=None)
```

Creates a rational number, stored exactly as a numerator and denominator in lowest terms. It can be created from two integers, a float, a `Decimal`, or a string such as `"3/4"` or `"1.25"`.

```python
from fractions import Fraction
x = Fraction(1, 3) + Fraction(1, 6)
print(x, x.numerator, x.denominator, float(x))      # 1/2 1 2 0.5
print(Fraction("0.75"), Fraction(0.1).limit_denominator(100))    # 3/4 1/10
```

Its methods include `limit_denominator(max_denominator=1000000)`, which returns the closest fraction whose denominator is no larger, `as_integer_ratio()` and `is_integer()`.

Errors: `ZeroDivisionError: Fraction(1, 0)`.

## random

The `random` module generates pseudo-random numbers. Its generator, the Mersenne Twister, is seeded from the system's random source when the module is first imported, so each run differs unless `seed()` is called. Do not use it for passwords or keys. Use `secrets` instead.

#### random.random

```python
random.random()
```

Returns a float from 0.0 up to, but not including, 1.0.

```python
import random
print(random.random())
```

#### random.randint

```python
random.randint(a, b)
```

Returns an integer from `a` to `b` inclusive.

```python
import random
roll = random.randint(1, 6)
```

#### random.randrange

```python
random.randrange(stop)
random.randrange(start, stop, step=1)
```

Returns a random item of `range(start, stop, step)`.

```python
import random
print(random.randrange(0, 640, 8))    # a multiple of 8 below 640
```

Errors: `ValueError: empty range in randrange(0, 0)`.

#### random.uniform

```python
random.uniform(a, b)
```

Returns a float between `a` and `b`.

#### random.choice

```python
random.choice(seq)
```

Returns a random item of a non-empty sequence.

```python
import random
print(random.choice(["rock", "paper", "scissors"]))
```

Errors: `IndexError: Cannot choose from an empty sequence`.

#### random.choices

```python
random.choices(population, weights=None, *, cum_weights=None, k=1)
```

Returns a list of `k` items chosen with replacement, with optional relative weights.

```python
import random
print(random.choices("ab", weights=[9, 1], k=10))
```

#### random.sample

```python
random.sample(population, k, *, counts=None)
```

Returns a list of `k` distinct items chosen without replacement.

```python
import random
print(sorted(random.sample(range(1, 50), 6)))
```

Errors: `ValueError: Sample larger than population or is negative`.

#### random.shuffle

```python
random.shuffle(x)
```

Shuffles a list in place.

```python
import random
deck = list(range(52))
random.shuffle(deck)
```

#### random.seed

```python
random.seed(a=None, version=2)
```

Starts the generator from a known value, so that the same numbers follow each time. Without an argument, it seeds the generator from the system's random source.

```python
import random
random.seed(42)
print(random.randint(1, 100), random.randint(1, 100))    # the same two numbers on every run
```

#### random.getstate

```python
random.getstate()
```

Returns the generator's state, which `setstate()` restores.

#### random.setstate

```python
random.setstate(state)
```

Restores a state that `getstate()` returned.

#### random.getrandbits

```python
random.getrandbits(k, /)
```

Returns an integer with `k` random bits.

#### random.randbytes

```python
random.randbytes(n)
```

Returns `n` random bytes.

#### random.gauss

```python
random.gauss(mu=0.0, sigma=1.0)
```

Returns a value from the normal distribution with mean `mu` and standard deviation `sigma`. `random.normalvariate()` does the same.

#### random.normalvariate

```python
random.normalvariate(mu=0.0, sigma=1.0)
```

Returns a value from the normal distribution.

#### random.triangular

```python
random.triangular(low=0.0, high=1.0, mode=None)
```

Returns a value from the triangular distribution between `low` and `high`, with its peak at `mode`.

#### random.expovariate

```python
random.expovariate(lambd=1.0)
```

Returns a value from the exponential distribution with rate `lambd`.

#### random.betavariate

```python
random.betavariate(alpha, beta)
```

Returns a value from the beta distribution, from 0 to 1.

#### random.gammavariate

```python
random.gammavariate(alpha, beta)
```

Returns a value from the gamma distribution.

#### random.lognormvariate

```python
random.lognormvariate(mu, sigma)
```

Returns a value from the log-normal distribution.

#### random.vonmisesvariate

```python
random.vonmisesvariate(mu, kappa)
```

Returns an angle from the von Mises distribution.

#### random.paretovariate

```python
random.paretovariate(alpha)
```

Returns a value from the Pareto distribution.

#### random.weibullvariate

```python
random.weibullvariate(alpha, beta)
```

Returns a value from the Weibull distribution.

#### random.binomialvariate

```python
random.binomialvariate(n=1, p=0.5)
```

Returns the number of successes in `n` trials, each with probability `p`.

#### random.Random

```python
random.Random(x=None)
```

A separate generator, with every function above as a method. Several generators, each with its own seed, produce independent sequences.

```python
import random
level_rng = random.Random(1234)
print(level_rng.randint(0, 9))
```

#### random.SystemRandom

```python
random.SystemRandom()
```

A generator that takes its numbers from the system's secure source, `os.urandom()`. It cannot be seeded.

The command `*Python3 -m random 6` prints a random integer from 1 to 6, and `-m random a b c` prints one of the words, chosen at random.

## statistics

The `statistics` module computes statistics of numeric data.

#### statistics.mean

```python
statistics.mean(data)
```

Returns the arithmetic mean.

```python
import statistics as st
data = [2, 4, 4, 4, 5, 5, 7, 9]
print(st.mean(data), st.median(data), st.mode(data), st.pstdev(data))    # 5 4.5 4 2.0
```

Errors: `statistics.StatisticsError: mean requires at least one data point`.

#### statistics.fmean

```python
statistics.fmean(data, weights=None)
```

Returns the mean as a float, faster than `mean()`, with optional weights.

#### statistics.geometric_mean

```python
statistics.geometric_mean(data)
```

Returns the geometric mean.

#### statistics.harmonic_mean

```python
statistics.harmonic_mean(data, weights=None)
```

Returns the harmonic mean.

#### statistics.median

```python
statistics.median(data)
```

Returns the middle value, or the mean of the two middle values.

#### statistics.median_low

```python
statistics.median_low(data)
```

Returns the lower of the two middle values when there are two.

#### statistics.median_high

```python
statistics.median_high(data)
```

Returns the higher of the two middle values when there are two.

#### statistics.median_grouped

```python
statistics.median_grouped(data, interval=1.0)
```

Returns the median of grouped continuous data.

#### statistics.mode

```python
statistics.mode(data)
```

Returns the most common value, or the first of them when several are equally common.

#### statistics.multimode

```python
statistics.multimode(data)
```

Returns a list of the most common values.

#### statistics.quantiles

```python
statistics.quantiles(data, *, n=4, method="exclusive")
```

Returns the `n - 1` cut points that divide the data into `n` groups of equal size.

```python
import statistics
print(statistics.quantiles([1, 2, 3, 4, 5, 6, 7, 8], n=4))    # [2.25, 4.5, 6.75]
```

#### statistics.pstdev

```python
statistics.pstdev(data, mu=None)
```

Returns the standard deviation of a whole population.

#### statistics.stdev

```python
statistics.stdev(data, xbar=None)
```

Returns the standard deviation of a sample.

#### statistics.pvariance

```python
statistics.pvariance(data, mu=None)
```

Returns the variance of a whole population.

#### statistics.variance

```python
statistics.variance(data, xbar=None)
```

Returns the variance of a sample.

#### statistics.covariance

```python
statistics.covariance(x, y, /)
```

Returns the sample covariance of two sequences.

#### statistics.correlation

```python
statistics.correlation(x, y, /, *, method="linear")
```

Returns Pearson's correlation coefficient, or Spearman's with `method="ranked"`.

#### statistics.linear_regression

```python
statistics.linear_regression(x, y, /, *, proportional=False)
```

Returns the slope and intercept of the least-squares line through the points.

```python
import statistics
print(statistics.linear_regression([1, 2, 3], [2, 4, 6]))    # LinearRegression(slope=2.0, intercept=0.0)
```

#### statistics.kde

```python
statistics.kde(data, h, kernel="normal", *, cumulative=False)
```

Returns a function that estimates the probability density, or the cumulative distribution, of the data.

#### statistics.kde_random

```python
statistics.kde_random(data, h, kernel="normal", *, seed=None)
```

Returns a function that draws random values from the estimated distribution.

#### statistics.NormalDist

```python
statistics.NormalDist(mu=0.0, sigma=1.0)
```

A normal distribution, with methods such as `pdf(x)`, `cdf(x)`, `inv_cdf(p)`, `samples(n)` and `overlap(other)`, and the class method `from_samples(data)`.

```python
from statistics import NormalDist
iq = NormalDist(100, 15)
print(round(iq.cdf(130), 3))    # 0.977
```

#### statistics.StatisticsError

```python
statistics.StatisticsError
```

The exception that the `statistics` functions raise for data they cannot use, such as an empty list given to `mean()`. It derives from `ValueError`.

```python
import statistics
try:
    statistics.mean([])
except statistics.StatisticsError as e:
    print(e)    # mean requires at least one data point
```

## See also

- [The math module](16-math-module.md)
- [Numbers](03-numbers.md)
- [The module catalogue](10-module-catalogue.md#numbers-and-mathematics)
