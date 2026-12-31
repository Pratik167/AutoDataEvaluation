"""Run the complete questionnaire against IBM's Telco Customer Churn CSV."""
from pathlib import Path
import sys

import nbformat

from churn import QUESTIONS
from pipeline import MODES, run


if __name__ == "__main__":
    questions = "\n".join(f"{i}. {question}" for i, question in enumerate(QUESTIONS, 1))
    path = run(Path(sys.argv[1]), "Churn", MODES[0], questions)
    document = nbformat.read(path, 4)
    nbformat.validate(document)
    findings = document.cells[-1].source
    for i, question in enumerate(QUESTIONS, 1):
        assert f"### {i}. {question}" in findings
    assert all(cell.execution_count for cell in document.cells if cell.cell_type == "code")
    print(path)
    print(findings)
