# novellum

<p align="center">
  <img src="docs/assets/logo.svg" alt="novellum logo" width="220">
</p>

![Static Badge](https://img.shields.io/badge/repo-novellum-blue?logo=github) ![Static Badge](https://img.shields.io/badge/status-dev-red?logo=github)

A CLI linked LaTeX note system for research logbooks.

> [!NOTE]
> This project is still early in development. The current workflow is already usable, but there is still a lot of room to improve and polish.
> If you have ideas, open an _issue_.

`novellum` is for people who want Obsidian-style linking and graph navigation, but do not want to leave normal LaTeX files behind.

Notes are just `.tex` fragments. Metadata lives in a LaTeX comment block. Links use `\nvlink{...}`. Bibliography stays in a shared `references.bib`. The workspace has a normal `tex/workspace.tex` root so editor tooling like VimTeX can still behave like it is inside a regular LaTeX project.

This repo came from a very particular irritation.

I wanted a notebook for theorem scraps, proof fragments, reading notes, and lab
log entries. I wanted linking and graph navigation. I also wanted normal TeX
files, normal shell tools, normal editor integration, and had approximately zero
interest in migrating my research notes into an app that would like to become
my entire lifestyle.

So the project became:

* local first, because I can't afford to pay Google Drive.
* LaTeX native, i.e. no funny parsing tricks that could make the LaTeX compiler angry.
* graph aware, i.e. fancy words that Obsidian people like to use
* CLI driven, for pedantic terminal users like me
* mildly theatrical, because apparently I cannot resist putting a little lore into my tooling

It also exists because my patience for opening a heavy note app just to write three lines of operator theory and one cursed bibliography entry is, technically speaking, not infinite.

> [!NOTE]
> The name _novellum_.
> I am obsessed with VTubers, and I put references everythwere I can. It is a mashup of [Shiori Novella](https://www.youtube.com/@ShioriNovella) and a __vellum__.

## Features

* Linked LaTeX notes with metadata stored in comment blocks
* Canonical IDs plus alias-based note resolution
* Search across IDs, titles, tags, aliases, and body text
* Machine-readable JSON output for editor and tooling integrations
* Backlinks and broken-link diagnostics
* Mermaid graph export for the note network
* Research log workflow with dated `log` notes and a `today` command
* Stitched LaTeX output for selected notes or the whole workspace
* Clickable internal note links inside stitched compiled documents
* Workspace root configured for `natbib` and BibTeX instead of `biblatex`/`biber`
* PDF opening through a configurable viewer command
* Default interactive note selection via `fzf`

## Installation

From the project root, build and install with an rpy version that includes
`rpy build`:

```sh
rpy build --wheel
rpy tool install ./dist/novellum-0.1.0-py3-none-any.whl
nv preview --help
```

Use the wheel filename printed by the build if the version differs. If the
selected Python is missing the build frontend, install it with `rpy pip install build`.
The tool install exposes both `nv` and `novellum`.

You can also install directly with pip:

```sh
pip install .
```

You will probably also want:

1. a LaTeX toolchain with `latexmk`
2. BibTeX
3. an editor configured through `$EDITOR`
4. `fzf` if you want the default interactive selection flow

## Quickstart

See the [10-minute guide](https://leogabac.github.io/novellum/getting-started/10-minute-guide/)

## Usage

There are a few main workflows.

### Basic note workflow

Create notes:

```sh
novellum new "Heat Kernel Experiment" --type experiment --alias hk
novellum new "Operator Semigroup" --type concept
novellum rename operator-semigroup operator-semigroup-notes
novellum rename operator-semigroup-notes osg-notes --no-rewrite-links
novellum move heat-kernel-experiment paper
novellum delete heat-kernel-experiment --yes
novellum retag operator-semigroup-notes --tag analysis --tag semigroup
novellum tag add operator-semigroup-notes operator-theory
novellum alias add operator-semigroup-notes osg
novellum rename
```

Inspect them:

```sh
novellum list
novellum ls
novellum show
novellum edit
novellum show hk --no-interactive
novellum edit operator-semigroup --no-interactive
novellum --json list
novellum --json search semigroup
novellum --json show hk --no-interactive
```

### Graph workflow

Find outgoing links, backlinks, and diagnostics:

```sh
novellum links
novellum backlinks
novellum broken
novellum graph --output build/graph.mmd
novellum graph --render svg
```

The plain `graph` command writes Mermaid text to stdout. File export and render
paths print status lines instead.

### Logbook workflow

Create an explicit dated log:

```sh
novellum log new --date 2026-04-03
```

Or just open today's:

```sh
EDITOR="nvim" novellum today
```

### Document workflow

Stitch specific notes:

```sh
novellum stitch spectral-gap lemma-poincare --title "Analysis Draft"
novellum stitch --concepts --proofs --title "Theory Notes"
novellum stitch beta --concepts
novellum stitch --title "Choose Notes Interactively"
```

Stitch everything:

```sh
novellum stitch --all --title "Notebook Draft"
```

Add stitched-only LaTeX packages or macros in `tex/stitched-preamble.tex`:

```tex
\usepackage{physics}
```

Compile either the workspace root or the stitched output:

```sh
novellum compile
novellum compile stitched
novellum compile build/drafts/custom.tex
```

Compile status is emitted through `sysentropy`, so successful runs show
logger-style progress messages before and after `latexmk`.

If you want live rebuilds while editing, watch either a stitched draft or the
workspace root:

```sh
novellum watch spectral-gap lemma-poincare
novellum watch --concepts --proofs --open
novellum watch --workspace
```

For a live PDF of a particular note, use `nv preview`. Type an ID, title,
alias, or tag to narrow the inline picker, press Ctrl-P for an excerpt, and
press Enter to build and open the PDF. Tab selects multiple notes. You can
also run `nv preview "Spectral Gap"` to skip the picker or
`nv preview --last` to reopen the last selection in this notebook.
Preview outputs and selection history live in `build/`. Ctrl-C stops
live rebuilding.

Configure categories in `.novellum/config.toml` under
`[workspace].note_types`, for example
`note_types = ["concept", "proof", "reading-group"]`. Use the same name
with `nv new "Reading notes" --type reading-group`,
`nv stitch --type reading-group`, or `nv watch --type reading-group --open`.
Repeat `--type` to include several categories. Existing note IDs and
aliases take precedence over exact, case-insensitive title matches in
commands that look up notes. In LaTeX, keep using IDs or aliases in
`\nvlink{...}`.

Open the resulting PDFs:

```sh
novellum open
novellum open stitched
novellum open workspace
NOVELLUM_PDF_VIEWER="zathura" novellum open stitched
```

## Current Commands

See the [CLI documentation](https://leogabac.github.io/novellum/cli/).

## Documentation

See the published [documentation site](https://leogabac.github.io/novellum/).

## Roadmap

The project is usable enough now ...

The fuller roadmap lives in [docs/roadmap.md](docs/roadmap.md).
