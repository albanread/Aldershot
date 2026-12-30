# Primitives

A primitive is an operation that the virtual machine performs itself, in Rust, rather than in Smalltalk. A method calls one with `<primitive: N>` at the start of its body (see [pragmas](../language/04-classes-and-methods.md#primitive)). When the primitive succeeds, its result is the method's answer. When it fails, for example because an argument has the wrong class, the rest of the method runs.

This appendix lists every numbered primitive the engine has, with the name the virtual machine gives it, its number of arguments, and the world's methods that call it. A primitive that the world does not call is still available for a program to use. Primitives 900 to 913 belong to the BOX engine. The table names the methods of MACVM's world on macOS, and `!Smalltalk`'s world leaves out the Objective-C classes. The engine has no macOS game pane, no worker virtual machines and no Objective-C runtime, so on ROSLIN the game pane primitives (200 to 219 and 253 to 276) have no effect, and the worker spawning primitives (220 and 280) and the Objective-C primitives (230 to 245) fail. ROSLIN's own `GamePane` methods replace the drawing primitives (see [GamePane and GraphTask](../riscos/03-gamepane-and-graphtask.md)).

## SmallInteger arithmetic and comparison

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 1 | `+` | 1 | `SmallInteger>>+` |
| 2 | `-` | 1 | `SmallInteger>>-` |
| 3 | `*` | 1 | `SmallInteger>>*` |
| 4 | `//` | 1 | `SmallInteger>>//` |
| 5 | `\\` | 1 | `SmallInteger>>\\` |
| 6 | `bitAnd:` | 1 | `SmallInteger>>bitAnd:` |
| 7 | `bitOr:` | 1 | `SmallInteger>>bitOr:` |
| 8 | `bitXor:` | 1 | `SmallInteger>>bitXor:` |
| 9 | `bitShift:` | 1 | `SmallInteger>>bitShift:` |
| 10 | `<` | 1 | `SmallInteger>><` |
| 11 | `<=` | 1 | `SmallInteger>><=` |
| 12 | `>` | 1 | `SmallInteger>>>` |
| 13 | `>=` | 1 | `SmallInteger>>>=` |
| 14 | `=` | 1 | `SmallInteger>>=` |
| 15 | `~=` | 1 | `SmallInteger>>~=` |

## Objects and indexing

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 20 | `identityHash` | 0 | `Object>>identityHash` |
| 21 | `class` | 0 | `Object>>class` |
| 22 | `==` | 1 | `Object>>==` |
| 23 | `basicNew` | 0 | `Object>>basicNew` |
| 24 | `basicNew:` | 1 | `Object>>basicNew:` |
| 25 | `instVarAt:` | 1 | `Object>>instVarAt:` |
| 26 | `at:` | 1 | `Array>>at:` |
| 27 | `at:put:` | 2 | `Array>>at:put:` |
| 28 | `size` | 0 | `Array>>size`, `ByteArray>>size`, `LargeInteger>>size`, `String>>size` |

## Bytes and strings

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 40 | `byteAt:` | 1 | `ByteArray>>at:`, `LargeInteger>>byteAt:`, `String>>basicByteAt:` |
| 41 | `byteAt:put:` | 2 | `ByteArray>>at:put:`, `LargeInteger>>byteAt:put:`, `String>>basicByteAt:put:` |
| 42 | `byteSize` | 0 | none in the world |
| 43 | `replaceFrom:to:with:` | 3 | `ByteArray>>replaceFrom:to:with:`, `String>>replaceFrom:to:with:` |
| 44 | `hashBytes` | 0 | `ByteArray>>hash`, `LargeInteger>>hash`, `String>>hash` |
| 45 | `compare:` | 1 | `ByteArray>>compare:`, `String>>compare:` |
| 46 | `concatBytes:` | 1 | none in the world |
| 47 | `smiPrintString` | 0 | `SmallInteger>>printString` |
| 48 | `bytesEqual:` | 1 | `String>>=` |

## Blocks, unwinding and reflection

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 50 | `value` | 0 | `BlockClosure>>value` |
| 51 | `value:` | 1 | `BlockClosure>>value:` |
| 52 | `value:value:` | 2 | `BlockClosure>>value:value:` |
| 53 | `value:value:value:` | 3 | `BlockClosure>>value:value:value:` |
| 54 | `valueWithArguments:` | 1 | `BlockClosure>>valueWithArguments:` |
| 60 | `ensure:` | 1 | `BlockClosure>>ensure:` |
| 61 | `ifCurtailed:` | 1 | `BlockClosure>>ifCurtailed:` |
| 62 | `primitiveOf:selector:` | 2 | `ClassMirror class>>primitiveOf:selector:` |
| 63 | `methodSends:selector:target:` | 3 | `ClassMirror class>>methodSends:selector:target:` |
| 64 | `perform:withArguments:` | 2 | `Object>>perform:withArguments:` |

## The system

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 90 | `quit` | 0 | none in the world |
| 91 | `printOnStdout:` | 1 | `TranscriptStream>>primPrint:` |
| 92 | `millisecondClock` | 0 | `SystemDictionary>>millisecondClock` |
| 93 | `gcScavenge` | 0 | `SystemDictionary>>gcScavenge` |
| 94 | `gcFull` | 0 | `SystemDictionary>>gcFull` |
| 95 | `error:` | 1 | `Object>>primError:` |
| 96 | `quit:` | 1 | `SystemDictionary>>quit:` |
| 97 | `gcStats` | 0 | `SystemDictionary>>gcStats` |
| 98 | `allClasses` | 0 | `ClassMirror class>>allClasses` |
| 99 | `selectorsOf:` | 1 | `ClassMirror class>>selectorsOf:` |

## Double

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 100 | `+` | 1 | `Double>>+` |
| 101 | `-` | 1 | `Double>>-` |
| 102 | `*` | 1 | `Double>>*` |
| 103 | `/` | 1 | `Double>>/` |
| 104 | `<` | 1 | `Double>><` |
| 105 | `=` | 1 | `Double>>=` |
| 106 | `sqrt` | 0 | `Double>>sqrt` |
| 107 | `floor` | 0 | `Double>>floor` |
| 108 | `asDouble` | 0 | `SmallInteger>>asDouble` |
| 109 | `printDigits` | 0 | `Double>>printDigits` |
| 110 | `asSymbol` | 0 | `String>>asSymbol` |
| 111 | `__vmStats` | 0 | none in the world |

## Double functions

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 121 | `sin` | 0 | `Double>>sin` |
| 122 | `cos` | 0 | `Double>>cos` |
| 123 | `tan` | 0 | `Double>>tan` |
| 124 | `exp` | 0 | `Double>>exp` |
| 125 | `ln` | 0 | `Double>>ln` |
| 126 | `atan` | 0 | `Double>>atan` |

## Vectors and FloatArray

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 127 | `x:y:` | 2 | `Float64x2 class>>x:y:` |
| 128 | `splat:` | 1 | `Float64x2 class>>splat:` |
| 129 | `+` | 1 | `Float64x2>>+` |
| 130 | `-` | 1 | `Float64x2>>-` |
| 131 | `*` | 1 | `Float64x2>>*` |
| 132 | `/` | 1 | `Float64x2>>/` |
| 133 | `at:` | 1 | `Float64x2>>at:` |
| 134 | `x:y:z:w:` | 4 | `Float32x4 class>>x:y:z:w:` |
| 135 | `splat:` | 1 | `Float32x4 class>>splat:` |
| 136 | `+` | 1 | `Float32x4>>+` |
| 137 | `-` | 1 | `Float32x4>>-` |
| 138 | `*` | 1 | `Float32x4>>*` |
| 139 | `/` | 1 | `Float32x4>>/` |
| 140 | `at:` | 1 | `Float32x4>>at:` |
| 141 | `new:` | 1 | `FloatArray class>>new:` |
| 142 | `at:` | 1 | `FloatArray>>at:` |
| 143 | `at:put:` | 2 | `FloatArray>>at:put:` |
| 144 | `size` | 0 | `FloatArray>>size` |
| 145 | `+@` | 1 | `FloatArray>>+@` |
| 146 | `sum` | 0 | `FloatArray>>sum` |
| 147 | `dot:` | 1 | `FloatArray>>dot:` |
| 148 | `x:y:z:w:` | 4 | `Int32x4 class>>x:y:z:w:` |
| 149 | `splat:` | 1 | `Int32x4 class>>splat:` |
| 150 | `+` | 1 | `Int32x4>>+` |
| 151 | `-` | 1 | `Int32x4>>-` |
| 152 | `*` | 1 | `Int32x4>>*` |
| 153 | `at:` | 1 | `Int32x4>>at:` |
| 154 | `scale:` | 1 | `FloatArray>>scale:` |
| 155 | `max` | 0 | `FloatArray>>max` |
| 156 | `min` | 0 | `FloatArray>>min` |

## Reflection

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 157 | `instanceVariablesOf:` | 1 | `ClassMirror class>>instanceVariablesOf:` |
| 158 | `classVariablesOf:` | 1 | `ClassMirror class>>classVariablesOf:` |

## The game pane, sprites and sound

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 200 | `GamePane>>clearR:g:b:` | 3 | none in the world |
| 201 | `GamePane>>paletteAt:r:g:b:` | 4 | none in the world |
| 202 | `GamePane>>cls:` | 1 | none in the world |
| 203 | `GamePane>>point:y:color:` | 3 | none in the world |
| 204 | `GamePane>>line:y:to:y:color:` | 5 | none in the world |
| 205 | `GamePane>>fill:y:width:height:color:` | 5 | none in the world |
| 206 | `GamePane>>disc:y:radius:color:` | 4 | none in the world |
| 207 | `GamePane>>present` | 0 | none in the world |
| 208 | `GamePane>>run` | 0 | none in the world |
| 209 | `GamePane>>stop` | 0 | none in the world |
| 210 | `GamePane>>primDefineSprite:rows:` | 2 | `GamePane>>primDefineSprite:rows:` |
| 211 | `GamePane>>primSpriteColor:index:r:g:b:` | 5 | `GamePane>>primSpriteColor:index:r:g:b:` |
| 212 | `GamePane>>primMoveSprite:x:y:` | 3 | `GamePane>>primMoveSprite:x:y:` |
| 213 | `Sound>>primPlay:` | 1 | `Sound>>primPlay:` |
| 214 | `Tune>>primPlayTune:` | 1 | `Tune>>primPlayTune:` |
| 215 | `GamePane>>blit:` | 1 | none in the world |

## Workers

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 220 | `Worker class>>primSpawn:` | 1 | `Worker class>>primSpawn:` |
| 221 | `Worker class>>primSend:corr:bytes:` | 3 | `Worker class>>primSend:corr:bytes:`, `Worker class>>primSendQuiet:corr:bytes:` |
| 222 | `Worker class>>primPoll` | 0 | `Worker class>>primPoll` |
| 223 | `Worker class>>primAwaitInbox:` | 1 | `Worker class>>primAwaitInbox:` |
| 224 | `Worker class>>primTerminate:` | 1 | `Worker class>>primTerminate:` |
| 225 | `Worker class>>primAlive:` | 1 | `Worker class>>primAlive:` |
| 226 | `Worker class>>primSelfId` | 0 | `Worker class>>primSelfId` |
| 227 | `Worker class>>pickle:` | 1 | `Worker class>>pickle:` |
| 228 | `Worker class>>unpickle:` | 1 | `Worker class>>unpickle:` |
| 229 | `Worker class>>primUiPeer` | 0 | `Worker class>>primUiPeer` |

## The Objective-C bridge

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 230 | `Cocoa class>>primClassNamed:` | 1 | `Cocoa class>>classNamed:` |
| 231 | `ObjcRef>>primSend:` | 1 | `ObjcRef>>send:` |
| 232 | `ObjcRef>>primSend:with:` | 2 | `ObjcRef>>send:with:` |
| 233 | `ObjcRef>>primSend:with:with:` | 3 | `ObjcRef>>send:with:with:` |
| 234 | `ObjcRef>>primSendI64:` | 1 | none in the world |
| 235 | `ObjcRef>>primSendString:` | 1 | `ObjcRef>>sendString:` |
| 236 | `ObjcRef>>primRelease` | 0 | `ObjcRef>>release` |
| 237 | `Cocoa class>>primNSString:` | 1 | `Cocoa class>>nsString:` |
| 238 | `Cocoa class>>primDrainPool` | 0 | `Cocoa class>>drainPool` |
| 239 | `ObjcRef>>primIsValid` | 0 | `ObjcRef>>isValid` |
| 240 | `ObjcRef>>primSend:args:ret:` | 3 | `ObjcRef>>send:args:ret:` |
| 241 | `ObjcRef>>primSendAuto:args:` | 2 | `ObjcRef>>primSendAuto:args:` |
| 242 | `ObjcRef>>primSendMainAuto:args:` | 2 | `ObjcRef>>primSendMainAuto:args:` |
| 243 | `Cocoa class>>primNewAction:` | 1 | `Cocoa class>>primNewAction:` |
| 244 | `Cocoa class>>primPoolPush` | 0 | `Cocoa class>>primPoolPush` |
| 245 | `Cocoa class>>primPoolPop` | 0 | `Cocoa class>>primPoolPop` |

## Objects, blocks and clocks

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 246 | `respondsTo:` | 1 | `Object>>respondsTo:` |
| 247 | `shallowCopy` | 0 | `Object>>shallowCopy` |
| 248 | `numArgs` | 0 | `BlockClosure>>numArgs` |
| 249 | `MacvmDelegate class>>primNewDelegate:ticket:` | 2 | none in the world |
| 250 | `Worker class>>primEvalDoit:` | 1 | none in the world |
| 251 | `halt` | 0 | none in the world |
| 252 | `microsecondClock` | 0 | none in the world |

## The game pane and workers

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 253 | `GamePane>>resizeTo:by:` | 2 | none in the world |
| 254 | `GamePane>>text:x:y:rgb:scale:` | 5 | none in the world |
| 255 | `GamePane>>textClear` | 0 | none in the world |
| 256 | `GamePane>>primAddFrame:rows:` | 2 | `GamePane>>primAddFrame:rows:` |
| 257 | `GamePane>>primPlace:x:y:frame:` | 4 | `GamePane>>primPlace:x:y:frame:` |
| 258 | `GamePane>>primHide:` | 1 | `GamePane>>primHide:` |
| 259 | `GamePane>>shader:` | 1 | `GamePane>>shader:` |
| 260 | `GamePane>>shaderParam:value:` | 2 | `GamePane>>shaderParam:value:` |
| 261 | `GamePane>>linePaletteAt:index:rgb:` | 3 | `GamePane>>linePaletteAt:index:rgb:` |
| 262 | `GamePane>>frameRate:` | 1 | `GamePane>>primFrameRate:` |
| 263 | `Sound class>>playEffect:` | 1 | `Sound class>>playEffect:` |
| 264 | `Worker class>>primEvalDoitQuiet:` | 1 | `Worker class>>primEvalDoitQuiet:` |
| 265 | `instVarAt:put:` | 2 | `Object>>instVarAt:put:` |
| 266 | `GamePane>>overscan:` | 1 | none in the world |
| 267 | `GamePane>>scrollTo:y:` | 2 | none in the world |
| 268 | `GamePane>>openDirect:height:` | 2 | none in the world |
| 269 | `GamePane>>screenMemory` | 0 | none in the world |
| 270 | `GamePane>>screenStride` | 0 | `GamePane>>screenStride` |
| 271 | `GamePane>>textMemory` | 0 | `GamePane>>textMemory` |
| 272 | `GamePane>>textCols` | 0 | `GamePane>>textCols` |
| 273 | `GamePane>>textRows` | 0 | `GamePane>>textRows` |
| 275 | `GamePane>>paletteMemory` | 0 | `GamePane>>paletteMemory` |
| 276 | `GamePane>>paletteGlobalBase` | 0 | `GamePane>>paletteGlobalBase` |
| 277 | `Worker class>>primTickEvery:` | 1 | `Worker class>>primTickEvery:` |
| 278 | `Worker class>>primExitSelf` | 0 | `Worker class>>primExitSelf` |
| 279 | `GamePane class>>primInputState` | 0 | `GamePane class>>inputState` |
| 280 | `Worker class>>primSpawnGranted:` | 1 | `Worker class>>primSpawnGranted:` |

## The Box class

| Number | Primitive | Arguments | Used by |
|---|---|---|---|
| 900 | `primSend:` | 1 | `Box class>>primSend:` |
| 901 | `nextLine:` | 1 | `Box class>>nextLine:` |
| 902 | `slotWidth:` | 1 | `Box class>>slotWidth:` |
| 903 | `slotHeight:` | 1 | `Box class>>slotHeight:` |
| 904 | `slot:fillX:y:w:h:rgb:` | 6 | `Box class>>slot:fillX:y:w:h:rgb:` |
| 905 | `slot:text:x:y:` | 4 | `Box class>>slot:text:x:y:` |
| 906 | `slot:scrollX:y:w:h:by:` | 6 | `Box class>>slot:scrollX:y:w:h:by:` |
| 907 | `slot:blitX:y:w:h:bytes:` | 6 | `Box class>>slot:blitX:y:w:h:bytes:` |
| 908 | `slot:damageX0:y0:x1:y1:` | 5 | `Box class>>slot:damageX0:y0:x1:y1:` |
| 909 | `fontSize:metric:` | 2 | `Box class>>fontSize:metric:` |
| 910 | `widthOf:size:` | 2 | `Box class>>widthOf:size:` |
| 911 | `pen:rgb:back:` | 3 | `Box class>>pen:rgb:back:` |
| 912 | `query:` | 1 | `Box class>>query:` |
| 913 | `stackText` | 0 | `Box class>>stackText` |
