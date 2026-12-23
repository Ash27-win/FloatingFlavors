from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parents[3]
REPORTS_DIR = Path(__file__).resolve().parents[1] / "reports"

SECRET_PATTERNS = [
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Private Key Block", re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Generic Bearer/API Secret Literal", re.compile(r"(?i)(api_key|secret_key|jwt_secret)\s*=\s*['\"][A-Za-z0-9_\-]{16,}['\"]")),
]


def run_bandit() -> dict:
    ai_app = REPO_ROOT / "ai-backend" / "app"
    if not ai_app.is_dir():
        return {"status": "skipped", "reason": "ai-backend/app not found"}

    out_json = REPORTS_DIR / "bandit_report.json"
    cmd = [sys.executable, "-m", "bandit", "-r", str(ai_app), "-f", "json", "-o", str(out_json), "-q"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if out_json.is_file():
        data = json.loads(out_json.read_text(encoding="utf-8"))
        metrics = data.get("metrics", {}).get("_totals", {})
        return {
            "status": "executed",
            "exit_code": proc.returncode,
            "high": metrics.get("SEVERITY.HIGH", 0),
            "medium": metrics.get("SEVERITY.MEDIUM", 0),
            "low": metrics.get("SEVERITY.LOW", 0),
            "report": str(out_json.relative_to(REPO_ROOT)),
        }
    return {"status": "error", "stderr": proc.stderr[:300]}


def scan_for_secrets() -> list[dict]:
    findings = []
    targets = [
        REPO_ROOT / "web-app" / "src",
        REPO_ROOT / "php-backend",
        REPO_ROOT / "ai-backend" / "app",
        REPO_ROOT / "android-frontend" / "app" / "src" / "main",
    ]
    exts = {".py", ".php", ".ts", ".tsx", ".kt", ".js", ".env"}
    for base in targets:
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in exts:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            for idx, line in enumerate(text.splitlines(), start=1):
                for label, pattern in SECRET_PATTERNS:
                    if pattern.search(line):
                        findings.append({
                            "rule": label,
                            "file": str(path.relative_to(REPO_ROOT)),
                            "line": idx,
                        })
    return findings


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    bandit_res = run_bandit()
    secret_findings = scan_for_secrets()
    summary = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "bandit": bandit_res,
        "secret_scan_findings_count": len(secret_findings),
        "secret_scan_findings": secret_findings,
    }
    out = REPORTS_DIR / "static_security_summary.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
