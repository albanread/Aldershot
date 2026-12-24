# Tests and reflection

This chapter describes two sets of classes that work on programs themselves. SUnit runs tests written as methods. `ClassMirror` answers questions about classes: their variables, their methods and their subclasses.

## SUnit

A test is a subclass of `TestCase` with methods whose names begin with `test`. Each test runs in a fresh instance, which runs `setUp` first, then the test, then `tearDown`, whether the test passed or not. An assertion that fails signals `TestFailure`, whereas any other error counts as an error, not a failure.

```smalltalk
TestCase subclass: StackTest [
    | stack |
    setUp [ stack := OrderedCollection new ]
    testPush [
        stack addLast: 3.
        self assert: stack size equals: 1 ]
    testPop [
        stack addLast: 3; addLast: 4.
        self assert: stack removeLast equals: 4.
        self assert: stack size equals: 1 ]
    testEmpty [
        self should: [ stack removeLast ] raise: Error ]
]

StackTest run.
```

`StackTest run` shows a line for each test and then a summary such as `3 run, 0 failures, 0 errors` in the Transcript, and answers the `TestResult`.

### TestCase

- Superclass: `Object`.
- Instance variables: `selector`.
- Defined in: `86_sunit.mst`.

The class a test subclasses.

#### assert:

```smalltalk
self assert: aBoolean
self assert: aBoolean description: aString
self deny: aBoolean
```

Fail the test unless the argument is true, or false for `deny:`.

#### assert:equals:

```smalltalk
self assert: actual equals: expected
self assert: actual closeTo: expected
self assert: actual closeTo: expected precision: epsilon
```

Fail the test, reporting the expected and actual values, unless the two are equal. Compare `Double` results with `closeTo:`, which allows a difference of 0.000001 unless a precision is given.

#### should:raise:

```smalltalk
self should: aBlock raise: anExceptionClass
self shouldnt: aBlock raise: anExceptionClass
```

Fail the test unless the block signals the exception or, for the second form, if it does.

Class side of `TestCase`:

| Message | What it does |
|---|---|
| `isHelper` | Answers false. A class that answers true is omitted from `TestRunner runAll`. |
| `run` | Runs every test of the class, shows the result in the Transcript and answers the `TestResult`. |
| `selector: aSymbol` | Answers an instance that runs the named test. |
| `testSelectors` | Answers the class's unary selectors that begin with `test`, sorted. |

Instance side of `TestCase`:

| Message | What it does |
|---|---|
| `assert: aBoolean` | Fails the test unless the argument is true. |
| `assert: actual closeTo: expected` | Fails unless the two numbers differ by no more than 0.000001. |
| `assert: actual closeTo: expected precision: epsilon` | Fails unless the two numbers are within the given precision of each other. |
| `assert: aBoolean description: aString` | Fails with the description unless the argument is true. |
| `assert: actual equals: expected` | Fails, reporting the expected and actual values, unless the two are equal. |
| `assert: actual equals: expected description: aString` | As `assert:equals:`, with the description added. |
| `deny: aBoolean` | Fails the test if the argument is true. |
| `deny: aBoolean description: aString` | Fails with the description if the argument is true. |
| `fail` | Fails the test. |
| `fail: aString` | Fails the test with the text, by signalling `TestFailure`. |
| `selector` | Answers the selector of the test the instance runs. |
| `setUp` | Runs before each test. Override it to build a fixture. |
| `should: aBlock raise: anExceptionClass` | Fails unless the block signals the exception class. |
| `shouldnt: aBlock raise: anExceptionClass` | Fails if the block signals the exception class. |
| `tearDown` | Runs after each test, whether it passes or not. |

Internal methods, used by the class itself: `describe:`, `performTest`, `runCase`, `setSelector:`.

### TestResult

- Superclass: `Object`.
- Instance variables: `passed`, `failures`, `errors`, `started`, `elapsed`.
- Defined in: `86_sunit.mst`.

The record of a run: the tests that passed, failed and ended in errors, and how long the run took.

Class side of `TestResult`:

| Message | What it does |
|---|---|
| `new` | Answers an empty result. |

Instance side of `TestResult`:

| Message | What it does |
|---|---|
| `elapsedMs` | Answers how long the run took, in milliseconds. |
| `errorCount` | Answers how many tests ended in an error. |
| `errors` | Answers the tests that ended in an error. |
| `failureCount` | Answers how many tests failed. |
| `failures` | Answers the tests that failed. |
| `isGreen` | Answers true when nothing failed and nothing ended in an error. |
| `passedCount` | Answers how many tests passed. |
| `printString` | Answers a line for each test, then the summary line. |
| `runCount` | Answers how many tests ran. |
| `showOn: aTranscript` | Writes the same lines on the Transcript or another stream. |
| `summaryLine` | Answers the last line, such as `3 run, 0 failures, 0 errors`. |

Internal methods, used by the class itself: `error:ms:message:`, `fail:ms:message:`, `finish`, `initResult`, `pass:ms:`.

### TestRunner

- Superclass: `Object`.
- Class variables: `Session`, `Depth`.
- Defined in: `86_sunit.mst`.

`TestRunner` runs test classes. `TestRunner runAllAndShow` runs every test class in the world and shows the result. `TestRunner report` ends the engine, so do not use it in the IDE.

Class side of `TestRunner`:

| Message | What it does |
|---|---|
| `allTestClasses` | Answers every subclass of `TestCase` in the world. |
| `closeSession` | Ends a session without showing it. |
| `report` | Shows the session's result and ends the engine with exit code 0 when it is green, otherwise 1. |
| `run: classes` | Runs every test of each class in the collection, or of one class, and answers the `TestResult`. |
| `runAll` | Runs every test class that is not a helper. |
| `runAllAndShow` | Runs every test class and shows the result in the Transcript. |
| `runNamed: names` | Runs the test classes named by strings or symbols. An unknown name is skipped. |
| `runNamed: aName selector: aSelector` | Runs one test of the named class. |
| `session` | Answers the open session's result, or `nil`. |
| `start` | Starts a session, in which later runs add to one result. |
| `treeReport` | Answers a line `CLASS name` for each test class, each followed by a line `TEST selector` for each test. |

Internal methods, used by the class itself: `asClassList:`, `run:into:`, `runOne:selector:into:`, `textOf:`.

### TestFailure

- Superclass: `Error`.
- Defined in: `86_sunit.mst`.

The `Error` that a failed assertion signals. It defines no methods itself.

## Reflection

The virtual machine keeps no source text once it has compiled a method, but it can answer what classes exist, what each declares and what each method sends. The IDE's Browser asks the engine's own index of the world's sources (see [the IDE classes](../riscos/05-ide-classes.md)), whereas a program asks `ClassMirror`.

```smalltalk
(ClassMirror on: Point) instanceVariables.      "#(#x #y)"
(ClassMirror on: Point) instanceSelectors size.
(ClassMirror allClasses select: [ :c | c inheritsFrom: Number ]) size.
(ClassMirror on: Magnitude) subclassMirrors collect: [ :m | m name ]
```

### ClassMirror

- Superclass: `Object`.
- Instance variables: `klass`.
- Defined in: `34_tools.mst`.

A `ClassMirror` answers questions about one class. Its class side answers questions about all of them, through primitives.

Class side of `ClassMirror`:

| Message | What it does |
|---|---|
| `allClasses` | Answers every class in the world. Primitive 98. |
| `classVariablesOf: aBehavior` | Answers the names of the class variables the class itself declares. Primitive 158. |
| `instanceVariablesOf: aBehavior` | Answers the names of the instance variables the class itself declares. Primitive 157. |
| `methodSends: aBehavior selector: mSel target: tSel` | Answers true when the class's method for the selector sends the target selector. Primitive 63. |
| `on: aClass` | Answers a mirror on the class. |
| `primitiveOf: aBehavior selector: aSelector` | Answers the primitive number of the class's method for the selector, or 0. Primitive 62. |
| `selectorsOf: aBehavior` | Answers the selectors of the methods the class itself defines. Primitive 99. |

Instance side of `ClassMirror`:

| Message | What it does |
|---|---|
| `classSelectors` | Answers the class-side selectors, sorted. |
| `classVariables` | Answers the class variable names. |
| `instanceSelectors` | Answers the instance-side selectors, sorted. |
| `instanceVariables` | Answers the instance variable names, in the order of their declaration. |
| `name` | Answers the class name as a `String`. |
| `subclassMirrors` | Answers a mirror on each direct subclass. |
| `theClass` | Answers the class. |

Internal methods, used by the class itself: `setClass:`.
