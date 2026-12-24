# SWIs and the desktop

On ROSLIN a Beef program is a Linux program. What it writes with `Console` appears in its task window, and `Console.ReadLine` reads what is typed there. With the library `RiscOs` it can do more. It can call SWIs and `*` commands, become a task of the desktop, and open windows ([Windows](02-windows.md)). A program uses the library when one of its files contains this line:

```beef not
using RiscOs;
```

`RiscOs` is part of `!Beef` and needs nothing else. `*Beef` runs a program that uses it, and `*Beef -build` builds one that runs by itself. Neither GraphTask nor the game pane has a library for Beef, so a Beef program draws in its own window.

## SWIs

`Swi.Call` calls a SWI by its number. The X form is always called, so an error is returned to the program and does not stop it. Given only the first registers, it returns the value of R0 afterwards, or 0 if the SWI failed:

```beef not
using System;
using RiscOs;

class Program {
	public static void Main() {
		// OS_ReadMonotonicTime: hundredths of a second since the machine started
		let now = Swi.Call(0x42);
		Console.WriteLine("up for {} seconds", now / 100);
	}
}
```

For more registers, or for the values a SWI returns in the others, there is a form that takes all ten in an array. It returns false if the SWI failed, and writes the error into a string if one is supplied. A register is 64 bits on ROSLIN, so it can hold a whole pointer, such as the address of a buffer or of a string's text. This example sets a system variable with a `*` command, and reads it back with OS_ReadVarVal (&23). That SWI takes the name in R0, a buffer in R1 and its size in R2, and returns the length in R2:

```beef not
using System;
using RiscOs;

class Program {
	public static int Main() {
		Desktop.Command("Set Beef$Greeting hello");
		char8[256] buffer = default;
		int[10] r = default;
		r[0] = (int)(void*)"Beef$Greeting".CStr();
		r[1] = (int)(void*)&buffer[0];
		r[2] = 255;
		let error = scope String();
		if (!Swi.Call(0x23, ref r, error)) {
			Console.WriteLine("not read: {}", error);
			return 1;
		}
		buffer[r[2]] = 0;
		Console.WriteLine("it says {}", StringView(&buffer[0]));
		return 0;
	}
}
```

The buffer must exist for as long as the SWI uses it. Here it is on the stack, which is sufficient, because the SWI has finished when `Call` returns.

A SWI that ROSLIN does not provide fails with the error "SWI &… not known". ROSLIN's PRMs list the SWIs it supports, and how fully.

## `*` commands

`Desktop.Command` runs a `*` command. It returns false if the command failed, and writes the error into the string, if one is supplied:

```beef not
using System;
using RiscOs;

class Program {
	public static void Main() {
		Desktop.Command("Set Tea$Time 4pm");
		let error = scope String();
		if (!Desktop.Command("NoSuchCommand", error))
			Console.WriteLine("it failed: {}", error);
	}
}
```

A command that starts a program does not wait for it.

## Files

The library's `File`, `Directory` and the streams take Linux names. `*Beef` understands RISC OS names for the *program's* files, but does not translate the names inside the program. A name that does not start with `/` is taken as relative to the directory the program was started in.

ROSLIN keeps a file's RISC OS type at the end of its Linux name, as in `Notes,fff` for Text. A Beef program sees that name, including the comma, and creates a file with a type by giving it such a name.

## C functions

A C function can be declared and called, if something provides it:

```beef
using System;

class C {
	[LinkName("strlen")]
	public static extern int StrLen(char8* text);
}

class Program {
	public static void Main() {
		Console.WriteLine(C.StrLen("four"));
	}
}
```

```text
4
```

`*Beef` provides a program that it runs with the C library's functions for memory and mathematics, and a few others, including `strlen`, `strcmp`, `qsort`, `printf`, `sprintf`, `puts`, `putchar`, `write`, `exit` and `getenv`. A function that takes any number of arguments is declared with `...` at the end, as in C. It also provides every function of ROSLIN's own C library, libriscos, which C programs on ROSLIN call, such as `os_cli`, `wimp_start_task` and the rest of the `riscos_*.h` headers in the SDK. `RiscOs` itself is written with them. A program built ahead of time is linked with the whole C library and with libriscos, so it can call any of them.

`*Beef` names any function that it does not provide, and runs nothing.

Nothing checks that a declaration is correct. A wrong one causes a fault, or a wrong answer. A C `int` is an `int32` in Beef, and a C pointer is a pointer, or an `int` that holds one.
