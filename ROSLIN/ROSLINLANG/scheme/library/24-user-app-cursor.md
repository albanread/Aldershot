# Cursors

The `user-app-cursor` module keeps a table of rows and a current row, with the browse, edit and insert states of a database form. It is MacScheme's library, shipped in the Scheme tree. Load it with `(load-module 'user-app-cursor)`.

A row is an association list, such as `((id . 1) (name . "Ada"))`. Rows are found by their `id` column. A cursor moves through the rows, edits a copy of the current row, and posts the copy back.

```mermaid
stateDiagram-v2
    [*] --> browse
    browse --> edit : begin-edit or set
    browse --> insert : begin-insert
    edit --> browse : post or cancel or move
    insert --> browse : post or cancel or move
```

The data procedures work independently. The procedures that build window nodes, such as [`user-app-cursor-input`](#user-app-cursor-input), call MacScheme's user-app library, which is not part of `!Scheme`. A program that needs them must define `user-app-input` and the others itself, and set a patch procedure with [`user-app-cursor-set-patch-fn!`](#user-app-cursor-set-patch-fn) that applies the cursor's updates, for example with [`decl-set`](../riscos/04-declaritive-windows.md#decl-set). Moving the cursor calls the patch procedure only when nodes are bound, so a cursor without bound nodes needs neither.

## Making a cursor

### `make-user-app-cursor`

```scheme
(make-user-app-cursor key value ...)
```

`make-user-app-cursor` creates a cursor, which is an object that holds a table of rows, each an association list, and a current row, with the browse, edit and insert states of a database form. The keys and values that follow set its options.

| Operand | Meaning |
|---|---|
| `'id` | the cursor's name, used to make node ids; default `""` |
| `'columns` | the list of column names, used for a new blank row; default `()` |
| `'rows` | the starting rows; default `()` |
| `'page-size` | the number of rows a page move covers; default 25 |
| `'load-page` | a procedure kept for loading more rows; default `#f` |
| `'version-column` | the column that holds a row's version; default `#f` |
| `'validators` | an association list from columns to predicates that values must pass; default `()` |

Returns a cursor.

```scheme
(load-module 'user-app-cursor)
(define c (make-user-app-cursor 'id "people" 'columns '(id name)
           'rows '(((id . 1) (name . "Ada")) ((id . 2) (name . "Alan")))))
(user-app-cursor-ref c 'name)        ; => "Ada"
(user-app-cursor-next! c)            ; => #t
(user-app-cursor-ref c 'name)        ; => "Alan"
```

See also: [`user-app-cursor-ref`](#user-app-cursor-ref), [`user-app-cursor-next!`](#user-app-cursor-next), [`user-app-cursor-set!`](#user-app-cursor-set).

### `cursor?`

```scheme
(cursor? obj)
```

`cursor?` returns `#t` when `obj` has the shape of a cursor, which is a vector of 15 slots. A cursor is stored as a plain vector.

Returns `#t` or `#f`.

```scheme
(cursor? c)                          ; => #t
```

See also: [`make-user-app-cursor`](#make-user-app-cursor).

## Reading

### `user-app-cursor-current`

```scheme
(user-app-cursor-current cursor)
```

`user-app-cursor-current` returns the row the cursor is on. This is the current row in the browse state, and the row being edited in the edit or insert state.

Returns an association list.

```scheme
(user-app-cursor-current c)          ; => ((id . 2) (name . "Alan"))
```

See also: [`user-app-cursor-ref`](#user-app-cursor-ref).

### `user-app-cursor-ref`

```scheme
(user-app-cursor-ref cursor column)
```

`user-app-cursor-ref` returns the value of `column`, a symbol or string, in the current row, or `""` when it has none. Keys match whether they are symbols or strings.

Returns the value, or `""`.

```scheme
(user-app-cursor-ref c "name")       ; => "Alan"
```

See also: [`user-app-cursor-current`](#user-app-cursor-current).

### `user-app-cursor-index`

```scheme
(user-app-cursor-index cursor)
```

`user-app-cursor-index` returns the index of the current row, from 0.

Returns an exact integer.

```scheme
(user-app-cursor-index c)            ; => 1
```

See also: [`user-app-cursor-count`](#user-app-cursor-count).

### `user-app-cursor-count`

```scheme
(user-app-cursor-count cursor)
```

`user-app-cursor-count` returns the number of rows.

Returns an exact integer.

```scheme
(user-app-cursor-count c)            ; => 2
```

See also: [`user-app-cursor-index`](#user-app-cursor-index).

### `user-app-cursor-state`

```scheme
(user-app-cursor-state cursor)
```

`user-app-cursor-state` returns the cursor's state: `browse`, `edit` or `insert`.

Returns a symbol.

```scheme
(user-app-cursor-state c)            ; => browse
```

See also: [`user-app-cursor-begin-edit!`](#user-app-cursor-begin-edit).

### `user-app-cursor-dirty?`

```scheme
(user-app-cursor-dirty? cursor)
```

`user-app-cursor-dirty?` returns `#t` when the row being edited has changes not yet posted.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-dirty? c)           ; => #f
```

See also: [`user-app-cursor-set!`](#user-app-cursor-set), [`user-app-cursor-post!`](#user-app-cursor-post).

### `user-app-cursor-version`

```scheme
(user-app-cursor-version cursor)
```

`user-app-cursor-version` returns the value of the version column in the current row, or `""` when no version column was given.

Returns the value, or `""`.

```scheme
(user-app-cursor-version c)          ; => ""
```

See also: [`make-user-app-cursor`](#make-user-app-cursor).

### `user-app-cursor-valid?`

```scheme
(user-app-cursor-valid? cursor)
```

`user-app-cursor-valid?` returns `#t` in the browse state, and otherwise `#t` only when every validator accepts its column's value in the row being edited.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-valid? c)           ; => #t
```

See also: [`make-user-app-cursor`](#make-user-app-cursor), [`user-app-cursor-set!`](#user-app-cursor-set).

### `user-app-cursor-at-first?`

```scheme
(user-app-cursor-at-first? cursor)
```

`user-app-cursor-at-first?` returns `#t` when the cursor is on the first row, or there are no rows.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-at-first? c)
```

See also: [`user-app-cursor-at-last?`](#user-app-cursor-at-last).

### `user-app-cursor-at-last?`

```scheme
(user-app-cursor-at-last? cursor)
```

`user-app-cursor-at-last?` returns `#t` when the cursor is on the last row, or there are no rows.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-at-last? c)
```

See also: [`user-app-cursor-at-first?`](#user-app-cursor-at-first).

## Moving

### `user-app-cursor-first!`

```scheme
(user-app-cursor-first! cursor)
```

`user-app-cursor-first!` moves to the first row. Every move leaves the edit or insert state, discarding unposted changes, and returns `#t` when the index changed, or `#f` when the cursor was already there.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-first! c)
```

See also: [`user-app-cursor-last!`](#user-app-cursor-last), [`user-app-cursor-next!`](#user-app-cursor-next).

### `user-app-cursor-last!`

```scheme
(user-app-cursor-last! cursor)
```

`user-app-cursor-last!` moves to the last row.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-last! c)
```

See also: [`user-app-cursor-first!`](#user-app-cursor-first).

### `user-app-cursor-next!`

```scheme
(user-app-cursor-next! cursor)
```

`user-app-cursor-next!` moves to the next row, staying on the last.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-next! c)
```

See also: [`user-app-cursor-prev!`](#user-app-cursor-prev).

### `user-app-cursor-prev!`

```scheme
(user-app-cursor-prev! cursor)
```

`user-app-cursor-prev!` moves to the previous row, staying on the first.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-prev! c)
```

See also: [`user-app-cursor-next!`](#user-app-cursor-next).

### `user-app-cursor-next-page!`

```scheme
(user-app-cursor-next-page! cursor)
```

`user-app-cursor-next-page!` moves forward by the page size, stopping at the last row.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-next-page! c)
```

See also: [`user-app-cursor-prev-page!`](#user-app-cursor-prev-page).

### `user-app-cursor-prev-page!`

```scheme
(user-app-cursor-prev-page! cursor)
```

`user-app-cursor-prev-page!` moves back by the page size, stopping at the first row.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-prev-page! c)
```

See also: [`user-app-cursor-next-page!`](#user-app-cursor-next-page).

### `user-app-cursor-move-to!`

```scheme
(user-app-cursor-move-to! cursor row-id)
```

`user-app-cursor-move-to!` moves to the row whose `id` column matches `row-id`, compared as text. It returns `#f` when there is no such row.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-move-to! c 1)
```

See also: [`user-app-cursor-index`](#user-app-cursor-index).

### `user-app-cursor-handle-nav!`

```scheme
(user-app-cursor-handle-nav! cursor event-name)
```

`user-app-cursor-handle-nav!` carries out a navigator event named by the string `event-name`: `nav-first`, `nav-prev`, `nav-next`, `nav-last`, `nav-prev-page`, `nav-next-page`, `nav-edit`, `nav-insert` or `nav-cancel`. It returns `#t` when it recognised the name.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-handle-nav! c "nav-next")   ; => #t
```

See also: [`user-app-cursor-navigator`](#user-app-cursor-navigator).

## Editing

### `user-app-cursor-begin-edit!`

```scheme
(user-app-cursor-begin-edit! cursor)
```

`user-app-cursor-begin-edit!` enters the edit state with a copy of the current row. It returns `#f` when the cursor is not browsing.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-begin-edit! c)
```

See also: [`user-app-cursor-set!`](#user-app-cursor-set), [`user-app-cursor-post!`](#user-app-cursor-post), [`user-app-cursor-cancel!`](#user-app-cursor-cancel).

### `user-app-cursor-begin-insert!`

```scheme
(user-app-cursor-begin-insert! cursor)
```

`user-app-cursor-begin-insert!` enters the insert state with a blank row, one empty string for each column.

Returns `#t`.

```scheme
(user-app-cursor-begin-insert! c)
```

See also: [`user-app-cursor-post!`](#user-app-cursor-post).

### `user-app-cursor-cancel!`

```scheme
(user-app-cursor-cancel! cursor)
```

`user-app-cursor-cancel!` leaves the edit or insert state and discards the changes. It returns `#f` when the cursor was browsing.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-cancel! c)
```

See also: [`user-app-cursor-begin-edit!`](#user-app-cursor-begin-edit).

### `user-app-cursor-set!`

```scheme
(user-app-cursor-set! cursor column value)
```

`user-app-cursor-set!` sets `column` to `value` in the row being edited, entering the edit state first when the cursor is browsing. It returns `#f`, and changes nothing, when the column's validator rejects the value.

Returns `#t` or `#f`.

```scheme
(user-app-cursor-set! c 'name "Grace")   ; => #t
(user-app-cursor-post! c)
```

See also: [`user-app-cursor-post!`](#user-app-cursor-post), [`user-app-cursor-valid?`](#user-app-cursor-valid).

### `user-app-cursor-post!`

```scheme
(user-app-cursor-post! cursor)
```

`user-app-cursor-post!` stores the row being edited. In the insert state the row is added at the end and becomes the current row, and in the edit state it replaces the current row. The cursor returns to browsing.

Returns an unspecified value, or `#f` when browsing.

```scheme
(user-app-cursor-post! c)
```

See also: [`user-app-cursor-set!`](#user-app-cursor-set).

### `user-app-cursor-delete-current!`

```scheme
(user-app-cursor-delete-current! cursor)
```

`user-app-cursor-delete-current!` removes the current row. The cursor stays at the same index, or moves to the new last row.

Returns an unspecified value.

```scheme
(user-app-cursor-delete-current! c)
```

See also: [`user-app-cursor-post!`](#user-app-cursor-post).

## Loading rows

### `user-app-cursor-load!`

```scheme
(user-app-cursor-load! cursor rows)
```

`user-app-cursor-load!` replaces the rows, moves to the first, and returns to browsing, without updating any bound window nodes.

Returns an unspecified value.

```scheme
(user-app-cursor-load! c '(((id . 9) (name . "Edsger"))))
```

See also: [`user-app-cursor-set-rows!`](#user-app-cursor-set-rows).

### `user-app-cursor-set-rows!`

```scheme
(user-app-cursor-set-rows! cursor rows)
```

`user-app-cursor-set-rows!` is like `user-app-cursor-load!`, and then updates the bound window nodes.

Returns an unspecified value.

```scheme
(user-app-cursor-set-rows! c new-rows)
```

See also: [`user-app-cursor-load!`](#user-app-cursor-load), [`user-app-cursor-set-patch-fn!`](#user-app-cursor-set-patch-fn).

### `user-app-cursor-reload!`

```scheme
(user-app-cursor-reload! cursor rows)
```

`user-app-cursor-reload!` is another name for `user-app-cursor-set-rows!`.

Returns an unspecified value.

```scheme
(user-app-cursor-reload! c new-rows)
```

See also: [`user-app-cursor-set-rows!`](#user-app-cursor-set-rows).

### `user-app-cursor-normalize-row`

```scheme
(user-app-cursor-normalize-row row)
```

`user-app-cursor-normalize-row` converts a row whose keys are strings or numbers into one whose keys are symbols, which JSON data needs before it is used as cursor rows.

Returns an association list.

```scheme
(user-app-cursor-normalize-row '(("id" . 1)))   ; => ((id . 1))
```

See also: [`user-app-cursor-normalize-rows`](#user-app-cursor-normalize-rows).

### `user-app-cursor-normalize-rows`

```scheme
(user-app-cursor-normalize-rows rows)
```

`user-app-cursor-normalize-rows` applies `user-app-cursor-normalize-row` to each row.

Returns a list.

```scheme
(user-app-cursor-normalize-rows (vector->list (json-read-string "[{\"id\":1}]")))   ; => (((id . 1)))
```

See also: [`user-app-cursor-normalize-row`](#user-app-cursor-normalize-row).

## Window nodes

### `user-app-cursor-set-patch-fn!`

```scheme
(user-app-cursor-set-patch-fn! procedure)
```

`user-app-cursor-set-patch-fn!` sets the procedure that receives the cursor's window updates. Each update is a vector of operations, each an association list such as `((op . "set-node-props") (id . "people-name") (props (value . "Ada")))`. Without it, the updates are passed to `user-app-patch!`, which belongs to MacScheme's user-app library and is not part of `!Scheme`. A program that binds a cursor to window nodes on ROSLIN sets a procedure here that applies the updates with `decl-set`.

Returns an unspecified value.

```scheme
(user-app-cursor-set-patch-fn!
  (lambda (ops)
    (vector-for-each
      (lambda (op) (let ([props (cdr (assq 'props op))])
                     (for-each (lambda (p) (decl-set w (cdr (assq 'id op)) (car p) (cdr p))) props)))
      ops)))
```

See also: [`decl-set`](../riscos/04-declaritive-windows.md#decl-set), [`user-app-cursor-input`](#user-app-cursor-input).

### `user-app-cursor-table`

```scheme
(user-app-cursor-table cursor key value ...)
```

`user-app-cursor-table` builds a table node for the cursor's rows with MacScheme's `user-app-table`, and binds the cursor's selection to it. The options are `'id`, `'label`, `'select-event` and `'columns`. `user-app-table` is not part of `!Scheme`, so the program must define it before calling this.

Returns a node.

```scheme
; needs user-app-table, which the program defines
```

See also: [`user-app-cursor-set-patch-fn!`](#user-app-cursor-set-patch-fn).

### `user-app-cursor-input`

```scheme
(user-app-cursor-input cursor column label event key value ...)
```

`user-app-cursor-input` builds a text input node for `column` with MacScheme's `user-app-input`, and binds it so that cursor moves update its value. The node's id is the cursor's id, a hyphen and the column, unless `'id` is given. `user-app-input` is not part of `!Scheme`.

Returns a node.

```scheme
; needs user-app-input, which the program defines
```

See also: [`user-app-cursor-textarea`](#user-app-cursor-textarea).

### `user-app-cursor-textarea`

```scheme
(user-app-cursor-textarea cursor column label event key value ...)
```

`user-app-cursor-textarea` is like `user-app-cursor-input`, for a text area made with `user-app-textarea`.

Returns a node.

```scheme
; needs user-app-textarea
```

See also: [`user-app-cursor-input`](#user-app-cursor-input).

### `user-app-cursor-select`

```scheme
(user-app-cursor-select cursor column label event options key value ...)
```

`user-app-cursor-select` is like `user-app-cursor-input`, for a choice list made with `user-app-select`.

Returns a node.

```scheme
; needs user-app-select
```

See also: [`user-app-cursor-input`](#user-app-cursor-input).

### `user-app-cursor-checkbox`

```scheme
(user-app-cursor-checkbox cursor column label event key value ...)
```

`user-app-cursor-checkbox` is like `user-app-cursor-input`, for a check box made with `user-app-checkbox`. A value of `#t` or the string `"true"` ticks it.

Returns a node.

```scheme
; needs user-app-checkbox
```

See also: [`user-app-cursor-input`](#user-app-cursor-input).

### `user-app-cursor-text`

```scheme
(user-app-cursor-text cursor procedure key value ...)
```

`user-app-cursor-text` builds a text node with `user-app-text`, whose text is `procedure` applied to the current row, and keeps it updated as the cursor moves.

Returns a node.

```scheme
; needs user-app-text
```

See also: [`user-app-cursor-input`](#user-app-cursor-input).

### `user-app-cursor-navigator`

```scheme
(user-app-cursor-navigator cursor key value ...)
```

`user-app-cursor-navigator` builds a row of navigation buttons with `user-app-button` and `user-app-node`, around a text that shows the position, such as `Row 2 of 5`. The `'events` option lists which buttons appear: `nav-first`, `nav-prev-page`, `nav-prev`, `nav-next`, `nav-next-page`, `nav-last`, `nav-edit`, `nav-insert`, `nav-save`, `nav-cancel` and `nav-delete`.

Returns a node.

```scheme
; needs user-app-button, user-app-text and user-app-node
```

See also: [`user-app-cursor-handle-nav!`](#user-app-cursor-handle-nav).

## Selections

### `make-cursor-selection`

```scheme
(make-cursor-selection cursor)
```

`make-cursor-selection` creates a selection, which is a set of row ids of a cursor's rows, for choosing several rows at once. It starts empty.

Returns a selection.

```scheme
(define sel (make-cursor-selection c))
(cursor-selection-add! sel 1)
(cursor-selection-count sel)         ; => 1
```

See also: [`cursor-selection-add!`](#cursor-selection-add), [`cursor-selection-rows`](#cursor-selection-rows).

### `cursor-selection?`

```scheme
(cursor-selection? obj)
```

`cursor-selection?` returns `#t` when `obj` has the shape of a selection, which is a vector of 2 slots.

Returns `#t` or `#f`.

```scheme
(cursor-selection? sel)              ; => #t
```

See also: [`make-cursor-selection`](#make-cursor-selection).

### `cursor-selection-add!`

```scheme
(cursor-selection-add! selection row-id)
```

`cursor-selection-add!` adds a row id to the selection, as text, unless it is already present.

Returns an unspecified value.

```scheme
(cursor-selection-add! sel 2)
```

See also: [`cursor-selection-remove!`](#cursor-selection-remove).

### `cursor-selection-remove!`

```scheme
(cursor-selection-remove! selection row-id)
```

`cursor-selection-remove!` removes a row id from the selection.

Returns an unspecified value.

```scheme
(cursor-selection-remove! sel 2)
```

See also: [`cursor-selection-add!`](#cursor-selection-add).

### `cursor-selection-toggle!`

```scheme
(cursor-selection-toggle! selection row-id)
```

`cursor-selection-toggle!` adds a row id when it is not selected, and removes it when it is.

Returns an unspecified value.

```scheme
(cursor-selection-toggle! sel 1)
```

See also: [`cursor-selection-contains?`](#cursor-selection-contains).

### `cursor-selection-clear!`

```scheme
(cursor-selection-clear! selection)
```

`cursor-selection-clear!` empties the selection.

Returns an unspecified value.

```scheme
(cursor-selection-clear! sel)
```

See also: [`cursor-selection-all!`](#cursor-selection-all).

### `cursor-selection-all!`

```scheme
(cursor-selection-all! selection)
```

`cursor-selection-all!` selects every row of the cursor.

Returns an unspecified value.

```scheme
(cursor-selection-all! sel)
```

See also: [`cursor-selection-clear!`](#cursor-selection-clear).

### `cursor-selection-contains?`

```scheme
(cursor-selection-contains? selection row-id)
```

`cursor-selection-contains?` returns `#t` when the row id is selected.

Returns `#t` or `#f`.

```scheme
(cursor-selection-contains? sel 1)
```

See also: [`cursor-selection-toggle!`](#cursor-selection-toggle).

### `cursor-selection-count`

```scheme
(cursor-selection-count selection)
```

`cursor-selection-count` returns the number of selected ids.

Returns an exact integer.

```scheme
(cursor-selection-count sel)
```

See also: [`cursor-selection-ids`](#cursor-selection-ids).

### `cursor-selection-ids`

```scheme
(cursor-selection-ids selection)
```

`cursor-selection-ids` returns the selected ids, as strings, most recently added first.

Returns a list of strings.

```scheme
(cursor-selection-ids sel)
```

See also: [`cursor-selection-rows`](#cursor-selection-rows).

### `cursor-selection-rows`

```scheme
(cursor-selection-rows selection)
```

`cursor-selection-rows` returns the cursor's rows whose ids are selected, in the cursor's order.

Returns a list.

```scheme
(cursor-selection-rows sel)
```

See also: [`cursor-selection-ids`](#cursor-selection-ids).

## Internal procedures and variables

#### `cursor-alist-ref`

```scheme
(cursor-alist-ref alist key)
(cursor-alist-ref alist key default)
```

`cursor-alist-ref` returns the value under `key` in an association list, trying the key as given and then as a symbol or string, or `default`, which is `""` when not given.

Returns the value, or the default.

```scheme
(cursor-alist-ref '((name . "Ada")) "name")   ; => "Ada"
```

See also: [`user-app-cursor-ref`](#user-app-cursor-ref).

#### `cursor-alist-set`

```scheme
(cursor-alist-set alist key value)
```

`cursor-alist-set` returns a new association list with `key` set to `value` at the front and any earlier entry for the key, as a symbol or string, removed.

Returns an association list.

```scheme
(cursor-alist-set '((a . 1) (b . 2)) 'a 9)   ; => ((a . 9) (b . 2))
```

See also: [`cursor-alist-ref`](#cursor-alist-ref).

#### `cursor-keys-equal?`

```scheme
(cursor-keys-equal? a b)
```

`cursor-keys-equal?` returns `#t` when two keys are `equal?`, or are a symbol and a string with the same name.

Returns `#t` or `#f`.

```scheme
(cursor-keys-equal? 'a "a")          ; => #t
```

See also: [`cursor-alist-set`](#cursor-alist-set).

#### `cursor-opt`

```scheme
(cursor-opt options key default)
```

`cursor-opt` returns the value after `key` in a list of alternating keys and values, or `default`.

Returns the value, or the default.

```scheme
(cursor-opt '(id "x" page-size 10) 'page-size 25)   ; => 10
```

See also: [`make-user-app-cursor`](#make-user-app-cursor).

#### `cursor-value->string`

```scheme
(cursor-value->string value)
```

`cursor-value->string` returns a field's text for a window node. This is the value itself for a string, a number in decimal, a boolean as `"true"` or `"false"`, and `""` for anything else.

Returns a string.

```scheme
(cursor-value->string #f)            ; => "false"
```

See also: [`cursor-id->string`](#cursor-id-string).

#### `cursor-id->string`

```scheme
(cursor-id->string value)
```

`cursor-id->string` returns a row id as text. This is the value itself for a string, a number without a fraction when it is whole, and `""` otherwise.

Returns a string.

```scheme
(cursor-id->string 3.0)              ; => "3"
```

See also: [`user-app-cursor-move-to!`](#user-app-cursor-move-to).

#### `cursor-SLOTS`

```scheme
cursor-SLOTS
```

`cursor-SLOTS` is a variable that holds the number of slots of a cursor's vector, 15. The variables `cursor-id-slot` (0), `cursor-columns-slot` (1), `cursor-rows-slot` (2), `cursor-index-slot` (3), `cursor-page-size-slot` (4), `cursor-state-slot` (5), `cursor-dirty-slot` (6), `cursor-edit-buf-slot` (7), `cursor-field-bnd-slot` (8), `cursor-table-id-slot` (9), `cursor-nav-id-slot` (10), `cursor-computed-bnd-slot` (11), `cursor-load-page-slot` (12), `cursor-version-col-slot` (13) and `cursor-validators-slot` (14) hold the slots' indexes.

```scheme
cursor-SLOTS                         ; => 15
```

See also: [`cursor-get`](#cursor-get).

#### `cursor-id-slot`

```scheme
cursor-id-slot
```

`cursor-id-slot` is a variable that holds 0, the index in a cursor's vector of the slot that holds the cursor's name.

```scheme
(cursor-get c cursor-id-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-columns-slot`

```scheme
cursor-columns-slot
```

`cursor-columns-slot` is a variable that holds 1, the index in a cursor's vector of the slot that holds the column names.

```scheme
(cursor-get c cursor-columns-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-rows-slot`

```scheme
cursor-rows-slot
```

`cursor-rows-slot` is a variable that holds 2, the index in a cursor's vector of the slot that holds the rows.

```scheme
(cursor-get c cursor-rows-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-index-slot`

```scheme
cursor-index-slot
```

`cursor-index-slot` is a variable that holds 3, the index in a cursor's vector of the slot that holds the current row's index.

```scheme
(cursor-get c cursor-index-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-page-size-slot`

```scheme
cursor-page-size-slot
```

`cursor-page-size-slot` is a variable that holds 4, the index in a cursor's vector of the slot that holds the page size.

```scheme
(cursor-get c cursor-page-size-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-state-slot`

```scheme
cursor-state-slot
```

`cursor-state-slot` is a variable that holds 5, the index in a cursor's vector of the slot that holds the state.

```scheme
(cursor-get c cursor-state-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-dirty-slot`

```scheme
cursor-dirty-slot
```

`cursor-dirty-slot` is a variable that holds 6, the index in a cursor's vector of the slot that holds whether there are unposted changes.

```scheme
(cursor-get c cursor-dirty-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-edit-buf-slot`

```scheme
cursor-edit-buf-slot
```

`cursor-edit-buf-slot` is a variable that holds 7, the index in a cursor's vector of the slot that holds the row being edited.

```scheme
(cursor-get c cursor-edit-buf-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-field-bnd-slot`

```scheme
cursor-field-bnd-slot
```

`cursor-field-bnd-slot` is a variable that holds 8, the index in a cursor's vector of the slot that holds the bindings of nodes to columns.

```scheme
(cursor-get c cursor-field-bnd-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-table-id-slot`

```scheme
cursor-table-id-slot
```

`cursor-table-id-slot` is a variable that holds 9, the index in a cursor's vector of the slot that holds the id of the bound table node.

```scheme
(cursor-get c cursor-table-id-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-nav-id-slot`

```scheme
cursor-nav-id-slot
```

`cursor-nav-id-slot` is a variable that holds 10, the index in a cursor's vector of the slot that holds the id of the navigator node.

```scheme
(cursor-get c cursor-nav-id-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-computed-bnd-slot`

```scheme
cursor-computed-bnd-slot
```

`cursor-computed-bnd-slot` is a variable that holds 11, the index in a cursor's vector of the slot that holds the bindings of nodes to computed text.

```scheme
(cursor-get c cursor-computed-bnd-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-load-page-slot`

```scheme
cursor-load-page-slot
```

`cursor-load-page-slot` is a variable that holds 12, the index in a cursor's vector of the slot that holds the page-loading procedure.

```scheme
(cursor-get c cursor-load-page-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-version-col-slot`

```scheme
cursor-version-col-slot
```

`cursor-version-col-slot` is a variable that holds 13, the index in a cursor's vector of the slot that holds the version column.

```scheme
(cursor-get c cursor-version-col-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-validators-slot`

```scheme
cursor-validators-slot
```

`cursor-validators-slot` is a variable that holds 14, the index in a cursor's vector of the slot that holds the validators.

```scheme
(cursor-get c cursor-validators-slot)
```

See also: [`cursor-get`](#cursor-get), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-get`

```scheme
(cursor-get cursor slot)
```

`cursor-get` returns slot `slot` of a cursor's vector.

Returns the slot's value.

```scheme
(cursor-get c cursor-state-slot)     ; => browse
```

See also: [`cursor-set!`](#cursor-set), [`cursor-SLOTS`](#cursor-slots).

#### `cursor-set!`

```scheme
(cursor-set! cursor slot value)
```

`cursor-set!` stores `value` in slot `slot` of a cursor's vector.

Returns an unspecified value.

```scheme
(cursor-set! c cursor-page-size-slot 10)
```

See also: [`cursor-get`](#cursor-get).

#### `cursor-id`

```scheme
(cursor-id cursor)
```

`cursor-id` and the other slot readers return one slot of a cursor: `cursor-id`, `cursor-columns`, `cursor-rows`, `cursor-current-index`, `cursor-page-size`, `cursor-state`, `cursor-dirty`, `cursor-edit-buffer`, `cursor-field-bindings`, `cursor-table-id`, `cursor-navigator-id`, `cursor-computed-bindings`, `cursor-load-page-fn`, `cursor-version-column` and `cursor-validators`. The slot writers `set-cursor-rows!`, `set-cursor-current-index!`, `set-cursor-state!`, `set-cursor-dirty!`, `set-cursor-edit-buffer!`, `set-cursor-field-bindings!`, `set-cursor-table-id!`, `set-cursor-navigator-id!` and `set-cursor-computed-bindings!` set one.

Returns the slot's value.

```scheme
(cursor-id c)                        ; => "people"
(length (cursor-rows c))
```

See also: [`cursor-get`](#cursor-get).

#### `cursor-columns`

```scheme
(cursor-columns cursor)
```

`cursor-columns` returns the column names of a cursor.

Returns the slot's value.

```scheme
(cursor-columns c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-rows`

```scheme
(cursor-rows cursor)
```

`cursor-rows` returns the rows of a cursor.

Returns the slot's value.

```scheme
(cursor-rows c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-current-index`

```scheme
(cursor-current-index cursor)
```

`cursor-current-index` returns the index of a cursor's current row.

Returns the slot's value.

```scheme
(cursor-current-index c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-page-size`

```scheme
(cursor-page-size cursor)
```

`cursor-page-size` returns the page size of a cursor.

Returns the slot's value.

```scheme
(cursor-page-size c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-state`

```scheme
(cursor-state cursor)
```

`cursor-state` returns the state of a cursor.

Returns the slot's value.

```scheme
(cursor-state c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-dirty`

```scheme
(cursor-dirty cursor)
```

`cursor-dirty` returns whether a cursor has unposted changes.

Returns the slot's value.

```scheme
(cursor-dirty c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-edit-buffer`

```scheme
(cursor-edit-buffer cursor)
```

`cursor-edit-buffer` returns the row of a cursor that is being edited.

Returns the slot's value.

```scheme
(cursor-edit-buffer c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-field-bindings`

```scheme
(cursor-field-bindings cursor)
```

`cursor-field-bindings` returns a cursor's bindings of nodes to columns.

Returns the slot's value.

```scheme
(cursor-field-bindings c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-table-id`

```scheme
(cursor-table-id cursor)
```

`cursor-table-id` returns the id of a cursor's bound table node.

Returns the slot's value.

```scheme
(cursor-table-id c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-navigator-id`

```scheme
(cursor-navigator-id cursor)
```

`cursor-navigator-id` returns the id of a cursor's navigator node.

Returns the slot's value.

```scheme
(cursor-navigator-id c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-computed-bindings`

```scheme
(cursor-computed-bindings cursor)
```

`cursor-computed-bindings` returns a cursor's bindings of nodes to computed text.

Returns the slot's value.

```scheme
(cursor-computed-bindings c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-load-page-fn`

```scheme
(cursor-load-page-fn cursor)
```

`cursor-load-page-fn` returns the page-loading procedure of a cursor.

Returns the slot's value.

```scheme
(cursor-load-page-fn c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-version-column`

```scheme
(cursor-version-column cursor)
```

`cursor-version-column` returns the version column of a cursor.

Returns the slot's value.

```scheme
(cursor-version-column c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `cursor-validators`

```scheme
(cursor-validators cursor)
```

`cursor-validators` returns the validators of a cursor.

Returns the slot's value.

```scheme
(cursor-validators c)
```

See also: [`cursor-id`](#cursor-id), [`cursor-get`](#cursor-get).

#### `set-cursor-rows!`

```scheme
(set-cursor-rows! cursor value)
```

`set-cursor-rows!` sets the rows of a cursor. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-rows! c (cursor-get c cursor-rows-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-current-index!`

```scheme
(set-cursor-current-index! cursor value)
```

`set-cursor-current-index!` sets the index of a cursor's current row. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-current-index! c (cursor-get c cursor-index-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-state!`

```scheme
(set-cursor-state! cursor value)
```

`set-cursor-state!` sets the state of a cursor. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-state! c (cursor-get c cursor-state-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-dirty!`

```scheme
(set-cursor-dirty! cursor value)
```

`set-cursor-dirty!` sets whether a cursor has unposted changes. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-dirty! c (cursor-get c cursor-dirty-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-edit-buffer!`

```scheme
(set-cursor-edit-buffer! cursor value)
```

`set-cursor-edit-buffer!` sets the row of a cursor that is being edited. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-edit-buffer! c (cursor-get c cursor-edit-buf-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-field-bindings!`

```scheme
(set-cursor-field-bindings! cursor value)
```

`set-cursor-field-bindings!` sets a cursor's bindings of nodes to columns. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-field-bindings! c (cursor-get c cursor-field-bnd-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-table-id!`

```scheme
(set-cursor-table-id! cursor value)
```

`set-cursor-table-id!` sets the id of a cursor's bound table node. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-table-id! c (cursor-get c cursor-table-id-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-navigator-id!`

```scheme
(set-cursor-navigator-id! cursor value)
```

`set-cursor-navigator-id!` sets the id of a cursor's navigator node. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-navigator-id! c (cursor-get c cursor-nav-id-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `set-cursor-computed-bindings!`

```scheme
(set-cursor-computed-bindings! cursor value)
```

`set-cursor-computed-bindings!` sets a cursor's bindings of nodes to computed text. It does not update bound window nodes.

Returns an unspecified value.

```scheme
(set-cursor-computed-bindings! c (cursor-get c cursor-computed-bnd-slot))
```

See also: [`cursor-id`](#cursor-id), [`cursor-set!`](#cursor-set).

#### `cursor-row-count`

```scheme
(cursor-row-count cursor)
```

`cursor-row-count` returns the number of rows, as `user-app-cursor-count` does.

Returns an exact integer.

```scheme
(cursor-row-count c)
```

See also: [`user-app-cursor-count`](#user-app-cursor-count).

#### `cursor-effective-row`

```scheme
(cursor-effective-row cursor)
```

`cursor-effective-row` returns the row in view, as `user-app-cursor-current` does.

Returns an association list.

```scheme
(cursor-effective-row c)
```

See also: [`user-app-cursor-current`](#user-app-cursor-current).

#### `cursor-index-by-id`

```scheme
(cursor-index-by-id cursor row-id)
```

`cursor-index-by-id` returns the index of the row whose id matches `row-id`, or -1.

Returns an exact integer.

```scheme
(cursor-index-by-id c 2)             ; => 1
```

See also: [`user-app-cursor-move-to!`](#user-app-cursor-move-to).

#### `cursor-clamp`

```scheme
(cursor-clamp cursor index)
```

`cursor-clamp` returns `index` limited to the range of the cursor's rows.

Returns an exact integer.

```scheme
(cursor-clamp c 99)                  ; => 1 with two rows
```

See also: [`cursor-move!`](#cursor-move).

#### `cursor-move!`

```scheme
(cursor-move! cursor index)
```

`cursor-move!` moves to the row at `index`, limited to the range of the rows, abandoning any edit and updating bound nodes. It returns `#t` when the index changed.

Returns `#t` or `#f`.

```scheme
(cursor-move! c 0)
```

See also: [`user-app-cursor-first!`](#user-app-cursor-first).

#### `cursor-node-id`

```scheme
(cursor-node-id cursor suffix)
```

`cursor-node-id` returns the cursor's id, a hyphen and `suffix`, which is the default id of a node bound to the cursor.

Returns a string.

```scheme
(cursor-node-id c "name")            ; => "people-name"
```

See also: [`user-app-cursor-input`](#user-app-cursor-input).

#### `cursor-col->string`

```scheme
(cursor-col->string column)
```

`cursor-col->string` returns a column name as a string.

Returns a string.

```scheme
(cursor-col->string 'name)           ; => "name"
```

See also: [`cursor-node-id`](#cursor-node-id).

#### `cursor-position-text`

```scheme
(cursor-position-text cursor)
```

`cursor-position-text` returns the navigator's position text: `New row` while inserting, `Editing N of M` while editing, `No rows` when empty, and `Row N of M` otherwise.

Returns a string.

```scheme
(cursor-position-text c)             ; => "Row 1 of 2"
```

See also: [`user-app-cursor-navigator`](#user-app-cursor-navigator).

#### `cursor-collect-patches`

```scheme
(cursor-collect-patches cursor)
```

`cursor-collect-patches` returns the list of window updates that bring the bound nodes into line with the row in view.

Returns a list.

```scheme
(cursor-collect-patches c)           ; => () when nothing is bound
```

See also: [`cursor-emit-patches!`](#cursor-emit-patches).

#### `cursor-emit-patches!`

```scheme
(cursor-emit-patches! cursor)
```

`cursor-emit-patches!` collects the updates and, when there are any, passes them as a vector to the patch procedure.

Returns an unspecified value.

```scheme
(cursor-emit-patches! c)
```

See also: [`user-app-cursor-set-patch-fn!`](#user-app-cursor-set-patch-fn).

#### `cursor-do-patch!`

```scheme
(cursor-do-patch! patch)
```

`cursor-do-patch!` passes a vector of updates to the procedure set with `user-app-cursor-set-patch-fn!`, or to `user-app-patch!` when none was set.

Returns the procedure's value.

```scheme
(cursor-do-patch! (vector))
```

Errors: With no patch procedure set, it raises `variable user-app-patch! is not bound`, because MacScheme's user-app library is not part of `!Scheme`.

See also: [`user-app-cursor-set-patch-fn!`](#user-app-cursor-set-patch-fn).

#### `cursor-patch-fn!`

```scheme
cursor-patch-fn!
```

`cursor-patch-fn!` is a variable that holds the procedure set with `user-app-cursor-set-patch-fn!`, or `#f`.

```scheme
cursor-patch-fn!                     ; => #f until one is set
```

See also: [`user-app-cursor-set-patch-fn!`](#user-app-cursor-set-patch-fn).

#### `cursor-set-node-props-op`

```scheme
(cursor-set-node-props-op node-id props)
```

`cursor-set-node-props-op` returns one update operation that sets the properties `props`, an association list, of the node `node-id`.

Returns an association list.

```scheme
(cursor-set-node-props-op "n" '((text . "x")))   ; => ((op . "set-node-props") (id . "n") (props (text . "x")))
```

See also: [`cursor-set-value-op`](#cursor-set-value-op).

#### `cursor-set-value-op`

```scheme
(cursor-set-value-op node-id value)
```

`cursor-set-value-op` returns an update that sets a node's `value`.

Returns an association list.

```scheme
(cursor-set-value-op "n" "Ada")
```

See also: [`cursor-set-node-props-op`](#cursor-set-node-props-op).

#### `cursor-set-checked-op`

```scheme
(cursor-set-checked-op node-id checked)
```

`cursor-set-checked-op` returns an update that sets a node's `checked`.

Returns an association list.

```scheme
(cursor-set-checked-op "n" #t)
```

See also: [`cursor-set-node-props-op`](#cursor-set-node-props-op).

#### `cursor-set-text-op`

```scheme
(cursor-set-text-op node-id text)
```

`cursor-set-text-op` returns an update that sets a node's `text`.

Returns an association list.

```scheme
(cursor-set-text-op "n" "Row 1 of 2")
```

See also: [`cursor-set-node-props-op`](#cursor-set-node-props-op).

#### `cursor-set-selected-id-op`

```scheme
(cursor-set-selected-id-op node-id row-id)
```

`cursor-set-selected-id-op` returns an update that sets a table node's `selectedId`.

Returns an association list.

```scheme
(cursor-set-selected-id-op "grid" "2")
```

See also: [`user-app-cursor-table`](#user-app-cursor-table).

#### `cursor-register-field!`

```scheme
(cursor-register-field! cursor node-id column type)
```

`cursor-register-field!` binds a node to a column, so that cursor moves update it. `type` is `input`, `textarea`, `select` or `checkbox`.

Returns an unspecified value.

```scheme
(cursor-register-field! c "people-name" 'name 'input)
```

See also: [`user-app-cursor-input`](#user-app-cursor-input).

#### `cursor-register-computed!`

```scheme
(cursor-register-computed! cursor node-id procedure)
```

`cursor-register-computed!` binds a node's text to `procedure` applied to the row in view.

Returns an unspecified value.

```scheme
(cursor-register-computed! c "people-title" (lambda (row) (cursor-alist-ref row 'name)))
```

See also: [`user-app-cursor-text`](#user-app-cursor-text).

#### `cursor-validator-for`

```scheme
(cursor-validator-for cursor column)
```

`cursor-validator-for` returns the validator for a column, matching it as a symbol or string, or `#f`.

Returns a procedure, or `#f`.

```scheme
(cursor-validator-for c 'name)       ; => #f
```

See also: [`make-user-app-cursor`](#make-user-app-cursor).

#### `cursor-sel-SLOTS`

```scheme
cursor-sel-SLOTS
```

`cursor-sel-SLOTS` is a variable that holds the number of slots of a selection's vector, 2. `cursor-sel-cur-slot` (0) holds the cursor and `cursor-sel-ids-slot` (1) the ids. `cursor-sel-cursor`, `cursor-sel-ids` and `cursor-sel-set-ids!` read and set them.

```scheme
(cursor-sel-cursor sel)
```

See also: [`make-cursor-selection`](#make-cursor-selection).

#### `cursor-sel-cur-slot`

```scheme
cursor-sel-cur-slot
```

`cursor-sel-cur-slot` is a variable that holds 0, the index of the slot of a selection that holds its cursor.

```scheme
cursor-sel-cur-slot
```

See also: [`make-cursor-selection`](#make-cursor-selection), [`cursor-sel-SLOTS`](#cursor-sel-slots).

#### `cursor-sel-ids-slot`

```scheme
cursor-sel-ids-slot
```

`cursor-sel-ids-slot` is a variable that holds 1, the index of the slot of a selection that holds its ids.

```scheme
cursor-sel-ids-slot
```

See also: [`make-cursor-selection`](#make-cursor-selection), [`cursor-sel-SLOTS`](#cursor-sel-slots).

#### `cursor-sel-cursor`

```scheme
(cursor-sel-cursor selection)
```

`cursor-sel-cursor` returns the cursor a selection belongs to.

Returns a cursor.

```scheme
(cursor-sel-cursor sel)
```

See also: [`make-cursor-selection`](#make-cursor-selection), [`cursor-sel-SLOTS`](#cursor-sel-slots).

#### `cursor-sel-ids`

```scheme
(cursor-sel-ids selection)
```

`cursor-sel-ids` returns the list of a selection's ids.

Returns a list of strings.

```scheme
(cursor-sel-ids sel)
```

See also: [`make-cursor-selection`](#make-cursor-selection), [`cursor-sel-SLOTS`](#cursor-sel-slots).

#### `cursor-sel-set-ids!`

```scheme
(cursor-sel-set-ids! selection ids)
```

`cursor-sel-set-ids!` replaces the list of a selection's ids.

Returns an unspecified value.

```scheme
(cursor-sel-set-ids! sel '("1"))
```

See also: [`make-cursor-selection`](#make-cursor-selection), [`cursor-sel-SLOTS`](#cursor-sel-slots).
