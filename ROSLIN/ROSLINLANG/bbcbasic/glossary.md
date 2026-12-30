# Glossary

This glossary explains the terms of BBC BASIC, RISC OS and ROSLIN that this manual uses. The entries are in alphabetical order, ignoring a leading `!` or `*`. Each entry links to the chapter that covers the term.

## A

**AArch64.** The 64-bit instruction set of ARM processors, one of the instruction sets that the inline assembler accepts. See [the inline assembler](language/11-inline-assembler.md#aarch64).

**Abbreviation.** A keyword shortened to its first letters and a full stop, such as `P.` for `PRINT`. See [program text](language/01-program-text.md#abbreviations).

**ABC notation.** A plain-text way of writing a tune, with notes as letters, that ROSLIN's music service plays. See [music and the synthesiser](riscos/06-music-and-synth.md#playabc).

**Action.** The way a graphics colour is combined with what is already on the screen: stored, ORed, ANDed, exclusive-ORed or inverted. It is set by the first number of `GCOL`. See [screen modes and colours](library/08-screen-modes-and-colour.md#gcol).

**Alias.** A `*` command defined as text in a system variable called `Alias$Name`. `Alias$@RunType_FFB` names the command that runs a file of type &FFB. See [the !BASIC application](guide/01-the-basic-application.md#the-files-that-basic-opens).

**Alone mode.** The BASIC engine run for one program with no `!BASIC` window, as `*BASIC -quit FILE` and desktop applications written in BASIC run it. See [running programs](guide/03-running-programs.md#basic-a-program-with-no-window).

**Application directory.** A directory whose name starts with `!`. It contains a program, its `!Boot` and `!Run` files and its icons, and the filer shows it as one object. See [files and RISC OS names](riscos/03-files-and-names.md#application-directories).

**Application space.** The memory of a RISC OS task, starting at the address &8000. BASIC keeps its program, variables and stack in it. Also called the task's slot. See [memory and indirection](language/10-memory-and-indirection.md#the-layout-of-basics-memory).

## B

**basengine.** The BASIC engine, which is the Linux program that contains the interpreter and the RISC OS modules it needs. Each `!BASIC` window has one. See [the !BASIC application](guide/01-the-basic-application.md#what-is-inside-the-application).

**BASIC V.** RISC OS's original ARM BBC BASIC, with five-byte real numbers. See [differences](appendix/04-differences.md#basic-vi-and-basic-v).

**BASIC VI.** BBC BASIC with 64-bit real numbers. The interpreter on ROSLIN is a BASIC VI. See [differences](appendix/04-differences.md#basic-vi-and-basic-v).

**BASICVFP.** The name of RISC OS 5's BBC BASIC VI interpreter that uses VFP arithmetic, and of the command that starts it. See [running programs](guide/03-running-programs.md#the-interpreters-command).

## C

**Caret.** The desktop's text cursor, which marks the window that receives keys. See [the !BASIC application](guide/01-the-basic-application.md#keys-and-the-mouse).

**Channel.** The number that identifies an open file, returned by `OPENIN`, `OPENOUT` or `OPENUP`. See [files](library/07-files.md#channels).

**Choices directory.** The directory where applications keep their settings, named by `<Choices$Write>`. See [files and RISC OS names](riscos/03-files-and-names.md#the-choices-directory).

**Command mode.** BASIC waiting at its `>` prompt, also called immediate mode. See [the prompt](guide/02-the-prompt.md).

**Command.** A keyword such as `LIST` or `SAVE` that works on the stored program and is used at the prompt. See [program commands](library/01-program-commands.md).

**Conditional keyword.** A keyword, such as `TIME` or `END`, that BASIC recognises only when no name character follows it. See [program text](language/01-program-text.md#keywords-inside-names).

## D

**Declaritive.** ROSLIN's library that creates windows from a description written as JSON. See [Declaritive](riscos/05-declaritive.md).

**DIM block.** A block of memory reserved with `DIM name size`. See [memory and indirection](language/10-memory-and-indirection.md#dim-blocks).

**Dynamic scope.** The rule by which a name refers to the most recent local variable of that name, whichever routine created it. See [procedures and functions](language/07-procedures-and-functions.md#scope).

## E

**Eigen factor.** The number of OS units in a pixel, as a power of two, across or up. See [screen modes and colours](library/08-screen-modes-and-colour.md#screen-modes).

**Engine.** See basengine.

**Escape.** The key that interrupts a running program, and the error 17 it raises. See [errors](language/09-errors.md#escape).

## F

**File type.** A 12-bit number, written in hexadecimal, that says what a RISC OS file holds, such as &FFB for a BASIC program. On ROSLIN it is kept as a suffix on the Linux name. See [files and RISC OS names](riscos/03-files-and-names.md#file-types).

**Filer.** The desktop program that shows directories as windows of icons, and that starts a file when you double-click it. See [the !BASIC application](guide/01-the-basic-application.md#running-a-program-from-the-filer).

**Filing system.** The part of RISC OS that holds files, named at the start of a full file name, such as `HostFS:`. See [files and RISC OS names](riscos/03-files-and-names.md#risc-os-names).

**Format variable.** The resident integer `@%`, which sets how `PRINT` shows numbers. See [text output](library/04-text-output.md#-format).

## G

**Graphics cursor.** The position of the last point that a graphics statement visited. See [drawing](library/09-drawing.md#the-graphics-cursor).

**Graphics window.** The rectangle of the screen to which graphics are confined, set with `VDU 24`. See [screen modes and colours](library/08-screen-modes-and-colour.md#windows-on-the-screen).

**GraphTask.** ROSLIN's application that shows the graphics of programs that write VDU codes, such as compiled ROSBAS programs. See [running programs](guide/03-running-programs.md#programs-that-start-basic).

## H

**Handler.** The statements that `ON ERROR` or `ON ERROR LOCAL` sets to run when an error occurs. See [errors](language/09-errors.md#handlers).

**HIMEM.** The top of the memory BASIC uses. See [memory and indirection](language/10-memory-and-indirection.md#himem).

**HostFS.** The filing system through which the BASIC engine reaches Linux files, with the discs that the filer shows and one for each other top-level Linux directory that is needed. See [files and RISC OS names](riscos/03-files-and-names.md#how-the-engine-maps-names-to-linux).

## I

**Icon bar.** The strip along the bottom of the desktop where tasks put an icon to show that they are running. See [desktop programs](riscos/04-wimp-programs.md#menus-icons-and-the-icon-bar).

**Immediate mode.** See command mode.

**Indirection.** Reading or writing memory by its address, with the operators `?`, `!`, `|` and `$`. See [memory and indirection](language/10-memory-and-indirection.md#indirection-operators).

**INKEY number.** The negative number with which `INKEY` tests whether a key is held down. See [keys and characters](appendix/05-keys-and-characters.md#inkey-numbers).

**Integer.** A whole number held in 32 bits, from -2147483648 to 2147483647. Its variables end in `%`. See [values and types](language/02-values-and-types.md#integers).

## K

**Keyword.** A word of the language, such as `PRINT` or `SIN`, stored as a token. See [keywords and tokens](appendix/02-keywords-and-tokens.md).

## L

**Library.** A file of procedures and functions loaded by `LIBRARY`, `INSTALL` or `OVERLAY`. See [libraries](language/08-libraries.md).

**Line number.** The number, from 0 to 65279, that labels and orders a line of a program. See [program text](language/01-program-text.md#lines-and-line-numbers).

**Local handler.** An error handler set with `ON ERROR LOCAL`, which runs inside its routine or loop. See [errors](language/09-errors.md#on-error-local).

**LOMEM.** The address where BASIC's variables start. See [memory and indirection](language/10-memory-and-indirection.md#lomem).

## M

**MIDI file.** A Standard MIDI File, which holds a piece of music as timed note events. ROSLIN's music service plays it with a SoundFont. See [music and the synthesiser](riscos/06-music-and-synth.md#playmidi).

**Mode selector.** A block that describes a screen mode by its size, depth and other variables, used for modes that have no number. See [screen modes and colours](library/08-screen-modes-and-colour.md#mode).

**Mode.** See screen mode.

**Module.** A part of RISC OS that provides SWIs and commands, such as FileSwitch or ColourTrans. See [SWIs](riscos/02-swis.md#the-swis-a-program-can-call).

## O

**Obey file.** A file of `*` commands, of type &FEB, such as an application's `!Run` file. See [running programs](guide/03-running-programs.md#writing-a-desktop-application-in-basic).

**OS unit.** RISC OS's measure of position on the screen. Most modes have two OS units to a pixel, so a screen of 640 by 480 pixels is 1280 by 960 OS units. See [drawing](library/09-drawing.md#coordinates).

## P

**PAGE.** The address of the start of the program in memory. See [memory and indirection](language/10-memory-and-indirection.md#page).

**Palette.** The table that gives the actual colour of each colour number in a mode of 256 colours or fewer. See [screen modes and colours](library/08-screen-modes-and-colour.md#colour).

**Path variable.** A system variable ending in `$Path` that lists directories, so that a name such as `MyApp:Data` is looked for in each. See [system variables and the environment](riscos/08-system-variables-and-environment.md#path-variables).

**Poll word.** A word of memory that a desktop task can ask the Wimp to watch. On ROSLIN its address is always 0. See [Declaritive](riscos/05-declaritive.md#declaritive_initialise).

**Print zone.** A column of the width set by `@%`, to which a comma in `PRINT` moves. See [text output](library/04-text-output.md#print).

**Pseudo-variable.** A keyword such as `TIME` or `HIMEM` that is read and assigned like a variable. See [variables](language/03-variables.md#pseudo-variables).

## Q

**Quirk.** A behaviour of RISC OS's interpreter that ROSBAS copies only when a program asks for it. See [compiling with ROSBAS](guide/05-compiling-with-rosbas.md#quirks).

## R

**Real.** A number with a fractional part, held as a 64-bit floating-point value. Its variables have no suffix. See [values and types](language/02-values-and-types.md#real-numbers).

**Resident integer.** One of the variables `@%` and `A%` to `Z%`, which always exist and keep their values when a program is run or chained. See [variables](language/03-variables.md#the-resident-integer-variables).

**RISC OS.** The operating system, first made by Acorn, whose desktop and BBC BASIC ROSLIN provides. See [the manual's introduction](README.md#where-this-basic-comes-from).

**ROSBAS.** The compiler that turns a BBC BASIC program into a native ROSLIN program. See [compiling with ROSBAS](guide/05-compiling-with-rosbas.md).

**ROSLIN.** A desktop inspired by RISC OS, made of ordinary Linux programs. See [the manual's introduction](README.md).

## S

**Screen mode.** The size, number of colours and text grid of BASIC's screen, chosen with `MODE`. See [screen modes and colours](library/08-screen-modes-and-colour.md#screen-modes).

**Session directory.** The temporary directory, `HostFS::Host.$`, that the engine creates when it starts and removes when it ends. See [files and RISC OS names](riscos/03-files-and-names.md#the-session-directory).

**soundd.** ROSLIN's sound server, which plays the sound of every program. See [music and the synthesiser](riscos/06-music-and-synth.md#how-sound-reaches-the-speakers).

**SoundFont.** A file of recorded instrument sounds that the General MIDI synthesiser plays notes with. See [music and the synthesiser](riscos/06-music-and-synth.md#soundfont).

**Sprite.** A RISC OS bitmap image, kept in a sprite area or a file of type &FF9. See [the screen and VDU codes](riscos/07-the-screen-and-vdu.md#sprites-and-fonts).

**Stack.** The memory below `HIMEM` where BASIC keeps the return addresses, loop records and local variables of the procedures and loops that are running. See [memory and indirection](language/10-memory-and-indirection.md#the-layout-of-basics-memory).

**Star command.** A command for the operating system, given after `*` or with `OSCLI`. See [star commands](riscos/01-star-commands.md).

**String.** A sequence of up to 255 characters. Its variables end in `$`. See [values and types](language/02-values-and-types.md#strings).

**SWI.** A call of an operating-system routine, made in BASIC with `SYS`. The name stands for software interrupt. See [SWIs](riscos/02-swis.md).

**Synth.** ROSLIN's music service, which BASIC reaches through the `Synth_` SWIs. See [music and the synthesiser](riscos/06-music-and-synth.md#the-synth-swis).

**System variable.** A named setting kept by RISC OS, such as `Sys$Time`. See [system variables and the environment](riscos/08-system-variables-and-environment.md).

## T

**Task window.** A desktop window that holds a command line, opened with `*TaskWindow`. See [running programs](guide/03-running-programs.md#task-windows).

**Task.** A program that takes part in the desktop, with its own windows. See [desktop programs](riscos/04-wimp-programs.md).

**Text window.** The rectangle of the screen to which text is confined, set with `VDU 28`. See [screen modes and colours](library/08-screen-modes-and-colour.md#windows-on-the-screen).

**Tint.** One of four lightnesses of a colour in a 256-colour mode with the old palette. See [screen modes and colours](library/08-screen-modes-and-colour.md#tint).

**Token.** The byte, or pair of bytes, that stands for a keyword in a stored program. See [keywords and tokens](appendix/02-keywords-and-tokens.md#how-tokens-are-numbered).

## V

**VDU variable.** A number that describes the screen, read with `VDU n` or `OS_ReadVduVariables`. See [the screen and VDU codes](riscos/07-the-screen-and-vdu.md#vdu-variables).

**VDU.** RISC OS's text and graphics drivers, and the stream of codes they obey. See [the screen and VDU codes](riscos/07-the-screen-and-vdu.md).

**VFP.** The floating-point unit of ARM processors, whose double-precision arithmetic this BASIC follows. See [values and types](language/02-values-and-types.md#real-numbers).

**Voice.** An instrument that a sound channel plays its notes with. See [sound](library/11-sound.md#voice).

## W

**Wimp.** RISC OS's window manager, reached through the `Wimp_` SWIs. On ROSLIN it is the window server `wimpd`. See [desktop programs](riscos/04-wimp-programs.md).

**wimpd.** ROSLIN's window server, which acts as the Wimp. See [desktop programs](riscos/04-wimp-programs.md).

## X

**X SWI.** The form of a SWI whose name starts with `X`, which returns an error with the V flag set instead of raising it. See [SWIs](riscos/02-swis.md#names-numbers-and-the-x-form).
