import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime
import json
import os
from pathlib import Path
import time
import requests


PHP_API_BASE_URL = os.getenv("PHP_API_BASE_URL", "http://127.0.0.1/floating_flavors_api").rstrip("/")
AI_CHATBOT_BASE_URL = os.getenv("AI_CHATBOT_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
SCENARIOS_FILE = Path(__file__).resolve().parents[1] / "scenarios" / "load_profiles.json"
REPORTS_DIR = Path(__file__).resolve().parents[1] / "reports"


def percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = min(len(sorted_vals) - 1, max(0, int(round((pct / 100.0) * (len(sorted_vals) - 1)))))
    return round(sorted_vals[idx], 2)


def hit_endpoint(name: str, method: str, url: str, json_body=None) -> dict:
    start = time.perf_counter()
    try:
        if method == "POST":
            r = requests.post(url, json=json_body, timeout=10)
        else:
            r = requests.get(url, timeout=10)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return {"endpoint": name, "status": r.status_code, "ok": r.status_code == 200, "ms": elapsed_ms}
    except Exception:
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return {"endpoint": name, "status": 0, "ok": False, "ms": elapsed_ms}


def main() -> int:
    parser = argparse.ArgumentParser(description="Controlled Floating Flavors load runner")
    parser.add_argument("--profile", default="smoke", choices=["smoke", "baseline", "ramp", "spike"])
    args = parser.parse_args()

    profiles = json.loads(SCENARIOS_FILE.read_text(encoding="utf-8"))["profiles"]
    cfg = profiles[args.profile]
    vus = int(cfg["virtual_users"])
    reqs_per_vu = int(cfg["requests_per_vu"])

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        probe = requests.get(f"{PHP_API_BASE_URL}/get_menu.php", timeout=3)
        if probe.status_code >= 500:
            raise RuntimeError("PHP server error")
    except Exception as exc:
        summary = {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "profile": args.profile,
            "status": "skipped",
            "reason": f"Local PHP backend not reachable at {PHP_API_BASE_URL}: {exc}",
        }
        (REPORTS_DIR / "performance_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(json.dumps(summary, indent=2))
        return 0

    targets = [
        ("GET get_menu.php", "GET", f"{PHP_API_BASE_URL}/get_menu.php", None),
        ("GET get_menu_for_booking.php", "GET", f"{PHP_API_BASE_URL}/get_menu_for_booking.php", None),
    ]
    try:
        if requests.post(f"{AI_CHATBOT_BASE_URL}/chat", json={"message": "hi", "role": "User", "user_id": 1}, timeout=2).status_code == 200:
            targets.append(("POST /chat", "POST", f"{AI_CHATBOT_BASE_URL}/chat", {"message": "hi", "role": "User", "user_id": 1}))
    except Exception:
        pass

    tasks = []
    for _ in range(vus * reqs_per_vu):
        for t in targets:
            tasks.append(t)

    t0 = time.perf_counter()
    results = []
    with ThreadPoolExecutor(max_workers=vus) as pool:
        futs = [pool.submit(hit_endpoint, *t) for t in tasks]
        for f in as_completed(futs):
            results.append(f.result())
    total_sec = max(0.001, time.perf_counter() - t0)

    latencies = sorted(r["ms"] for r in results)
    ok_count = sum(1 for r in results if r["ok"])
    summary = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "profile": args.profile,
        "status": "executed",
        "virtual_users": vus,
        "total_requests": len(results),
        "passed_requests": ok_count,
        "failed_requests": len(results) - ok_count,
        "error_rate_pct": round(((len(results) - ok_count) / max(1, len(results))) * 100.0, 2),
        "rps": round(len(results) / total_sec, 2),
        "min_ms": round(min(latencies), 2) if latencies else 0.0,
        "avg_ms": round(sum(latencies) / max(1, len(latencies)), 2),
        "p95_ms": percentile(latencies, 95),
        "max_ms": round(max(latencies), 2) if latencies else 0.0,
        "target_p95_ms": cfg["target_p95_ms"],
    }

    (REPORTS_DIR / "performance_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (REPORTS_DIR / "performance_raw.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["endpoint", "status", "ok", "ms"])
        writer.writeheader()
        writer.writerows(results)

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
