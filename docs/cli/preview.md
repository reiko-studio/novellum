# Live preview

Run `nv preview` from a notebook to pick notes, stitch them, compile the
draft, and open the PDF. The watcher rebuilds it as you save. Press Ctrl-C
to stop rebuilding.

With `fzf` installed, the inline picker searches IDs, titles, aliases, and
tags. Press Ctrl-P for an excerpt, Tab to select multiple notes, and Enter
to build the selection. You can also skip the picker:

```sh
nv preview spectral-gap
nv preview "Spectral Gap"
nv preview --last
```

An exact title match is case-insensitive and is tried after IDs and aliases.
Ambiguous references report the matching IDs. Use IDs or aliases in LaTeX
links. Each preview selection has its own output path under `build/`, where
Novellum also remembers the last selection for this notebook.

## Custom note types

Edit `.novellum/config.toml` and set `note_types` under `[workspace]`. The list
can replace the built-in categories entirely. Existing notes keep their
types until you move them with `nv move`. Pass an explicit `--type` on
`nv new` if your list omits the default `concept`.

```sh
nv new "Reading notes" --type reading-group
nv stitch --type reading-group
nv watch --type reading-group --open
```

Add `reading-group` to the configuration before running these examples.
Repeat `--type` to include more categories in a stitch or watch session.
