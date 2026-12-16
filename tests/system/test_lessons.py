"""T15: every lesson fails on its start folder and passes on its solution folder.

Lessons are found by file name, so adding `docs/class/test_lesson_NN.py` needs no edit here. A
checker has one function, `test_exercise(work: Path)`, and may set `DIFFERS_ABOUT`: the full IRIs,
as strings, of the terms its solution files change from the main model files of the same name.
"""

import importlib.util
import re
from pathlib import Path

import pytest
from rdflib import Graph
from rdflib.compare import graph_diff, to_isomorphic

ROOT = Path(__file__).parents[2]
CLASS_DIR = ROOT / "docs" / "class"
CHECKERS = sorted(CLASS_DIR.glob("test_lesson_*.py"))
NUMBERS = [re.fullmatch(r"test_lesson_(\d\d)\.py", p.name)[1] for p in CHECKERS]
HEADINGS = ["Concept", "Worked example", "Exercise", "Hint", "Answer explained"]
IDS = [f"lesson_{n}" for n in NUMBERS]
PARAMS = [pytest.param(n, id=i) for n, i in zip(NUMBERS, IDS, strict=True)]


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def checker(number: str):
    return load_module(CLASS_DIR / f"test_lesson_{number}.py", f"lesson_checker_{number}")


def folder(number: str, which: str) -> Path:
    return CLASS_DIR / "exercises" / number / which


def files_under(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def test_there_are_lessons():
    assert CHECKERS, "no docs/class/test_lesson_NN.py found"


def test_the_class_has_its_seven_lessons_linked_in_order():
    assert NUMBERS == [f"{n:02d}" for n in range(1, 8)]
    text = (CLASS_DIR / "README.md").read_text(encoding="utf-8")
    links = [t.split("#")[0] for t in re.findall(r"\]\(([^)\s]+)\)", text) if "://" not in t]
    missing = [t for t in links if not (CLASS_DIR / t).is_file()]
    assert not missing, f"the class index has links that do not resolve: {missing}"
    pages = [t for t in links if re.fullmatch(r"\d\d-[a-z0-9-]+\.md", t)]
    assert [p[:2] for p in pages] == NUMBERS


@pytest.mark.parametrize("number", PARAMS)
def test_fails_on_start(number):
    with pytest.raises(AssertionError):
        checker(number).test_exercise(folder(number, "start"))


@pytest.mark.parametrize("number", PARAMS)
def test_passes_on_solution(number):
    checker(number).test_exercise(folder(number, "solution"))


@pytest.mark.parametrize("number", PARAMS)
def test_solution_has_every_start_file(number):
    start, solution = files_under(folder(number, "start")), files_under(folder(number, "solution"))
    assert start, f"lesson {number} has an empty start folder"
    assert not start - solution, f"solution is missing: {sorted(start - solution)}"


@pytest.mark.parametrize("number", PARAMS)
def test_missing_work_folder_is_reported(number, tmp_path):
    guard = load_module(CLASS_DIR / "conftest.py", "lesson_conftest")
    assert guard.missing_files(tmp_path, number) == sorted(files_under(folder(number, "start")))
    assert guard.missing_files(tmp_path / "absent", number)
    assert guard.missing_files(folder(number, "start"), number) == []
    (tmp_path / "x.txt").write_text("not a start file")
    assert guard.missing_files(tmp_path, number)


@pytest.mark.parametrize("number", PARAMS)
def test_one_page_with_the_five_headings(number):
    pages = sorted(CLASS_DIR.glob(f"{number}-*.md"))
    assert len(pages) == 1, f"lesson {number} needs exactly one page, found {len(pages)}"
    found = re.findall(r"^## (.+?)\s*$", pages[0].read_text(encoding="utf-8"), re.MULTILINE)
    assert [h for h in found if h in HEADINGS] == HEADINGS


@pytest.mark.parametrize("number", PARAMS)
def test_solution_copies_differ_only_where_declared(number):
    declared = set(getattr(checker(number), "DIFFERS_ABOUT", ()))
    stale = []
    for kind in ("ontology", "data"):
        for path in sorted(folder(number, "solution").glob(f"{kind}/*.ttl")):
            main = ROOT / kind / path.name
            if not main.is_file():
                continue
            ours = to_isomorphic(Graph().parse(path, format="turtle"))
            theirs = to_isomorphic(Graph().parse(main, format="turtle"))
            _, only_solution, only_main = graph_diff(ours, theirs)
            for triple in (*only_solution, *only_main):
                if not declared & {str(triple[0]), str(triple[2])}:
                    stale.append(f"{kind}/{path.name}: {triple[0]} {triple[1]} {triple[2]}")
    assert not stale, "changed from the main file without being declared in DIFFERS_ABOUT: " + (
        "; ".join(stale[:3])
    )
