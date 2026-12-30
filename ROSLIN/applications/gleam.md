# !Gleam

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Gleam**

Gleam is a small language in which the compiler checks every value before the program runs. It has no null and no exceptions, and its messages say plainly what is wrong. Programs run on [!Erlang](erlang.md), with all its processes. Most of ROSLIN's own services are written in Gleam.

![!Gleam: a project being built and run](pictures/gleam.jpg)

## How to start

1. Open !Gleam from the Languages tab of !Launch. A task window opens with the list of the compiler's commands, and then a `*` prompt.
2. Type these commands there.

```
*Project new gleam shapes
*Dir /home/projects/gleam/shapes
*Gleam run
```

3. The new project is compiled and run. It says hello, and squares three numbers.
4. Open [!Code](code.md), and drop the folder `projects.gleam.shapes`, in Home, on its icon. Press Ctrl-F5 to run it from there.

## See the compiler help

Add this to the end of `src/shapes.gleam`.

```gleam
pub type Shape {
  Square(side: Int)
  Oblong(width: Int, height: Int)
}

pub fn area(shape: Shape) -> Int {
  case shape {
    Square(side:) -> side * side
    Oblong(width:, height:) -> width * height
  }
}
```

Now take out the line for `Oblong` in `area`, and type `*Gleam build`. The compiler shows the place and names the shape that you forgot.

## Commands

| Type | What it does |
| --- | --- |
| `*Gleam check` | look for mistakes, and make nothing |
| `*Gleam run` | build and run |
| `*Gleam build` | build, and do not run |
| `*Gleam format` | lay out the source in the usual way |
| `*Gleam add gleam_stdlib` | add a package, here the standard library |

Type them in the project's folder.

## Files

A project is a folder with a `gleam.toml`, and its source is in `src`. A double-click on a Gleam file opens it in !Code.

## Advice

- **Work in !Code.** It marks mistakes as you type, and F8 goes to the next.
- **Choose which way to begin.** `*Project new gleam` makes a project that needs no network. `*Gleam new` fetches the standard library when you first run it.
- **Add the standard library early.** Lists, strings and dictionaries are in it. It needs the network once.
- **Use the operators with a dot for numbers with a fraction.** `2 * 3` is for whole numbers, and `2.0 *. 3.0` for the others.
- **Write `todo` for a part that you have not written.** The rest compiles, and you are reminded.
- **After Escape in a running program, type `a` and Return.** Escape shows Erlang's break menu.
- **Make a service with one choice.** `*Project new gleam-service greeter` is a small web service. !Code's `Install as a service` puts it in Home.

## More

- [The Gleam book](../ROSLINLANG/gleam/README.md) has [a first session](../ROSLINLANG/gleam/guide/05-tutorial.md), the language and its library.
- [The article](../languages/Gleam/README.md) tells its story.
- [Writing a service](../ROSLINLANG/gleam/riscos/03-writing-a-service.md) explains the template. [!Services](services.md) starts and stops what you install.
- [!Elixir](elixir.md) runs on the same machinery.
