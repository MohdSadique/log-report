#!/usr/bin/env python3
import json
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path

TASK = Path(__file__).resolve().parents[1]
SIM = Path(__file__).resolve().parent


def write_oracle_report(app_dir: Path) -> None:
    paths, ips, total = Counter(), set(), 0
    with open(app_dir / "access.log") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            ips.add(line.split()[0])
            m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
            if m:
                paths[m.group(1)] += 1
    (app_dir / "report.json").write_text(
        json.dumps(
            {
                "total_requests": total,
                "unique_ips": len(ips),
                "top_path": paths.most_common(1)[0][0],
            }
        )
    )


def run_verifier(run_dir: Path) -> None:
    logs = run_dir / "logs" / "verifier"
    logs.mkdir(parents=True, exist_ok=True)
    tests = run_dir / "tests"
    tests.mkdir(parents=True, exist_ok=True)
    app = run_dir / "app"
    app.mkdir(parents=True, exist_ok=True)

    shutil.copy(TASK / "environment" / "access.log", app / "access.log")
    test_src = (TASK / "tests" / "test_outputs.py").read_text().replace(
        'Path("/app/report.json")', f'Path("{app / "report.json"}")'
    )
    (tests / "test_outputs.py").write_text(test_src)

    ctrf = logs / "ctrf.json"
    reward = logs / "reward.txt"
    proc = subprocess.run(
        [
            "python3",
            "-m",
            "pytest",
            f"--ctrf={ctrf}",
            str(tests / "test_outputs.py"),
            "-rA",
        ],
        capture_output=True,
        text=True,
    )
    reward.write_text("1\n" if proc.returncode == 0 else "0\n")


def summarize(run_dir: Path, label: str) -> None:
    ctrf = json.loads((run_dir / "logs" / "verifier" / "ctrf.json").read_text())
    results = ctrf.get("results", ctrf)
    summary = results.get("summary", {})
    reward = (run_dir / "logs" / "verifier" / "reward.txt").read_text().strip()

    print(f"========== {label} ==========")
    print("reward.txt:")
    print(reward)
    print()
    print("ctrf summary:")
    print(f"status: {summary.get('status')}")
    print(
        f"tests: {summary.get('tests')} | passed: {summary.get('passed')} | "
        f"failed: {summary.get('failed')} | skipped: {summary.get('skipped')}"
    )
    for t in results.get("tests", []):
        print(f"  {t.get('status', '?'):>7}  {t.get('name', '?')}")
    print()


def main() -> None:
    oracle = SIM / "oracle"
    nop = SIM / "nop"
    for d in (oracle, nop):
        if d.exists():
            shutil.rmtree(d)

    oracle.mkdir(parents=True)
    (oracle / "app").mkdir(parents=True)
    shutil.copy(TASK / "environment" / "access.log", oracle / "app" / "access.log")
    write_oracle_report(oracle / "app")
    run_verifier(oracle)

    nop.mkdir(parents=True)
    run_verifier(nop)

    summarize(oracle, "oracle (-a oracle)")
    summarize(nop, "nop (--agent nop)")


if __name__ == "__main__":
    main()
