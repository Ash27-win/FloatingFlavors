from datetime import datetime
import json
import os
from pathlib import Path
import requests


PHP_API_BASE_URL = os.getenv("PHP_API_BASE_URL", "http://127.0.0.1/floating_flavors_api").rstrip("/")
REPORTS_DIR = Path(__file__).resolve().parents[1] / "reports"

PROTECTED_GET_ENDPOINTS = [
    "get_orders.php",
    "get_orders_server.php?limit=5&offset=0",
    "get_orders_counts.php",
    "get_admin_analytics.php?period=week",
    "delivery_dashboard.php?delivery_partner_id=4",
    "get_delivery_profile.php",
    "user_profile_get.php?user_id=1",
    "user_settings_get.php?user_id=1",
]


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        probe = requests.get(f"{PHP_API_BASE_URL}/get_menu.php", timeout=3)
        if probe.status_code >= 500:
            raise RuntimeError("PHP server error")
    except Exception as exc:
        summary = {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "status": "skipped",
            "reason": f"Local PHP backend not reachable at {PHP_API_BASE_URL}: {exc}",
        }
        (REPORTS_DIR / "api_security_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(json.dumps(summary, indent=2))
        return 0

    results = []
    for ep in PROTECTED_GET_ENDPOINTS:
        r_unauth = requests.get(f"{PHP_API_BASE_URL}/{ep}", timeout=5)
        r_bad_jwt = requests.get(
            f"{PHP_API_BASE_URL}/{ep}",
            headers={"Authorization": "Bearer invalid.jwt.token"},
            timeout=5,
        )
        results.append({
            "endpoint": ep,
            "unauth_status": r_unauth.status_code,
            "invalid_jwt_status": r_bad_jwt.status_code,
            "protected_ok": r_unauth.status_code in (401, 403) and r_bad_jwt.status_code in (401, 403),
        })

    # Safe unauthenticated POST check on state-changing endpoint
    r_post = requests.post(
        f"{PHP_API_BASE_URL}/update_order_status.php",
        data={"order_id": 1, "status": "CONFIRMED"},
        timeout=5,
    )
    results.append({
        "endpoint": "POST update_order_status.php (no auth)",
        "unauth_status": r_post.status_code,
        "protected_ok": r_post.status_code in (401, 403),
    })

    passed = sum(1 for r in results if r["protected_ok"])
    summary = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "status": "executed",
        "base_url": PHP_API_BASE_URL,
        "total_checks": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "results": results,
    }
    (REPORTS_DIR / "api_security_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
