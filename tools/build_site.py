"""Build a static, searchable source browser from tracked project files."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public"
EXTENSIONS = {".java", ".py", ".sql", ".csv", ".md", ".toml", ".txt"}


def main():
    patterns = (
        "*.md", "*.toml", "*.py", "requirements*.txt",
        "src/**/*.java", "student_performance/**/*.py", "tests/**/*.py",
        "tests/**/*.java", "sql/**/*.sql", "data/**/*.csv",
    )
    paths = sorted({path for pattern in patterns for path in ROOT.glob(pattern) if path.is_file()})
    files = [
        {"path": path.relative_to(ROOT).as_posix(), "content": path.read_text(encoding="utf-8")}
        for path in paths
    ]
    if not files:
        raise RuntimeError("No source files found")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    shutil.copytree(ROOT / "tools" / "site", OUTPUT)
    (OUTPUT / "files.json").write_text(json.dumps(files), encoding="utf-8")


if __name__ == "__main__":
    main()
