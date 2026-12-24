# Files, dates and the system

## Files and directories

| Function | |
|---|---|
| `file-exists?(F)` | whether a file or a directory of that name exists |
| `file-type(F)` | `#"file"`, `#"directory"` or `#"link"` |
| `file-property(F, #"size")` | the size in bytes. Also `#"creation-date"`, `#"modification-date"`, `#"access-date"` |
| `delete-file(F)`, `rename-file(OLD, NEW)`, `copy-file(OLD, NEW)` | |
| `create-directory(PARENT, NAME)`, `delete-directory(D)` | |
| `ensure-directories-exist(F)` | creates the directories that are to contain a file |
| `directory-contents(D)` | the contents of a directory, as locators |
| `do-directory(F, D)` | calls a function of the directory, a name and a type for each entry |
| `working-directory()`, `home-directory()`, `temp-directory()` | |

```dylan
with-open-file (f = "a", direction: #"output") write(f, "hello") end;
file-property("a", #"size")                         // => 5
rename-file("a", "b");
file-exists?("a")                                   // => #f
map(locator-name, directory-contents(working-directory()))      // => #["b"]
delete-file("b");
delete-file("b")                                    // error: No such file or directory: Can't delete b
```

### Locators

Wherever a name is expected, a string is accepted. A locator is a name divided into its parts. `as(<file-locator>, S)` and `as(<directory-locator>, S)` create one, and `as(<string>, L)` converts it back to a string.

```dylan
let l = as(<file-locator>, "/Home/Letters/ada.txt");
locator-name(l)                                     // => "ada.txt"
locator-base(l)                                     // => "ada"
locator-extension(l)                                // => "txt"
as(<string>, locator-directory(l))                  // => "/Home/Letters/"
as(<string>, merge-locators(as(<file-locator>, "x.txt"), as(<directory-locator>, "/a/b")))        // => "/a/b/x.txt"
```

## Dates

A `<date>` is a moment in time. `current-date()` returns the present moment.

```dylan
let d = encode-date(2026, 12, 25, 9, 30, 0);
date-year(d)                                        // => 2026
date-day-of-week(d)                                 // => #"friday"
as-iso8601-string(d)                                // => "2026-12-25T09:30:00+00:00"
format-date("%d/%m/%Y %H:%M", d)                    // => "25/12/2026 09:30"
encode-date(2026, 1, 2, 0, 0, 0) < d                // => #t
```

`date-month`, `date-day`, `date-hours`, `date-minutes` and `date-seconds` return the other parts, and `decode-date` returns all of them as values. `sleep(N)` waits for N seconds.

## The program

| Function | |
|---|---|
| `application-name()` | the program's name |
| `application-arguments()` | a vector of its arguments, which are strings |
| `exit-application(CODE)` | ends the program. 0 means success |
| `environment-variable(NAME)` | a variable in its environment, or `#f`. It can be set |
| `current-process-id()` | |

`*Dylan` passes a program the arguments after `--`:

```
*Dylan count -- letters 5
```

A program that ends with an error, or by `exit-application` with a code other than 0, sets `Sys$ReturnCode`.
