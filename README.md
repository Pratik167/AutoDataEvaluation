# DataNotebook

DataNotebook builds and executes a Jupyter notebook from a CSV or Excel workbook on Windows.

## Install

Download [DataNotebook for Windows](https://github.com/Pratik167/AutoDataEvaluation/releases/latest/download/DataNotebook-Windows.zip). Extract the ZIP to a permanent writable folder, install the prerequisites below and double-click `Install.cmd`. The desktop shortcut points to that folder.

Install Python 3.11–3.13 with Tkinter, Codex CLI and VS Code with the Python and Jupyter extensions. Verify that `python`, `codex` and `code` work in PowerShell. Sign in with `codex login` if needed.

From the project folder run

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

The script installs dependencies in `.venv` and creates a DataNotebook desktop shortcut using `pythonw.exe`. Keep the project in a writable location. For a console launch use `.\.venv\Scripts\python.exe app.py`.

## Use

1. Choose a comma-separated CSV or an XLS, XLSX or XLSM workbook. Excel imports the first worksheet.
2. Select a target for prediction. Text labels and numeric targets with up to ten distinct nonmissing values suggest classification. Other numeric targets suggest regression. Constant targets default to exploration. Without a target, datasets with at least ten rows and two columns suggest clustering. You can override the selection.
3. Enter optional questions and click **Create notebook**. The app opens the completed notebook in VS Code. To rerun it there, choose the project’s `.venv` interpreter as the kernel.

Each run gets a timestamped folder under `outputs` with a dataset copy, profile, CLI logs, responses and `DataNotebook.ipynb`. Keep the copy next to the notebook for reruns. A failed cell triggers up to three Codex repairs, each followed by a fresh kernel run. The last failed notebook retains its traceback.

## Data and execution

Use trusted files. Codex receives column metadata, five sample rows, questions, relevant errors and textual notebook outputs. These may include sensitive values. The CLI uses the signed-in account, default model, ephemeral sessions and read-only mode with user configuration ignored. Generated Python runs locally with your account permissions. The CLI sandbox applies only to Codex itself.

The generation instructions require training-only preprocessing, selective scaling, class balance checks and appropriate evaluation. Review the generated analysis for dataset-specific leakage and assumptions. The app appends findings after execution and checks that each answer quotes real output and that its numeric tokens occur in that quote. This check cannot verify the interpretation of the evidence.

## Smoke test

Run `.\.venv\Scripts\python.exe smoke.py` with internet access and a signed-in Codex CLI. It generates Iris CSV and Diabetes Excel samples with a missing feature, checks detection, runs both workflows and validates the saved notebooks and findings. Model choices and metrics can vary between runs.

## Customer churn questionnaire

Choose the churn label as the target, select Classification and paste the ten questions from `churn.py`, one per line. Numbering is optional. The app requests a comparison by churn F1, a majority baseline, error counts and a training-only KNN cross-validation study. It checks that all ten answers are present and that empirical answers cite output. Theory and business recommendations can stand on their own. If validation fails, Codex gets two more attempts to correct the findings.

To reproduce the test, download [IBM's Telco Customer Churn CSV](https://github.com/IBM-Labs/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv) as `telco.csv` and run `.\.venv\Scripts\python.exe test_churn.py telco.csv`. The test checks the executed notebook and all ten question headings.
