# DataNotebook

DataNotebook builds and executes a Jupyter notebook from a CSV or Excel workbook on Windows.

## Install

Download [DataNotebook-Setup.exe](https://github.com/Pratik167/AutoDataEvaluation/releases/latest/download/DataNotebook-Setup.exe) for Windows x64. Run it and open DataNotebook from the desktop or Start menu. The installer includes Python, the notebook libraries and Codex CLI. Use **Sign in to Codex** if you haven't already signed in. Generation requires an internet connection and a Codex account.

The installed app stores runs under `%USERPROFILE%\DataNotebook\outputs`. It opens the notebook in VS Code when its CLI is available. Otherwise it opens an HTML preview in your default browser alongside the saved notebook. Uninstalling leaves the runs in your profile.

## Automatic updates

Install version 1.2.0 or later once on each Windows device. The installed app checks GitHub at startup and every six hours while open. It downloads newer stable releases in the background and verifies their size and SHA-256 digest against GitHub's release metadata. Close all DataNotebook windows after your notebook finishes. The update installs silently, and the next launch uses the new version. If the download is still running when you close the window, allow time for it to finish. A failed check or interrupted installation is retried on the next launch.

Only the installed edition checks for updates. The app uses the repository's latest published release and trusts the GitHub account that publishes it. For new releases, update `version.txt` to a higher three-part version and push the matching `v` tag. The release workflow checks the tag against the installer version.

## Run from source

Install Python 3.11–3.13 with Tkinter, Codex CLI and VS Code with the Python and Jupyter extensions. Verify that `python`, `codex` and `code` work in PowerShell. Sign in with `codex login` if needed.

From the project folder run

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

The script installs dependencies in `.venv` and creates a DataNotebook desktop shortcut using `pythonw.exe`. Keep the project in a writable location. For a console launch use `.\.venv\Scripts\python.exe app.py`.

To build the installer on Windows x64, install uv and Inno Setup 7, then run `./build-installer.ps1 -Compiler "C:\path\to\ISCC.exe"`. The executable appears in `dist`.

## Use

1. Choose a comma-separated CSV or an XLS, XLSX or XLSM workbook. Excel imports the first worksheet.
2. Select a target for prediction. Text labels and numeric targets with up to ten distinct nonmissing values suggest classification. Other numeric targets suggest regression. Constant targets default to exploration. Without a target, datasets with at least ten rows and two columns suggest clustering. You can override the selection.
3. Enter optional questions and click **Create notebook**. The app opens the completed notebook in VS Code. To rerun it there, choose the project’s `.venv` interpreter as the kernel.

Each run gets a timestamped folder under `outputs` with a dataset copy, profile, CLI logs, responses and `DataNotebook.ipynb`. Keep the copy next to the notebook for reruns. A failed cell triggers up to three Codex repairs, each followed by a fresh kernel run. The last failed notebook retains its traceback.

## Questions and follow-ups

Enter one question per line before creating a notebook. Ask for a statistic, a comparison, an explanation of a method or a mix of these. If you need ideas, type `Make 5 questions about this dataset and answer them`. DataNotebook generates the questions before it analyzes the data. You can request 1–30 questions. The findings cite printed output for measured results and explain concepts in plain language.

After a run, select **Ask a new question**. To return to an earlier conversation, choose **Open saved run…** and select `DataNotebook.ipynb` in its run folder. Keep the dataset copy and `profile.json` alongside it. Save your VS Code edits before asking. DataNotebook appends the question, any new calculations and the answer to the bottom of the same notebook. If VS Code still shows the old version, reopen the saved file. The browser preview is regenerated when VS Code is unavailable.

Follow-ups use the original profile, printed outputs and recent questions and answers. They can explain theory, answer general questions or run new Python calculations on the saved dataset. These requests use Codex online, even for general questions. Use trusted notebooks and datasets.

## Data and execution

Use trusted files. Codex receives column metadata, five sample rows, questions, relevant errors and textual notebook outputs. These may include sensitive values. The CLI uses the signed-in account, default model, ephemeral sessions and read-only mode with user configuration ignored. Generated Python runs locally with your account permissions. The CLI sandbox applies only to Codex itself.

The generation instructions require training-only preprocessing, selective scaling, class balance checks and appropriate evaluation. Review the generated analysis for dataset-specific leakage and assumptions. The app appends findings after execution and checks that each answer quotes real output and that its numeric tokens occur in that quote. This check cannot verify the interpretation of the evidence.

## Smoke test

Run `.\.venv\Scripts\python.exe smoke.py` with internet access and a signed-in Codex CLI. It generates Iris CSV and Diabetes Excel samples with a missing feature, checks detection, runs both workflows and validates the saved notebooks and findings. Model choices and metrics can vary between runs.

## Customer churn questionnaire

Choose the churn label as the target, select Classification and paste the ten questions from `churn.py`, one per line. Numbering is optional. The app requests a comparison by churn F1, a majority baseline, error counts and a training-only KNN cross-validation study. It checks that all ten answers are present and that empirical answers cite output. Theory and business recommendations can stand on their own. If validation fails, Codex gets two more attempts to correct the findings.

To reproduce the test, download [IBM's Telco Customer Churn CSV](https://github.com/IBM-Labs/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv) as `telco.csv` and run `.\.venv\Scripts\python.exe test_churn.py telco.csv`. The test checks the executed notebook and all ten question headings.
