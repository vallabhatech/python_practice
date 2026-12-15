"""Command-line interface for student performance analysis."""

import argparse
import json
import sys
from pathlib import Path

from student_performance.analysis import (
    CATEGORIES,
    analyze,
    load_records,
    select_records,
    summarize,
)
from student_performance.plots import save_charts


def percentage(value: str) -> float:
    number = float(value)
    if not 0 <= number <= 100:
        raise argparse.ArgumentTypeError("must be between 0 and 100")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Input CSV")
    parser.add_argument("--output", type=Path, default=Path("reports"))
    parser.add_argument("--min-average", type=percentage, default=0)
    parser.add_argument("--category", choices=CATEGORIES)
    parser.add_argument(
        "--sort", choices=["student_id", "student_name", "attendance", "average"], default="average"
    )
    parser.add_argument("--ascending", action="store_true")
    args = parser.parse_args()
    try:
        frame, warnings = load_records(args.input)
        for warning in warnings:
            print(warning, file=sys.stderr)
        result = analyze(frame)
        selected = select_records(
            result, args.min_average, args.category, args.sort, args.ascending
        )
        report = summarize(result)
        args.output.mkdir(parents=True, exist_ok=True)
        selected.to_csv(args.output / "students.csv", index=False)
        (args.output / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        save_charts(result, args.output)
        print(json.dumps(report, indent=2))
        print(f"Reports saved to {args.output}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
