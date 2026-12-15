import json
import subprocess
import sys
from pathlib import Path

import pytest

from student_performance.analysis import analyze, category, load_records, select_records, summarize
from student_performance.plots import save_charts

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("mark", "expected"),
    [
        (0, "Needs Improvement"),
        (49.99, "Needs Improvement"),
        (50, "Average"),
        (70, "Good"),
        (85, "Excellent"),
        (100, "Excellent"),
    ],
)
def test_categories(mark, expected):
    assert category(mark) == expected


def test_analysis_and_selection():
    frame, warnings = load_records(ROOT / "data/students.csv")
    assert not warnings
    result = analyze(frame)
    report = summarize(result)
    assert report["students"] == 5
    assert report["highest"] == ["S001"]
    assert report["lowest"] == ["S004"]
    assert report["subject_averages"]["Mathematics"] == pytest.approx(70.2)
    selected = select_records(result, 80, "Excellent", "average", True)
    assert selected["student_id"].tolist() == ["S005", "S001"]


def test_invalid_rows_and_ties(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text(
        "student_id,student_name,attendance,Math\n"
        "01,A,90,80\n02,B,90,80\n01,Duplicate,90,90\n"
        "03,C,NaN,50\n04,D,101,50\n05,E,90,\n06,F,90\n",
        encoding="utf-8",
    )
    frame, warnings = load_records(path)
    assert len(warnings) == 5
    report = summarize(analyze(frame))
    assert report["highest"] == report["lowest"] == ["01", "02"]


@pytest.mark.parametrize(
    "content",
    [
        "",
        "student_id,student_name,attendance\n",
        "foo,Math\n",
        "student_id,student_name,attendance,Math,Math\n",
        "student_id,student_name,attendance,average\n",
        "student_id,student_name,attendance,Math\n1,A,0,invalid\n",
    ],
)
def test_invalid_file(tmp_path, content):
    path = tmp_path / "input.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        load_records(path)


def test_charts_and_cli(tmp_path):
    frame, _ = load_records(ROOT / "data/students.csv")
    assert all(p.stat().st_size > 0 for p in save_charts(analyze(frame), tmp_path / "charts"))
    command = [
        sys.executable,
        "-m",
        "student_performance.cli",
        str(ROOT / "data/students.csv"),
        "--output",
        str(tmp_path / "report"),
        "--min-average",
        "85",
    ]
    subprocess.run(command, check=True, capture_output=True, text=True)
    report = tmp_path / "report"
    assert json.loads((report / "summary.json").read_text())["students"] == 5
    assert len((report / "students.csv").read_text().splitlines()) == 3
    failure = subprocess.run(
        command[:3] + ["missing.csv"], capture_output=True, text=True, cwd=tmp_path
    )
    assert failure.returncode == 1
    assert "Error:" in failure.stderr
