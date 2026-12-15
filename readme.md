I developed a Student Performance Analysis System using Python to analyze academic data and understand student performance through data processing and visualization.

The main objective of this project was to process student information, including marks, attendance, and subject-wise performance, and generate meaningful insights from the collected data.

I applied Python programming concepts such as variables, data types, conditional statements, loops, functions, lists, dictionaries, and exception handling to build the application. I used Pandas for data manipulation and analysis, NumPy for numerical operations, and Matplotlib for generating visual representations of student performance.

The application processes student records, calculates average marks, identifies highest and lowest scores, and categorizes students based on their academic performance. I also implemented data filtering and sorting to identify performance trends and understand areas where students need improvement.

During development, I focused on writing structured, reusable code and handling invalid or missing data to improve reliability. I tested the application with sample datasets to verify the accuracy of the calculations and generated results.

Through this project, I gained practical experience in Python programming, data handling, problem-solving, and data visualization. It helped me understand how Python can be used to transform raw data into meaningful information that supports better decision-making.

## Run locally

Requires Python 3.10 or newer. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
# On Windows PowerShell use .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
student-analysis data/students.csv
```

Use `python -m student_performance.cli` in place of `student-analysis` if preferred.

## Input and output

Provide a UTF-8 CSV with unique column names. Required columns are
`student_id`, `student_name`, and `attendance`, followed by one or more
subject columns containing marks. IDs are strings and must be unique.
Marks and attendance are percentages from 0 to 100. The names `average`
and `category` are reserved.

Invalid rows are skipped with warnings on stderr. Missing columns, malformed
CSV, or a file with no valid records cause an error and a nonzero exit.
Each student's average is the equally weighted mean of their subject marks.
Categories use inclusive lower bounds of 85 for Excellent, 70 for Good,
and 50 for Average. Lower marks are Needs Improvement. Tied highest and
lowest scores include all corresponding IDs.

The default `reports/` directory receives filtered `students.csv`, full-class
`summary.json`, and three PNG charts for student averages, subject averages,
and categories. Filters apply to the student CSV only. Sorting defaults to
descending average.

```bash
student-analysis data/students.csv --output reports --min-average 70 --category Good --sort average --ascending
```

## Verification

```bash
python -m pytest
python -m ruff check .
python -m mypy student_performance
python -m pip wheel --no-deps --wheel-dir dist .
```
