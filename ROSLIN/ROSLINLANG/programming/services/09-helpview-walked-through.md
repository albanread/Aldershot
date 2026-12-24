# HelpView walked through

`!HelpView` is one of the services that come with ROSLIN. It serves ROSLIN's HTML manuals as web pages, and it searches all of them at once. This chapter explains its code, as an example of a Gleam service with a supervision tree, a table of shared state in ETS, and a port open to the local network. The code is in `apps/helpview` in ROSLIN's sources, which are not published here.

## What it does

The manuals are static web sites. On a machine they are stored in `Home.Documents.ROSLINLANG`, with a site for each book, and `Home.Documents.ROSLINSPEC`, which contains the specification's site: its `index.html`, `key` and the rest. A browser can open them from the disc, but each site searches only itself. `!HelpView` serves both folders unchanged, on port 8084, so that a phone on the local network can also read them, and adds one search across every book and the specification.

Its front page lists the books on the shelf and the specification, with a search box. A search, `/search?q=words`, returns the pages that contain every word, best first. Each result has the page's title, its book, a short excerpt with the words marked, and a link to the heading nearest the words. A word matches a whole word of the page or the start of one, in upper or lower case, so `supervis` finds `supervisor` and `supervision`.

## The description

```
| !HelpView: ROSLIN's manuals as web pages, with one search across all
| of them ...
run        erl-shipment erlang-shipment
start      asked
ready      notify
reads      Home.Documents.ROSLINLANG
reads      Home.Documents.ROSLINSPEC
listen     tcp 8084 network
```

`reads` shows it the two folders, read-only, and nothing else of Home. `network` allows other machines on the local network to reach it, because the manuals contain nothing private and it accepts no input. `ready notify` makes the manager wait for it to write `READY`, which it does once its page answers. Like every service in `System.Services`, it is off until it is started in `!Services`.

## Its parts

| File | Contains |
|---|---|
| `src/helpview.gleam` | `main`: where the manuals are, and the supervision tree |
| `src/helpview/indexer.gleam` | The indexer, an actor that builds the index and rebuilds it when the manuals change |
| `src/helpview/page.gleam` | The page: the routes, the checks on a path, and the HTML of the front page and the results |
| `src/helpview/ffi.gleam` | The types shared with the Erlang part, and its functions |
| `src/helpview_ffi.erl` | The Erlang part: `gen_tcp`, the files, and the index in ETS |

The Gleam part decides what is answered. The Erlang part does the work that is quickest on Erlang's binaries: reading requests, removing the tags from 18 MB of HTML, and walking the index. Neither part needs a package beyond `gleam_stdlib`, `gleam_erlang` and `gleam_otp`.

## The supervision tree

`main` finds the manuals, opens the line to the manager, takes the socket, and starts two actors under one supervisor:

```gleam
pub fn main() -> Nil {
  let docs = case ffi.getenv("SERVICE_HOME", "") {
    "" -> ffi.getenv("HELPVIEW_DOCS", "./Documents")
    home -> home <> "/Documents"
  }
  ...
  ffi.setup()
  case ffi.listen() {
    Error(why) -> ffi.log("helpview: no page: " <> why)
    Ok(listener) -> {
      let tree =
        supervisor.new(supervisor.OneForOne)
        |> supervisor.restart_tolerance(intensity: 10, period: 60)
        |> supervisor.add(
          supervision.worker(fn() { indexer.start(docs, every) }),
        )
        |> supervisor.add(
          supervision.worker(fn() { page.start(listener, docs) }),
        )
      case supervisor.start(tree) {
        Ok(_) -> {
          ffi.notify("READY")
          process.sleep_forever()
        }
        Error(_) -> ffi.log("helpview: the supervisor did not start")
      }
    }
  }
}
```

`OneForOne` restarts only the actor that ended. If the indexer crashes, the page continues to answer. More than ten restarts in a minute end the supervisor, and the program with it, and the manager then starts the whole program again after its back-off.

`ffi.setup()` creates a named ETS table, `helpview_meta`, owned by this first process, which sleeps for as long as the program runs. The table records which index is current, so that this survives an indexer that crashes. `setup` also opens the line to the manager on the descriptor in `SERVICE_NOTIFY`, as an Erlang port that any process may write to.

## The indexer

The indexer is an actor with one message, `Check`. It sends itself the first one as it starts, and after each check it asks for the next one, a minute later. This is its handler, without the lines that time the build for the log:

```gleam
fn handle(s: State, message: Message) -> actor.Next(State, Message) {
  case message {
    Check -> {
      let sig = ffi.signature(s.docs)
      let s = case sig == s.last {
        True -> s
        False -> {
          ffi.notify("STATUS=index being built")
          let #(pages, words) = ffi.build(s.docs)
          let line = int.to_string(pages) <> " pages, "
            <> int.to_string(words) <> " words indexed"
          ffi.notify("STATUS=" <> line)
          State(..s, last: sig)
        }
      }
      process.send_after(s.me, s.every, Check)
      actor.continue(s)
    }
  }
}
```

`ffi.signature` lists every page of the two folders with its size and the time it was changed, and returns a hash of the list. When a page is changed, added or removed, the hash changes, and the index is rebuilt. This needs no notification from the filing system, only a check of the folders every minute, which reads no page. The `STATUS=` lines appear beside the service in `!Services` and in `*Services`.

## The index in ETS

`build` creates two new ETS tables and fills them one page at a time:

| Table | Kind | Each entry |
|---|---|---|
| pages | `set` | `{Id, Url, Title, Book, Text, Heads}`: the page's address, title and book, its text without tags, and its headings, each with the byte of `Text` where it starts and its `id` |
| words | `ordered_set` | `{{Word, Id}, Count}`: how often a word is in a page, a word of its title counting ten times |

The text of a page is the part inside its `<main>` element, with its scripts, styles, pictures and comments omitted and its tags removed. A tag that starts a block, such as `<p>` or `<li>`, leaves a space, so that the words on each side of it stay apart. Character references such as `&amp;` are converted back into characters. A word is a run of letters and digits, in lower case.

The title and the book come from the page's `<title>`, which the manuals' builder writes as `Title - Book Help`.

The new tables are built while the old ones still answer searches. Only when the new index is complete does `build` record it in `helpview_meta` as the current one, and it then deletes the old tables. A search that was reading the old tables at that moment receives an error from ETS, and tries once more on the new ones. The page shows "The index is being made again" while this happens, and "The index is being built" before the first index is ready.

The tables belong to the indexer's process. If it crashes, they are deleted with it, the supervisor restarts it, and it builds a new index from the start.

## The page and the folders

The page's actor owns the socket's loop. For each connection, the Erlang part starts a separate process, reads the request, and calls `route`, a Gleam function, with the method, the path and the query. `route` answers with a `Reply`, which is a page it made, a file of the manuals to send unchanged, or a redirection to a folder's address with its `/`.

```gleam
pub fn route(docs: String, _method: String, path: String, query: String) -> Reply {
  case uri.percent_decode(path) {
    Error(_) -> Page(400, refused(path))
    Ok(decoded) ->
      case string.split(decoded, "/") {
        ["", ""] -> Page(200, front(ffi.status(), ffi.shelf(docs)))
        ["", "search"] -> search(docs, query)
        [_, ..names] ->
          manual(docs, path, decoded, list.filter(names, fn(n) { n != "" }))
        [] -> Page(400, refused(path))
      }
  }
}
```

Only the two folders are served, and nothing outside them. The path is checked after it is decoded, so that `%2e%2e` is the same as `..`:

- A name that starts with a dot is refused with 403. That covers `..` and `.`, and hidden files.
- The first name must be `ROSLINLANG` or `ROSLINSPEC`.
- `ffi.find` follows the path one name at a time with `file:read_link_info`, which does not follow links, and refuses the path if any name on the way is a link.

The specification is looked for in two places. If `ROSLINSPEC.site` contains an `index.html`, as in ROSLIN's sources, that folder is the site, and its pages are at `/ROSLINSPEC/site/...`. Otherwise `ROSLINSPEC` itself is the site, as on a machine, and its pages are at `/ROSLINSPEC/...`. The Erlang function `spec_root` makes this choice, for the shelf and for the index. Serving needs no choice, because an address is the file's path under `Home.Documents` in either case.

A folder's address is answered with its `index.html`. Only `GET` and `HEAD` are answered, and anything else receives 405.

## Searching

`search` takes the query's `q`, splits it into words with the same function the index uses, and asks the Erlang part for the pages that contain every one of them:

```gleam
let terms = ffi.words(q) |> list.unique |> list.take(most_terms)
case terms {
  [] -> Page(200, front(ffi.status(), ffi.shelf(docs)))
  _ -> {
    let #(total, hits) = ffi.search(terms, most)
    Page(200, results(q, ffi.status(), total, hits))
  }
}
```

Because the words table is an `ordered_set` keyed by `{Word, Id}`, the words that start with a term are stored together, in order. The Erlang part starts at `{Term, -1}`, which comes just before the first entry for the term, and walks on with `ets:next` until it reaches a word that does not start with it:

```erlang
postings(W, T) -> postings(W, T, byte_size(T), ets:next(W, {T, -1}), #{}).

postings(_, _, _, '$end_of_table', M) -> M;
postings(W, T, Sz, {Word, Id} = K, M) ->
    case Word of
        T -> postings(W, T, Sz, ets:next(W, K), add(Id, 3 * ets:lookup_element(W, K, 2), M));
        <<T:Sz/binary, _/binary>> when Sz > 1 ->
            postings(W, T, Sz, ets:next(W, K), add(Id, ets:lookup_element(W, K, 2), M));
        _ -> M
    end.
```

A word that is the term counts three times, and one that only starts with it counts once. A term of one letter or digit is matched whole only. The pages kept are those found for every term. Each is scored by adding, for each term, one plus the logarithm of its count, times the logarithm of one plus the number of pages over the number that contain the term, so that a rare word weighs more than a common one. The best fifty are shown.

The excerpt is taken around the first place in the page of its rarest term, about seventy bytes before it and 170 after, cut at spaces so that no word is broken. Every term is marked in it with `<mark>`. The link leads to the `id` of the last heading before that place. The Erlang part returns the excerpt as a list of pieces, `Plain(text)` and `Marked(text)`, and the Gleam part writes the HTML, escaping every piece.

## Trying it by hand

When it is run by hand, it has no `SERVICE_HOME`, so it reads the folder that `HELPVIEW_DOCS` names, or `Documents` in the current directory, and it opens port 8084 on 127.0.0.1 itself. `HELPVIEW_EVERY_SECONDS` sets the time between its checks of the manuals, which is 60 seconds when it is not set. Its log shows what it found:

```
helpview: the manuals in /home/Documents, looked at every 60 s
helpview: 734 pages, 20457 words indexed in 4602 ms
helpview: search "supervisor restart": 19 pages
```

The box test `svc-helpview` runs it under the test's own manager, with the manuals in a separate Home, and checks the front page, a page and a stylesheet served byte for byte, searches of the programming manual and of K21, the refusals, a page added and found, and the program killed and started again. [Testing a service](07-testing-a-service.md) describes how to do the same by hand.

## See also

- [The description](02-the-description.md)
- [Ports and the firewall](04-ports-and-the-firewall.md)
- [A service in each language](06-a-service-in-each-language.md)
- [Supervisors](../beam/05-supervisors.md)
- [State and storage](../beam/07-state-and-storage.md)
