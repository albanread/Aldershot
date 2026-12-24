# C input and output

`stdio.h` provides C's input and output through *streams*, which a program reads and writes as text or as bytes, over files, the terminal or a pipe. This chapter describes streams, opening and closing files, reading and writing, the formats of `printf` and `scanf`, buffering, and errors.

## Streams

A stream is a `FILE *`. Three are open when a program starts:

| Stream | Is | On ROSLIN |
|---|---|---|
| `stdin` | Standard input | The task window's keyboard, a pipe, or `/dev/null` in `!Code`'s Output tab |
| `stdout` | Standard output | The task window, `!Code`'s Output tab, or `!GraphTask`'s screen |
| `stderr` | Standard error, for messages | As `stdout`, but not buffered |

## Opening and closing files

```c
FILE *fopen(const char *path, const char *mode);
int fclose(FILE *f);
```

| Mode | Opens for | If the file exists | If not |
|---|---|---|---|
| `"r"` | Reading | From its start | Fails |
| `"w"` | Writing | Emptied first | Created |
| `"a"` | Appending | Writes are added at its end | Created |
| `"r+"` | Reading and writing | From its start | Fails |
| `"w+"` | Reading and writing | Emptied first | Created |
| `"a+"` | Reading, and appending | Writes are added at its end | Created |
| `"wx"` | Writing, only a new file | Fails | Created |

A `b` in the mode (`"rb"`) is accepted and changes nothing on Linux. The path is a Linux path. A RISC OS name is converted to one with `ro_host_path()` (see [Files, names and types](../riscos/03-files-names-and-types.md)). `fopen` returns `NULL` on failure, with the reason in `errno`, which `perror(path)` prints.

`fclose` writes what is left in the buffer, and that write may fail, so check its result after writing.

## Reading and writing

| Function | Does |
|---|---|
| `int fgetc(FILE *f)`, `getc`, `getchar()` | Reads a byte; `EOF` at the end or on an error |
| `int ungetc(int c, FILE *f)` | Pushes a byte back, to be read again |
| `char *fgets(char *buf, int n, FILE *f)` | Reads a line, with its `\n`, of at most `n - 1` bytes; `NULL` at the end |
| `ssize_t getline(char **line, size_t *n, FILE *f)` | Reads a whole line of any length into a buffer it grows (POSIX); free `*line` afterwards |
| `size_t fread(void *buf, size_t size, size_t n, FILE *f)` | Reads `n` items of `size` bytes; returns how many it read |
| `int fputc(int c, FILE *f)`, `putc`, `putchar(c)` | Writes a byte |
| `int fputs(const char *s, FILE *f)`, `puts(s)` | Writes a string; `puts` adds a `\n` |
| `size_t fwrite(const void *buf, size_t size, size_t n, FILE *f)` | Writes `n` items |
| `int fprintf(FILE *f, const char *fmt, ...)`, `printf` | Writes formatted text |
| `int fscanf(FILE *f, const char *fmt, ...)`, `scanf` | Reads formatted text |

This program reads a file line by line:

```c
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    FILE *f = fopen(argc > 1 ? argv[1] : "/roslin/sdk/README", "r");
    if (!f) { perror("open"); return 1; }
    char *line = NULL;
    size_t room = 0;
    long count = 0;
    while (getline(&line, &room, f) != -1) count++;
    free(line);
    fclose(f);
    printf("%ld lines\n", count);
    return 0;
}
```

A `char` read by `getc` must be kept in an `int`, so that `EOF` (-1) can be distinguished from the byte 255.

## Strings as streams

| Function | Does |
|---|---|
| `int snprintf(char *buf, size_t n, const char *fmt, ...)` | Formats into `buf`, at most `n` bytes with the ending; returns the length the whole text needed |
| `int sprintf(char *buf, const char *fmt, ...)` | The same with no limit: avoid it |
| `int sscanf(const char *s, const char *fmt, ...)` | Reads formatted text from a string |
| `int asprintf(char **s, const char *fmt, ...)` | Formats into a new buffer from `malloc` (with `_GNU_SOURCE`) |
| `FILE *fmemopen(void *buf, size_t n, const char *mode)` | A stream over a buffer |
| `FILE *open_memstream(char **buf, size_t *n)` | A stream that writes into a growing buffer |

`snprintf`'s result shows whether the text fitted. If it is `n` or more, the text was truncated.

## printf's formats

A format is text containing *conversions*. Each is a `%`, then optional flags, width, precision and length, then a letter:

| Conversion | Prints | Example | Output |
|---|---|---|---|
| `%d`, `%i` | A signed integer in decimal | `printf("%d", -42)` | `-42` |
| `%u` | An unsigned integer | `printf("%u", 42u)` | `42` |
| `%x`, `%X` | Unsigned, hexadecimal | `printf("%X", 255)` | `FF` |
| `%o` | Unsigned, octal | `printf("%o", 8)` | `10` |
| `%c` | A character | `printf("%c", 65)` | `A` |
| `%s` | A string | `printf("%s", "tea")` | `tea` |
| `%f` | A floating value, fixed | `printf("%f", 3.5)` | `3.500000` |
| `%e`, `%E` | Exponent form | `printf("%e", 1234.5)` | `1.234500e+03` |
| `%g`, `%G` | `%f` or `%e`, whichever is shorter, without trailing zeros | `printf("%g", 0.0001)` | `0.0001` |
| `%a` | Hexadecimal floating | `printf("%a", 1.0)` | `0x1p+0` |
| `%p` | A pointer | `printf("%p", (void *)p)` | `0x4a3f10` |
| `%n` | Nothing: stores the count so far | | |
| `%%` | A `%` | | `%` |

| Part | Meaning | Example | Output |
|---|---|---|---|
| Width | At least this many characters, spaces in front | `%5d` of 42 | `   42` |
| `-` | Left-justified | `%-5d` of 42 | `42`, then three spaces |
| `0` | Zeros in front | `%05d` of 42 | `00042` |
| `+` | A sign always | `%+d` of 42 | `+42` |
| space | A space for a positive sign | `% d` of 42 | ` 42` |
| `#` | `0x` before hex, `0` before octal | `%#x` of 255 | `0xff` |
| `.precision` | Digits after the point; for `%s`, the most characters | `%.2f` of 3.14159; `%.3s` of "teapot" | `3.14`; `tea` |
| `*` | Width or precision from an argument | `%*d` with 5, 42 | `   42` |

| Length | For |
|---|---|
| `hh`, `h` | `char`, `short` |
| `l` | `long`, and `wint_t` / `wchar_t *` with `%c`, `%s` |
| `ll` | `long long` |
| `z` | `size_t` (`%zu`) |
| `t` | `ptrdiff_t` (`%td`) |
| `j` | `intmax_t` |
| `L` | `long double` (`%Lf`) |

`stdint.h`'s types use `inttypes.h`'s macros: `printf("%" PRIu32 "\n", x)`. A `float` passed to `printf` becomes a `double`, so `%f` serves both. clang checks every `printf` format against its arguments, with `-Wall`.

## scanf's formats

`scanf` uses the same letters, and needs the address of each variable: `scanf("%d %lf", &n, &x)`. `%lf` reads a `double` (in `printf`, `%f` is enough). `%s` reads a word, and must be given a width to stay inside its buffer, for example `%63s` for a `char[64]`. `%[a-z]` reads a run of the characters listed. `scanf` returns the number of items it read, which a program checks:

```c
#include <stdio.h>

int main(void)
{
    int minutes;
    char tea[32];
    printf("Tea and minutes? ");
    fflush(stdout);
    if (scanf("%31s %d", tea, &minutes) != 2) {
        fprintf(stderr, "a word and a number, please\n");
        return 1;
    }
    printf("%s for %d minutes\n", tea, minutes);
    return 0;
}
```

For input that may be wrong, it is safer to read a line with `fgets` or `getline` and parse it with `sscanf`, `strtol` or `strtod`.

## Moving in a file

| Function | Does |
|---|---|
| `int fseek(FILE *f, long off, int whence)` | Moves to `off` from the start (`SEEK_SET`), the current position (`SEEK_CUR`) or the end (`SEEK_END`) |
| `long ftell(FILE *f)` | The current position |
| `void rewind(FILE *f)` | Back to the start |
| `int fgetpos`, `fsetpos` | The same, for any size of file |

## Buffering

A stream collects what is written in a buffer, and writes it in one go. `stdout` is written when a line ends if it is a terminal, and otherwise when the buffer is full, but `stderr` is written immediately. Output to a pipe, to `!Code`'s Output tab or to `!GraphTask` may therefore be delayed. `fflush(f)` writes it without waiting. `setvbuf(stdout, NULL, _IONBF, 0)` turns buffering off, and `_IOLBF` selects line buffering.

ROSLIN's desktop programs call `fflush(stdout)` after a line that a tester or `!Code` waits for, and GraphTask programs after each frame they draw.

## Errors

| Function | Does |
|---|---|
| `int feof(FILE *f)` | Non-zero once a read has reached the end |
| `int ferror(FILE *f)` | Non-zero once an error has occurred |
| `void clearerr(FILE *f)` | Clears both |
| `void perror(const char *s)` | Prints `s`, a colon, and `errno`'s message, to `stderr` |

A loop reads until its read call reports the end, and only then asks `feof` or `ferror` which it was, because `feof` is not true until a read has failed.

## Files and directories by name

| Function | Does |
|---|---|
| `int remove(const char *path)` | Deletes a file (or an empty directory) |
| `int rename(const char *from, const char *to)` | Renames, replacing `to` if it exists |
| `FILE *tmpfile(void)` | A temporary file, deleted when closed |

To set a file's RISC OS type, rename it with its `,xxx` suffix, or call `ro_set_type()`. Directories are listed with `opendir` (see [Linux calls](05-linux-calls.md#files-and-directories)).

## See also

- [C strings, memory and utilities](03-c-strings-memory-and-utilities.md)
- [Linux calls](05-linux-calls.md)
