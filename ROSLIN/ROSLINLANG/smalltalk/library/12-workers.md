# Workers

A worker is a second virtual machine in the same process, with its own heap and its own copy of the world, running on its own thread. Workers share nothing. Instead, they exchange messages, which are copied from one heap to the other. The world's `Worker` class spawns them and sends to them, and its supervision classes restart workers that crash.

The `!Smalltalk` engine does not set workers up. On ROSLIN, `Worker spawn` signals an `Error` with the text `cannot spawn a worker (no boot registered, or at the cap)`, and the classes in this chapter, with `IoWorker`, `DnsService`, `ParallelMandel` and the demo hosts that depend on them, are loaded but cannot start a worker. One method of `Worker` does work, and the IDE depends on it. This is `Worker primEvalDoit:`, which compiles and runs source text in the engine's own virtual machine.

## Worker

### Worker

- Superclass: `Object`.
- Instance variables: `id`.
- Class variables: `Handler`, `ReplyHandler`, `PendingReplies`, `NextCorr`, `CurrentCorr`, `CurrentPeer`, `CocoaEventHandler`, `UiReqHandler`, `SnapshotHandler`, `TranscriptLineHandler`, `DiedHandler`, `AnyDiedHook`, `DeadlineSweepHook`, `InFlightPeer`, `InFlightCorr`, `TickHandler`, `DeathWatchers`, `ExitWatchers`, `ExitHook`.
- Defined in: `47_worker.mst`.

#### primEvalDoit:

```smalltalk
Worker primEvalDoit: aString
```

Compiles the text as a file of class definitions and statements, as the world's own files are, installs the classes and methods, runs the statements, and answers the value of the last one. A text that does not compile answers a string that starts with `parse error` or `compile error`. Primitive 250. The Workspace's Do it and File it in, `*Smalltalk`'s programs and the layer of your changes all use it.

```smalltalk
Worker primEvalDoit: '3 + 4'.            "7"
Worker primEvalDoit: '3 +'               "a string that starts with parse error"
```

Class side of `Worker`: `abandonPending`, `alsoOnVmExiting:`, `alsoOnWorkerDied:`, `announceExiting:`, `classNamed:`, `dispatchInbox`, `dispatchOne:`, `dispatchPending`, `dispatchTick`, `exit`, `exit:`, `fireContinuationFor:corr:payload:`, `hasUi`, `isRpcRequest:`, `nextCorr`, `onAnyWorkerDied:`, `onCocoaEvent:`, `onDeadlineSweep:`, `onExit:`, `onMessage:`, `onReply:`, `onSnapshot:`, `onTick:`, `onTranscriptLine:`, `onUiRequest:`, `onWorkerDied:`, `pendingReplyCount`, `pickle:`, `primAlive:`, `primAwaitInbox:`, `primEvalDoit:`, `primEvalDoitQuiet:`, `primExitSelf`, `primPoll`, `primSelfId`, `primSend:corr:bytes:`, `primSendQuiet:corr:bytes:`, `primSpawn:`, `primSpawnGranted:`, `primTerminate:`, `primTickEvery:`, `primUiPeer`, `pumpInbox:`, `recoverInFlightWith:`, `registerReply:fromPeer:corr:`, `reply:`, `replyKeyFor:corr:`, `replyTo:corr:payload:`, `retireReplyFromPeer:corr:`, `runLoopWhile:`, `selfId`, `serveRpc:`, `serveUiDoit:peer:corr:`, `serveUiDoitQuiet:peer:corr:`, `serveUiRefresh:`, `serveUiReq:`, `serveUiSaveMethod:`, `serveUiSelect:`, `spawn`, `spawn:`, `spawnGranted:`, `stopTick`, `sweepIfArmed`, `tickEvery:`, `ui`, `uiDoit:onReply:`, `uiDoit:onReplyTimed:`, `uiPeer`, `uiRequest:args:onReply:`, `uiRequest:args:onReplyTimed:`, `unpickle:`.

Instance side of `Worker`: `call:on:args:onReply:`, `call:on:args:onReply:onError:`, `id`, `isAlive`, `send:`, `send:onReply:`, `setId:`, `terminate`.

### WorkerMessage

- Superclass: `Object`.
- Instance variables: `from`, `payload`.
- Defined in: `47_worker.mst`.

A worker's message handler receives one of these, containing the sender and the payload.

Class side of `WorkerMessage`: `from:payload:`.

Instance side of `WorkerMessage`: `from`, `isCocoaEvent`, `isSnapshot`, `isTick`, `isUiReq`, `isVmExiting`, `isWorkerDied`, `isWorkerTranscript`, `payload`, `setFrom:payload:`.

## Supervision

### WorkerSpec

- Superclass: `Object`.
- Instance variables: `name`, `initSource`, `restart`, `worker`, `startedAt`, `supervisorChild`, `afterRestart`.
- Defined in: `74_supervisor.mst`.

Class side of `WorkerSpec`: `forSupervisor:`, `named:init:restart:`.

Instance side of `WorkerSpec`: `afterRestart`, `afterRestart:`, `initSource`, `isSupervisorChild`, `name`, `restart`, `setName:init:restart:`, `setSupervisorChild:`, `startedAt`, `startedAt:`, `supervisorChild`, `worker`, `worker:`.

### WorkerSupervisor

- Superclass: `Object`.
- Instance variables: `name`, `strategy`, `children`, `maxRestarts`, `perSeconds`, `restartTimes`, `parent`, `state`.
- Class variables: `SpawnHook`.
- Defined in: `74_supervisor.mst`.

Class side of `WorkerSupervisor`: `clockHook:`, `named:strategy:`, `spawnHook:`, `spawnWorker:`.

Instance side of `WorkerSupervisor`: `applyStrategyFor:`, `childDied:`, `children`, `childSupervisorGaveUp:`, `clockNow`, `giveUp`, `initNamed:strategy:`, `maxRestarts:perSeconds:`, `name`, `parent:`, `pruneRestartsBefore:`, `restartAllFrom:`, `restartCount`, `restartOrGiveUp:`, `start`, `startChild:`, `state`, `stop`, `stopChild:`, `strategy`, `superviseNamed:init:`, `superviseNamed:init:afterRestart:`, `superviseNamed:init:restart:`, `superviseNamed:init:restart:afterRestart:`, `superviseSupervisor:`.

### ServiceWorker

- Superclass: `Object`.
- Instance variables: `targetName`.
- Class variables: `Deadlines`, `SendHook`.
- Defined in: `74_supervisor.mst`.

Class side of `ServiceWorker`: `cancelDeadline:`, `failPendingCallsTo:`, `isRpcErrorShaped:`, `liveDeadlineCount`, `named:`, `noteDeadlineKey:peer:corr:dueAt:onError:`, `reset`, `sendHook:`, `sendPeer:corr:payload:`, `sweepDeadlines`.

Instance side of `ServiceWorker`: `call:timeoutMs:onReply:onError:`, `cast:`, `setTargetName:`, `targetName`.

### SupervisorRegistry

- Superclass: `Object`.
- Class variables: `Owners`, `Installed`.
- Defined in: `74_supervisor.mst`.

Class side of `SupervisorRegistry`: `ensureInstalled`, `register:supervisor:spec:`, `reset`, `unregister:`, `workerDied:`.

### WorkerNames

- Superclass: `Object`.
- Class variables: `Table`.
- Defined in: `74_supervisor.mst`.

Class side of `WorkerNames`: `bind:to:`, `named:`, `reset`, `unbind:`.

### SupervisionClock

- Superclass: `Object`.
- Class variables: `Hook`.
- Defined in: `74_supervisor.mst`.

Class side of `SupervisionClock`: `hook:`, `now`.

## Applications and demos in workers

These classes run an AppSpec application or a game pane demo in its own worker, with the display in another. They are used by the macOS front end.

### AppVmClient

- Superclass: `Object`.
- Class variables: `Tool`, `AppId`.
- Defined in: `93_appvm.mst`.

Class side of `AppVmClient`: `appId`, `collectPanesOf:into:window:`, `currentSpec`, `handle:`, `installTick`, `localWindow`, `paneBlits`, `publish`, `serve:as:`, `tool`.

### AppVmHost

- Superclass: `Object`.
- Class variables: `Apps`, `Watching`.
- Defined in: `93_appvm.mst`.

Class side of `AppVmHost`: `appNamed:`, `apps`, `initSourceFor:tool:`, `liveCount`, `named:`, `noteDeath:`, `noteExit:why:`, `start:tool:`, `stop:`, `watchDeaths`.

### AppVmDisplay

- Superclass: `Object`.
- Class variables: `Frames`, `Peers`, `Previous`, `Installed`, `Retired`.
- Defined in: `93_appvm.mst`.

Class side of `AppVmDisplay`: `applyBlit:to:`, `frame:for:from:`, `frame:for:from:blits:`, `frameFor:`, `frames`, `idForPeer:`, `install`, `passOn:`, `peers`, `receive:`, `registerWindowFor:spec:`, `requestExit:for:`, `reset`, `retire:`, `retired`, `send:value:to:`, `vmExiting:from:`.

### DemoVmClient

- Superclass: `Object`.
- Class variables: `Fps`, `StartGen`.
- Defined in: `94_demovm.mst`.

Class side of `DemoVmClient`: `fps`, `handle:`, `serve`, `serveAt:`, `shutdown`, `tick`.

### DemoVmHost

- Superclass: `Object`.
- Class variables: `Vms`, `Watching`.
- Defined in: `94_demovm.mst`.

Class side of `DemoVmHost`: `initSourceFor:`, `liveCount`, `note:`, `start:`, `stopAll`, `vms`, `watchExits`.
