# CLI

Novellum is a command-line note system because opening a full GUI just to jot
down a theorem fragment, one citation, and a short research-log sentence felt
like overkill.

This whole repo came from a very specific mood:

You are in the middle of reading something technical. You want normal LaTeX
files. You want links, but not a database-shaped application stack. You want a
daily log, but not a life-optimization dashboard.

So the answer, naturally, was to build a CLI.

Sensibly.

## How The CLI Thinks

Novellum does not treat notes as opaque blobs in an app sandbox. It assumes:

* notes are plain `.tex` files
* metadata lives in a comment block
* internal links are explicit `\nvlink{...}` commands
* the filesystem is still the source of truth

The CLI is mostly there to save you from repetitive maintenance and to give the
workspace a useful graph-shaped brain.

## Machine-Readable Output

Novellum now supports a global `--json` flag for a first set of read/query
commands. This is primarily for editor integrations, shell pipelines, and
future tooling that should not scrape human-oriented table output.

Currently supported:

* `list`
* `search`
* `show`
* `links`
* `backlinks`
* `broken`
* `select`

Example:

```sh
novellum --json list
novellum --json show spectral-gap --no-interactive
novellum --json broken
```

In JSON mode, command failures return a structured error object on stdout and a
nonzero exit code.

## Core Workflow

The usual rhythm is:

1. `novellum init` once.
2. `novellum new` whenever a new idea deserves a real file.
   `rename` is now available for controlled note-ID changes, including optional inbound link rewrites.
   `move` can shift a note into another type directory without manual edits.
   `delete` removes a note with explicit confirmation.
   `retag`, `tag`, and `alias` now cover the remaining metadata edits.
3. `novellum today` when you want the daily logbook loop.
4. `novellum links`, `backlinks`, `broken`, and `search` when the notebook stops fitting in your head.
   `graph` exports the resolved network as Mermaid when you want a broader view.
5. `novellum stitch`, `compile`, and `open` when the loose scraps need to become an actual draft.
   `stitch` can work from explicit references, category flags like `--concepts`, or `--all`.
   Use `preview` to pick notes and open a live PDF in one step.
   `watch` can also rebuild the workspace root.

## Interactive Selection

Several commands support interactive note picking when you omit a note
reference. If `fzf` is installed, Novellum will use it. If not, it falls back
to non-interactive behavior and tells you what went wrong.

Commands that can prompt this way include:

* `show`
* `edit`
* `rename`
* `move`
* `delete`
* `retag`
* `tag`
* `alias`
* `links`
* `backlinks`
* `stitch`
* `select`

## Per-Command Reference

The command surface is now split into one page per command so it reads more
like an API manual and less like one very long reference page.

Start wherever you need:

* [init](init.md)
* [new](new.md)
* [rename](rename.md)
* [move](move.md)
* [delete](delete.md)
* [retag](retag.md)
* [tag](tag.md)
* [alias](alias.md)
* [list](list.md)
* [show](show.md)
* [edit](edit.md)
* [links](links.md)
* [backlinks](backlinks.md)
* [broken](broken.md)
* [search](search.md)
* [graph](graph.md)
* [stitch](stitch.md)
* [compile](compile.md)
* [open](open.md)
* [watch](watch.md)
* [preview](preview.md)
* [select](select.md)
* [log new](log-new.md)
* [today](today.md)
