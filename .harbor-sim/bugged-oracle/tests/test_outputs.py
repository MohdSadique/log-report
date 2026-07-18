import json
from pathlib import Path

REPORT = Path("/Users/sadique/Downloads/log-report/.harbor-sim/bugged-oracle/app/report.json")
EXPECTED = {
    "total_requests": 6,
    "unique_ips": 3,
    "top_path": "/index.html",
}


def test_report_exists():
    """The agent produced a report file at the required path."""
    assert REPORT.exists(), "no report.json found at /app/report.json"


def test_report_valid_json():
    """The report file contains valid JSON."""
    json.loads(REPORT.read_text())


def test_total_requests():
    """The report counts every non-empty log line."""
    data = json.loads(REPORT.read_text())
    assert data["total_requests"] == EXPECTED["total_requests"]


def test_unique_ips():
    """The report counts distinct client IP addresses."""
    data = json.loads(REPORT.read_text())
    assert data["unique_ips"] == EXPECTED["unique_ips"]


def test_top_path():
    """The report identifies the most requested path."""
    data = json.loads(REPORT.read_text())
    assert data["top_path"] == EXPECTED["top_path"]
