param([switch]$PrepareOnly, [switch]$Rebuild)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$python = Join-Path $PWD '.venv\Scripts\python.exe'

function Invoke-IntentGuardPython {
    & $python @args
    if ($LASTEXITCODE -ne 0) { throw "IntentGuard command failed with code $LASTEXITCODE. See the output above." }
}

if (-not (Test-Path -LiteralPath $python)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.11 x64 and ensure python is available.' }
}
Invoke-IntentGuardPython -c "import sys; assert sys.version_info[:2] == (3,11), 'Use Python 3.11 for the pinned environment.'"
& $python -c "from importlib.metadata import distributions; from pathlib import Path; import sys; pins={d.name.lower()+'=='+d.version for d in distributions() if d.name}; sys.exit(not set(Path('requirements.txt').read_text().lower().splitlines())<=pins)"
if ($LASTEXITCODE -ne 0) {
    Invoke-IntentGuardPython -m pip install --disable-pip-version-check --timeout 120 -r requirements.txt
}
if ($Rebuild -or -not (Test-Path 'data\synthetic_emails.csv')) {
    Invoke-IntentGuardPython -m data.generate_dataset
}
Invoke-IntentGuardPython -m data.validate_dataset
$required = 'models\model_metadata.json','models\baseline_model.joblib','models\hybrid_model.joblib'
if ($Rebuild -or ($required | Where-Object { -not (Test-Path -LiteralPath $_) })) {
    Invoke-IntentGuardPython -m ml.train
}
Invoke-IntentGuardPython -c "import json, plotly, streamlit; from ml.pipeline import load; from config import DATA, MODELS, digest; load(); load('baseline'); assert json.loads((MODELS/'model_metadata.json').read_text())['dataset']==digest(DATA)[:12], 'Dataset differs from the model. Retrain and evaluate.'"
$files = 'reports\metrics.json','reports\predictions.csv','reports\misclassified.csv','reports\confusion_matrix.csv','reports\evaluation_report.md'
if ($Rebuild -or ($files | Where-Object { -not (Test-Path -LiteralPath $_) }) -or ((Get-Content 'reports\metrics.json' -Raw | ConvertFrom-Json).metadata.version -ne (Get-Content 'models\model_metadata.json' -Raw | ConvertFrom-Json).version)) {
    Invoke-IntentGuardPython -m ml.evaluate
}
Write-Host 'IntentGuard AI is ready.'
if (-not $PrepareOnly) {
    Write-Host 'Open http://127.0.0.1:8501 in your browser. Press Ctrl+C to stop.'
    Invoke-IntentGuardPython -m streamlit run app.py
}
