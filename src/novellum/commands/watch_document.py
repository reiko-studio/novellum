"""Implementation of the ``novellum watch`` command."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import time

from novellum.commands.compile_document import compile_command
from novellum.commands.open_document import open_command
from novellum.commands.stitch_notes import stitch_command
from novellum.index import find_note, load_index
from novellum.logging import get_cli_logger
from novellum.selection import select_note_references
from novellum.storage import find_workspace, get_note_types


WATCHABLE_SUFFIXES = {".tex", ".sty", ".bib", ".toml"}


@dataclass(slots=True)
class WatchSnapshot:
    """Filesystem snapshot used to detect relevant workspace changes."""

    entries: dict[Path, int]


def watch_command(
    references: list[str],
    stitch_all: bool = False,
    note_types: list[str] | None = None,
    interactive: bool = True,
    title: str = "Novellum Stitch",
    output_path: Path | None = None,
    watch_workspace: bool = False,
    open_pdf: bool = False,
    interval: float = 1.0,
    debounce: float = 0.25,
    cwd: Path = Path("."),
    *,
    preview: bool = False,
    preview_last: bool = False,
) -> int:
    """Watch the workspace and rebuild document outputs on relevant changes."""

    if interval <= 0:
        raise ValueError("--interval must be greater than zero.")
    if debounce < 0:
        raise ValueError("--debounce cannot be negative.")

    logger = get_cli_logger("novellum.watch")
    workspace = find_workspace(cwd)
    if preview:
        index = load_index(workspace)
        history = workspace.build_dir / "last-preview.json"
        if preview_last:
            if not history.exists():
                raise ValueError("No previous preview in this workspace.")
            references = json.loads(history.read_text(encoding="utf-8"))
            if not isinstance(references, list) or not all(isinstance(ref, str) for ref in references):
                raise ValueError("Invalid last preview selection.")
        elif not references:
            selected = select_note_references(index)
            if selected is None:
                raise RuntimeError("Interactive preview requires fzf.")
            references = selected
        if not references:
            return 0
        references = list(dict.fromkeys(find_note(index, ref).metadata.id for ref in references))
        selection = json.dumps(references)
        key = sha256(selection.encode()).hexdigest()[:20]
        output_path = workspace.build_dir / f"preview-{key}.tex"
        workspace.build_dir.mkdir(parents=True, exist_ok=True)
        history.write_text(selection + "\n", encoding="utf-8")
        interactive = False
    resolved_output = _resolve_output_path(workspace.root, output_path)
    plan = _resolve_watch_plan(
        workspace=workspace,
        references=references,
        stitch_all=stitch_all,
        note_types=note_types or [],
        interactive=interactive,
        title=title,
        output_path=resolved_output,
        watch_workspace=watch_workspace,
    )

    logger.info("Watching %s", _describe_plan(plan, workspace.root))
    snapshot = collect_watch_snapshot(workspace)
    opened_pdf = False

    try:
        opened_pdf = _build_for_watch_plan(plan, open_pdf=open_pdf, opened_pdf=opened_pdf)
        while True:
            time.sleep(interval)
            current = collect_watch_snapshot(workspace)
            changed_paths = diff_watch_snapshots(snapshot, current)
            if not changed_paths:
                continue

            logger.info("Detected changes in %s", _format_changed_paths(changed_paths, workspace.root))
            if debounce > 0:
                time.sleep(debounce)
                current = collect_watch_snapshot(workspace)
            opened_pdf = _build_for_watch_plan(plan, open_pdf=open_pdf, opened_pdf=opened_pdf)
            snapshot = current
    except KeyboardInterrupt:
        logger.info("Stopped watcher.")
        return 0


@dataclass(slots=True)
class _WorkspaceWatchPlan:
    """Watch plan for recompiling the normal workspace root."""

    workspace: object
    open_target: str = "workspace"


@dataclass(slots=True)
class _StitchedWatchPlan:
    """Watch plan for restitching notes and recompiling the stitched output."""

    workspace: object
    references: list[str]
    stitch_all: bool
    note_types: list[str]
    interactive: bool
    title: str
    output_path: Path | None
    compile_target: str
    open_target: str


def _resolve_watch_plan(
    *,
    workspace,
    references: list[str],
    stitch_all: bool,
    note_types: list[str],
    interactive: bool,
    title: str,
    output_path: Path | None,
    watch_workspace: bool,
):
    """Resolve command arguments into a concrete watch plan."""

    if watch_workspace:
        if references or stitch_all or note_types or output_path is not None or title != "Novellum Stitch":
            raise ValueError(
                "--workspace cannot be combined with stitched-note selection flags, references, --title, or --output."
            )
        return _WorkspaceWatchPlan(workspace=workspace)

    prepared_references = references
    if stitch_all and (references or note_types):
        raise ValueError("Use either explicit note references/category flags or --all, not both.")
    if note_types:
        unknown = set(note_types) - set(get_note_types(workspace))
        if unknown:
            raise ValueError(f"Unknown note types: {', '.join(sorted(unknown))}")
    prepared_interactive = interactive
    if not prepared_references and not stitch_all and not note_types:
        if interactive:
            index = load_index(workspace)
            prepared_references = select_note_references(index) or []
            prepared_interactive = False
        if not prepared_references:
            raise ValueError(
                "Provide note references, pass --type or category flags, use --all, or install fzf."
            )

    compile_target = "stitched"
    open_target = "stitched"
    if output_path is not None:
        compile_target = str(output_path)
        open_target = compile_target

    return _StitchedWatchPlan(
        workspace=workspace,
        references=prepared_references,
        stitch_all=stitch_all,
        note_types=note_types,
        interactive=prepared_interactive,
        title=title,
        output_path=output_path,
        compile_target=compile_target,
        open_target=open_target,
    )


def _build_for_watch_plan(plan, *, open_pdf: bool, opened_pdf: bool) -> bool:
    """Run one watch rebuild cycle and optionally open the resulting PDF once."""

    logger = get_cli_logger("novellum.watch")
    try:
        if isinstance(plan, _WorkspaceWatchPlan):
            compile_command(target="workspace", cwd=plan.workspace.root)
        else:
            stitch_command(
                references=plan.references,
                stitch_all=plan.stitch_all,
                note_types=plan.note_types,
                interactive=plan.interactive,
                title=plan.title,
                output_path=plan.output_path,
                cwd=plan.workspace.root,
            )
            compile_command(target=plan.compile_target, cwd=plan.workspace.root)
    except (FileExistsError, FileNotFoundError, LookupError, RuntimeError, ValueError) as error:
        logger.error("Build failed: %s", error)
        return opened_pdf

    if open_pdf and not opened_pdf:
        open_command(target=plan.open_target, cwd=plan.workspace.root)
        return True
    return opened_pdf


def collect_watch_snapshot(workspace) -> WatchSnapshot:
    """Collect modification times for workspace files that affect rendering."""

    entries: dict[Path, int] = {}
    watch_roots = (
        workspace.config_dir,
        workspace.notes_dir,
        workspace.tex_dir,
        workspace.bibliography_dir,
    )
    for root in watch_roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix not in WATCHABLE_SUFFIXES:
                continue
            entries[path] = path.stat().st_mtime_ns
    return WatchSnapshot(entries=entries)


def diff_watch_snapshots(previous: WatchSnapshot, current: WatchSnapshot) -> list[Path]:
    """Return the workspace paths whose relevant file state changed."""

    changed = {
        path
        for path in set(previous.entries) | set(current.entries)
        if previous.entries.get(path) != current.entries.get(path)
    }
    return sorted(changed)


def _resolve_output_path(workspace_root: Path, output_path: Path | None) -> Path | None:
    """Resolve a stitched output path relative to the workspace root."""

    if output_path is None or output_path.is_absolute():
        return output_path
    return workspace_root / output_path


def _describe_plan(plan, workspace_root: Path) -> str:
    """Return a concise human-readable watch target description."""

    if isinstance(plan, _WorkspaceWatchPlan):
        return "workspace root document"

    if plan.output_path is not None:
        return f"stitched document {plan.output_path.relative_to(workspace_root)}"
    return "default stitched document"


def _format_changed_paths(paths: list[Path], workspace_root: Path) -> str:
    """Summarize changed paths without spamming the terminal."""

    display = [str(path.relative_to(workspace_root)) for path in paths[:3]]
    if len(paths) > 3:
        display.append(f"+{len(paths) - 3} more")
    return ", ".join(display)
