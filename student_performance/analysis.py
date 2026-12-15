"""Validation and analysis of student records."""

import csv
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE = ["student_id", "student_name", "attendance"]
CATEGORIES = ("Excellent", "Good", "Average", "Needs Improvement")


def category(mark: float) -> str:
    """Classify a percentage using inclusive lower bounds."""
    if mark >= 85:
        return "Excellent"
    if mark >= 70:
        return "Good"
    if mark >= 50:
        return "Average"
    return "Needs Improvement"


def load_records(path: Path) -> tuple[Any, list[str]]:
    """Load a CSV, rejecting invalid rows and reporting their line numbers."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        try:
            header = [name.strip() for name in next(reader)]
        except StopIteration as exc:
            raise ValueError("Empty CSV") from exc
        except csv.Error as exc:
            raise ValueError(f"Invalid CSV: {exc}") from exc
        if len(set(header)) != len(header) or any(not name for name in header):
            raise ValueError("Column names must be nonempty and unique")
        if {"average", "category"} & set(header):
            raise ValueError("Column names average and category are reserved")
        missing = set(BASE) - set(header)
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        subjects = [c for c in header if c not in BASE]
        if not subjects:
            raise ValueError("At least one subject column is required")
        rows = []
        warnings = []
        seen: set[str] = set()
        try:
            for values in reader:
                line = reader.line_num
                try:
                    if len(values) != len(header):
                        raise ValueError("incorrect number of columns")
                    row = dict(zip(header, (v.strip() for v in values), strict=True))
                    if not row["student_id"] or not row["student_name"]:
                        raise ValueError("student ID and name are required")
                    if row["student_id"] in seen:
                        raise ValueError("duplicate student ID")
                    numbers = {c: float(row[c]) for c in ["attendance", *subjects]}
                    if not all(np.isfinite(v) and 0 <= v <= 100 for v in numbers.values()):
                        raise ValueError(
                            "attendance and marks must be finite numbers from 0 to 100"
                        )
                    seen.add(row["student_id"])
                    rows.append({**row, **numbers})
                except ValueError as exc:
                    warnings.append(f"Row {line}: {exc}")
        except csv.Error as exc:
            raise ValueError(f"Invalid CSV at line {reader.line_num}: {exc}") from exc
    if not rows:
        raise ValueError(
            "No valid student records remain" + (f" ({'; '.join(warnings)})" if warnings else "")
        )
    return pd.DataFrame(rows), warnings


def analyze(frame: Any) -> Any:
    """Add each student's mean mark and performance category."""
    subjects = [c for c in frame.columns if c not in BASE]
    result = frame.copy()
    result["average"] = result[subjects].mean(axis=1)
    result["category"] = result["average"].map(category)
    return result


def summarize(result: Any) -> dict[str, Any]:
    """Return class and subject statistics, including tied top and bottom students."""
    subjects = [c for c in result.columns if c not in [*BASE, "average", "category"]]
    return {
        "students": len(result),
        "class_average": float(result["average"].mean()),
        "mean_attendance": float(result["attendance"].mean()),
        "highest": result.loc[result["average"] == result["average"].max(), "student_id"].tolist(),
        "lowest": result.loc[result["average"] == result["average"].min(), "student_id"].tolist(),
        "subject_averages": {c: float(result[c].mean()) for c in subjects},
        "categories": {c: int((result["category"] == c).sum()) for c in CATEGORIES},
    }


def select_records(
    result: Any, minimum: float, category_filter: str | None, sort: str, ascending: bool
) -> Any:
    """Filter and stably sort the calculated records."""
    selected = result[result["average"] >= minimum]
    if category_filter:
        selected = selected[selected["category"] == category_filter]
    return selected.sort_values(sort, ascending=ascending, kind="stable")
