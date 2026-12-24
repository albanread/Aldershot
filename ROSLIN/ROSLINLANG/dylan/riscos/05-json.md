# JSON

The library `json` reads JSON, a way of writing data as text that many programs and services use.

### parse-json

`parse-json(TEXT)` returns the contents of the text:

| JSON | Dylan |
|---|---|
| an object | a table, with strings for keys |
| an array | a stretchy vector |
| a string | a string |
| a number | an integer, or a float if it has a point or an exponent |
| `true`, `false`, `null` | `#t`, `#f`, `#f` |

Text that is not JSON causes a `<json-error>`, which reports the position.

### json-get

`json-get(OBJECT, KEY, default: #f)` returns a member of an object, or the default.

```dylan window
Module: weather

define library weather
  use dylan;
  use json;
end library;

define constant $text = "{\"place\":\"Ely\",\"days\":[{\"high\":9},{\"high\":7.5}]}";

define function main () => ()
  let w = parse-json($text);
  format-out("%s\n", json-get(w, "place"));
  for (day in json-get(w, "days"))
    format-out("%=\n", json-get(day, "high"));
  end for;
  block ()
    parse-json("{oops}");
  exception (e :: <json-error>)
    format-out("%s\n", condition-to-string(e));
  end block;
end function main;
```

```text
Ely
9
7.5
```

`json-string-of`, `json-integer-of` and `json-list-of` take an object and a key, and return "", 0 or an empty sequence if there is no such member of that kind.

## Writing JSON

There is no function that writes a whole object. `json-string(S)`, in the library `declaritive`, writes a string with its quotes, and `format-to-string` and `join` do the rest.
