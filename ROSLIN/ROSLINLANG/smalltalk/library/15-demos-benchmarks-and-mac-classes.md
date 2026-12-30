# Demonstrations, benchmarks and macOS classes

Besides the library, MACVM's world carries benchmarks, games and demonstrations, the classes of macOS's own user interfaces, and the bridge to Objective-C. This chapter lists them and describes what each does on ROSLIN. `!Smalltalk` loads all of them but the Objective-C bridge and the classes marked "on macOS only", so the names of the others are in use and their code can be read in the Browser.

| Group | On ROSLIN |
|---|---|
| Benchmarks | Run. The icon bar menu's Benchmarks item runs them. |
| Game pane demos | Run in `!GamePane`, without sound. The programs in `!Smalltalk.Demos` start most of them. |
| AppSpec demos | Open as windows, and `!Smalltalk.Demos` starts them. Their panes stay empty in `!Smalltalk`, because `AppPixels` is not connected to them. |
| Web and macOS interface classes | Create HTML or macOS controls that `!Smalltalk` does not use. |
| Objective-C bridge | Not in the world. |

## Benchmarks

### BenchmarkDashboard

- Superclass: `Object`.
- Instance variables: `stream`.
- Defined in: `42_benchdash.mst`.

Runs seven benchmarks in the world and draws them as a chart on macOS. Its class side answers each one: `benchArith`, `benchFib`, `benchSieve`, `benchDict`, `benchAlloc`, `benchRichards` and `benchDeltaBlue`, and `median:` of a set of times. The IDE's Benchmarks item runs each once cold and nine times warm, after 25 runs to let the compiler settle, and shows the times in microseconds in a Workspace.

```smalltalk
Time millisecondsToRun: [ BenchmarkDashboard benchRichards ]
```

Class side of `BenchmarkDashboard`: `benchAlloc`, `benchArith`, `benchDeltaBlue`, `benchDict`, `benchFib`, `benchRichards`, `benchSieve`, `chartForWidth:height:`, `fib:`, `median:`, `new`, `row:block:`, `run`, `sieveOnce`, `time:reps:`.

Instance side of `BenchmarkDashboard`: `align:`, `fill:`, `font:`, `num:`, `put:`, `rectX:y:w:h:`, `renderRows:width:height:`, `text:x:y:`.

### RichardsBenchmark

- Superclass: `RBObject`.
- Instance variables: `taskList`, `currentTask`, `currentTaskIdentity`, `taskTable`, `queuePacketCount`, `holdCount`.
- Defined in: `41a_bench_workloads.mst`.

The Richards benchmark, a simulation of an operating system's scheduler passing packets between tasks. Its classes are `RBObject`, `Packet`, `TaskState`, `TaskControlBlock`, `IdleTask`, `WorkerTask`, `HandlerTask`, `DeviceTask` and the four task data records below.

Class side of `RichardsBenchmark`: `checkResult:`, `create`, `runOne`, `setUp`.

Instance side of `RichardsBenchmark`: `addTask:identity:`, `createDevice:priority:work:state:`, `createHandler:priority:work:state:`, `createIdler:priority:work:state:`, `createPacket:identity:kind:`, `createWorker:priority:work:state:`, `findTask:`, `holdSelf`, `init`, `markWaiting`, `queuePacket:`, `release:`, `schedule`, `start`.

### RBObject

- Superclass: `Object`.
- Defined in: `41a_bench_workloads.mst`.

The superclass of the Richards classes.

Instance side of `RBObject`: `append:head:`, `deviceA`, `deviceB`, `devicePacketKind`, `handlerA`, `handlerB`, `idlerId`, `workPacketKind`, `workerId`.

### Packet

- Superclass: `RBObject`.
- Instance variables: `link`, `identity`, `kind`, `datum`, `data`.
- Defined in: `41a_bench_workloads.mst`.

A packet passed between Richards tasks.

Class side of `Packet`: `link:identity:kind:`.

Instance side of `Packet`: `data`, `datum`, `datum:`, `identity`, `identity:`, `initLink:identity:kind:`, `kind`, `link`, `link:`.

### TaskState

- Superclass: `RBObject`.
- Instance variables: `packetPendingIV`, `taskWaiting`, `taskHolding`.
- Defined in: `41a_bench_workloads.mst`.

The scheduling state of a Richards task.

Class side of `TaskState`: `running`, `waiting`, `waitingWithPacket`.

Instance side of `TaskState`: `isPacketPending`, `isRunning`, `isTaskHolding`, `isTaskHoldingOrWaiting`, `isTaskWaiting`, `isWaiting`, `isWaitingWithPacket`, `packetPending`, `packetPending:`, `running`, `taskHolding:`, `taskWaiting:`, `waiting`, `waitingWithPacket`.

### TaskControlBlock

- Superclass: `TaskState`.
- Instance variables: `link`, `identity`, `priority`, `input`, `handle`, `scheduler`.
- Defined in: `41a_bench_workloads.mst`.

One Richards task.

Class side of `TaskControlBlock`: `link:identity:priority:work:state:scheduler:data:`.

Instance side of `TaskControlBlock`: `addInput:checkPriority:`, `identity`, `initLink:identity:priority:work:state:scheduler:data:`, `link`, `priority`, `processWork:`, `runTask`.

### IdleTask

- Superclass: `TaskControlBlock`.
- Defined in: `41a_bench_workloads.mst`.

The Richards idle task.

Instance side of `IdleTask`: `processWork:`.

### WorkerTask

- Superclass: `TaskControlBlock`.
- Defined in: `41a_bench_workloads.mst`.

The Richards worker task.

Instance side of `WorkerTask`: `processWork:`.

### HandlerTask

- Superclass: `TaskControlBlock`.
- Defined in: `41a_bench_workloads.mst`.

A Richards handler task.

Instance side of `HandlerTask`: `processWork:`.

### DeviceTask

- Superclass: `TaskControlBlock`.
- Defined in: `41a_bench_workloads.mst`.

A Richards device task.

Instance side of `DeviceTask`: `processWork:`.

### DeviceTaskDataRecord

- Superclass: `RBObject`.
- Instance variables: `pending`.
- Defined in: `41a_bench_workloads.mst`.

A device task's data.

Class side of `DeviceTaskDataRecord`: `create`.

Instance side of `DeviceTaskDataRecord`: `init`, `pending`, `pending:`.

### HandlerTaskDataRecord

- Superclass: `RBObject`.
- Instance variables: `workIn`, `deviceIn`.
- Defined in: `41a_bench_workloads.mst`.

A handler task's data.

Class side of `HandlerTaskDataRecord`: `create`.

Instance side of `HandlerTaskDataRecord`: `deviceIn`, `deviceIn:`, `deviceInAdd:`, `init`, `workIn`, `workIn:`, `workInAdd:`.

### IdleTaskDataRecord

- Superclass: `RBObject`.
- Instance variables: `control`, `count`.
- Defined in: `41a_bench_workloads.mst`.

The idle task's data.

Class side of `IdleTaskDataRecord`: `create`.

Instance side of `IdleTaskDataRecord`: `control`, `control:`, `count`, `count:`, `init`.

### WorkerTaskDataRecord

- Superclass: `RBObject`.
- Instance variables: `destination`, `count`.
- Defined in: `41a_bench_workloads.mst`.

The worker task's data.

Class side of `WorkerTaskDataRecord`: `create`.

Instance side of `WorkerTaskDataRecord`: `count`, `count:`, `destination`, `destination:`, `init`.

### DeltaBlue

- Superclass: `Object`.
- Defined in: `41a_bench_workloads.mst`.

The DeltaBlue benchmark, an incremental constraint solver. Its classes are `Planner`, `Plan`, `Strength`, `Variable` and the constraint classes below.

Class side of `DeltaBlue`: `chainTest:`, `change:to:`, `checkResult:`, `projectionTest:`, `runOne`, `setUp`.

### Planner

- Superclass: `Object`.
- Instance variables: `currentMark`.
- Class variables: `Current`.
- Defined in: `41a_bench_workloads.mst`.

The DeltaBlue solver.

Class side of `Planner`: `current`, `new`, `reset`.

Instance side of `Planner`: `addConstraintsConsuming:to:`, `addPropagate:mark:`, `constraintsConsuming:do:`, `extractPlanFromConstraints:`, `incrementalAdd:`, `incrementalRemove:`, `init`, `makePlan:`, `newMark`, `removePropagateFrom:`.

### Plan

- Superclass: `OrderedCollection`.
- Defined in: `41a_bench_workloads.mst`.

An ordered list of constraints to execute.

Instance side of `Plan`: `execute`.

### Strength

- Superclass: `Object`.
- Instance variables: `symbolicValue`, `arithmeticValue`.
- Class variables: `Table`, `Required`, `StrongPreferred`, `Preferred`, `StrongDefault`, `Normal`, `WeakDefault`, `Weakest`.
- Defined in: `41a_bench_workloads.mst`.

A DeltaBlue constraint strength.

Class side of `Strength`: `addStrength:value:`, `initStrengths`, `normal`, `of:`, `preferred`, `required`, `strongDefault`, `strongPreferred`, `weakDefault`, `weakest`.

Instance side of `Strength`: `arithmeticValue`, `initSymbol:value:`, `sameAs:`, `stronger:`, `weaker:`, `weakest:`.

### Variable

- Superclass: `Object`.
- Instance variables: `value`, `constraints`, `determinedBy`, `walkStrength`, `stay`, `mark`.
- Defined in: `41a_bench_workloads.mst`.

A DeltaBlue constrained variable.

Class side of `Variable`: `new`, `value:`.

Instance side of `Variable`: `addConstraint:`, `constraints`, `determinedBy`, `determinedBy:`, `init`, `mark`, `mark:`, `removeConstraint:`, `stay`, `stay:`, `value`, `value:`, `walkStrength`, `walkStrength:`.

### AbstractConstraint

- Superclass: `Object`.
- Instance variables: `strength`.
- Defined in: `41a_bench_workloads.mst`.

The superclass of DeltaBlue constraints.

Instance side of `AbstractConstraint`: `addConstraint`, `destroyConstraint`, `inputsKnown:`, `isInput`, `markInputs:`, `satisfy:`, `strength`.

### UnaryConstraint

- Superclass: `AbstractConstraint`.
- Instance variables: `output`, `satisfied`.
- Defined in: `41a_bench_workloads.mst`.

A constraint on one variable.

Class side of `UnaryConstraint`: `var:strength:`.

Instance side of `UnaryConstraint`: `addToGraph`, `chooseMethod:`, `initVar:strength:`, `inputsDo:`, `isSatisfied`, `markUnsatisfied`, `output`, `recalculate`, `removeFromGraph`.

### StayConstraint

- Superclass: `UnaryConstraint`.
- Defined in: `41a_bench_workloads.mst`.

A constraint that keeps a variable's value.

Instance side of `StayConstraint`: `execute`.

### EditConstraint

- Superclass: `UnaryConstraint`.
- Defined in: `41a_bench_workloads.mst`.

A constraint that marks a variable being edited.

Instance side of `EditConstraint`: `execute`, `isInput`.

### BinaryConstraint

- Superclass: `AbstractConstraint`.
- Instance variables: `v1`, `v2`, `direction`.
- Defined in: `41a_bench_workloads.mst`.

A constraint between two variables.

Class side of `BinaryConstraint`: `var:var:strength:`.

Instance side of `BinaryConstraint`: `addToGraph`, `chooseMethod:`, `initVar:var:strength:`, `inputsDo:`, `isSatisfied`, `markUnsatisfied`, `output`, `recalculate`, `removeFromGraph`.

### EqualityConstraint

- Superclass: `BinaryConstraint`.
- Defined in: `41a_bench_workloads.mst`.

A constraint that two variables are equal.

Instance side of `EqualityConstraint`: `execute`.

### ScaleConstraint

- Superclass: `BinaryConstraint`.
- Instance variables: `scale`, `offset`.
- Defined in: `41a_bench_workloads.mst`.

A constraint that one variable is another scaled and offset.

Class side of `ScaleConstraint`: `src:scale:offset:dst:strength:`.

Instance side of `ScaleConstraint`: `addToGraph`, `execute`, `initSrc:scale:offset:dst:strength:`, `inputsDo:`, `recalculate`, `removeFromGraph`.

## Game pane demos

Each game or demonstration class here has a class method `launch` that starts it, but the helper classes (`Mandelbrot`, `Worm`, `Galaxigan` and the `Gx` classes) do not. They use sprites, the text plane, screen memory or colours by line, so run them in `!GamePane`, from a file that sends `launch` or from `!Smalltalk.Demos` (see [the demonstrations](../guide/05-running-programs.md#the-demonstrations)). `ParallelMandel` needs workers, which `!Smalltalk` does not have. To write a game of your own, start from the `Bounce` example in [GamePane and GraphTask](../riscos/03-gamepane-and-graphtask.md#a-game).

### Breakout

- Superclass: `Object`.
- Instance variables: `pane`, `bx`, `by`, `vx`, `vy`, `paddleX`, `score`, `lives`, `bricks`, `bricksLeft`.
- Defined in: `44_breakout.mst`.

The game of Breakout, with a paddle, a ball and a wall of bricks.

Class side of `Breakout`: `launch`.

Instance side of `Breakout`: `bouncePaddle`, `buildBricks`, `buildPalette`, `checkBottom`, `draw`, `hitBricks`, `input`, `loseLife`, `move`, `resetBall`, `resetGame`, `start`, `step`.

### MandelZoom

- Superclass: `Object`.
- Instance variables: `pane`, `mb`, `maxIter`, `buf`, `centerR`, `centerI`, `scale`, `zoomStep`.
- Defined in: `45_mandelzoom.mst`.

A Mandelbrot set that zooms in frame by frame.

Class side of `MandelZoom`: `launch`.

Instance side of `MandelZoom`: `buildPalette`, `diveBottomed`, `start`, `step`.

### MandelVM

- Superclass: `MandelZoom`.
- Defined in: `46_mandelvm.mst`, on macOS only.

`MandelZoom` that dives once and stops.

Class side of `MandelVM`: `launch`.

Instance side of `MandelVM`: `diveBottomed`.

### Mandelbrot

- Superclass: `Object`.
- Instance variables: `maxIter`.
- Defined in: `35_mandelbrot.mst`.

The Mandelbrot calculation in `Double` arithmetic that the zoom demos use. `escapeAtRe:im:` answers the escape count for one point, and works anywhere.

Class side of `Mandelbrot`: `new`.

Instance side of `Mandelbrot`: `escapeAtRe:im:`, `init`, `maxIter:`, `pixelsForWidth:height:`, `pixmapForWidth:height:`.

### ParallelMandel

- Superclass: `Object`.
- Instance variables: `pane`, `workers`, `pendingBands`, `centerR`, `centerI`, `scale`, `zoomStep`.
- Defined in: `48_parallelmandel.mst`.

`MandelZoom` computed in bands by worker virtual machines, which `!Smalltalk` does not have.

Class side of `ParallelMandel`: `computeBand:`, `launch`, `maxIter`, `workerCount`.

Instance side of `ParallelMandel`: `bandArrived:`, `buildPalette`, `kickRound`, `paramsForBand:rows:`, `start`, `step`, `teardownWorkers`.

### Life

- Superclass: `Object`.
- Instance variables: `pane`, `cols`, `rows`, `cell`, `cells`, `next`, `buf`, `gen`, `running`, `spaceWas`, `ticks`, `perGen`, `dirty`, `aliveC`, `deadC`, `gridC`.
- Class variables: `Current`.
- Defined in: `45a_life.mst`.

Conway's Game of Life on an 80 by 60 grid that wraps round.

Class side of `Life`: `current`, `launch`.

Instance side of `Life`: `advance`, `at:y:`, `at:y:put:`, `drawHud`, `generation`, `isRunning`, `neighboursAtX:y:`, `paint`, `population`, `readMouseFrom:`, `readSpaceFrom:`, `seed`, `setX:y:`, `start`, `stepWith:`.

### FreeCell

- Superclass: `Object`.
- Instance variables: `pane`, `buf`, `worldW`, `worldH`, `cols`, `free`, `found`, `deal`, `dragCards`, `dragFrom`, `dragIndex`, `dragX`, `dragY`, `dragging`, `moves`, `won`, `dirty`, `rngState`, `prevSpace`, `prevRight`.
- Class variables: `Current`.
- Defined in: `45c_freecell.mst`.

The card game FreeCell, dealt by deal number.

Class side of `FreeCell`: `cFace`, `cInk`, `cRed`, `cShade`, `cSlot`, `cTable`, `cardH`, `cardW`, `current`, `fan`, `launch`, `launchDeal:`, `originX`, `pitch`, `tableY`, `topY`.

Instance side of `FreeCell`: `autoPlay`, `availableEmpties`, `beginDragAt:y:`, `buildPalette`, `canFound:`, `canStack:on:`, `cardAtColumn:index:`, `checkWon`, `clearColumn:`, `clearFoundations`, `columnHitAt:y:`, `columnSize:`, `columnString:`, `dealNumber`, `dealNumber:`, `dealRaw:`, `drawCard:at:y:full:`, `drawColumn:`, `drawFoundationSlotAt:y:suit:`, `drawHand`, `drawHud`, `drawRank:at:y:color:`, `drawSlotAt:y:`, `dropAt:y:`, `dropOnColumn:`, `dropOnFoundation:`, `dropOnFree:`, `emptyColumns`, `fill:y:width:height:color:`, `foundationAt:`, `foundationAt:put:`, `freeAt:`, `freeAt:put:`, `freeCellsOpen`, `freeCellsUsed`, `glyph:`, `glyphA`, `glyphForRank:`, `glyphJ`, `glyphK`, `glyphQ`, `hasWon`, `heldCount`, `isDragging`, `isRed:`, `isSafe:`, `locationAt:y:`, `moveCapacityToEmpty:`, `moveCount`, `nameOfCard:`, `nextRandom`, `paint`, `pickUpAt:y:`, `plot:y:color:`, `rankOf:`, `readMouseFrom:`, `readSpaceFrom:`, `returnHeld`, `rightClickAt:y:`, `runLengthAt:from:`, `sendToFoundation:from:index:`, `stamp:at:y:color:`, `startDeal:`, `stepWith:`, `suitArt:`, `suitOf:`.

### Worms

- Superclass: `Object`.
- Instance variables: `pane`, `player`, `ai1`, `ai2`, `fruits`, `tickCounter`, `moveInterval`, `score`, `rng`.
- Defined in: `48a_worms.mst`.

A game of worms on a grid, with the player against two computer worms.

Class side of `Worms`: `cellSize`, `cols`, `fieldTop`, `fruitCount`, `launch`, `respawnTicks`, `rows`.

Instance side of `Worms`: `addOneFruit`, `advanceWorms`, `anyWormOccupiesCol:row:`, `buildPalette`, `decideAiDir:`, `distanceAfter:for:toward:`, `draw`, `drawWorm:`, `fruitAtCol:row:`, `isFatalCol:row:for:`, `isSafeDir:for:`, `killAiWorm:`, `nearestFruitTo:`, `onFruitEaten:at:`, `placeFruits`, `readInput`, `resetGame`, `respawn:`, `serviceRespawns`, `start`, `step`, `worms`.

### Worm

- Superclass: `Object`.
- Instance variables: `segments`, `dirX`, `dirY`, `pendingDirX`, `pendingDirY`, `alive`, `isPlayer`, `bodyColor`, `headColor`, `respawnIn`.
- Defined in: `48a_worms.mst`.

One worm of `Worms`.

Instance side of `Worm`: `advanceToCol:row:grew:`, `alive`, `bodyColor`, `considerDir:`, `dirX`, `dirY`, `head`, `headCol`, `headColor`, `headRow`, `isPlayer`, `kill`, `occupiesCol:row:`, `respawnIn`, `respawnIn:`, `segments`, `setDir:`, `startAt:row:dir:length:body:head:isPlayer:`.

### Galaxigans

- Superclass: `Object`.
- Instance variables: `pane`, `rng`, `gameState`, `stateTimer`, `frame`, `shipX`, `shipSprite`, `lives`, `score`, `hiScore`, `wave`, `respawn`, `fleet`, `swayX`, `swayDir`, `diveTimer`, `bombTimer`, `bullets`, `bombs`, `mines`, `sparks`, `level`, `scene`, `theme`, `flap`, `danceT`, `mineDrops`, `saucerDrops`, `hiTable`, `hiNewRow`, `boss`, `bossOn`, `pilots`, `abducting`, `abducteeX`, `abducteeY`, `beamPhase`, `pilotsTaken`, `saucer`, `saucerX`, `saucerDir`, `saucerTimer`, `saucerWah`, `saucerBombT`, `cooldown`, `fireWasDown`.
- Class variables: `Sine`, `Species`, `Current`, `Hall`.
- Defined in: `49_galaxigans.mst`.

A fixed shooter with waves of attackers. Its helper classes are `Galaxigan`, `GxShot`, `GxMine`, `GxBoss`, `GxSpark` and `GxSpecies`.

Class side of `Galaxigans`: `attractLength`, `beamCharge`, `beamHold`, `beamRamp`, `beeArt`, `beetleSpecies`, `bombPeriod`, `bossArt`, `bossCaptureY`, `bossDwell`, `bossFirst`, `bossPalette`, `bossRespawn`, `bossScore`, `bossStationY`, `buildSine`, `butterflyArt`, `colGap`, `cols`, `cosmosShader`, `current`, `danceAngleStep`, `danceCX`, `danceCY`, `danceLength`, `danceR0`, `danceR1`, `danceRadStep`, `defaultHall`, `divePeriod`, `fieldHeight`, `fieldWidth`, `gridX`, `gridY`, `gruntSpecies`, `hallSourceFor:`, `hiscoreLength`, `hornetSpecies`, `jellyfishSpecies`, `launch`, `levels`, `loadHall`, `mantisSpecies`, `mineArt`, `minePalette`, `mineScore`, `mothSpecies`, `paneHeight`, `paneWidth`, `pilotArt`, `pilotGap`, `pilotPalette`, `pilotRowY`, `pilotX0`, `playerY`, `register:`, `rowGap`, `rows`, `saucerArt`, `saucerBombGap`, `saucerPeriod`, `saucerY`, `saveHall:`, `sceneNames`, `scorpionSpecies`, `shipArt`, `sineAt:`, `species`, `spiderSpecies`, `squidSpecies`, `stingraySpecies`, `themes`, `tuneAlienVictory`, `tuneSaucer`, `tuneStageClear`, `tuneTitle`.

Instance side of `Galaxigans`: `abductReport`, `aliveCount`, `beginDance`, `bossOn`, `bossReport`, `buildPalette`, `buildSprites`, `burstAt:y:colour:`, `cascadeBeam`, `checkBossHit`, `checkCollisions`, `dance`, `danceNow`, `danceSpread`, `divePeriodNow`, `dragPilot`, `draw`, `drawBeam`, `drawHiscores`, `drawHud`, `dressFleet`, `dropBomb`, `enterHiscores`, `fire`, `firePressed`, `forceNextWave`, `gameState`, `hallReport`, `launchDiver`, `levelReport`, `lives`, `loseLife`, `mineReport`, `newGame`, `paintSprite:with:count:`, `pilotsTaken`, `placePilots`, `placeSprites`, `releasePilot`, `saucerDrop`, `saucerReport`, `score`, `score6:`, `setLives:`, `setScore:`, `showHiscores`, `start`, `startWave`, `step`, `stepAttract`, `stepBombs`, `stepBoss`, `stepBullets`, `stepCleared`, `stepFleet`, `stepHiscores`, `stepMines`, `stepOver`, `stepPlay`, `stepSaucer`, `stepShip`, `stepSparks`, `summary`, `summonSaucer`, `swayFleet`, `warble`, `wave`.

### Galaxigan

- Superclass: `Object`.
- Instance variables: `x`, `y`, `homeX`, `homeY`, `state`, `kind`, `dt`, `seed`, `bank`, `alive`, `sprite`, `species`.
- Defined in: `49_galaxigans.mst`.

An attacker in `Galaxigans`.

Class side of `Galaxigan`: `homeX:homeY:kind:`.

Instance side of `Galaxigan`: `alive`, `diveStep:height:`, `diveWithSeed:`, `followFormation:`, `frameFor:`, `hits:y:halfWidth:`, `homeX`, `homeY`, `isDiving`, `kill`, `kind`, `moveToX:y:`, `points`, `reenterAt:`, `returnStep:`, `setHomeX:homeY:kind:`, `species`, `species:name:`, `sprite`, `sprite:`, `state`, `x`, `y`.

### GxShot

- Superclass: `Object`.
- Instance variables: `x`, `y`, `dy`, `live`.
- Defined in: `49_galaxigans.mst`.

A shot in `Galaxigans`.

Class side of `GxShot`: `empty`.

Instance side of `GxShot`: `fireFrom:y:dy:`, `hits:y:halfWidth:halfHeight:`, `kill`, `live`, `setDead`, `stepIn:`, `x`, `y`.

### GxMine

- Superclass: `Object`.
- Instance variables: `x`, `y`, `anim`, `live`, `sprite`.
- Defined in: `49_galaxigans.mst`.

A mine in `Galaxigans`.

Class side of `GxMine`: `empty`.

Instance side of `GxMine`: `dropAt:y:`, `frame`, `hits:y:halfWidth:halfHeight:`, `kill`, `live`, `setDead`, `sprite`, `sprite:`, `stepIn:`, `x`, `y`.

### GxBoss

- Superclass: `Object`.
- Instance variables: `state`, `x`, `y`, `anim`, `timer`, `beamT`, `sprite`.
- Defined in: `49_galaxigans.mst`.

A boss attacker in `Galaxigans`.

Class side of `GxBoss`: `empty`.

Instance side of `GxBoss`: `beamBottom:`, `beamT`, `beamTop`, `beamX`, `frame`, `hits:y:`, `isBeaming`, `isIdle`, `isVulnerable`, `retreat`, `setIdle`, `sprite`, `sprite:`, `state`, `stepWithLives:enabled:`, `vanish`, `wake`, `x`, `y`.

### GxSpark

- Superclass: `Object`.
- Instance variables: `x`, `y`, `vx`, `vy`, `life`, `colour`.
- Defined in: `49_galaxigans.mst`.

A spark of an explosion in `Galaxigans`.

Class side of `GxSpark`: `at:y:vx:vy:colour:`.

Instance side of `GxSpark`: `colour`, `live`, `setX:y:vx:vy:colour:`, `step`, `x`, `y`.

### GxSpecies

- Superclass: `Object`.
- Instance variables: `name`, `art`, `art2`, `palette`.
- Defined in: `49_galaxigans.mst`.

A kind of attacker in `Galaxigans`.

Class side of `GxSpecies`: `name:art:art2:palette:`.

Instance side of `GxSpecies`: `art`, `art2`, `name`, `paint:`, `setName:art:art2:palette:`.

### Plasma

- Superclass: `Object`.
- Instance variables: `pane`, `w`, `h`, `phase`, `palShift`, `prevSpace`.
- Class variables: `Current`.
- Defined in: `45d_plasma.mst`.

A plasma effect written straight into screen memory.

Class side of `Plasma`: `current`, `launch`.

Instance side of `Plasma`: `buildPalette`, `drawHud`, `paintInto:stride:`, `readSpaceFrom:`, `start`, `stepWith:`, `wave:`.

### TextPages

- Superclass: `Object`.
- Instance variables: `pane`, `pages`, `current`, `prevSpace`, `built`.
- Class variables: `Current`.
- Defined in: `45e_textpages.mst`.

Four pages of text shown through the text plane.

Class side of `TextPages`: `current`, `launch`.

Instance side of `TextPages`: `buildPages`, `cellPageCols:rows:`, `creditsPageCols:rows:`, `currentPage`, `pageCount`, `readSpaceFrom:`, `showPage`, `start`, `stepWith:`, `titlePageCols:rows:`, `whyPageCols:rows:`.

### Copper

- Superclass: `Object`.
- Instance variables: `pane`, `t`, `sineTable`, `scheme`, `prevSpace`, `painted`.
- Class variables: `Current`.
- Defined in: `45f_copper.mst`.

Colour bars made by changing the palette on each scanline.

Class side of `Copper`: `current`, `height`, `launch`, `tableSize`.

Instance side of `Copper`: `backdropAt:`, `barCentre:`, `barColour:`, `barHalfHeight`, `buildSineTable`, `currentScheme`, `drawHud`, `lineColour:`, `readSpaceFrom:`, `schemeCount`, `sineAt:`, `start`, `stepWith:`.

### Attractor

- Superclass: `Object`.
- Instance variables: `pane`, `density`, `w`, `h`, `a`, `b`, `c`, `d`, `x`, `y`, `rng`, `drift`, `prevSpace`, `frames`.
- Class variables: `Current`.
- Defined in: `45g_attractor.mst`.

A de Jong strange attractor drawn by the density of its points.

Class side of `Attractor`: `current`, `launch`, `pointsPerFrame`.

Instance side of `Attractor`: `addPoints`, `buildPalette`, `clearDensity`, `driftParameters`, `fade`, `newParameters`, `paintInto:stride:`, `parameters`, `readSpaceFrom:`, `spreads`, `start`, `stepWith:`.

### Julia

- Superclass: `Object`.
- Instance variables: `pane`, `w`, `h`, `maxIter`, `angle`, `shift`, `prevSpace`.
- Class variables: `Current`.
- Defined in: `45h_julia.mst`.

A Julia set whose constant moves round a circle.

Class side of `Julia`: `current`, `launch`, `maxIterations`.

Instance side of `Julia`: `band:`, `buildPalette`, `constant`, `cyclePalette`, `readSpaceFrom:`, `renderInto:stride:cr:ci:`, `start`, `stepWith:`.

### FftScope

- Superclass: `Object`.
- Instance variables: `pane`, `fft`, `re`, `im`, `t`, `mag`, `frame`, `manualFreq`.
- Defined in: `61b_fftscope.mst`, on macOS only.

A spectrum analyser of a test signal, using `FftSetup`.

Class side of `FftScope`: `launch`, `log2n`, `n`.

Instance side of `FftScope`: `buildPalette`, `computeMagnitude`, `drawSpectrum`, `drawWaveform`, `readInput`, `start`, `step`, `sweepFreq`, `synthesize`, `teardown`.

## Canvas demos

### Pixmap

- Superclass: `Object`.
- Instance variables: `width`, `height`, `bytes`.
- Defined in: `36_pixmap.mst`, `58a_base64.mst`.

A buffer of RGBA pixels with clipped stores and line drawing, for macOS's Canvas view. The buffer itself works anywhere.

Class side of `Pixmap`: `width:height:`.

Instance side of `Pixmap`: `asCanvasBase64`, `atX:y:r:g:b:`, `basicAtX:y:r:g:b:`, `bytes`, `height`, `lineFrom:y:to:y:r:g:b:`, `setWidth:height:`, `width`.

### WaveChart

- Superclass: `Object`.
- Instance variables: `stream`, `w`, `h`, `midY`, `amp`.
- Defined in: `37_waves.mst`.

A plot of sine, cosine and a damped sine for macOS's Canvas view.

Class side of `WaveChart`: `new`.

Instance side of `WaveChart`: `commandsForWidth:height:`, `curve:color:`, `lineFrom:y:toX:y:`, `put:`, `putNum:`, `strokeStyle:width:`.

## AppSpec demos and tools

### DemoTool

- Superclass: `Object`.
- Class variables: `Clicks`, `Note`, `Loud`, `Colour`, `Shape`.
- Defined in: `91_windemotool.mst`.

`WinDemoTool` on macOS. The smallest AppSpec tool, with a title, a render block and a handler block.

Class side of `DemoTool`: `clicks`, `colour`, `colourOptions`, `handle:value:`, `install`, `loud`, `note`, `shape`, `shapeOptions`, `spec`.

### AppDemoPane

- Superclass: `Object`.
- Class variables: `Cells`, `Colour`, `Painted`.
- Defined in: `91a_appdemopane.mst`.

An AppSpec tool with a pane it draws in through `AppPixels`.

Class side of `AppDemoPane`: `atX:y:`, `atX:y:put:`, `bgraOf:`, `cellSize`, `cells`, `clearCells`, `colour`, `colourOptions`, `gridN`, `handle:value:in:`, `install`, `paint:damage:in:`, `painted`, `paneSize`, `rgbFor:`, `spec`.

### AppMixedDemo

- Superclass: `Object`.
- Class variables: `Count`, `Note`.
- Defined in: `91d_appmixed.mst`, on macOS only.

An AppSpec window with one foreign view.

Class side of `AppMixedDemo`: `count`, `handle:value:`, `install`, `note`, `spec`.

### AppClock

- Superclass: `Object`.
- Class variables: `Shown`.
- Defined in: `91e_appclock.mst`.

A clock, with a drawn face in a pane beside the time and date as text, moved by a tick.

Class side of `AppClock`: `at:x:y:stride:put:`, `beat:`, `centre`, `dateString`, `dialRadius`, `digitalString`, `disc:stride:radius:colour:`, `drawFaceOn:stride:`, `install`, `pad:`, `paint:damage:in:`, `ring:stride:radius:colour:`, `size`, `spec`, `spoke:stride:angle:from:to:width:colour:`.

### SpriteEditor

- Superclass: `Object`.
- Class variables: `Doc`, `CurFrame`, `SelColor`, `Tool`, `Status`, `WantW`, `WantH`.
- Defined in: `91b_winspriteed.mst`.

`WinSpriteEd` on macOS. A sprite editor written in AppSpec over `SpriteDoc`.

Class side of `SpriteEditor`: `attach:`, `cellRangeFor:`, `cellSize`, `channel:`, `colourCard`, `copyCode`, `curFrame`, `doc`, `frameCard`, `gotoFrame:`, `gridBox`, `gridHeight`, `gridWidth`, `handle:value:`, `install`, `integerTriplesIn:`, `invalidateCellX:y:`, `invalidateGrid`, `invalidateSwatches`, `joined:`, `load`, `nudge:dy:`, `paintAt:`, `paintGridOn:damage:`, `paintPane:damage:in:`, `paintSwatchesOn:`, `preview`, `previewDoit`, `quotedStringsIn:`, `resize`, `save`, `selColor`, `selectColour:`, `selectTool:`, `setChannel:to:`, `sheetCard`, `sheets`, `sizeCard`, `spec`, `spedColor:`, `spedPaintX:y:`, `spedRows`, `spedStatus`, `spedTool:`, `status`, `status:`, `swatchAt:`, `swatchCell`, `swatchHeight`, `swatchWidth`, `tool`, `toolLabel:`, `wantH`, `wantW`.

### SoundEditor

- Superclass: `Object`.
- Class variables: `Doc`, `PresetIx`, `Rng`, `Status`.
- Defined in: `91c_winsoundtool.mst`.

`WinSoundEd` on macOS. A sound editor written in AppSpec over `SoundDoc`.

Class side of `SoundEditor`: `attach:`, `audition`, `copyCode`, `curveFields`, `doc`, `envLevelAt:`, `handle:value:`, `handleOsc:value:`, `handleRecipe:value:`, `install`, `invalidateEnv`, `oscCard`, `oscEvent:kind:`, `oscSlider:kind:label:value:lo:hi:`, `paintEnvOn:`, `posFor:lo:hi:`, `presetIx`, `presetLabel`, `readingFor:`, `recipeCard`, `recipeFields`, `rng`, `round2:`, `save`, `sliderFor:`, `sndParams`, `sndPreset:`, `sndStatus`, `spec`, `status`, `status:`, `valueFor:lo:hi:`.

## Web interface classes

These make HTML for MACVM's web-based interface on macOS.

### SmapplRegistry

- Superclass: `Object`.
- Class variables: `Widgets`, `Counter`.
- Defined in: `33_smappl.mst`.

The registry of live widgets.

Class side of `SmapplRegistry`: `fire:`, `register:`, `reset`.

### Visual

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

The root of the web widget classes.

Class side of `Visual`: `coerce:`.

Instance side of `Visual`: `activate`, `htmlFragment`, `promptOk:title:type:action:`, `topVisualWithHRule:`, `with3DBorder`, `withBorder:`.

### Border

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

A border decoration.

Class side of `Border`: `standard3DRaised:`.

### Glue

- Superclass: `Visual`.
- Instance variables: `size`.
- Defined in: `33_smappl.mst`.

An invisible spacer.

Class side of `Glue`: `xRigid:`.

Instance side of `Glue`: `htmlFragment`, `setSize:`.

### Button

- Superclass: `Visual`.
- Instance variables: `label`, `iconName`, `action`.
- Defined in: `33_smappl.mst`.

A push button.

Class side of `Button`: `labeled:action:`, `withImage:action:`.

Instance side of `Button`: `activate`, `htmlFragment`, `setIcon:action:`, `setLabel:action:`.

### FilePath

- Superclass: `Object`.
- Instance variables: `path`.
- Defined in: `33_smappl.mst`.

A file path string.

Class side of `FilePath`: `for:`.

Instance side of `FilePath`: `path`, `setPath:`.

### Image

- Superclass: `Object`.
- Instance variables: `source`.
- Defined in: `33_smappl.mst`.

A named image resource.

Class side of `Image`: `fromFile:`.

Instance side of `Image`: `logicalName`, `setSource:`.

### LauncherElement

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

An entry of the environment's launcher.

Instance side of `LauncherElement`: `browseStartPage`, `findDefinition`, `findImplementors`, `findSenders`, `inSessionProcessDo:`, `openClassHierarchyOutliner`, `openUserClassHierarchyOutliner`.

### Launcher

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

The launcher's entry point.

Class side of `Launcher`: `anElement`, `launchers`.

### Workspace

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

Opens the web interface's workspace. The `!Smalltalk` Workspace is `BoxWorkspace`.

Class side of `Workspace`: `new`.

Instance side of `Workspace`: `launch`.

### CodeEditor

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

Opens the web interface's code editor.

Class side of `CodeEditor`: `new`.

Instance side of `CodeEditor`: `launch`.

### HTMLView

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

Opens the web interface's documentation viewer.

Class side of `HTMLView`: `forDoc`.

Instance side of `HTMLView`: `launch`.

### Application

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

An empty class that documentation pages browse.

### Test

- Superclass: `Object`.
- Defined in: `33_smappl.mst`.

An empty class that documentation pages browse.

### HtmlWriter

- Superclass: `Object`.
- Instance variables: `stream`.
- Defined in: `34_tools.mst`.

Builds HTML text.

Class side of `HtmlWriter`: `new`.

Instance side of `HtmlWriter`: `contents`, `escaped:`, `init`, `raw:`.

### CodeView

- Superclass: `Visual`.
- Instance variables: `source`, `doneBlock`.
- Defined in: `34_tools.mst`.

Shows a method's source in a web page.

Class side of `CodeView`: `forString`.

Instance side of `CodeView`: `doneBlock:`, `htmlFragment`, `imbeddedVisual`, `model:`.

### ClassHierarchyOutliner

- Superclass: `Visual`.
- Instance variables: `rootMirror`.
- Defined in: `34_tools.mst`.

Shows a class hierarchy as an HTML tree.

Class side of `ClassHierarchyOutliner`: `for:`, `imbeddedVisualForClass:`.

Instance side of `ClassHierarchyOutliner`: `filterOnCommentsContaining:`, `filterOnUIUserClasses`, `htmlFragment`, `newClassNodeOn:`, `orSubclasses`, `render:on:open:`, `setRoot:`.

### ClassOutliner

- Superclass: `Visual`.
- Instance variables: `mirror`.
- Defined in: `34_tools.mst`.

Shows one class as an HTML outline.

Class side of `ClassOutliner`: `for:`.

Instance side of `ClassOutliner`: `addVarNodeFor:on:`, `editorFor:side:on:`, `htmlFragment`, `newMethodNodeFor:on:`, `openSide:selector:`, `primNote:on:`, `setMirror:`, `side:selectors:behavior:on:`, `subclassesOn:`, `varGroup:kind:names:on:`, `variablesOn:`.

### ImplementorsView

- Superclass: `Visual`.
- Instance variables: `query`.
- Defined in: `34_tools.mst`.

Lists the implementors of a selector.

Class side of `ImplementorsView`: `of:`.

Instance side of `ImplementorsView`: `defines:`, `htmlFragment`, `item:side:on:`, `setQuery:`.

### SendersView

- Superclass: `Visual`.
- Instance variables: `query`, `target`.
- Defined in: `34_tools.mst`.

Lists the senders of a selector.

Class side of `SendersView`: `of:`.

Instance side of `SendersView`: `htmlFragment`, `item:selector:side:on:`, `setQuery:`.

### DefinitionsView

- Superclass: `Visual`.
- Instance variables: `query`.
- Defined in: `34_tools.mst`.

Lists the classes whose names contain some text.

Class side of `DefinitionsView`: `of:`.

Instance side of `DefinitionsView`: `contains:sub:`, `htmlFragment`, `matches:in:at:`, `setQuery:`.

### UiBrowserService

- Superclass: `Object`.
- Defined in: `34_tools.mst`.

Answers the class tree that macOS's native browser shows.

Class side of `UiBrowserService`: `browseSnapshot`, `childrenOf:`, `namesOf:`, `nodeFor:`.

## The Objective-C bridge

These classes send messages to Objective-C objects on macOS. ROSLIN's engine has no Objective-C runtime, so they are not in `!Smalltalk`'s world.

### Cocoa

- Superclass: `Object`.
- Class variables: `Actions`, `NextTicket`.
- Defined in: `49_cocoa.mst`.

The bridge's entry point.

Class side of `Cocoa`: `action:`, `classNamed:`, `dispatchAction:`, `drainPool`, `nsString:`, `poolDo:`, `primNewAction:`, `primPoolPop`, `primPoolPush`, `unregisterAction:`.

### ObjcRef

- Superclass: `Object`.
- Defined in: `49_cocoa.mst`.

A handle on one Objective-C object.

Instance side of `ObjcRef`: `asString`, `copy`, `doesNotUnderstand:`, `isValid`, `objcClass`, `onMain`, `primSendAuto:args:`, `primSendMainAuto:args:`, `release`, `send:`, `send:args:`, `send:args:ret:`, `send:with:`, `send:with:with:`, `sendBool:`, `sendBool:args:`, `sendF64:`, `sendF64:args:`, `sendI64:`, `sendMain:args:`, `sendPoint:`, `sendRange:args:`, `sendRect:`, `sendString:`.

### ObjcMainProxy

- Superclass: `Object`.
- Instance variables: `ref`.
- Defined in: `49_cocoa.mst`.

Runs messages on the main thread.

Class side of `ObjcMainProxy`: `on:`.

Instance side of `ObjcMainProxy`: `doesNotUnderstand:`, `setRef:`, `target`.

### CocoaPool

- Superclass: `Object`.
- Instance variables: `kept`.
- Defined in: `49_cocoa.mst`.

Releases the objects made inside a block.

Class side of `CocoaPool`: `new`.

Instance side of `CocoaPool`: `init`, `isKept:`, `keep:`.

### CocoaString

- Superclass: `Object`.
- Instance variables: `ref`, `mutable`.
- Defined in: `50_cocoastring.mst`, on macOS only.

A string that is an `NSString`.

Class side of `CocoaString`: `fromString:`, `mutable:`, `new`, `on:`.

Instance side of `CocoaString`: `,`, `<`, `<=`, `=`, `>=`, `append:`, `asCocoaString`, `asLowercase`, `asNsFor:`, `asString`, `asSymbol`, `asUppercase`, `at:`, `characterCount`, `checkMutable`, `codePointAt:`, `compare:`, `copyFrom:to:`, `endsWith:`, `hash`, `includesSubstring:`, `indexOfSubstring:`, `isEmpty`, `isMutable`, `isValid`, `localizedCompare:`, `notEmpty`, `objcRef`, `printOn:`, `rangeAll`, `rangeOf:`, `release`, `setRef:mutable:`, `size`, `startsWith:`, `trimmed`.

### CocoaFile

- Superclass: `Object`.
- Defined in: `49a_cocoafile.mst`, on macOS only.

Reads and writes whole files as UTF-8 through Cocoa. On ROSLIN, use `Box query:` instead (see [files and paths](../riscos/04-files-and-paths.md)).

Class side of `CocoaFile`: `exists:`, `slurp:`, `spit:contents:`, `utf8`.

### CocoaPad

- Superclass: `Object`.
- Class variables: `Win`, `Field`, `Btn`, `Act`, `Count`.
- Defined in: `50_cocoapad.mst`, on macOS only.

A native window built from Smalltalk.

Class side of `CocoaPad`: `clicked`, `launch`, `teardown`.
