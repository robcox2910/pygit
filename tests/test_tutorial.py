"""Test the build-along tutorial page -- its code must really work.

The tutorial in ``docs/tutorial.md`` has readers write a tiny Git
themselves. These tests pull the code out of the page and run it, so the
page can never show an output its own program doesn't print.
"""

import re
import runpy
from pathlib import Path

import pytest

from pygit.hashing import hash_object

TUTORIAL = Path(__file__).parent.parent / "docs" / "tutorial.md"
PROGRAM_MARKERS = ("<!-- tutorial:program:start -->", "<!-- tutorial:program:end -->")
OUTPUT_MARKERS = ("<!-- tutorial:output:start -->", "<!-- tutorial:output:end -->")
DEFINITION_STARTS = ("import ", "def ", "class ", "    def ")
PROGRAM_FILE = "tiny_git.py"
REPO_FOLDER = ".tinygit"
HELLO = b"Hello, world!\n"
ROSES = b"Roses are red\n"


def _page() -> str:
    """Return the tutorial page's markdown."""
    return TUTORIAL.read_text(encoding="utf-8")


def _between(text: str, markers: tuple[str, str]) -> str:
    """Return the body of the single fenced block between two HTML-comment markers."""
    start, end = markers
    section = text.split(start, 1)[1].split(end, 1)[0]
    return section.split("\n", 2)[2].rsplit("```", 1)[0]


def _python_blocks(text: str) -> list[str]:
    """Return every fenced Python block on the page, in order."""
    return re.findall(r"```python\n(.*?)```", text, re.DOTALL)


def _write_program(folder: Path) -> Path:
    """Save the page's finished program to a file, as a reader would."""
    path = folder / PROGRAM_FILE
    path.write_text(_between(_page(), PROGRAM_MARKERS), encoding="utf-8")
    return path


class TestFinishedProgram:
    """The whole program at the end of the page."""

    def test_prints_exactly_what_the_page_shows(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """Verify running the program prints the output block shown under it."""
        monkeypatch.chdir(tmp_path)
        runpy.run_path(str(_write_program(tmp_path)), run_name="__main__")
        assert capsys.readouterr().out == _between(_page(), OUTPUT_MARKERS)

    def test_prints_the_same_output_when_run_twice(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """Verify a second run in the same folder prints the same output."""
        monkeypatch.chdir(tmp_path)
        program = str(_write_program(tmp_path))
        runpy.run_path(program, run_name="__main__")
        first = capsys.readouterr().out
        runpy.run_path(program, run_name="__main__")
        assert capsys.readouterr().out == first

    def test_every_step_appears_in_the_finished_program(self) -> None:
        """Verify each step's code is copied word for word into the whole program."""
        page = _page()
        program = _between(page, PROGRAM_MARKERS)
        steps = [block for block in _python_blocks(page) if block.startswith(DEFINITION_STARTS)]
        assert steps
        for step in steps:
            if step != program:
                assert step in program


class TestStepOutputs:
    """The small outputs shown after individual steps."""

    def test_fingerprint_output_matches_the_page(self, tmp_path: Path) -> None:
        """Verify step 1's fingerprint is what the code really prints."""
        program = runpy.run_path(str(_write_program(tmp_path)))
        name = program["fingerprint"]("blob", HELLO)
        assert f"```text\n{name}\n```" in _page()

    def test_fingerprint_matches_git_hash_object(self) -> None:
        """Verify the git hash-object line agrees with PyGit's own Git-compatible hash."""
        name = hash_object("blob", HELLO)
        expected = f'$ echo "Hello, world!" | git hash-object --stdin\n{name}\n```'
        assert expected in _page()

    def test_storing_twice_matches_the_page(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Verify step 2's two calls give the same name and leave one file."""
        monkeypatch.chdir(tmp_path)
        program = runpy.run_path(str(_write_program(tmp_path)))
        first = program["store"]("blob", ROSES)
        second = program["store"]("blob", ROSES)
        assert f"```text\n{first}\n{second}\n```" in _page()
        stored = [path for path in (tmp_path / REPO_FOLDER).rglob("*") if path.is_file()]
        assert len(stored) == 1

    def test_second_commit_matches_the_page(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Verify step 3's commit text is the demo's real second commit."""
        monkeypatch.chdir(tmp_path)
        path = str(_write_program(tmp_path))
        runpy.run_path(path, run_name="__main__")
        program = runpy.run_path(path)
        head = (tmp_path / REPO_FOLDER / "HEAD").read_text(encoding="utf-8")
        fields, _ = program["read_commit"](head)
        text = program["read_object"](fields["parent"]).decode()
        assert f"```text\n{text}```" in _page()
