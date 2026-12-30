# The generated modules

Forty-five modules of the riscos package are generated from a database of the SWIs that the RISC OS Programmer's Reference Manuals (the PRMs) describe. Each has one Mojo function for each SWI of one RISC OS module, named after the SWI in lower case with underscores. For example, `OS_ReadMonotonicTime` is `os.read_monotonic_time`, and `Wimp_CreateWindow` is `wimp.create_window`. This chapter lists every function, the SWI it calls, its page in the PRMs, and whether ROSLIN answers the SWI. It also describes `riscos.clib` and the `demos` package.

```mojo
from riscos import os


def main():
    var start = os.read_monotonic_time()
    var width = os.read_mode_variable(Int32(-1), Int32(11)) + 1
    print("running for", start // 100, "seconds; the screen is", width, "pixels wide")
```

## How the bindings work

Each binding is one `external_call` to a C function named exactly like its SWI. On ROSLIN those C functions are made by `apps/mojo/gen_shims.py` from BOX's shims, into `out/gen/mojo/swis_roslin.c`. Each places its arguments in ten 64-bit registers, calls `rmj_gate` with the SWI's number and name, and returns the register that holds the SWI's result. The two shims that the generator omits, `Wimp_Initialise` and `Wimp_CloseDown`, are written by hand in `mojo_swis.c`.

These rules follow:

- **Arguments.** A register that holds a number is an `Int32`, and a register that holds an address is an `UnsafePointer[UInt8, MutUntrackedOrigin]` (shown as `Ptr` in the tables) or a pointer to `Int32` words (`WordPtr`). A parameter named `out_...` is a pointer to a word that the SWI's output is written to.
- **Results.** A SWI with one result returns it as an `Int32`. A SWI with none returns `None`. A SWI with several results returns one and writes the rest through `out_` pointers, or has no binding that returns all of them. For such a SWI, call [`swi.call`](02-swi.md#call).
- **Errors end the program.** `rmj_gate` behaves as a SWI without the X bit does on RISC OS. An error is written to standard error as `<SWI>: <message> (error &<number>)`, shown in an error box titled `Error`, and the program exits with status 1. The same happens for a SWI that ROSLIN does not answer, with the message `SWI &<number> is not known on ROSLIN`.
- **On ROSLIN.** The "ROSLIN" column in the tables shows whether ROSLIN answers the SWI, yes or no. Only call a binding whose SWI ROSLIN answers. [SWIs on ROSLIN](12-swis-on-roslin.md) describes how each one behaves.

To use a SWI whose binding ROSLIN does not answer, or to catch its error, call it through [riscos.swi](02-swi.md) instead, which raises an error the program can catch.

Of the 438 bindings, ROSLIN answers 200.

| Module | Bindings | Answered on ROSLIN |
|---|---|---|
| [`riscos.adfs`](#riscosadfs) | 13 | 0 |
| [`riscos.basictrans`](#riscosbasictrans) | 3 | 0 |
| [`riscos.buffer`](#riscosbuffer) | 8 | 0 |
| [`riscos.cache`](#riscoscache) | 5 | 0 |
| [`riscos.colour_picker`](#riscoscolour_picker) | 9 | 9 |
| [`riscos.colour_trans`](#riscoscolour_trans) | 29 | 29 |
| [`riscos.compress_jpeg`](#riscoscompress_jpeg) | 2 | 0 |
| [`riscos.debugger`](#riscosdebugger) | 1 | 0 |
| [`riscos.device_fs`](#riscosdevice_fs) | 5 | 0 |
| [`riscos.dma`](#riscosdma) | 4 | 0 |
| [`riscos.dosfs`](#riscosdosfs) | 2 | 0 |
| [`riscos.drag_an_object`](#riscosdrag_an_object) | 1 | 1 |
| [`riscos.drag_asprite`](#riscosdrag_asprite) | 1 | 0 |
| [`riscos.draw`](#riscosdraw) | 4 | 4 |
| [`riscos.draw_file`](#riscosdraw_file) | 1 | 0 |
| [`riscos.econet`](#riscoseconet) | 26 | 0 |
| [`riscos.file_core`](#riscosfile_core) | 4 | 0 |
| [`riscos.filer_action`](#riscosfiler_action) | 3 | 0 |
| [`riscos.filter`](#riscosfilter) | 1 | 0 |
| [`riscos.font`](#riscosfont) | 30 | 23 |
| [`riscos.fpemulator`](#riscosfpemulator) | 1 | 0 |
| [`riscos.fslock`](#riscosfslock) | 2 | 0 |
| [`riscos.hourglass`](#riscoshourglass) | 7 | 5 |
| [`riscos.iic`](#riscosiic) | 1 | 0 |
| [`riscos.joystick`](#riscosjoystick) | 1 | 0 |
| [`riscos.jpeg`](#riscosjpeg) | 5 | 5 |
| [`riscos.make_psfont`](#riscosmake_psfont) | 1 | 0 |
| [`riscos.message_trans`](#riscosmessage_trans) | 5 | 3 |
| [`riscos.net_fs`](#riscosnet_fs) | 15 | 0 |
| [`riscos.net_print`](#riscosnet_print) | 8 | 0 |
| [`riscos.os`](#riscosos) | 77 | 38 |
| [`riscos.parallel`](#riscosparallel) | 1 | 0 |
| [`riscos.pdriver`](#riscospdriver) | 21 | 16 |
| [`riscos.pdumper`](#riscospdumper) | 6 | 0 |
| [`riscos.podule`](#riscospodule) | 14 | 0 |
| [`riscos.portable`](#riscosportable) | 4 | 0 |
| [`riscos.ram_fs`](#riscosram_fs) | 4 | 0 |
| [`riscos.resource_fs`](#riscosresource_fs) | 2 | 0 |
| [`riscos.screen_blanker`](#riscosscreen_blanker) | 1 | 0 |
| [`riscos.shared_clibrary`](#riscosshared_clibrary) | 2 | 0 |
| [`riscos.shell`](#riscosshell) | 1 | 0 |
| [`riscos.sound`](#riscossound) | 23 | 0 |
| [`riscos.task_manager`](#riscostask_manager) | 3 | 3 |
| [`riscos.territory`](#riscosterritory) | 32 | 16 |
| [`riscos.wimp`](#riscoswimp) | 49 | 48 |

## The modules

### riscos.adfs

The ADFS filing system: discs, drives and the disc controller. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `controller_type` | `drive: Int32` | `None` | ADFS_ControllerType &40248 | 2-294 | no |
| `describe_disc` |  | `None` | ADFS_DescribeDisc &40245 | 2-290 | no |
| `disc_op` |  | `None` | ADFS_DiscOp &40240 | 2-283 | no |
| `drives` |  | `None` | ADFS_Drives &40242 | 2-286 | no |
| `eccsand_retries` |  | `None` | ADFS_ECCSAndRetries &40250 | 2-303 | no |
| `flp_process_dcb` |  | `None` | ADFS_FlpProcessDCB &40247 | 2-293 | no |
| `free_space` |  | `None` | ADFS_FreeSpace &40243 | 2-287 | no |
| `free_space64` |  | `None` | ADFS_FreeSpace64 &40252 | 5a-189 | no |
| `lock_ide` | `flags: Int32` | `None` | ADFS_LockIDE &40251 | 5a-188 | no |
| `misc_op` |  | `None` | ADFS_MiscOp &4024C | 2-302 | no |
| `retries` | `mask: Int32, value: Int32, out_value: WordPtr, out_value2: WordPtr` | `Int32` | ADFS_Retries &40244 | 2-288 | no |
| `sector_disc_op` |  | `None` | ADFS_SectorDiscOp &4024D | 5a-187 | no |
| `vet_format` | `ptr: Ptr, parameter: Int32` | `None` | ADFS_VetFormat &40246 | 2-291 | no |

See also: [riscos.basictrans](#riscosbasictrans).

### riscos.basictrans

BASICTrans, the module that holds BBC BASIC's messages and help in a language. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `error` | `unique: Int32, buffer: Ptr` | `None` | BASICTrans_Error &42C81 | 4-243 | no |
| `help` | `ptr: Ptr, ptr2: Ptr, ptr3: Ptr` | `None` | BASICTrans_HELP &42C80 | 4-242 | no |
| `message` | `message: Int32, message2: Int32` | `None` | BASICTrans_Message &42C82 | 4-244 | no |

See also: [riscos.adfs](#riscosadfs), [riscos.buffer](#riscosbuffer).

### riscos.buffer

The buffer manager: buffers that device drivers fill and empty. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `create` | `buffer: Ptr, size: Ptr, handle: Ptr` | `None` | Buffer_Create &42940 | 4-88 | no |
| `deregister` | `handle: Ptr` | `None` | Buffer_Deregister &42943 | 4-93 | no |
| `get_info` | `handle: Ptr, out_buffer: WordPtr, out_offset: WordPtr, out_offset2: WordPtr, out_buffer2: WordPtr, out_count: WordPtr` | `Int32` | Buffer_GetInfo &42947 | 4-99 | no |
| `modify_flags` | `handle: Ptr, mask: Int32, mask2: Int32, out_value: WordPtr` | `Int32` | Buffer_ModifyFlags &42944 | 4-94 | no |
| `register` | `buffer: Ptr, buffer2: Ptr, buffer3: Ptr, handle: Ptr` | `None` | Buffer_Register &42942 | 4-91 | no |
| `remove` | `handle: Ptr` | `None` | Buffer_Remove &42941 | 4-90 | no |
| `threshold` | `handle: Ptr, threshold: Int32` | `Int32` | Buffer_Threshold &42948 | 4-101 | no |
| `unlink_device` | `handle: Ptr` | `None` | Buffer_UnlinkDevice &42946 | 4-98 | no |

See also: [riscos.basictrans](#riscosbasictrans), [riscos.cache](#riscoscache).

### riscos.cache

The processor's caches. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `cacheable` | `mask: Int32, mask2: Int32` | `Int32` | Cache_Cacheable &281 | 4-194 | no |
| `control` | `mask: Int32, mask2: Int32` | `Int32` | Cache_Control &280 | 4-192 | no |
| `disruptive` | `mask: Int32, mask2: Int32` | `Int32` | Cache_Disruptive &283 | 4-198 | no |
| `flush` |  | `None` | Cache_Flush &284 | 4-200 | no |
| `updateable` | `mask: Int32, mask2: Int32` | `Int32` | Cache_Updateable &282 | 4-196 | no |

See also: [riscos.buffer](#riscosbuffer), [riscos.colour_picker](#riscoscolour_picker).

### riscos.colour_picker

The ColourPicker: the standard dialogue for choosing a colour. ROSLIN answers every SWI of this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `close_dialogue` | `flags: Int32, handle: Int32` | `None` | ColourPicker_CloseDialogue &47703 | 5a-566 | yes |
| `deregister_model` |  | `None` | ColourPicker_DeregisterModel &47701 | 5a-561 | yes |
| `help_reply` | `flags: Int32, block: Ptr` | `None` | ColourPicker_HelpReply &47707 | 5a-572 | yes |
| `model_swi` |  | `None` | ColourPicker_ModelSWI &47708 | 5a-574 | yes |
| `open_dialogue` | `flags: Int32, block: Ptr` | `Int32` | ColourPicker_OpenDialogue &47702 | 5a-563 | yes |
| `read_dialogue` | `flags: Int32, handle: Int32, block: Ptr` | `Int32` | ColourPicker_ReadDialogue &47705 | 5a-569 | yes |
| `register_model` |  | `None` | ColourPicker_RegisterModel &47700 | 5a-561 | yes |
| `set_colour` |  | `None` | ColourPicker_SetColour &47706 | 5a-571 | yes |
| `update_dialogue` |  | `None` | ColourPicker_UpdateDialogue &47704 | 5a-568 | yes |

See also: [riscos.cache](#riscoscache), [riscos.colour_trans](#riscoscolour_trans).

### riscos.colour_trans

ColourTrans: colours by red, green and blue, translation tables, calibration. ROSLIN answers every SWI of this module.

```mojo
from riscos import colour_trans


def main():
    var colour = colour_trans.gcolto_colour_number(Int32(0x2A))
    print("GCOL &2A is colour", colour)
    print("and back", colour_trans.colour_number_to_gcol(colour))
```

See also: [riscos.vdu](05-vdu-graphics.md), [set_colour](07-desktop-applications.md#set_colour).

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `colour_number_to_gcol` | `colour: Int32` | `Int32` | ColourTrans_ColourNumberToGCOL &4074D | 3-367 | yes |
| `convert_cieto_rgb` | `value: Int32, value2: Int32, value3: Int32, out_green: WordPtr, out_blue: WordPtr` | `Int32` | ColourTrans_ConvertCIEToRGB &40756 | 3-381 | yes |
| `convert_cmykto_rgb` | `cyan: Int32, magenta: Int32, yellow: Int32, key: Int32, out_green: WordPtr, out_blue: WordPtr` | `Int32` | ColourTrans_ConvertCMYKToRGB &4075B | 3-391 | yes |
| `convert_device_colour` | `colour: Int32, ptr: Ptr` | `Int32` | ColourTrans_ConvertDeviceColour &40753 | 3-376 | yes |
| `convert_device_palette` | `count: Int32, colour: Ptr, colour2: Ptr, ptr: Ptr` | `None` | ColourTrans_ConvertDevicePalette &40754 | 3-377 | yes |
| `convert_hsvto_rgb` | `hue: Int32, saturation: Int32, value: Int32, out_green: WordPtr, out_blue: WordPtr` | `Int32` | ColourTrans_ConvertHSVToRGB &40759 | 3-387 | yes |
| `convert_rgbto_cie` | `red: Int32, green: Int32, blue: Int32, out_value: WordPtr, out_value2: WordPtr` | `Int32` | ColourTrans_ConvertRGBToCIE &40755 | 3-379 | yes |
| `convert_rgbto_cmyk` | `red: Int32, green: Int32, blue: Int32, out_magenta: WordPtr, out_yellow: WordPtr, out_key: WordPtr` | `Int32` | ColourTrans_ConvertRGBToCMYK &4075A | 3-389 | yes |
| `convert_rgbto_hsv` | `red: Int32, green: Int32, blue: Int32, out_saturation: WordPtr, out_value: WordPtr` | `Int32` | ColourTrans_ConvertRGBToHSV &40758 | 3-385 | yes |
| `gcolto_colour_number` | `gcol: Int32` | `Int32` | ColourTrans_GCOLToColourNumber &4074C | 3-366 | yes |
| `generate_table` |  | `None` | ColourTrans_GenerateTable &40763 | 3-406 | yes |
| `invalidate_cache` |  | `None` | ColourTrans_InvalidateCache &40750 | 3-372 | yes |
| `misc_op` |  | `None` | ColourTrans_MiscOp &4075F | 3-399 | yes |
| `read_calibration` | `size: Ptr` | `Int32` | ColourTrans_ReadCalibration &40752 | 3-375 | yes |
| `return_colour_number` | `palette_entry: Int32` | `Int32` | ColourTrans_ReturnColourNumber &40744 | 3-352 | yes |
| `return_colour_number_for_mode` | `palette_entry: Int32, mode: Int32, palette: Ptr` | `Int32` | ColourTrans_ReturnColourNumberForMode &40746 | 3-355 | yes |
| `return_font_colours` | `font: Int32, palette_entry: Int32, palette_entry2: Int32, offset: Int32, out_offset: WordPtr` | `Int32` | ColourTrans_ReturnFontColours &4074E | 3-368 | yes |
| `return_gcol` | `palette_entry: Int32` | `Int32` | ColourTrans_ReturnGCOL &40742 | 3-348 | yes |
| `return_gcolfor_mode` | `palette_entry: Int32, mode: Int32, palette: Ptr` | `Int32` | ColourTrans_ReturnGCOLForMode &40745 | 3-353 | yes |
| `return_opp_colour_number` | `palette_entry: Int32` | `Int32` | ColourTrans_ReturnOppColourNumber &40749 | 3-361 | yes |
| `return_opp_colour_number_for_mode` | `palette_entry: Int32, mode: Int32, palette: Ptr` | `Int32` | ColourTrans_ReturnOppColourNumberForMode &4074B | 3-364 | yes |
| `return_opp_gcol` | `palette_entry: Int32` | `Int32` | ColourTrans_ReturnOppGCOL &40747 | 3-357 | yes |
| `return_opp_gcolfor_mode` | `palette_entry: Int32, mode: Int32, palette: Ptr` | `Int32` | ColourTrans_ReturnOppGCOLForMode &4074A | 3-362 | yes |
| `set_calibration` | `ptr: Ptr` | `None` | ColourTrans_SetCalibration &40751 | 3-374 | yes |
| `set_font_colours` | `font: Int32, palette_entry: Int32, palette_entry2: Int32, offset: Int32, out_offset: WordPtr` | `Int32` | ColourTrans_SetFontColours &4074F | 3-370 | yes |
| `set_opp_text_colour` | `palette_entry: Int32, colour: Int32` | `Int32` | ColourTrans_SetOppTextColour &40762 | 3-403 | yes |
| `set_text_colour` | `palette_entry: Int32, colour: Int32` | `Int32` | ColourTrans_SetTextColour &40761 | 3-401 | yes |
| `write_calibration_to_file` | `flags: Int32, file: Int32` | `None` | ColourTrans_WriteCalibrationToFile &40757 | 3-383 | yes |
| `write_loadings_to_file` | `file: Int32` | `None` | ColourTrans_WriteLoadingsToFile &40760 | 3-400 | yes |

### riscos.compress_jpeg

CompressJPEG: making JPEG files. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `finish` | `jpeg: Int32` | `Int32` | CompressJPEG_Finish &4A502 | 5a-622 | no |
| `write_line` | `jpeg: Int32, buffer: Ptr` | `None` | CompressJPEG_WriteLine &4A501 | 5a-621 | no |

See also: [riscos.colour_trans](#riscoscolour_trans), [riscos.debugger](#riscosdebugger).

### riscos.debugger

The Debugger module. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `disassemble` |  | `None` | Debugger_Disassemble &40380 | 4-226 | no |

See also: [riscos.compress_jpeg](#riscoscompress_jpeg), [riscos.device_fs](#riscosdevice_fs).

### riscos.device_fs

DeviceFS: devices as files. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `deregister` | `handle: Int32` | `None` | DeviceFS_Deregister &42741 | 2-438 | no |
| `deregister_objects` | `handle: Int32, ptr: Ptr` | `None` | DeviceFS_DeregisterObjects &42743 | 2-440 | no |
| `received_character` | `byte: Int32, handle: Int32` | `None` | DeviceFS_ReceivedCharacter &42746 | 2-443 | no |
| `register_objects` | `handle: Int32, ptr: Ptr` | `None` | DeviceFS_RegisterObjects &42742 | 2-439 | no |
| `threshold` | `handle: Int32, value: Int32` | `None` | DeviceFS_Threshold &42745 | 2-442 | no |

See also: [riscos.debugger](#riscosdebugger), [riscos.dma](#riscosdma).

### riscos.dma

The DMA manager. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `deregister_channel` | `handle: Int32` | `None` | DMA_DeregisterChannel &46141 | 5a-90 | no |
| `resume_transfer` | `flags: Int32, dma: Int32` | `None` | DMA_ResumeTransfer &46145 | 5a-97 | no |
| `suspend_transfer` | `flags: Int32, dma: Int32` | `None` | DMA_SuspendTransfer &46144 | 5a-95 | no |
| `terminate_transfer` | `block: Ptr, dma: Int32` | `None` | DMA_TerminateTransfer &46143 | 5a-93 | no |

See also: [riscos.device_fs](#riscosdevice_fs), [riscos.dosfs](#riscosdosfs).

### riscos.dosfs

DOSFS: discs in the MS-DOS format. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `disc_format` | `ptr: Ptr, swi: Int32, parameter: Int32, format: Int32` | `None` | DOSFS_DiscFormat &44B00 | 2-335 | no |
| `layout_structure` | `structure: Int32, block: Ptr, ptr: Ptr, file: Int32` | `None` | DOSFS_LayoutStructure &44B01 | 2-338 | no |

See also: [riscos.dma](#riscosdma), [riscos.drag_an_object](#riscosdrag_an_object).

### riscos.drag_an_object

DragAnObject: dragging a drawn object. ROSLIN answers every SWI of this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `stop` |  | `None` | DragAnObject_Stop &49C41 | 5a-519 | yes |

See also: [riscos.dosfs](#riscosdosfs), [riscos.drag_asprite](#riscosdrag_asprite).

### riscos.drag_asprite

DragASprite: dragging a sprite. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `stop` |  | `None` | DragASprite_Stop &42401 | 3-300 | no |

See also: [riscos.drag_an_object](#riscosdrag_an_object), [riscos.draw](#riscosdraw).

### riscos.draw

The Draw module: paths, fills and strokes. ROSLIN answers every SWI of this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `fill` | `ptr: Ptr, fill: Int32, ptr2: Ptr, flatness: Int32` | `None` | Draw_Fill &40702 | 3-548 | yes |
| `flatten_path` | `ptr: Ptr, size: Ptr, flatness: Int32` | `None` | Draw_FlattenPath &40708 | 3-554 | yes |
| `process_path` |  | `None` | Draw_ProcessPath &40700 | 3-546 | yes |
| `transform_path` | `ptr: Ptr, ptr2: Ptr, ptr3: Ptr, arg3: Int32` | `None` | Draw_TransformPath &4070A | 3-556 | yes |

See also: [riscos.drag_asprite](#riscosdrag_asprite), [riscos.draw_file](#riscosdraw_file).

### riscos.draw_file

DrawFile: rendering Draw files. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `declare_fonts` |  | `None` | DrawFile_DeclareFonts &45542 | 5a-530 | no |

See also: [riscos.draw](#riscosdraw), [riscos.econet](#riscoseconet).

### riscos.econet

Econet networking. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `abandon_and_read_receive` | `handle: Int32, out_flags: WordPtr, out_port: WordPtr, out_station: WordPtr, out_net: WordPtr, out_buffer: WordPtr, out_size: WordPtr` | `Int32` | Econet_AbandonAndReadReceive &40018 | 2-695 | no |
| `abandon_receive` | `handle: Int32` | `Int32` | Econet_AbandonReceive &40003 | 2-663 | no |
| `abandon_transmit` | `handle: Int32` | `Int32` | Econet_AbandonTransmit &40008 | 2-671 | no |
| `allocate_port` |  | `Int32` | Econet_AllocatePort &40013 | 2-688 | no |
| `claim_port` | `port: Int32` | `None` | Econet_ClaimPort &40015 | 2-690 | no |
| `de_allocate_port` | `port: Int32` | `None` | Econet_DeAllocatePort &40014 | 2-689 | no |
| `enumerate_receive` | `block: Ptr` | `None` | Econet_EnumerateReceive &40005 | 2-666 | no |
| `enumerate_transmit` | `block: Ptr` | `None` | Econet_EnumerateTransmit &4001F | 5a-274 | no |
| `examine_receive` | `handle: Int32` | `Int32` | Econet_ExamineReceive &40001 | 2-659 | no |
| `hardware_addresses` | `out_address: WordPtr, out_mask: WordPtr` | `Int32` | Econet_HardwareAddresses &40020 | 5a-276 | no |
| `inet_rx_direct` |  | `None` | Econet_InetRxDirect &4001D | 5a-271 | no |
| `network_parameters` |  | `None` | Econet_NetworkParameters &40021 | 5a-278 | no |
| `network_state` | `station: Int32, net: Int32` | `Int32` | Econet_NetworkState &4001A | 2-698 | no |
| `packet_size` | `station: Int32, net: Int32` | `Int32` | Econet_PacketSize &4001B | 2-700 | no |
| `poll_transmit` | `handle: Int32` | `Int32` | Econet_PollTransmit &40007 | 2-669 | no |
| `print_banner` |  | `None` | Econet_PrintBanner &40010 | 2-684 | no |
| `read_local_station_and_net` | `out_net: WordPtr` | `Int32` | Econet_ReadLocalStationAndNet &4000A | 2-674 | no |
| `read_protection` |  | `Int32` | Econet_ReadProtection &4000D | 2-679 | no |
| `read_receive` | `handle: Int32, out_flags: WordPtr, out_port: WordPtr, out_station: WordPtr, out_net: WordPtr, out_buffer: WordPtr, out_size: WordPtr` | `Int32` | Econet_ReadReceive &40002 | 2-661 | no |
| `read_station_number` | `string: Ptr, out_net: WordPtr` | `Int32` | Econet_ReadStationNumber &4000F | 2-683 | no |
| `read_transport_name` | `station: Int32, net: Int32` | `Int32` | Econet_ReadTransportName &4001C | 2-702 | no |
| `read_transport_type` | `station: Int32, net: Int32, arg2: Int32` | `Int32` | Econet_ReadTransportType &40011 | 2-685 | no |
| `release_port` | `port: Int32` | `None` | Econet_ReleasePort &40012 | 2-687 | no |
| `set_protection` | `mask: Int32, mask2: Int32` | `Int32` | Econet_SetProtection &4000E | 2-681 | no |
| `version` | `station: Int32, net: Int32` | `Int32` | Econet_Version &40019 | 2-697 | no |
| `wait_for_reception` | `handle: Int32, delay: Int32, arg2: Int32, out_flags: WordPtr, out_port: WordPtr, out_station: WordPtr, out_net: WordPtr, out_buffer: WordPtr, out_size: WordPtr` | `Int32` | Econet_WaitForReception &40004 | 2-664 | no |

See also: [riscos.draw_file](#riscosdraw_file), [riscos.file_core](#riscosfile_core).

### riscos.file_core

FileCore, the core of the disc filing systems. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `disc_format` | `ptr: Ptr, swi: Int32, parameter: Int32, format: Int32` | `None` | FileCore_DiscFormat &40547 | 2-236 | no |
| `disc_op` |  | `None` | FileCore_DiscOp &40540 | 2-224 | no |
| `floppy_structure` | `buffer: Ptr, ptr: Ptr, arg2: Int32, ptr2: Ptr` | `None` | FileCore_FloppyStructure &40544 | 2-232 | no |
| `layout_structure` | `identifier: Int32, block: Ptr, ptr: Ptr, file: Int32` | `None` | FileCore_LayoutStructure &40548 | 2-239 | no |

See also: [riscos.econet](#riscoseconet), [riscos.filer_action](#riscosfiler_action).

### riscos.filer_action

FilerAction: the Filer's copy, move and delete operations. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `send_selected_directory` | `task: Int32, ptr: Ptr` | `None` | FilerAction_SendSelectedDirectory &40F80 | 2-514 | no |
| `send_selected_file` | `task: Int32, ptr: Ptr` | `None` | FilerAction_SendSelectedFile &40F81 | 2-515 | no |
| `send_start_operation` |  | `None` | FilerAction_SendStartOperation &40F82 | 2-518 | no |

See also: [riscos.file_core](#riscosfile_core), [riscos.filter](#riscosfilter).

### riscos.filter

The filter manager: Wimp_Poll filters. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `de_register_pre_filter` | `ptr: Ptr, ptr2: Ptr, value: Int32, task: Int32` | `None` | Filter_DeRegisterPreFilter &42642 | 3-308 | no |

See also: [riscos.filer_action](#riscosfiler_action), [riscos.font](#riscosfont).

### riscos.font

The Font Manager: outline fonts. ROSLIN answers 23 of these 30 SWIs.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `apply_fields` | `ptr: Ptr, ptr2: Ptr, size: Ptr, size2: Ptr` | `None` | Font_ApplyFields &400A7 | 3-504 | no |
| `cache_addr` | `out_size: WordPtr, out_amount: WordPtr` | `Int32` | Font_CacheAddr &40080 | 3-426 | yes |
| `char_bbox` | `font: Int32, ascii: Int32, flags: Int32, out_bbox: WordPtr, out_bbox2: WordPtr, out_bbox3: WordPtr` | `Int32` | Font_CharBBox &4008E | 3-454 | yes |
| `convertto_os` | `x: Int32, y: Int32, out_y: WordPtr` | `Int32` | Font_ConverttoOS &40088 | 3-446 | yes |
| `converttopoints` | `x: Int32, y: Int32, out_y: WordPtr` | `Int32` | Font_Converttopoints &40089 | 3-447 | yes |
| `current_font` | `out_colour: WordPtr, out_colour2: WordPtr, out_offset: WordPtr` | `Int32` | Font_CurrentFont &4008B | 3-449 | yes |
| `current_rgb` | `out_colour: WordPtr, out_colour2: WordPtr, out_offset: WordPtr` | `Int32` | Font_CurrentRGB &400A3 | 3-497 | yes |
| `find_caret` | `string: Ptr, offset: Int32, offset2: Int32, out_offset: WordPtr, out_count: WordPtr, out_string: WordPtr` | `Int32` | Font_FindCaret &4008D | 3-452 | yes |
| `find_field` | `ptr: Ptr, character: Int32` | `None` | Font_FindField &400A6 | 3-503 | no |
| `future_font` | `out_colour: WordPtr, out_colour2: WordPtr, out_offset: WordPtr` | `Int32` | Font_FutureFont &4008C | 3-451 | yes |
| `future_rgb` | `out_colour: WordPtr, out_colour2: WordPtr, out_offset: WordPtr` | `Int32` | Font_FutureRGB &400A4 | 3-499 | yes |
| `lookup_font` | `font: Int32, arg1: Int32, arg2: Int32` | `Int32` | Font_LookupFont &400A8 | 3-506 | no |
| `lose_font` | `font: Int32` | `None` | Font_LoseFont &40082 | 3-431 | yes |
| `paint` |  | `None` | Font_Paint &40086 | 3-438 | yes |
| `read_colour_table` | `ptr: Ptr` | `None` | Font_ReadColourTable &40098 | 3-473 | no |
| `read_defn` | `font: Int32, size: Ptr, arg3: Int32, out_size: WordPtr, out_value: WordPtr, out_value2: WordPtr, out_age: WordPtr, out_usage: WordPtr` | `Int32` | Font_ReadDefn &40083 | 3-432 | yes |
| `read_encoding_filename` | `font: Int32, buffer: Ptr, length: Ptr` | `Int32` | Font_ReadEncodingFilename &400A5 | 3-501 | no |
| `read_font_max` | `out_value: WordPtr` | `Int32` | Font_ReadFontMax &4009C | 3-480 | yes |
| `read_font_prefix` | `font: Int32, buffer: Ptr, length: Ptr` | `None` | Font_ReadFontPrefix &4009D | 3-481 | no |
| `read_info` | `font: Int32, out_y: WordPtr, out_x: WordPtr, out_y2: WordPtr` | `Int32` | Font_ReadInfo &40084 | 3-434 | yes |
| `read_scale_factor` | `out_value: WordPtr` | `Int32` | Font_ReadScaleFactor &4008F | 3-456 | yes |
| `read_thresholds` | `buffer: Ptr` | `None` | Font_ReadThresholds &40094 | 3-465 | yes |
| `set_colour_table` |  | `None` | Font_SetColourTable &400A2 | 3-495 | yes |
| `set_font` | `handle: Int32` | `None` | Font_SetFont &4008A | 3-448 | yes |
| `set_font_colours` | `font: Int32, colour: Int32, colour2: Int32, offset: Int32` | `None` | Font_SetFontColours &40092 | 3-461 | yes |
| `set_scale_factor` | `arg1: Int32, arg2: Int32` | `None` | Font_SetScaleFactor &40090 | 3-457 | yes |
| `set_thresholds` | `ptr: Ptr` | `None` | Font_SetThresholds &40095 | 3-468 | yes |
| `string_bbox` | `string: Ptr, out_bbox: WordPtr, out_bbox2: WordPtr` | `Int32` | Font_StringBBox &40097 | 3-471 | yes |
| `switch_output_to_buffer` | `flags: Int32, buffer: Ptr` | `Int32` | Font_SwitchOutputToBuffer &4009E | 3-483 | yes |
| `un_cache_file` | `filename: Ptr, flags: Int32` | `None` | Font_UnCacheFile &4009A | 3-476 | no |

See also: [riscos.filter](#riscosfilter), [riscos.fpemulator](#riscosfpemulator).

### riscos.fpemulator

The floating-point emulator. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `version` |  | `Int32` | FPEmulator_Version &40480 | 4-190 | no |

See also: [riscos.font](#riscosfont), [riscos.fslock](#riscosfslock).

### riscos.fslock

FSLock: locking a filing system. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `status` | `out_locked: WordPtr` | `Int32` | FSLock_Status &44781 | 5a-252 | no |
| `version` | `out_ptr: WordPtr` | `Int32` | FSLock_Version &44780 | 5a-251 | no |

See also: [riscos.fpemulator](#riscosfpemulator), [riscos.hourglass](#riscoshourglass).

### riscos.hourglass

The hourglass. ROSLIN answers 5 of these 7 SWIs.

```mojo
from riscos import hourglass


def main():
    hourglass.on()
    var total = 0
    for i in range(10):
        hourglass.percentage(Int32(i * 10))
        total += i
    hourglass.off()
    print("total", total)
```

See also: [riscos.system](04-system.md).

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `colours` | `colour: Int32, colour2: Int32, out_colour: WordPtr` | `Int32` | Hourglass_Colours &406C6 | 2-755 | no |
| `leds` | `value: Int32` | `Int32` | Hourglass_LEDs &406C5 | 2-754 | no |
| `off` |  | `None` | Hourglass_Off &406C1 | 2-748 | yes |
| `on` |  | `None` | Hourglass_On &406C0 | 2-746 | yes |
| `percentage` | `percentage: Int32` | `None` | Hourglass_Percentage &406C4 | 2-752 | yes |
| `smash` |  | `None` | Hourglass_Smash &406C2 | 2-750 | yes |
| `start` | `delay: Int32` | `None` | Hourglass_Start &406C3 | 2-751 | yes |

### riscos.iic

The IIC (I2C) bus. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `control` | `address: Ptr, block: Ptr, block2: Ptr` | `None` | IIC_Control &240 | 1-979 | no |

See also: [riscos.hourglass](#riscoshourglass), [riscos.joystick](#riscosjoystick).

### riscos.joystick

Joysticks. ROSLIN answers none of the SWIs in this module. A program on ROSLIN reads a controller with [`riscos.gamepad`](14-gamepane.md#game-controllers).

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `calibrate_top_right` |  | `None` | Joystick_CalibrateTopRight &43F41 | 5a-651 | no |

See also: [riscos.iic](#riscosiic), [riscos.jpeg](#riscosjpeg).

### riscos.jpeg

SpriteExtend's JPEG calls: information and plotting. ROSLIN answers every SWI of this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `file_info` | `flags: Int32, ptr: Ptr, out_width: WordPtr, out_height: WordPtr, out_value: WordPtr, out_value2: WordPtr, out_sprite: WordPtr` | `Int32` | JPEG_FileInfo &49981 | 5a-151 | yes |
| `info` | `flags: Int32, buffer: Ptr, length: Int32, out_width: WordPtr, out_height: WordPtr, out_value: WordPtr, out_value2: WordPtr, out_sprite: WordPtr` | `Int32` | JPEG_Info &49980 | 5a-149 | yes |
| `pdriver_intercept` | `flags: Int32` | `Int32` | JPEG_PDriverIntercept &49986 | 5a-161 | yes |
| `plot_file_transformed` | `ptr: Ptr, block: Ptr, block2: Ptr` | `None` | JPEG_PlotFileTransformed &49985 | 5a-159 | yes |
| `plot_transformed` | `buffer: Ptr, block: Ptr, block2: Ptr, length: Int32` | `None` | JPEG_PlotTransformed &49984 | 5a-157 | yes |

See also: [riscos.joystick](#riscosjoystick), [riscos.make_psfont](#riscosmake_psfont).

### riscos.make_psfont

MakePSFont: PostScript fonts for printing. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `make_font` |  | `None` | MakePSFont_MakeFont &43440 | 3-742 | no |

See also: [riscos.jpeg](#riscosjpeg), [riscos.message_trans](#riscosmessage_trans).

### riscos.message_trans

MessageTrans: messages files and translated errors. ROSLIN answers 3 of these 5 SWIs.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `close_file` | `message: Ptr` | `None` | MessageTrans_CloseFile &41504 | 3-759 | yes |
| `copy_error` | `block: Ptr` | `None` | MessageTrans_CopyError &41508 | 3-766 | no |
| `file_info` | `filename: Ptr, out_size: WordPtr` | `Int32` | MessageTrans_FileInfo &41500 | 3-750 | yes |
| `make_menus` | `message: Ptr, ptr: Ptr, buffer: Ptr, size: Ptr` | `None` | MessageTrans_MakeMenus &41503 | 3-756 | no |
| `open_file` | `ptr: Ptr, filename: Ptr, buffer: Ptr` | `None` | MessageTrans_OpenFile &41501 | 3-752 | yes |

See also: [riscos.make_psfont](#riscosmake_psfont), [riscos.net_fs](#riscosnet_fs).

### riscos.net_fs

NetFS: the Econet filing system. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `convert_date` | `ptr: Ptr, buffer: Ptr` | `None` | NetFS_ConvertDate &4004B | 2-364 | no |
| `do_fsop` | `file: Int32, buffer: Ptr, count: Ptr, size: Ptr` | `Int32` | NetFS_DoFSOp &40048 | 2-358 | no |
| `enable_cache` |  | `None` | NetFS_EnableCache &40051 | 2-376 | no |
| `enumerate_fs` | `offset: Int32, buffer: Ptr, size: Ptr, count: Int32, out_count: WordPtr` | `Int32` | NetFS_EnumerateFS &4004A | 2-362 | no |
| `enumerate_fscontexts` | `entry: Int32, buffer: Ptr, count: Ptr, count2: Int32, out_count: WordPtr` | `Int32` | NetFS_EnumerateFSContexts &4004E | 2-370 | no |
| `enumerate_fslist` | `offset: Int32, buffer: Ptr, size: Ptr, count: Int32, out_count: WordPtr` | `Int32` | NetFS_EnumerateFSList &40049 | 2-360 | no |
| `read_current_context` |  | `None` | NetFS_ReadCurrentContext &40044 | 2-354 | no |
| `read_fsname` | `buffer: Ptr, size: Ptr` | `Int32` | NetFS_ReadFSName &40042 | 2-352 | no |
| `read_fsnumber` | `out_net: WordPtr` | `Int32` | NetFS_ReadFSNumber &40040 | 2-350 | no |
| `read_fstimeouts` | `out_transmit: WordPtr, out_machine: WordPtr, out_machine2: WordPtr, out_receive: WordPtr, out_broadcast: WordPtr` | `Int32` | NetFS_ReadFSTimeouts &40046 | 2-356 | no |
| `read_user_id` | `buffer: Ptr, count: Ptr` | `None` | NetFS_ReadUserId &4004F | 2-372 | no |
| `set_current_context` |  | `None` | NetFS_SetCurrentContext &40045 | 2-355 | no |
| `set_fsname` | `buffer: Ptr` | `None` | NetFS_SetFSName &40043 | 2-353 | no |
| `set_fsnumber` | `station: Int32, net: Int32` | `None` | NetFS_SetFSNumber &40041 | 2-351 | no |
| `update_fslist` | `station: Int32, net: Int32` | `None` | NetFS_UpdateFSList &4004D | 2-368 | no |

See also: [riscos.message_trans](#riscosmessage_trans), [riscos.net_print](#riscosnet_print).

### riscos.net_print

NetPrint: printing over Econet. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `bind_psname` | `buffer: Ptr` | `Int32` | NetPrint_BindPSName &40206 | 2-404 | no |
| `convert_status_to_string` |  | `None` | NetPrint_ConvertStatusToString &40208 | 2-408 | no |
| `list_servers` | `format: Int32, buffer: Ptr, length: Ptr, time: Int32, out_buffer: WordPtr` | `Int32` | NetPrint_ListServers &40207 | 2-405 | no |
| `read_psname` | `buffer: Ptr, size: Ptr` | `Int32` | NetPrint_ReadPSName &40202 | 2-399 | no |
| `read_psnumber` | `out_net: WordPtr` | `Int32` | NetPrint_ReadPSNumber &40200 | 2-397 | no |
| `read_pstimeouts` | `out_transmit: WordPtr, out_machine: WordPtr, out_machine2: WordPtr, out_receive: WordPtr, out_broadcast: WordPtr` | `Int32` | NetPrint_ReadPSTimeouts &40204 | 2-402 | no |
| `set_psname` | `buffer: Ptr` | `None` | NetPrint_SetPSName &40203 | 2-401 | no |
| `set_psnumber` | `station: Int32, net: Int32` | `None` | NetPrint_SetPSNumber &40201 | 2-398 | no |

See also: [riscos.net_fs](#riscosnet_fs), [riscos.os](#riscosos).

### riscos.os

The kernel: output, input, files, variables, the time, vectors, memory and more. ROSLIN answers 38 of these 77 SWIs.

The module also has two hand-written functions, `write0` and `write_s`, described in [the os module's own functions](09-the-wimp-module.md#the-os-modules-own-functions).

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `add_call_back` | `address: Ptr, value: Int32` | `None` | OS_AddCallBack &54 | 1-326 | no |
| `add_to_vector` | `vector: Int32, address: Ptr, value: Int32` | `None` | OS_AddToVector &47 | 1-72 | no |
| `bget` | `file: Int32` | `Int32` | OS_BGet &A | 2-63 | yes |
| `binary_to_decimal` | `signed_: Int32, buffer: Ptr, length: Int32` | `Int32` | OS_BinaryToDecimal &28 | 1-470 | no |
| `bput` | `byte: Int32, file: Int32` | `None` | OS_BPut &B | 2-65 | yes |
| `break_ctrl` | `block: Ptr, handle: Ptr` | `None` | OS_BreakCtrl &18 | 1-312 | no |
| `break_pt` |  | `None` | OS_BreakPt &17 | 1-311 | no |
| `byte` | `os_byte: Int32, arg1: Int32` | `Int32` | OS_Byte &6 | 1-54 | yes |
| `call_after` | `time: Int32, address: Ptr, value: Int32` | `None` | OS_CallAfter &3B | 1-443 | no |
| `call_back` | `block: Ptr, handle: Ptr` | `None` | OS_CallBack &15 | 1-309 | no |
| `call_every` | `delay: Int32, address: Ptr, value: Int32` | `None` | OS_CallEvery &3C | 1-445 | no |
| `change_dynamic_area` | `area: Int32, amount: Int32` | `Int32` | OS_ChangeDynamicArea &2A | 1-386 | yes |
| `change_environment` | `handle: Int32, handle2: Ptr, handle3: Int32, buffer: Ptr` | `Int32` | OS_ChangeEnvironment &40 | 1-322 | yes |
| `change_redirection` | `arg0: Int32, string: Int32` | `Int32` | OS_ChangeRedirection &5E | 1-966 | no |
| `changed_box` | `arg0: Int32, out_block: WordPtr` | `Int32` | OS_ChangedBox &5A | 1-754 | yes |
| `check_mode_valid` | `mode: Int32` | `Int32` | OS_CheckModeValid &3F | 1-744 | yes |
| `claim` | `vector: Int32, address: Ptr, value: Int32` | `None` | OS_Claim &1F | 1-66 | no |
| `claim_screen_memory` | `arg0: Int32, length: Int32, out_address: WordPtr` | `Int32` | OS_ClaimScreenMemory &41 | 1-390 | no |
| `cli` | `string: Ptr` | `None` | OS_CLI &5 | 1-963 | yes |
| `confirm` |  | `Int32` | OS_Confirm &59 | 1-975 | no |
| `control` | `handle: Ptr, buffer: Ptr, handle2: Ptr, handle3: Ptr` | `None` | OS_Control &F | 1-301 | no |
| `convert_date_and_time` | `block: Ptr, string: Ptr, size: Ptr, string2: Ptr` | `None` | OS_ConvertDateAndTime &C1 | 1-451 | yes |
| `convert_file_size` | `size: Int32, buffer: Ptr, length: Ptr` | `Int32` | OS_ConvertFileSize &EC | 1-494 | yes |
| `convert_fixed_file_size` | `size: Int32, buffer: Ptr, length: Ptr` | `Int32` | OS_ConvertFixedFileSize &EB | 1-492 | yes |
| `convert_fixed_net_station` | `block: Ptr, string: Ptr, size: Ptr` | `None` | OS_ConvertFixedNetStation &E9 | 1-488 | no |
| `convert_net_station` | `block: Ptr, string: Ptr, size: Ptr` | `None` | OS_ConvertNetStation &EA | 1-490 | no |
| `convert_standard_date_and_time` | `block: Ptr, string: Ptr, size: Ptr` | `None` | OS_ConvertStandardDateAndTime &C0 | 1-449 | yes |
| `crc` | `value: Int32, block: Ptr, block2: Ptr, increment: Int32` | `Int32` | OS_CRC &5B | 1-977 | yes |
| `delink_application` | `buffer: Ptr, size: Ptr` | `None` | OS_DelinkApplication &4D | 1-74 | no |
| `enter_os` | `arg0: Int32, event: Int32` | `Int32` | OS_EnterOS &16 | 1-141 | no |
| `evaluate_expression` | `string: Ptr, buffer: Ptr, length: Ptr` | `None` | OS_EvaluateExpression &2D | 1-472 | no |
| `exit` | `buffer: Ptr, abex: Int32, return_: Int32` | `None` | OS_Exit &11 | 1-305 | yes |
| `exit_and_die` | `buffer: Ptr, abex: Int32, return_: Int32, module: Ptr` | `None` | OS_ExitAndDie &50 | 1-325 | no |
| `generate_error` | `block: Ptr` | `None` | OS_GenerateError &2B | 1-45 | yes |
| `get_env` | `out_address: WordPtr, out_ptr: WordPtr` | `Int32` | OS_GetEnv &10 | 1-303 | yes |
| `gsinit` | `string: Ptr, flags: Int32, out_value: WordPtr` | `Int32` | OS_GSInit &25 | 1-464 | no |
| `gsread` | `arg0: Int32, arg2: Int32, out_next: WordPtr, out_string: WordPtr` | `Int32` | OS_GSRead &26 | 1-466 | no |
| `gstrans` | `string: Ptr, buffer: Ptr, size: Ptr` | `None` | OS_GSTrans &27 | 1-468 | yes |
| `install_key_handler` |  | `None` | OS_InstallKeyHandler &3E | 1-948 | no |
| `int_off` |  | `None` | OS_IntOff &14 | 1-140 | no |
| `int_on` |  | `None` | OS_IntOn &13 | 1-139 | no |
| `mouse` | `out_y: WordPtr, out_mouse: WordPtr, out_time: WordPtr` | `Int32` | OS_Mouse &1C | 1-728 | yes |
| `plot` | `plot: Int32, x: Int32, y: Int32` | `None` | OS_Plot &45 | 1-746 | yes |
| `pretty_print` | `string: Ptr, ptr: Ptr, string2: Ptr` | `None` | OS_PrettyPrint &44 | 1-538 | no |
| `print_char` | `character: Int32` | `None` | OS_PrintChar &5D | 1-541 | no |
| `read_args` | `value: Int32, string: Ptr, size: Ptr` | `Int32` | OS_ReadArgs &49 | 1-482 | no |
| `read_dynamic_area` | `area: Int32, out_count: WordPtr` | `Int32` | OS_ReadDynamicArea &5C | 1-398 | yes |
| `read_escape_state` |  | `None` | OS_ReadEscapeState &2C | 1-945 | yes |
| `read_mem_map_entries` | `buffer: Ptr` | `None` | OS_ReadMemMapEntries &52 | 1-394 | no |
| `read_mem_map_info` | `out_count: WordPtr` | `Int32` | OS_ReadMemMapInfo &51 | 1-393 | yes |
| `read_mode_variable` | `mode: Int32, variable: Int32` | `Int32` | OS_ReadModeVariable &35 | 1-738 | yes |
| `read_monotonic_time` |  | `Int32` | OS_ReadMonotonicTime &42 | 1-448 | yes |
| `read_palette` | `colour: Int32, colour2: Int32, out_colour: WordPtr` | `Int32` | OS_ReadPalette &2F | 1-730 | yes |
| `read_point` | `x: Int32, y: Int32, out_tint: WordPtr, out_flags: WordPtr` | `Int32` | OS_ReadPoint &32 | 1-736 | yes |
| `read_ramfs_limits` | `out_address: WordPtr` | `Int32` | OS_ReadRAMFsLimits &4A | 1-392 | no |
| `read_unsigned` | `flags: Int32, string: Ptr, value: Int32` | `Int32` | OS_ReadUnsigned &21 | 1-462 | yes |
| `read_vdu_variables` | `block: Ptr, block2: Ptr` | `None` | OS_ReadVduVariables &31 | 1-732 | yes |
| `release` | `vector: Int32, address: Ptr, value: Int32` | `None` | OS_Release &20 | 1-68 | no |
| `remove_call_back` |  | `None` | OS_RemoveCallBack &5F | 1-330 | no |
| `remove_cursors` |  | `None` | OS_RemoveCursors &36 | 1-741 | yes |
| `remove_ticker_event` | `address: Ptr, value: Int32` | `None` | OS_RemoveTickerEvent &3D | 1-447 | no |
| `restore_cursors` |  | `None` | OS_RestoreCursors &37 | 1-743 | yes |
| `service_call` | `service: Int32` | `None` | OS_ServiceCall &30 | 1-256 | no |
| `set_call_back` |  | `None` | OS_SetCallBack &1B | 1-315 | no |
| `set_colour` | `colour: Int32, colour2: Ptr` | `None` | OS_SetColour &61 | 1-756 | yes |
| `set_ecforigin` | `x: Int32, y: Int32` | `None` | OS_SetECFOrigin &56 | 1-747 | yes |
| `set_mem_map_entries` | `ptr: Ptr` | `None` | OS_SetMemMapEntries &53 | 1-396 | no |
| `swinumber_from_string` | `name: Ptr` | `Int32` | OS_SWINumberFromString &39 | 1-476 | yes |
| `swinumber_to_string` | `swi: Int32, buffer: Ptr, length: Ptr` | `None` | OS_SWINumberToString &38 | 1-474 | yes |
| `unused_swi` | `handle: Ptr` | `None` | OS_UnusedSWI &19 | 1-314 | no |
| `update_memc` | `new: Int32, mask: Int32, out_mask: WordPtr` | `Int32` | OS_UpdateMEMC &1A | 1-375 | no |
| `validate_address` | `address: Ptr, address2: Ptr` | `None` | OS_ValidateAddress &3A | 1-388 | yes |
| `write0` | `string: Ptr` | `None` | OS_Write0 &2 | 1-30 | yes |
| `write_c` | `character: Int32` | `None` | OS_WriteC &0 | 1-517 | yes |
| `write_env` | `string: Ptr, ptr: Ptr` | `None` | OS_WriteEnv &48 | 1-324 | no |
| `write_n` | `string: Ptr, count: Int32` | `None` | OS_WriteN &46 | 1-542 | yes |
| `write_s` |  | `None` | OS_WriteS &1 | 1-519 | no |

See also: [riscos.net_print](#riscosnet_print), [riscos.parallel](#riscosparallel).

### riscos.parallel

The parallel port. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `hardware_address` |  | `None` | Parallel_HardwareAddress &42EC0 | 2-489 | no |

See also: [riscos.os](#riscosos), [riscos.pdriver](#riscospdriver).

### riscos.pdriver

The printer driver. ROSLIN answers 16 of these 21 SWIs.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `abort_job` | `file: Int32` | `None` | PDriver_AbortJob &80149 | 3-628 | yes |
| `cancel_job` | `file: Int32` | `None` | PDriver_CancelJob &8014E | 3-638 | yes |
| `cancel_job_with_error` | `file: Int32, block: Ptr` | `None` | PDriver_CancelJobWithError &80152 | 3-642 | yes |
| `check_features` | `mask: Int32, value: Int32` | `None` | PDriver_CheckFeatures &80142 | 3-617 | yes |
| `current_job` |  | `Int32` | PDriver_CurrentJob &80146 | 3-624 | yes |
| `declare_font` | `handle: Int32, name: Ptr, flags: Int32` | `None` | PDriver_DeclareFont &80155 | 3-648 | yes |
| `draw_page` | `count: Int32, block: Ptr, page: Int32, string: Ptr, out_identification: WordPtr` | `Int32` | PDriver_DrawPage &8014C | 3-635 | yes |
| `end_job` | `file: Int32` | `None` | PDriver_EndJob &80148 | 3-626 | yes |
| `enumerate_drivers` | `handle: Int32, out_printer: WordPtr` | `Int32` | PDriver_EnumerateDrivers &80159 | 3-655 | no |
| `enumerate_jobs` | `handle: Int32` | `Int32` | PDriver_EnumerateJobs &80150 | 3-640 | yes |
| `font_swi` |  | `None` | PDriver_FontSWI &80147 | 3-625 | no |
| `get_rectangle` | `block: Ptr, out_identification: WordPtr` | `Int32` | PDriver_GetRectangle &8014D | 3-637 | yes |
| `info` | `out_value: WordPtr, out_value2: WordPtr, out_features: WordPtr, out_ptr: WordPtr, out_value3: WordPtr, out_value4: WordPtr, out_printer: WordPtr` | `Int32` | PDriver_Info &80140 | 3-611 | yes |
| `page_size` | `out_size: WordPtr, out_left: WordPtr, out_bottom: WordPtr, out_right: WordPtr, out_top: WordPtr` | `Int32` | PDriver_PageSize &80143 | 3-618 | yes |
| `remove_driver` | `printer: Int32` | `None` | PDriver_RemoveDriver &80157 | 3-652 | no |
| `reset` |  | `None` | PDriver_Reset &8014A | 3-630 | yes |
| `screen_dump` | `file: Int32` | `None` | PDriver_ScreenDump &8014F | 3-639 | no |
| `select_driver` | `printer: Int32` | `Int32` | PDriver_SelectDriver &80158 | 3-653 | yes |
| `select_illustration` | `file: Int32, string: Ptr` | `Int32` | PDriver_SelectIllustration &80153 | 3-644 | yes |
| `select_job` | `file: Int32, string: Ptr` | `Int32` | PDriver_SelectJob &80145 | 3-622 | yes |
| `set_printer` |  | `None` | PDriver_SetPrinter &80151 | 3-641 | no |

See also: [riscos.parallel](#riscosparallel), [riscos.pdumper](#riscospdumper).

### riscos.pdumper

Printer dumpers. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `copy_filename` | `string: Ptr, size: Ptr, string2: Ptr` | `None` | PDumper_CopyFilename &41B09 | 3-706 | no |
| `find` | `ptr: Ptr, block: Ptr` | `None` | PDumper_Find &41B03 | 3-695 | no |
| `free` | `ptr: Ptr, block: Ptr` | `None` | PDumper_Free &41B02 | 3-694 | no |
| `info` | `out_colour: WordPtr` | `Int32` | PDumper_Info &41B00 | 3-690 | no |
| `lookup_error` | `block: Ptr, string: Ptr` | `None` | PDumper_LookupError &41B08 | 3-704 | no |
| `start_job` | `ptr: Ptr, flags: Int32, filename: Ptr` | `None` | PDumper_StartJob &41B04 | 3-696 | no |

See also: [riscos.pdriver](#riscospdriver), [riscos.podule](#riscospodule).

### riscos.podule

Expansion cards (podules). ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `call_loader` | `user: Int32, expansion: Int32` | `Int32` | Podule_CallLoader &40286 | 4-149 | no |
| `enumerate_chunks` | `chunk: Int32, section: Int32, out_size: WordPtr, out_operating: WordPtr` | `Int32` | Podule_EnumerateChunks &40282 | 4-142 | no |
| `enumerate_chunks_with_info` | `chunk: Int32, section: Int32, out_size: WordPtr, out_operating: WordPtr` | `Int32` | Podule_EnumerateChunksWithInfo &4028A | 4-157 | no |
| `hardware_address` | `section: Ptr` | `None` | Podule_HardwareAddress &40289 | 4-155 | no |
| `hardware_addresses` | `section: Int32, out_address: WordPtr` | `Int32` | Podule_HardwareAddresses &4028B | 4-159 | no |
| `raw_read` | `offset: Ptr, count: Int32, buffer: Ptr, section: Int32` | `None` | Podule_RawRead &40287 | 4-151 | no |
| `raw_write` | `offset: Ptr, count: Int32, buffer: Ptr, expansion: Int32` | `None` | Podule_RawWrite &40288 | 4-153 | no |
| `read_bytes` | `offset: Int32, count: Int32, buffer: Ptr, expansion: Int32` | `None` | Podule_ReadBytes &40284 | 4-145 | no |
| `read_chunk` | `chunk: Int32, buffer: Ptr, section: Int32` | `None` | Podule_ReadChunk &40283 | 4-144 | no |
| `read_header` | `buffer: Ptr, section: Int32` | `None` | Podule_ReadHeader &40281 | 4-140 | no |
| `read_id` | `section: Int32` | `Int32` | Podule_ReadID &40280 | 4-139 | no |
| `read_info` | `mask: Int32, buffer: Ptr, length: Ptr, section: Int32` | `None` | Podule_ReadInfo &4028D | 5a-631 | no |
| `return_number` | `out_count: WordPtr` | `Int32` | Podule_ReturnNumber &4028C | 4-161 | no |
| `write_bytes` | `offset: Int32, count: Int32, buffer: Ptr, expansion: Int32` | `None` | Podule_WriteBytes &40285 | 4-147 | no |

See also: [riscos.pdumper](#riscospdumper), [riscos.portable](#riscosportable).

### riscos.portable

Portable machines' power control. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `control` | `mask: Int32, mask2: Int32, out_new: WordPtr` | `Int32` | Portable_Control &42FC1 | 4-210 | no |
| `read_bmuvariable` | `bmu: Int32` | `Int32` | Portable_ReadBMUVariable &42FC2 | 4-212 | no |
| `speed` | `mask: Int32, mask2: Int32, out_new: WordPtr` | `Int32` | Portable_Speed &42FC0 | 4-208 | no |
| `write_bmuvariable` | `bmu: Int32, value: Int32` | `None` | Portable_WriteBMUVariable &42FC3 | 4-214 | no |

See also: [riscos.podule](#riscospodule), [riscos.ram_fs](#riscosram_fs).

### riscos.ram_fs

RamFS: the RAM disc. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `describe_disc` |  | `None` | RamFS_DescribeDisc &40785 | 2-320 | no |
| `disc_op` |  | `None` | RamFS_DiscOp &40780 | 2-317 | no |
| `drives` |  | `None` | RamFS_Drives &40782 | 2-318 | no |
| `free_space` |  | `None` | RamFS_FreeSpace &40783 | 2-319 | no |

See also: [riscos.portable](#riscosportable), [riscos.resource_fs](#riscosresource_fs).

### riscos.resource_fs

ResourceFS: files built into ROM modules. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `deregister_files` |  | `None` | ResourceFS_DeregisterFiles &41B41 | 2-424 | no |
| `register_files` | `ptr: Ptr` | `None` | ResourceFS_RegisterFiles &41B40 | 2-422 | no |

See also: [riscos.ram_fs](#riscosram_fs), [riscos.screen_blanker](#riscosscreen_blanker).

### riscos.screen_blanker

The screen blanker. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `control` |  | `None` | ScreenBlanker_Control &43100 | 4-112 | no |

See also: [riscos.resource_fs](#riscosresource_fs), [riscos.shared_clibrary](#riscosshared_clibrary).

### riscos.shared_clibrary

The SharedCLibrary's entry points. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `lib_init_apcs_a` |  | `None` | SharedCLibrary_LibInitAPCS_A &80680 | 4-262 | no |
| `lib_init_apcs_r` |  | `None` | SharedCLibrary_LibInitAPCS_R &80681 | 4-264 | no |

See also: [riscos.screen_blanker](#riscosscreen_blanker), [riscos.shell](#riscosshell).

### riscos.shell

The Shell module. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `create` |  | `None` | Shell_Create &405C0 | 3-328 | no |

See also: [riscos.shared_clibrary](#riscosshared_clibrary), [riscos.sound](#riscossound).

### riscos.sound

The sound system: channels, voices, the scheduler and the volume. ROSLIN answers none of these SWIs, so a program on ROSLIN cannot use this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `attach_named_voice` | `channel: Int32, string: Ptr` | `None` | Sound_AttachNamedVoice &4018A | 4-43 | no |
| `attach_voice` | `channel: Int32, voice: Int32` | `Int32` | Sound_AttachVoice &40185 | 4-37 | no |
| `control` | `channel: Int32, date: Int32, pitch: Int32, time: Int32` | `None` | Sound_Control &40189 | 4-41 | no |
| `control_packed` | `aaaacccc: Int32, ddddpppp: Int32` | `None` | Sound_ControlPacked &40186 | 4-38 | no |
| `enable` | `new: Int32` | `Int32` | Sound_Enable &40141 | 4-20 | no |
| `log_scale` | `arg0: Int32` | `Int32` | Sound_LogScale &40182 | 4-28 | no |
| `pitch` | `value: Int32` | `None` | Sound_Pitch &40188 | 4-40 | no |
| `qbeat` | `length: Int32` | `Int32` | Sound_QBeat &401C6 | 4-54 | no |
| `qfree` |  | `Int32` | Sound_QFree &401C3 | 4-51 | no |
| `qinit` |  | `Int32` | Sound_QInit &401C0 | 4-47 | no |
| `qinterface` |  | `None` | Sound_QInterface &401C7 | 4-56 | no |
| `qremove` |  | `None` | Sound_QRemove &401C2 | 4-50 | no |
| `qschedule` | `schedule: Int32, arg1: Int32, swi: Int32, swi2: Int32` | `Int32` | Sound_QSchedule &401C1 | 4-48 | no |
| `qsdispatch` |  | `None` | Sound_QSDispatch &401C4 | 4-52 | no |
| `qtempo` | `new: Int32` | `Int32` | Sound_QTempo &401C5 | 4-53 | no |
| `read_control_block` | `channel: Int32, offset: Int32` | `Int32` | Sound_ReadControlBlock &4018B | 4-44 | no |
| `remove_voice` | `voice: Int32, out_voice: WordPtr` | `Int32` | Sound_RemoveVoice &40184 | 4-35 | no |
| `sound_log` | `arg0: Int32` | `Int32` | Sound_SoundLog &40181 | 4-27 | no |
| `speaker` | `new: Int32` | `Int32` | Sound_Speaker &40143 | 4-24 | no |
| `stereo` | `channel: Int32, image: Int32` | `Int32` | Sound_Stereo &40142 | 4-22 | no |
| `tuning` | `value: Int32` | `Int32` | Sound_Tuning &40187 | 4-39 | no |
| `volume` | `sound: Int32` | `Int32` | Sound_Volume &40180 | 4-26 | no |
| `write_control_block` | `channel: Int32, offset: Int32, arg2: Int32` | `Int32` | Sound_WriteControlBlock &4018C | 4-45 | no |

See also: [riscos.shell](#riscosshell), [riscos.task_manager](#riscostask_manager).

### riscos.task_manager

The Task Manager. ROSLIN answers every SWI of this module.

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `enumerate_tasks` | `value: Int32, buffer: Ptr, length: Ptr` | `Int32` | TaskManager_EnumerateTasks &42681 | 3-313 | yes |
| `shutdown` | `flags: Int32` | `None` | TaskManager_Shutdown &42682 | 3-315 | yes |
| `task_name_from_handle` | `task: Int32` | `Int32` | TaskManager_TaskNameFromHandle &42680 | 3-312 | yes |

See also: [riscos.sound](#riscossound), [riscos.territory](#riscosterritory).

### riscos.territory

The Territory Manager: dates, times, alphabets, number formats. ROSLIN answers 16 of these 32 SWIs.

```mojo
from riscos import territory


def main():
    print("territory number", territory.number())
```

See also: [date_text](04-system.md#date_text), [riscos.text](10-workers-text-and-maths.md).

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `alphabet` | `territory: Int32` | `Int32` | Territory_Alphabet &43052 | 3-829 | no |
| `alphabet_identifier` | `territory: Int32` | `Int32` | Territory_AlphabetIdentifier &43053 | 3-830 | no |
| `alphabet_number_to_name` | `alphabet: Int32, buffer: Ptr, length: Ptr` | `None` | Territory_AlphabetNumberToName &43045 | 3-806 | no |
| `character_property_table` | `territory: Int32, code: Ptr` | `Int32` | Territory_CharacterPropertyTable &43056 | 3-834 | yes |
| `collate` | `territory: Int32, string: Ptr, string2: Ptr, flags: Int32` | `Int32` | Territory_Collate &4305D | 3-842 | yes |
| `control_table` | `territory: Int32` | `Int32` | Territory_ControlTable &43059 | 3-838 | no |
| `convert_ordinals_to_time` | `territory: Int32, block: Ptr, block2: Ptr` | `None` | Territory_ConvertOrdinalsToTime &43051 | 3-827 | yes |
| `convert_standard_date` | `territory: Int32, ptr: Ptr, string: Ptr, size: Ptr` | `Int32` | Territory_ConvertStandardDate &4304D | 3-819 | yes |
| `convert_standard_date_and_time` | `territory: Int32, ptr: Ptr, string: Ptr, size: Ptr` | `Int32` | Territory_ConvertStandardDateAndTime &4304C | 3-817 | yes |
| `convert_standard_time` | `territory: Int32, ptr: Ptr, string: Ptr, size: Ptr` | `Int32` | Territory_ConvertStandardTime &4304E | 3-821 | yes |
| `convert_text_to_string` |  | `None` | Territory_ConvertTextToString &43075 | 3-812 | no |
| `convert_time_to_ordinals` | `territory: Int32, ptr: Ptr, buffer: Ptr` | `None` | Territory_ConvertTimeToOrdinals &4304F | 3-823 | yes |
| `convert_time_to_utcordinals` | `ptr: Ptr, buffer: Ptr` | `None` | Territory_ConvertTimeToUTCOrdinals &43049 | 3-810 | yes |
| `deregister` | `territory: Int32` | `None` | Territory_Deregister &43042 | 3-803 | no |
| `exists` | `territory: Int32` | `None` | Territory_Exists &43044 | 3-805 | no |
| `lower_case_table` | `territory: Int32` | `Int32` | Territory_LowerCaseTable &43057 | 3-836 | yes |
| `name_to_number` | `territory: Int32, territory2: Ptr` | `Int32` | Territory_NameToNumber &43060 | 3-849 | yes |
| `number` |  | `Int32` | Territory_Number &43040 | 3-800 | yes |
| `number_to_name` | `territory: Int32, buffer: Ptr, length: Ptr` | `None` | Territory_NumberToName &43043 | 3-804 | yes |
| `plain_table` | `territory: Int32` | `Int32` | Territory_PlainTable &4305A | 3-839 | no |
| `read_calendar_information` | `territory: Int32, ptr: Ptr, buffer: Ptr` | `None` | Territory_ReadCalendarInformation &4305F | 3-847 | no |
| `read_current_time_zone` | `out_offset: WordPtr` | `Int32` | Territory_ReadCurrentTimeZone &43048 | 3-809 | yes |
| `read_time_zones` | `territory: Int32, out_name: WordPtr, out_offset: WordPtr, out_offset2: WordPtr` | `Int32` | Territory_ReadTimeZones &4304A | 3-814 | yes |
| `register` | `territory: Int32, ptr: Ptr, territory2: Int32` | `None` | Territory_Register &43041 | 3-801 | no |
| `representation_table` | `territory: Int32` | `Int32` | Territory_RepresentationTable &4305C | 3-841 | no |
| `select_alphabet` | `territory: Int32` | `None` | Territory_SelectAlphabet &43046 | 3-807 | no |
| `select_keyboard_handler` | `territory: Int32` | `None` | Territory_SelectKeyboardHandler &43054 | 3-831 | no |
| `set_time` | `ptr: Ptr` | `None` | Territory_SetTime &43047 | 3-808 | no |
| `transform_string` | `territory: Int32, string: Ptr, string2: Ptr, length: Ptr` | `Int32` | Territory_TransformString &43061 | 3-850 | no |
| `upper_case_table` | `territory: Int32` | `Int32` | Territory_UpperCaseTable &43058 | 3-837 | yes |
| `value_table` | `territory: Int32` | `Int32` | Territory_ValueTable &4305B | 3-840 | no |
| `write_direction` | `territory: Int32` | `Int32` | Territory_WriteDirection &43055 | 3-832 | yes |

### riscos.wimp

The Window Manager. ROSLIN answers 48 of these 49 SWIs.

The module also has a hand-written layer, described in [the wimp module](09-the-wimp-module.md).

| Function | Arguments | Returns | SWI | PRM | ROSLIN |
|---|---|---|---|---|---|
| `add_messages` | `message: Ptr` | `None` | Wimp_AddMessages &400F6 | 3-224 | yes |
| `base_of_sprites` | `out_sprite_area: WordPtr` | `Int32` | Wimp_BaseOfSprites &400EA | 3-200 | yes |
| `claim_free_memory` | `arg0: Int32, amount: Int32, out_address: WordPtr` | `Int32` | Wimp_ClaimFreeMemory &400EE | 3-208 | yes |
| `close_template` |  | `None` | Wimp_CloseTemplate &400DA | 3-166 | yes |
| `close_window` | `block: Ptr` | `None` | Wimp_CloseWindow &400C6 | 3-111 | yes |
| `command_window` | `operation: Int32` | `None` | Wimp_CommandWindow &400EF | 3-210 | yes |
| `create_icon` | `icon: Int32, block: Ptr` | `Int32` | Wimp_CreateIcon &400C2 | 3-93 | yes |
| `create_menu` | `block: Ptr, x: Int32, y: Int32` | `None` | Wimp_CreateMenu &400D4 | 3-153 | yes |
| `create_sub_menu` | `block: Ptr, x: Int32, y: Int32` | `None` | Wimp_CreateSubMenu &400E8 | 3-196 | yes |
| `create_window` | `window_block: Ptr` | `Int32` | Wimp_CreateWindow &400C1 | 3-87 | yes |
| `decode_menu` | `ptr: Ptr, ptr2: Ptr, buffer: Ptr` | `None` | Wimp_DecodeMenu &400D5 | 3-158 | yes |
| `delete_icon` | `block: Ptr` | `None` | Wimp_DeleteIcon &400C4 | 3-107 | yes |
| `delete_window` | `block: Ptr` | `None` | Wimp_DeleteWindow &400C3 | 3-105 | yes |
| `drag_box` | `arg1: Int32` | `None` | Wimp_DragBox &400D0 | 3-142 | yes |
| `extend` |  | `None` | Wimp_Extend &400FB | 5a-507 | yes |
| `get_caret_position` | `block: Ptr` | `None` | Wimp_GetCaretPosition &400D3 | 3-151 | yes |
| `get_icon_state` | `block: Ptr` | `None` | Wimp_GetIconState &400CE | 3-138 | yes |
| `get_menu_state` | `arg0: Int32, buffer: Ptr, window: Int32, icon: Int32` | `None` | Wimp_GetMenuState &400F4 | 3-220 | no |
| `get_pointer_info` | `block: Ptr` | `None` | Wimp_GetPointerInfo &400CF | 3-140 | yes |
| `get_rectangle` | `block: Ptr` | `Int32` | Wimp_GetRectangle &400CA | 3-130 | yes |
| `get_window_info` | `block: Ptr` | `None` | Wimp_GetWindowInfo &400CC | 3-134 | yes |
| `get_window_outline` | `block: Ptr` | `None` | Wimp_GetWindowOutline &400E0 | 3-179 | yes |
| `get_window_state` |  | `None` | Wimp_GetWindowState &400CB | 3-132 | yes |
| `open_template` | `ptr: Ptr` | `None` | Wimp_OpenTemplate &400D9 | 3-165 | yes |
| `open_window` | `block: Ptr` | `None` | Wimp_OpenWindow &400C5 | 3-109 | yes |
| `plot_icon` | `icon_block: Ptr` | `None` | Wimp_PlotIcon &400E2 | 3-183 | yes |
| `poll` | `mask: Int32, block: Ptr, ptr: Ptr` | `Int32` | Wimp_Poll &400C7 | 3-112 | yes |
| `process_key` | `character: Int32` | `None` | Wimp_ProcessKey &400DC | 3-170 | yes |
| `read_palette` | `block: Ptr` | `None` | Wimp_ReadPalette &400E5 | 3-189 | yes |
| `read_pix_trans` |  | `None` | Wimp_ReadPixTrans &400ED | 3-206 | yes |
| `read_sys_info` | `information: Int32` | `Int32` | Wimp_ReadSysInfo &400F2 | 3-216 | yes |
| `redraw_window` | `block: Ptr` | `Int32` | Wimp_RedrawWindow &400C8 | 3-126 | yes |
| `register_filter` |  | `None` | Wimp_RegisterFilter &400F5 | 3-222 | yes |
| `remove_messages` | `message: Ptr` | `None` | Wimp_RemoveMessages &400F7 | 3-225 | yes |
| `report_error` | `block: Ptr, flags: Int32, ptr: Ptr` | `Int32` | Wimp_ReportError &400DF | 3-176 | yes |
| `resize_icon` |  | `None` | Wimp_ResizeIcon &400FC | 5a-510 | yes |
| `send_message` | `event: Int32, block: Ptr, task: Int32, icon: Int32` | `Int32` | Wimp_SendMessage &400E7 | 3-193 | yes |
| `set_colour` | `colour: Int32` | `None` | Wimp_SetColour &400E6 | 3-191 | yes |
| `set_extent` | `window: Int32, block: Ptr` | `None` | Wimp_SetExtent &400D7 | 3-161 | yes |
| `set_font_colours` | `colour: Int32, colour2: Int32` | `None` | Wimp_SetFontColours &400F3 | 3-218 | yes |
| `set_icon_state` | `block: Ptr` | `None` | Wimp_SetIconState &400CD | 3-136 | yes |
| `set_mode` | `mode: Int32` | `None` | Wimp_SetMode &400E3 | 3-185 | yes |
| `set_palette` | `block: Ptr` | `None` | Wimp_SetPalette &400E4 | 3-187 | yes |
| `set_watchdog_state` | `state: Int32, code: Int32` | `None` | Wimp_SetWatchdogState &400FA | 5a-506 | yes |
| `slot_size` | `size: Int32, size2: Int32, out_size: WordPtr, out_size2: WordPtr` | `Int32` | Wimp_SlotSize &400EC | 3-203 | yes |
| `start_task` | `ptr: Ptr` | `None` | Wimp_StartTask &400DE | 3-174 | yes |
| `text_colour` | `colour: Int32` | `None` | Wimp_TextColour &400F0 | 3-212 | yes |
| `update_window` | `block: Ptr` | `Int32` | Wimp_UpdateWindow &400C9 | 3-128 | yes |
| `which_icon` | `window: Int32, block: Ptr, mask: Int32, arg3: Int32` | `None` | Wimp_WhichIcon &400D6 | 3-159 | yes |

See also: [riscos.territory](#riscosterritory).

## riscos.clib

`riscos.clib` provides the C library as 344 Mojo functions, generated from a description of RISC OS's SharedCLibrary. Each is an `external_call` to the C function of the same name. On RISC OS they reach the SharedCLibrary in ROM through veneers, so that a program continues to work on a later version of RISC OS.

ROSLIN provides no SharedCLibrary veneers. A call to a `clib` function links against the C library that every ROSLIN program is linked with, musl, when musl has a function of that name, and the program fails to link when it does not. The names fall into these groups:

| Group | Functions | On ROSLIN |
|---|---|---|
| Characters | `isblank`, `tolower`, `toupper` | musl's |
| Standard I/O and files | `fopen`, `fclose`, `fread`, `fwrite`, `fgets`, `fputs`, `fgetc`, `fputc`, `puts`, `remove`, `rename`, `tmpfile`, `setvbuf` and the rest | musl's, by Linux path |
| Memory and strings | `malloc`, `calloc`, `realloc`, `free`, `memcpy`, `memmove`, `memset`, `memcmp`, `strlen`, `strcpy`, `strcmp`, `strchr`, `strstr`, `strtok` and the rest | musl's |
| Wide characters | `wcslen`, `wcscpy`, `mbrtowc`, `iswalpha`, `towlower` and the rest | musl's |
| Time | `time`, `clock`, `mktime`, `gmtime`, `localtime`, `strftime`, `asctime`, `ctime` | musl's |
| Processes and environment | `getenv`, `system`, `exit`, `abort`, `getpid`, `getcwd`, `chdir`, `isatty`, `sysconf` and the rest | musl's |
| Directories | `opendir`, `readdir`, `closedir`, `rewinddir`, `telldir`, `seekdir`, `alphasort` | musl's |
| Networking | `getaddrinfo`, `gethostbyname`, `inet_pton`, `inet_ntop`, `if_nametoindex` and the rest | musl's where it has them |
| The RISC OS kernel library | `_kernel_oscli`, `_kernel_osrdch`, `_kernel_last_oserror`, `_kernel_setenv` and the other `_kernel_` functions | Not provided, so a program that calls one does not link |
| RISC OS's network library extras | `namisipadr`, `socketversion`, `xgets`, `xperror`, `getvarhostname` and others of TCPIPLibs | Not provided |

The Mojo standard library already provides most of these through `std.os`, `std.io` and `std.time`, as [system, time and files](../library/06-system-and-files.md) describes. A ROSLIN program has little reason to use `riscos.clib`.

## demos

`demos` is a second package, beside `riscos`, with two modules that the example programs share. A program that imports `demos` is linked with ROSLIN's libraries, as one that imports `riscos` is.

### demos.vdu

Three functions that write characters and numbers through `os_writec`, the C function behind OS_WriteC, so that a program needs no other output. Under VDU 5 each character is drawn at the graphics cursor.

#### putc

```
putc(c: Int32)
```

Writes one character (OS_WriteC).

See also: [puts](#puts).

#### puts

```
puts(s: StringLiteral)
```

Writes a string literal, a character at a time. Nothing is added after it, so write `"\r\n"` for a new line.

See also: [putc](#putc), [put_int](#put_int).

#### put_int

```
put_int(v: Int64)
```

Writes a number in decimal, with a `-` in front if it is negative.

```mojo
from demos.vdu import puts, put_int


def main():
    puts("The squares of 1 to 10:")
    for i in range(1, 11):
        puts(" ")
        put_int(Int64(i * i))
    puts("\r\n")
```

See also: [puts](#puts), [demos.othello](#demosothello).

### demos.othello

The rules of Othello and a simple engine, which the windowed Othello example uses. The board is 64 bytes, one for each square, with a1 at index 0 and h8 at 63. Each byte holds `EMPTY` (0), `BLACK` (1) or `WHITE` (2). It provides `flips`, which counts the discs a move would turn; `play`, which makes a move; `best_move`, which chooses one; and `count`, which counts a colour's discs.

See also: [put_int](#put_int).

## See also

- [SWIs on ROSLIN](12-swis-on-roslin.md)
- [riscos.swi](02-swi.md)
- [The wimp module](09-the-wimp-module.md)
