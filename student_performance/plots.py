"""Non-interactive charts for class analysis."""

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from student_performance.analysis import CATEGORIES


def save_charts(result: Any, directory: Path) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    summary = [
        ("student_averages.png", "Student average marks", result["student_id"], result["average"]),
        (
            "categories.png",
            "Performance categories",
            list(CATEGORIES),
            [(result["category"] == c).sum() for c in CATEGORIES],
        ),
    ]
    subjects = [
        c
        for c in result.columns
        if c not in {"student_id", "student_name", "attendance", "average", "category"}
    ]
    summary.append(("subject_averages.png", "Subject averages", subjects, result[subjects].mean()))
    paths = []
    for filename, title, labels, values in summary:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(labels, values, color="#3978a8")
        ax.set_title(title)
        if filename != "categories.png":
            ax.set_ylim(0, 100)
            ax.set_ylabel("Marks (%)")
        else:
            ax.set_ylabel("Students")
        ax.tick_params(axis="x", labelrotation=25)
        fig.tight_layout()
        path = directory / filename
        fig.savefig(path, dpi=150)
        plt.close(fig)
        paths.append(path)
    return paths
