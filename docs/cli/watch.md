# `watch`

`novellum watch` keeps an eye on the workspace and reruns the document build
loop when relevant files change.

The default mode is stitched-document watching:

```sh
novellum watch spectral-gap lemma-poincare
novellum watch --concepts --proofs --title "Theory Draft"
novellum watch --all --open
```

In this mode, Novellum:

1. stitches the requested notes into a `.tex` document
2. compiles that document with `latexmk`
3. polls the workspace for note, bibliography, config, and TeX helper changes
4. repeats the stitch-and-compile cycle whenever something changes

If you omit note references and category flags, `watch` uses the same
interactive note selection flow as `stitch`, but only once at startup.

## Workspace Mode

If you want to watch and recompile the normal workspace root instead of a
stitched draft:

```sh
novellum watch --workspace
novellum watch --workspace --open
```

That mode skips stitching and recompiles `tex/workspace.tex` directly.

## Useful Flags

```sh
novellum watch alpha beta --interval 0.5 --debounce 0.2
novellum watch --concepts --output build/drafts/theory.tex
novellum watch --workspace --open
```

Available options:

* `--all` to watch a stitched document containing every note
* category flags like `--concepts` or `--proofs` to stitch whole note groups
* `--title` to set the stitched document title
* `--output` to write the stitched `.tex` somewhere other than `build/stitched.tex`
* `--open` to open the compiled PDF after the first successful build
* `--interval` to control polling frequency in seconds
* `--debounce` to wait briefly after a detected change before rebuilding
* `--workspace` to watch the workspace root document instead of stitched output

Stop the watcher with `Ctrl-C`.
