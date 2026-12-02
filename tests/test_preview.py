from pathlib import Path
from unittest.mock import patch

from novellum.cli import main


def test_preview_reopens_selection_from_custom_category(tmp_path):
    cwd = ["--cwd", str(tmp_path)]
    assert main(["init", str(tmp_path)]) == 0
    config = tmp_path / ".novellum" / "config.toml"
    config.write_text(config.read_text().replace('"concept",', '"concept", "reading-group",'))
    assert main(["new", "Reading Notes", "--type", "reading-group", *cwd]) == 0
    assert main(["stitch", "--type", "reading-group", *cwd]) == 0

    watcher = "novellum.commands.watch_document."
    with (
        patch(watcher + "compile_command") as compile_pdf,
        patch(watcher + "open_command") as open_pdf,
        patch(watcher + "time.sleep", side_effect=KeyboardInterrupt),
    ):
        assert main(["preview", "reading notes", *cwd]) == 0
        assert main(["preview", "--last", *cwd]) == 0
        assert compile_pdf.call_count == open_pdf.call_count == 2
        assert compile_pdf.call_args_list[0] == compile_pdf.call_args_list[1]
        source = Path(compile_pdf.call_args.kwargs["target"])
        assert source.name.startswith("preview-")
        assert "Reading Notes" in source.read_text()
