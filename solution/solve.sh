#!/bin/bash
set -euo pipefail

python3 /solution/solve.py

# BUG: deliberately wrong count to prove verifier catches bad output
python3 - <<'PY'
import json
from pathlib import Path
report = Path("/app/report.json")
data = json.loads(report.read_text())
data["total_requests"] = 999
report.write_text(json.dumps(data))
PY