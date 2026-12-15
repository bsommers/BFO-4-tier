"""Shared by the lesson checkers: the learner's work folder and the guard that protects it."""

import re
from pathlib import Path

import pytest

CLASS_DIR = Path(__file__).parent
ROOT = CLASS_DIR.parents[1]


def missing_files(work: Path, number: str) -> list[str]:
    """The files of the start folder that `work` does not have, as paths relative to the folder.

    A work folder that does not exist misses all of them.
    """
    start = CLASS_DIR / "exercises" / number / "start"
    wanted = sorted(p.relative_to(start).as_posix() for p in start.rglob("*") if p.is_file())
    return [name for name in wanted if not (work / name).is_file()]


def lesson_number(module_file: str) -> str:
    match = re.fullmatch(r"test_lesson_(\d\d)\.py", Path(module_file).name)
    if match is None:
        raise ValueError(f"not a lesson checker: {module_file}")
    return match[1]


@pytest.fixture
def work(request) -> Path:
    """`output/lesson-NN`, the learner copy of the start folder, or a failure saying how to make it.

    The check never falls back to the main model: a missing folder is a failed check.
    """
    number = lesson_number(request.module.__file__)
    folder = ROOT / "output" / f"lesson-{number}"
    if missing_files(folder, number):
        pytest.fail(
            f"copy the start folder first: cp -r docs/class/exercises/{number}/start "
            f"output/lesson-{number}",
            pytrace=False,
        )
    return folder
