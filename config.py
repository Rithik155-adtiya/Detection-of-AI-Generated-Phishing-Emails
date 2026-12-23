from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "synthetic_emails.csv"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
VERSION = "1.0.0"
MAX_TEXT = 20000
MAX_UPLOAD = 262144


def digest(path):
    return sha256(path.read_bytes()).hexdigest()
