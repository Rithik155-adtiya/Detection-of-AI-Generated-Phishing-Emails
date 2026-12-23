# Detection of AI-Generated Phishing Emails

IntentGuard AI uses logistic regression and context-aware intent detection to identify suspicious requests in emails.

**Explainable AI for Phishing Email Detection**  
Detect deception beyond writing style.

ZEITGEIST’26 · Cybersecurity Innovation · JNTUK · CS07

A local Streamlit prototype for comparing helpful guidance with deceptive requests. It analyzes requested actions in English messages. It cannot tell whether a human or AI wrote them.

## Start on Windows

Use **64-bit Python 3.11**. The pinned environment was tested on Python 3.11.9. Open PowerShell in the project folder.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1
```

Open [IntentGuard AI](http://127.0.0.1:8501). Stop a foreground server with Ctrl+C. Only one server can use port 8501. The script sets its own working directory. It creates a virtual environment if absent, installs missing requirements, validates the CSV and checks model hashes. It generates missing data, trains missing models and refreshes missing or stale evaluation results. Use `-PrepareOnly` to verify without starting or `-Rebuild` to regenerate data, train and evaluate from source. Rebuilding replaces generated artifacts and benchmark timings.

A fresh machine needs the packages installed before offline use. Internet access may be needed once for installation. No API keys, external AI services, model hub downloads or cloud accounts are needed for scanning. Do not copy the virtual environment between computers.

## Manual commands

Run these from the project root. Installation on a fresh machine uses an isolated environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The CSV, fitted pipelines and test reports are included. To reproduce them in order, run

```powershell
.\.venv\Scripts\python.exe -m data.generate_dataset
.\.venv\Scripts\python.exe -m data.validate_dataset
.\.venv\Scripts\python.exe -m ml.train
.\.venv\Scripts\python.exe -m ml.evaluate
```

Test or start the app with

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Use module commands from the project root so imports resolve. Restart after editing code. File watching is disabled on the main server. The prepared laptop environment shares already installed system packages and contains the missing libraries in `.venv`. The script checks pinned versions before launch.

[Verification record and screenshots](reports/verification.md)

## Using the interface

Choose **Scan an email** or scroll to the scanner. **Compare emails** opens the side-by-side view. Select the IntentGuard logo to return to the homepage.

The floating navigation bar moves to the bottom on smaller screens. Open the sliders next to the model status to select Full or Reduced motion. The operating system's reduced-motion setting takes priority. The background renders locally and uses a bundled still image if WebGL is unavailable.

[Homepage](docs/screenshots/home.png) · [Scanner](docs/screenshots/scanner.png) · [Phone](docs/screenshots/mobile.png)

The white tick on the score bar marks the trained decision threshold. Expand the explanation for highlighted passages and signed model contributions. The bars show absolute contribution size relative to the largest displayed term. The Guide also has a shortcut to try the OTP pair.

## Three-minute demo

1. On **Email Scanner**, choose **Benign email** and click **Analyze Email**. Repeat with **Simulated phishing** and **Security awareness**. Inspect the evidence and signed contributions. Download a text report.
2. In **Compare Emails**, choose **Similar words, different action**, click **Load Sample Pair**, then **Analyze Both Emails**. Change the second sentence manually and analyze again. The supplied labels disappear on manual edit.
3. Open **Model Performance**. Compare baseline and hybrid error counts. Explain the eight missed phishing messages. Use **Dataset Explorer** to inspect example E3011.
4. Show the metadata controls under **Scan History**. Use **How It Works** for the architecture.

See the [talk and 15 judge questions](docs/demo_script.md), [workbook answers](docs/workbook_answers.md), [architecture](docs/architecture.md) and [limitations](docs/limitations.md).

## Recorded synthetic benchmark

The generator uses fictional example.com identities and links. There are 150 benign and 150 simulated phishing originals plus 40 AI-authored rewrites, 20 per class. The edited CSV is a subset. There are 30 matched families across 11 topics. The deterministic split uses 200 training, 50 validation and 90 held-out test messages. The validation audit found seven high-similarity pairs within families and zero across families at cosine ≥ 0.80.

| Metric | Baseline | Hybrid scanner |
|---|---:|---:|
| Validation-selected threshold | 0.47 | 0.50 |
| Accuracy, n=90 | 84.44% | 91.11% |
| Precision | 41/51 · 80.39% | 37/37 · 100% |
| Recall, n=45 phishing | 91.11% | 82.22% |
| F1, n=90 | 85.42% | 90.24% |
| False positive rate, n=45 benign | 22.22% | 0.00% |
| False negative rate, n=45 phishing | 8.89% | 17.78% |
| Mean analysis time, n=90 | 4.77 ms | 6.03 ms |
| Maximum time, n=90 | 15.84 ms | 11.26 ms |
| Accuracy on 40 unfamiliar-style edits | 30/40 | 37/40 |
| Decisions unchanged after editing | 27/40 | 35/40 |

The hybrid met the false-alarm and benchmark latency goals but missed 90% recall. Six misses involved indirect scholarship charges or deposits, two involved abbreviated disclosure requests. The text baseline caught four more threats while producing ten more false alarms. Neither model met both detection goals. The small synthetic test set does not establish production performance. All rewrites are AI-authored, and there is no independent human-edited benchmark. The 40 unfamiliar-style examples are the same 40 rewrites.

The score is uncalibrated. Review warnings do not change the recorded classifier output. Timings measure one in-memory analysis with the fitted pipeline, excluding upload parsing, UI and database overhead. Hardware and load affect timings. These are the original evaluation results. The dashboard reads the current evaluation files after retraining.

## Project map

- `app.py` and `frontend/` contain the six screens and local visual assets.
- `backend/` contains safe parsing, context and sender rules, inference orchestration, comparison, report generation and SQLite.
- `ml/` contains the pipeline, training and independent evaluation commands.
- `data/` contains the generator, validator, full synthetic CSV and edited subset.
- `models/` contains two Joblib pipelines and their model manifest.
- `reports/` contains dataset validation, metrics JSON, confusion counts, every test prediction, errors, evaluation notes and JUnit results.
- `tests/` contains software and UI regression tests. These tests do not estimate accuracy.
- `scripts/` contains the PowerShell launcher and optional browser checks.

## Privacy and security

Use fictional data. The app binds to IPv4 loopback only. It reads a body up to 20,000 characters plus optional subject and addresses. Uploads must be UTF-8 TXT or readable EML up to 256 KiB. HTML email is converted to text. Editing an imported body removes original HTML link metadata. Link hosts are compared locally without following URLs. No attachment processing, delivery, authentication verification or semantic model is included.

SQLite defaults to `%LOCALAPPDATA%\IntentGuardAI\history.sqlite` on Windows. The metadata toggle controls new scans for the current session. No raw message, address, URL, token or evidence excerpt is stored in history. Reports omit message text. The database is unencrypted, shared by local sessions and persists until deleted. Clear active forms on shared devices. The prototype has no user accounts or access controls for network deployment.

Joblib can execute code during loading. Use only trusted artifacts. Manifest checks detect corruption but cannot authenticate a replaced manifest. For unknown sources, inspect the source and retrain locally before running the app. If an artifact check fails, use `-Rebuild` with trusted source. If a dashboard reports stale evaluation results, rerun `python -m ml.evaluate` in the project environment.

## Optional browser regression

The check uses Playwright for Python with its installed Chromium browser or Microsoft Edge. It visits a separate loopback server, uses fictional inputs and writes screenshots into ignored `qa-output/`. In one PowerShell terminal run

```powershell
.\.venv\Scripts\python.exe -m pip install playwright==1.50.0
$env:INTENTGUARD_DB = "$PWD\qa-output\browser.sqlite"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8503
```

In a second terminal run

```powershell
.\.venv\Scripts\python.exe scripts\browser_check.py
```

The browser test exercises navigation, uploads, scoring, comparison, plots, four downloads, mobile layout and console errors. The SQLite deletion tests use temporary files. Stop the QA server with Ctrl+C and close that terminal to discard its temporary environment setting.
