# Other run-time names

The run-time system that ROSLIN's compiler uses is shared with MacBCPL on macOS. Its table of built-in routines therefore contains some names that do nothing useful on ROSLIN: the sound and music routines, the iGui window routines and the compiler's own internal helpers. A program can call the first two groups without a link error, but they make no sound and open no window. This chapter lists them so that you can recognise them, and so that you do not choose them as names for your own procedures.

Each name in this chapter can also be called in lower case, like every built-in routine.

## Sound and music

The `Sound_*` and `Music_*` routines keep a table of numbered sound and tune slots, but play nothing. A routine that makes a sound records the slot and its length, and `Sound_Play` and `Music_Play` return immediately. For sound on ROSLIN, use the game pane's tunes and effects. See [graphics and sound](../riscos/06-graphics-and-sound.md#sound).

Their float parameters, such as frequencies and lengths in seconds, are declared to the compiler as plain words, so floats passed to them do not arrive as floats. They are of no use in a ROSLIN program.

### Sound routines

| Routine | Parameters |
|---|---|
| `Sound_Beep`, `Sound_Coin`, `Sound_Jump`, `Sound_Explode`, `Sound_BigExplode`, `Sound_SmallExplode`, `Sound_DistantExplode`, `Sound_MetalExplode`, `Sound_Zap`, `Sound_Shoot`, `Sound_Powerup`, `Sound_Hurt`, `Sound_Click`, `Sound_Bang`, `Sound_Blip`, `Sound_Pickup` | slot, a parameter, length |
| `Sound_SweepUp`, `Sound_SweepDown` | slot, start frequency, end frequency, length |
| `Sound_RandomBeep` | slot, seed, length |
| `Sound_Tone` | slot, frequency, length, waveform |
| `Sound_Note` | slot, MIDI note, length, waveform, attack, decay, sustain, release |
| `Sound_Noise` | slot, kind of noise, length |
| `Sound_FM` | slot, carrier, modulator, index, length |
| `Sound_Reverb`, `Sound_Delay`, `Sound_Distort` | slot, frequency, length, waveform, and three settings |
| `Sound_FilterTone`, `Sound_FilterNote` | slot, the sound, and filter settings |
| `Sound_Play` | slot, volume, pan |
| `Sound_StopAll`, `Sound_FreeAll`, `Sound_Count`, `Sound_GetVolume` | none |
| `Sound_Free`, `Sound_Playing`, `Sound_Duration` | slot |
| `Sound_SetVolume` | volume |

### Music routines

| Routine | Parameters |
|---|---|
| `Music_Load` | slot, a tune in ABC notation |
| `Music_Play` | slot, volume |
| `Music_StopAll`, `Music_PauseAll`, `Music_ResumeAll`, `Music_FreeAll`, `Music_Count`, `Music_State`, `Music_GetVolume` | none |
| `Music_Free`, `Music_Playing`, `Music_Tempo` | slot |
| `Music_SetVolume` | volume |

## iGui

The `iGui_*` routines are the window and drawing interface of NewBCPL on Windows. On ROSLIN each returns immediately and draws nothing. `iGui_OpenChild` and `iGui_OpenText` return increasing window numbers, and `iGui_NextEvent` reports no event. For windows on ROSLIN, use [Declaritive](../riscos/04-declaritive.md). For drawing, use [the game pane](../riscos/05-gamepane.md) or [VDU graphics](../riscos/06-graphics-and-sound.md).

| Group | Routines |
|---|---|
| Windows | `iGui_OpenChild`, `iGui_CloseChild`, `iGui_SetTitle`, `iGui_Quit` |
| Drawing | `iGui_BeginBatch`, `iGui_SubmitBatch`, `iGui_Clear`, `iGui_FillRect`, `iGui_StrokeRect`, `iGui_FillCircle`, `iGui_DrawLine`, `iGui_DrawText` |
| Events | `iGui_NextEvent`, `iGui_NextEventFor`, `iGui_DiscardStashedEvents`, `iGui_FilterOnWindow`, `iGui_UnfilterWindow`, `iGui_ClearFilter` |
| Text panes | `iGui_OpenText`, `iGui_TextWriteStr`, `iGui_TextWriteChar`, `iGui_TextNewline`, `iGui_TextSetCursor`, `iGui_TextClear`, `iGui_TextClearEol`, `iGui_TextClearEos`, `iGui_TextScrollUp`, `iGui_TextSetPen`, `iGui_TextResetPen`, `iGui_TextShowCaret` |

## Internal names

The compiler calls these names itself, to carry out operators and to manage memory. They are listed so that a program does not use them for its own procedures. A program should not call them.

| Names | Used for |
|---|---|
| `__newbcpl_len`, `__newbcpl_cons_len` | `LEN` of a vector or a list |
| `__newbcpl_freevec`, `__newbcpl_freelist` | `FREEVEC` and `FREELIST` |
| `__newbcpl_cons_alloc` | Making list cells |
| `__newbcpl_alloc_rec`, `__newbcpl_alloc_rec_arena`, `bcpl_promote` | Allocating vectors on the heap or in a scope's memory |
| `bcpl_arena_enter`, `bcpl_arena_free`, `bcpl_arena_reset` | A scope's memory, entered and freed |
| `__newbcpl_new_rec`, `__newbcpl_safepoint`, `__newbcpl_collect`, `__newbcpl_lookup_method`, `__newbcpl_default_method` | Records and methods, from the collector of NewBCPL |
| `__newbcpl_brk` | The `BRK` statement |
| `__newbcpl_test_panic` | A test of error handling, which stops the program |
| `bcpl_str_len`, `bcpl_str_char`, `bcpl_str_release` | `LEN` and `%` of a string, and freeing a string |
| `bcpl_objc_nsstring`, `bcpl_objc_nsstring_immortal`, `bcpl_objc_nsstring_to_utf8`, `bcpl_objc_retain`, `bcpl_objc_release` | Making, copying and counting strings |
| `bcpl_objc_get_class`, `bcpl_objc_sel`, `bcpl_objc_msgsend_ptr`, `bcpl_objc_msgsend_super_ptr`, `bcpl_objc_new`, `bcpl_objc_alloc_init`, `bcpl_objc_allocate_class`, `bcpl_objc_add_ivar`, `bcpl_objc_add_method`, `bcpl_objc_register_class`, `bcpl_objc_field_base`, `bcpl_objc_field_base_for`, `bcpl_objc_is_kind_of`, `bcpl_objc_make_block` | Objects, which stop the program on ROSLIN |
| `bcpl_obj_new`, `bcpl_obj_nil`, `bcpl_obj_field`, `bcpl_obj_method`, `bcpl_obj_is`, `bcpl_obj_as`, `bcpl_obj_class_name`, `bcpl_obj_dispose`, `bcpl_obj_end`, `bcpl_obj_free` | [Objects](../language/14-classes-and-objects.md) |
| `bcpl_autorelease_pool_push`, `bcpl_autorelease_pool_pop` | `POOL` blocks, which do nothing on ROSLIN |

## See also

- [Reserved features](../language/13-reserved-features.md)
- [Graphics and sound](../riscos/06-graphics-and-sound.md)
