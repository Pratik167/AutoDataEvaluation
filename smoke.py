"""Run with the project interpreter and a signed-in Codex CLI."""
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path

import nbformat
from sklearn.datasets import load_iris, load_diabetes

from pipeline import detect, run, MODES


def check(index):
    frame = [load_iris, load_diabetes][index](as_frame=True).frame
    frame.iloc[0, 0] = None
    with TemporaryDirectory() as directory:
        source = Path(directory) / ("sample.csv" if index == 0 else "sample.xlsx")
        if index == 0:
            frame.to_csv(source, index=False)
        else:
            frame.to_excel(source, index=False)
        mode = detect(frame, "target")
        assert mode == MODES[index]
        metric = ["macro F1", "MAE"][index]
        path = run(source, "target", mode, f"Which model performed best by {metric}?")
        document = nbformat.read(path, as_version=4)
        nbformat.validate(document)
        for i, cell in enumerate(document.cells):
            if cell.cell_type == "code":
                assert document.cells[i - 1].cell_type == "markdown"
                assert cell.execution_count and all(o.output_type != "error" for o in cell.outputs)
        assert "```text" in document.cells[-1].source
        print(mode, path, document.cells[-1].source)


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(check, range(2)))
