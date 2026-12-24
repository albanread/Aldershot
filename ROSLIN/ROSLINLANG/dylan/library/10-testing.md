# Testing

A program can contain tests, which state what its functions should return. They follow the form of Open Dylan's testworks library, and need `use testworks;` in the library definition.

```dylan
Module: temperature

define library temperature
  use dylan;
  use testworks;
end library;

define function celsius (f) (f - 32) * 5 / 9 end function;

define test test-celsius ()
  assert-equal(0, celsius(32));
  assert-equal(100, celsius(212));
end test;

define test test-types ()
  assert-true(celsius(50) < 50, "it is less in celsius");
  assert-signals(<error>, celsius("hot"));
end test;

define function main ()
  run-test-application();
end function;
```

```text
suite (tests in no suite)
  test test-celsius: ok
  test test-types: ok
checks: 4 passed, 0 failed, 0 crashed
tests: 2 run, 0 with failures
```

`run-test-application()` runs them all, writes a line for each check that failed, and reports the totals at the end.

| In a test | Passes if |
|---|---|
| `assert-equal(WANTED, X)` | X is `=` to the wanted value |
| `assert-not-equal(A, B)` | they are not equal |
| `assert-true(X)`, `assert-false(X)` | X is true, or is `#f` |
| `assert-instance?(TYPE, X)` | X is an instance of the type |
| `assert-signals(CLASS, X)` | evaluating X signals a condition of the class |
| `assert-no-errors(X)` | evaluating X does not signal an error |

Each also accepts a description as its last argument. When one fails, the rest of the test is skipped. `expect-equal`, `expect-true` and the others make the same checks, but the test continues after a failure.

`define suite NAME () test A; test B; end suite;` groups tests, and `run-test-application(NAME)` runs only that suite.
