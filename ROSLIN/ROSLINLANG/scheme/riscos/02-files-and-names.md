# Files and RISC OS names

The engine is a Linux program, so Scheme's file procedures take Linux paths, such as `/tmp/data.txt`. RISC OS names files differently, and ROSLIN maps between the two. This chapter describes the mapping, so that a Scheme program can find and create files that the RISC OS desktop shows properly.

## RISC OS names and Linux paths

A RISC OS file name uses `.` to separate directories and `/` where Linux would use `.`, so the RISC OS name `Scheme.demos.hello/ss` is the Linux path `Scheme/demos/hello.ss`. A full RISC OS name starts with the names of a filing system and a disc, and may use system variables, such as `<Scheme$Dir>`.

The front end turns RISC OS names into Linux paths before it passes them to the engine. This applies to a file dropped on the window, the save box's answer, and a file named on `!Run`'s command line. Inside Scheme you therefore always work with Linux paths. [`scheme-box-dir`](../library/20-roslin-library.md#scheme-box-dir) gives the Linux path of the Scheme tree, and the file a buffer was loaded from is passed as a Linux path.

## File types

RISC OS identifies the kind of a file by a 12-bit file type, written in hexadecimal, for example &FFF for text and &ED1 for Scheme source. ROSLIN keeps the type in the Linux file name, as a suffix of a comma and three hexadecimal digits, as in `notes,fff` and `prog,ed1`. A file without a suffix has no type itself, but ROSLIN may take one from its extension, as the run targets do for `.ss` and `.scm`.

Give a file that a program writes a suffix, so that the desktop shows it with the right type:

```scheme
(call-with-output-file "/tmp/report,fff"        ; a text file
  (lambda (o) (display "Totals" o) (newline o))
  'replace)
(call-with-output-file "/tmp/next,ed1"          ; a Scheme source file
  (lambda (o) (write '(display "hello") o))
  'replace)
```

The IDE's save box does this itself, and gives `,ed1` to a name with neither a type suffix nor an extension.

## Line endings and characters

RISC OS text files end lines with a single line feed, as Linux does, so Scheme's ports read and write them without translation. Text files on RISC OS are in Latin-1, while Scheme's default transcoder is UTF-8. To read or write Latin-1 text, use a Latin-1 transcoder:

```scheme
(define latin-1 (make-transcoder (latin-1-codec)))
(define in (open-file-input-port "/tmp/readme,fff" (file-options) (buffer-mode block) latin-1))
(get-line in)
```

## An example

The demonstration `demos/files.ss` in the Scheme tree writes a file of lines, reads them back one at a time, reads the file whole, writes Scheme data and reads it back, and deletes the file. It uses only Scheme's ports, and runs wherever a program can run.

```scheme
(define path "/tmp/scheme-files-demo.txt")
(call-with-output-file path
  (lambda (o) (do ([i 1 (+ i 1)]) ((> i 5)) (fprintf o "line ~a: ~a squared is ~a~%" i i (* i i))))
  'replace)
(printf "~a characters~%" (string-length (call-with-input-file path get-string-all)))
(delete-file path)
```
