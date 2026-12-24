# Gleam

*24 December 2026*

## Introduction

Gleam is a small, statically typed language for the Erlang virtual
machine. ROSLIN carries it as !Gleam, and most of ROSLIN's own services
are written in it.

This article covers:

- the language and where it came from;
- how ROSLIN builds and runs it;
- the services we have written in it;
- a small program;
- the screenshots.

---

## 1 The language

Gleam was created by Louis Pilfold; work began in 2016 and version 1.0
was released in 2024. It compiles to Erlang, and so runs on the BEAM with
Erlang's processes and supervisors, or to JavaScript.

Gleam's character comes from the ML family of languages:

- every value has a type, checked by the compiler, and types are
  inferred, so few need to be written;
- there is no null and there are no exceptions: a function that can fail
  returns a `Result`;
- data is made of custom types and matched with `case`;
- the language is deliberately small, with one way to do most things.

The compiler is written in Rust and includes the build tool, the
formatter, the package manager and a language server. Gleam shares Hex,
the package repository, with Erlang and Elixir, and can call their code.

---

## 2 Gleam in ROSLIN

| | |
| --- | --- |
| Application | !Gleam |
| Version | Gleam 1.19.2, on Erlang/OTP 29 |
| Command | `*Gleam` |
| File type | &A69 `Gleam` (`.gleam`) |
| Runs as | compiled to Erlang, then to byte code for !Erlang's BEAM, with its JIT, on `aarch64` and `x86_64` |
| Licence | Gleam: Apache License 2.0. ROSLIN's own parts: MIT OR Apache-2.0 |

We build the Gleam compiler from its own sources for both of ROSLIN's
processors. ROSLIN has no JavaScript runtime outside the browser, so only
the Erlang target is used. `*Gleam` is a small launcher of ours that puts
!Erlang's programs first on the path; a Gleam program is run by the same
small C program that stands in for Erlang's `erl` script.

- Double-clicking !Gleam opens a task window with `gleam --help`.
- !Code knows Gleam, through `gleam lsp`, Gleam's own language server:
  colouring, errors as you type, Build and Run. It can make a new Gleam
  service from a template, and install a project as a service.
- Gleam has no binding to the Wimp. A program is a command or a service.

The manual, [*Gleam on
ROSLIN*](../../../ROSLIN/ROSLINLANG/gleam/README.md), describes the
language and the compiler, and has a part on RISC OS and ROSLIN: files and
the Erlang side, writing a service, the backup service, logs, ports and the
firewall.

---

## 3 What it is good for

Gleam suits the same programs as Erlang and Elixir, for those who want the
compiler to check types:

- servers, network services and messaging;
- programs of many processes, supervised;
- web front ends, by its JavaScript target (not on ROSLIN).

We write ROSLIN's own services in Gleam. Each is off until the user
starts it.

| Service | What it does |
| --- | --- |
| !Hello | a demonstration web page |
| !Feeds | fetches RSS and Atom feeds and podcast episodes into Home's Feeds, one process to each feed |
| !DropBox | takes files uploaded from a phone into Home's Inbox |
| !Backup | versioned backups, keeping RISC OS's file attributes |
| !Viewdata | a Prestel-style page service, by telnet and on the web |
| !HelpView | serves the manuals to !ViewHelp, and searches them |
| !Chat | the beginning of a chat room: so far it serves a placeholder page over TLS, on this machine only |

---

## 4 An example

This is the program !Code's Gleam template makes. It needs no packages:
`println` is Erlang's `io:put_chars`, reached by `@external`.

```gleam
@external(erlang, "io", "put_chars")
fn put_chars(text: String) -> Nil

fn println(text: String) -> Nil {
  put_chars(text <> "\n")
}

@external(erlang, "erlang", "integer_to_binary")
fn int_to_string(n: Int) -> String

fn squares(n: Int, last: Int) -> Nil {
  case n > last {
    True -> Nil
    False -> {
      println(int_to_string(n) <> " squared is " <> int_to_string(n * n))
      squares(n + 1, last)
    }
  }
}

pub fn main() {
  println("Hello, world!")
  squares(1, 3)
}
```

`*Gleam run`, in the project's directory, compiles it and runs `main`.

---

## 5 Screenshots

The pictures were taken in ROSLIN rr4, running in QEMU on an Apple silicon Mac.

![The program above, compiled and run by *Gleam run](gleam-run.png)

*The program above, compiled and run by `*Gleam run`.*

![The same program in !Code with a mistake put in: Gleam's language server has marked the string given where a number is wanted](gleam-code.png)

*The same program in !Code with a mistake put in: Gleam's language server
has marked the string given where a number is wanted.*
