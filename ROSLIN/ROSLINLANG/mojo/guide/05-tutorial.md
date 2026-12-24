# Tutorial

This tutorial builds one small program in stages, from a calculation that prints its answer to a desktop application with a window, a menu and an icon bar icon. Each stage is a complete program that you can build and run with Ctrl-F5 in !Code. The program counts words in text files.

## 1. A program that prints

Create a directory `WordCount` in your Documents, and in it a file `count/mojo`, which is `count.mojo` in Linux terms. Open it in !Code and type:

```mojo
def count_words(text: String) -> Int:
    var n = 0
    for word in text.split():
        if word.byte_length() > 0:
            n += 1
    return n


def main():
    var text = String("The quick brown fox jumps over the lazy dog")
    print("There are", count_words(text), "words")
```

Press Ctrl-F5. !Code saves the file, builds the program `count` beside it, and runs it in the task window. The Output tab shows:

```
There are 9 words
```

Notice three things:

- Every function declares the types of its arguments and its result. See [functions](../language/06-functions.md).
- `text.split()` with no separator splits at white space and omits empty parts. The parts are views of the text. See [String.split](../library/03-strings.md#stringsplit).
- `var` declares a variable. See [variables](../language/03-variables-and-constants.md).

## 2. Reading a file

Now count the words in a real file. RISC OS names a file with dots between directories, and the name may use system variables. `<Obey$Dir>` is the directory of the running application, and `&` is your home directory. The riscos package's [files](../riscos/03-files.md) module reads a file by such a name.

```mojo
from riscos import files


def count_words(text: String) -> Int:
    var n = 0
    for word in text.split():
        if word.byte_length() > 0:
            n += 1
    return n


def main() raises:
    var name = String("&.Documents.Samples.Examples.Mojo.ReadMe")
    var text = files.load_text(name)
    print(files.leaf_name(name), "has", count_words(text), "words,",
          len(text.splitlines()), "lines and", text.byte_length(), "bytes")
```

This `main` is declared `raises`, because `load_text` raises an error when the file cannot be read. Because the program imports `riscos`, it is linked with ROSLIN's libraries. If you try a name that does not exist, the program ends with `Unhandled exception caught during execution: File '...' not found`.

## 3. Handling the error

A program should report an error in its own words. Catch it with `try`:

```mojo
from riscos import files, system


def count_words(text: String) -> Int:
    var n = 0
    for word in text.split():
        if word.byte_length() > 0:
            n += 1
    return n


def main():
    var name = system.arg(1)
    if name.byte_length() == 0:
        print("Syntax: count <file>")
        system.exit(1)
    try:
        var text = files.load_text(name)
        print(count_words(text))
    except e:
        print("count:", e)
        system.exit(1)
```

[`system.arg(1)`](../riscos/04-system.md#arg) is the first word after the program's name on its command line. Build it, then type in a task window:

```
*Dir &.Documents.WordCount
*count &.Documents.Samples.Examples.Mojo.ReadMe
*count NoSuchFile
```

The second command prints `count: File 'NoSuchFile' not found` and sets the return code to 1, so an Obey file can tell that it failed.

## 4. A window with Declaritive

Now give the program a window with a field for the file's name, a button and the answer. [riscos.declaritive](../riscos/08-declaritive.md) lays it out from a description in JSON.

```mojo
from riscos.declaritive import App, report, CLICK, SUBMIT, DROP
from riscos import files

comptime SPEC = (
    "{'type':'window','title':'Word count',"
    "'menu':[{'id':'quit','text':'Quit'}],"
    "'body':{'type':'stack','children':["
    "{'type':'form','children':["
    "{'type':'input','id':'name','label':'File','text':'','width':320,'event':'go'},"
    "{'type':'text','id':'answer','label':'Words','text':'-'}]},"
    "{'type':'row','children':[{'type':'spacer'},"
    "{'type':'button','text':'Count','default':true,'event':'go'}]}]}}"
)


def count_words(text: String) -> Int:
    var n = 0
    for word in text.split():
        if word.byte_length() > 0:
            n += 1
    return n


def main():
    try:
        var app = App("Word count")
        var win = app.window(SPEC)
        while app.running:
            var ev = app.poll()
            var name = String("")
            if ev.name == "go":
                name = win.get("name", "text")
            elif ev.kind == DROP:
                name = ev.value
                win.set("name", "text", name)
            if name.byte_length() > 0:
                try:
                    var n = count_words(files.load_text(name))
                    win.set("answer", "text", String(n))
                except e:
                    win.set("answer", "text", String(e))
        app.close_down()
    except e:
        report(String(e))
```

Run it, and the window opens on the desktop. Type a file's name and press Return or click Count. Alternatively, drag a file from a Filer window into the window, which arrives as a DROP event with the file's name in its value. When you close the window or choose Quit from its menu, the program ends, because `app.running` becomes False.

## 5. An application on the icon bar

A RISC OS application usually sits on the icon bar and opens its window when the icon is clicked. [riscos.desktop](../riscos/07-desktop-applications.md) provides that structure, with a struct whose methods handle each event. This version counts any text file dropped on its icon, and shows the answer in an error box:

```mojo
from riscos.desktop import Desktop, WimpApp, Click, Menu, iconbar_icon, report_error
from riscos import files


def count_words(text: String) -> Int:
    var n = 0
    for word in text.split():
        if word.byte_length() > 0:
            n += 1
    return n


struct WordCount(WimpApp):
    var menu: Menu

    def __init__(out self, mut desk: Desktop) raises:
        _ = iconbar_icon("file_fff")
        self.menu = Menu("WordCount", "Info,Quit")

    def click(mut self, mut desk: Desktop, c: Click) raises:
        if c.on_iconbar() and c.is_menu():
            desk.open_iconbar_menu(self.menu, c.x)
        elif c.on_iconbar():
            desk.report("Drop a text file on this icon to count its words.")

    def menu_selection(mut self, mut desk: Desktop, menu: Int, item: Int, sub_item: Int) raises:
        if item == 0:
            desk.report("WordCount, a tutorial program in Mojo.")
        elif item == 1:
            desk.quit()

    def accepts(mut self, file_type: Int) -> Bool:
        return file_type == files.TYPE_TEXT

    def opens(mut self, file_type: Int) -> Bool:
        return False

    def load_file(mut self, mut desk: Desktop, path: String, file_type: Int, window: Int) raises:
        var n = count_words(files.load_text(path))
        desk.report(files.leaf_name(path) + " has " + String(n) + " words.")


def main():
    try:
        var desk = Desktop("WordCount")
        var app = WordCount(desk)
        desk.run(app)
    except e:
        _ = report_error(String(e), app_name="WordCount")
```

`accepts` states which file types the program takes. Because `opens` returns False, double-clicking a text file in the Filer still opens it in the editor, not in this program. An error that `load_file` raises, such as a file that cannot be read, is reported by `Desktop.run`, which then continues polling.

## 6. Making it an application

Press Ctrl-F6. !Code builds the program and creates the application directory `!Count` beside the source, with `!RunImage`, `!Run`, `!Boot` and `!Sprites`. Double-click `!Count` in the Filer and its icon appears on the icon bar. See [making an application](04-kinds-of-program.md#making-an-application).

## Where to go next

- The [language reference](../language/01-lexical-structure.md) describes Mojo in full: structs and traits, ownership, errors, and compile-time programming.
- The [library reference](../library/01-built-in-functions.md) lists the standard library's functions and collections.
- [riscos.vdu](../riscos/05-vdu-graphics.md) draws as BBC BASIC does, and [riscos.desktop](../riscos/07-desktop-applications.md) covers windows the program draws itself.
- The examples in `&.Documents.Samples.Examples.Mojo` are larger programs to read and change.
