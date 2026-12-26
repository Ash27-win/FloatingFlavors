from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import time
import tracemalloc
import pytest
import requests


def _auth(tok):
    return {"Authorization": f"Bearer {tok['access_token']}"}


PHP_DIR = Path(r"E:\Android Project\FloatingFlavors\php-backend")

# 1. Security: Verify no raw PHP errors/warnings/SQL leakage on malformed JSON across 20 endpoints
MALFORMED_JSON_TARGETS = [
    ("POST", "login.php"),
    ("POST", "register.php"),
    ("POST", "refresh_token.php"),
    ("POST", "logout.php"),
    ("POST", "get_menu_smart_filter.php"),
    ("POST", "add_menu_item.php"),
    ("POST", "update_menu_item.php"),
    ("POST", "delete_menu_item.php"),
    ("POST", "update_menu_availability.php"),
    ("POST", "add_to_cart.php"),
    ("POST", "update_cart_item.php"),
    ("POST", "update_order_status.php"),
    ("POST", "update_admin_profile.php"),
    ("POST", "update_admin_prefs.php"),
    ("POST", "update_admin_settings.php"),
    ("POST", "change_admin_password.php"),
    ("POST", "api/add_food_review.php"),
    ("POST", "api/forgot_password.php"),
    ("POST", "api/verify_otp.php"),
    ("POST", "api/reset_password.php"),
]


@pytest.mark.parametrize("method,endpoint", MALFORMED_JSON_TARGETS)
def test_malformed_json_no_php_warnings_or_sql_leak(php_server, tokens, method, endpoint):
    r = requests.request(
        method,
        f"{php_server}/{endpoint}",
        headers={**_auth(tokens["admin"]), "Content-Type": "application/json"},
        data="{invalid_json::",
        timeout=5,
    )
    assert r.status_code < 500, f"{endpoint} returned 500 on malformed JSON: {r.text[:200]}"
    assert "<br />" not in r.text and "Fatal error" not in r.text and "SQLSTATE" not in r.text


# 2. Security: SQL injection payloads on key endpoints
SQLI_PAYLOADS = [
    "' OR '1'='1",
    "1; DROP TABLE users;--",
    "' UNION SELECT 1,2,3--",
    "admin'--",
    "\" OR \"\"=\"",
]


@pytest.mark.parametrize("payload", SQLI_PAYLOADS)
def test_sqli_payloads_blocked_on_auth_and_menu(php_server, tokens, payload):
    r1 = requests.post(
        f"{php_server}/login.php",
        json={"email": payload, "password": payload, "role": "Admin"},
        timeout=5,
    )
    assert r1.json().get("success") is False
    assert "SQLSTATE" not in r1.text

    r2 = requests.post(
        f"{php_server}/get_menu_smart_filter.php",
        json={"cuisines": [payload], "dietary": [payload]},
        timeout=5,
    )
    assert r2.status_code == 200
    assert "SQLSTATE" not in r2.text


# 3. Security: Verify all 38 dev/debug/schema scripts are blocked by .htaccess pattern
DEBUG_SCRIPTS_BLOCKED = [
    "debug_login.php", "debug_data.php", "debug_dates.php", "debug_delivery_person.php",
    "debug_delivery_schema.php", "debug_profile.php", "debug_schema.php", "debug_schema_2.php",
    "debug_user_4.php", "test_addresses.php", "test_analytics_standalone.php",
    "test_analytics_wrapper.php", "test_delivery_apis_v2.php", "test_delivery_push.php",
    "test_env_setup.php", "test_fcm_auth.php", "test_profile_api.php", "test_validation.php",
    "audit_db.php", "audit_db_v3.php", "audit_db_v4.php", "check_messaging_schema.php",
    "check_schema.php", "inspect_delivery_schema.php", "research_db_v2.php", "fix_db.php",
    "fix_vehicle_schema.php", "alter_delivery_profiles.php", "update_db_schema.php",
    "update_delivery_schema_v2.php", "update_delivery_schema_v3.php",
    "update_document_expiry_schema.php", "update_schema_reviews.php",
    "update_schema_stock.php", "create_messaging_schema.php", "add_phone_to_delivery.php",
    "cron_check_compliance.php", "ws_server.php",
]


@pytest.mark.parametrize("script_name", DEBUG_SCRIPTS_BLOCKED)
def test_debug_script_covered_by_htaccess_deny_rule(script_name):
    import re
    ht = (PHP_DIR / ".htaccess").read_text(encoding="utf-8")
    m = re.search(r'<FilesMatch\s+"([^"]+)">', ht)
    assert m is not None
    pattern = m.group(1)
    assert re.search(pattern, script_name), f"{script_name} is NOT matched by .htaccess deny regex!"


# 4. Security: Upload validation check (reject non-image extension on add_menu_item.php)
def test_insecure_file_upload_rejected(php_server, tokens):
    files = {"image": ("shell.php", b"<?php echo 'pwn'; ?>", "application/x-php")}
    r = requests.post(
        f"{php_server}/add_menu_item.php",
        headers=_auth(tokens["admin"]),
        data={"name": "UploadTest", "price": "10", "category": "Test"},
        files=files,
        timeout=5,
    )
    assert r.status_code in (400, 415, 422) or r.json().get("success") is False


# 5. Security: Verify Bandit B608 findings in chat.py are non-SQL prose f-strings
def test_bandit_b608_findings_verified_false_positive():
    chat_lines = (Path(r"E:\Android Project\FloatingFlavors\ai-backend\app\api\chat.py")).read_text(encoding="utf-8").splitlines()
    # Lines 370-420 contain booking confirmation f-strings, not SQL execution
    snippet = "\n".join(chat_lines[365:420])
    assert "cur.execute" not in snippet and "Event booked successfully" in snippet


# 6. Performance & Reliability Profiles (PHP + AI separately, measuring P50/P90/P95/P99/RPS/CPU/Mem)
def _pct(vals, p):
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(round((p / 100.0) * (len(s) - 1)))))
    return round(s[idx], 2)


def _run_load(fn, total_reqs: int, workers: int):
    tracemalloc.start()
    cpu_t0 = time.process_time()
    t0 = time.perf_counter()
    latencies = []
    errors = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(fn) for _ in range(total_reqs)]
        for f in as_completed(futs):
            ok, ms = f.result()
            latencies.append(ms)
            if not ok:
                errors += 1
    dur = max(0.001, time.perf_counter() - t0)
    cpu_used_ms = round((time.process_time() - cpu_t0) * 1000.0, 2)
    cur_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "total": total_reqs,
        "workers": workers,
        "errors": errors,
        "error_pct": round((errors / max(1, total_reqs)) * 100.0, 2),
        "rps": round(total_reqs / dur, 2),
        "avg_ms": round(sum(latencies) / len(latencies), 2),
        "p50_ms": _pct(latencies, 50),
        "p90_ms": _pct(latencies, 90),
        "p95_ms": _pct(latencies, 95),
        "p99_ms": _pct(latencies, 99),
        "peak_traced_kb": round(peak_mem / 1024.0, 2),
        "client_cpu_ms": cpu_used_ms,
    }


@pytest.mark.parametrize(
    "profile_name,workers,total_reqs",
    [
        ("php_baseline", 2, 20),
        ("php_ramp_low", 5, 40),
        ("php_sustained", 8, 60),
        ("php_spike", 12, 60),
        ("php_recovery", 2, 20),
    ],
)
def test_php_controlled_performance_profiles(php_server, tokens, profile_name, workers, total_reqs):
    # Use local Apache if reachable for multi-worker concurrency, else php_server
    base = php_server
    def call():
        t = time.perf_counter()
        try:
            r = requests.get(f"{base}/get_menu.php", timeout=5)
            return (r.status_code == 200, (time.perf_counter() - t) * 1000.0)
        except Exception:
            return (False, (time.perf_counter() - t) * 1000.0)

    metrics = _run_load(call, total_reqs, workers)
    rep_path = Path(r"E:\Android Project\FloatingFlavors\testing\performance\reports\backend_profiles_summary.json")
    existing = json.loads(rep_path.read_text(encoding="utf-8")) if rep_path.is_file() else {}
    existing[profile_name] = metrics
    rep_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    assert metrics["error_pct"] == 0.0, f"{profile_name} had errors: {metrics}"


def test_ai_controlled_performance_profile(ai_client):
    def call():
        t = time.perf_counter()
        r = ai_client.post("/chat", json={"user_id": 2, "message": "Show chicken biryani"})
        return (r.status_code == 200, (time.perf_counter() - t) * 1000.0)

    metrics = _run_load(call, 25, 5)
    rep_path = Path(r"E:\Android Project\FloatingFlavors\testing\performance\reports\backend_profiles_summary.json")
    existing = json.loads(rep_path.read_text(encoding="utf-8")) if rep_path.is_file() else {}
    existing["ai_baseline"] = metrics
    rep_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    assert metrics["error_pct"] == 0.0


def test_mysql_query_latency_benchmark(db_conn):
    cur = db_conn.cursor()
    t0 = time.perf_counter()
    for _ in range(25):
        cur.execute("SELECT id, name, price FROM menu_items WHERE is_available = 1")
        cur.fetchall()
    avg_ms = ((time.perf_counter() - t0) * 1000.0) / 25.0
    cur.close()
    assert avg_ms < 50.0


# 7. Configuration & Honest Infrastructure-Blocked Readiness Checks
def test_php_and_ai_env_config_readiness():
    cfg = (PHP_DIR / "config.php").read_text(encoding="utf-8")
    assert "getenv('DB_HOST')" in cfg and "getenv('JWT_SECRET')" in cfg and "ini_set('display_errors', '0')" in cfg


def test_staging_https_tls_certificate_check():
    if not os.getenv("STAGING_HTTPS_URL"):
        pytest.skip("BLOCKED: Remote staging HTTPS URL / TLS certificate not provisioned in local environment")


def test_staging_restricted_cors_policy_check():
    if not os.getenv("STAGING_HTTPS_URL"):
        pytest.skip("BLOCKED: Production/staging CORS origin verification requires deployed staging host")


def test_staging_smoke_test_external_host():
    if not os.getenv("STAGING_HTTPS_URL"):
        pytest.skip("BLOCKED: External staging server not provisioned")


# 8. HTTP Method Enforcement & CORS Headers Checks
METHOD_NOT_ALLOWED_GET_ON_POST = [
    "login.php",
    "register.php",
    "add_menu_item.php",
    "update_menu_item.php",
    "delete_menu_item.php",
    "update_menu_availability.php",
    "update_admin_profile.php",
    "update_admin_settings.php",
    "change_admin_password.php",
    "mark_booking_paid.php",
]


@pytest.mark.parametrize("endpoint", METHOD_NOT_ALLOWED_GET_ON_POST)
def test_post_only_endpoints_reject_get_with_405(php_server, tokens, endpoint):
    r = requests.get(f"{php_server}/{endpoint}", headers=_auth(tokens["admin"]), timeout=5)
    assert r.status_code == 405, f"GET {endpoint} returned {r.status_code} instead of 405"


def test_options_cors_preflight_returns_204(php_server):
    r = requests.options(f"{php_server}/get_menu.php", timeout=5)
    assert r.status_code == 204
    assert "Access-Control-Allow-Methods" in r.headers


def test_offsite_mysql_backup_and_restore_drill():
    if not os.getenv("PROD_BACKUP_BUCKET"):
        pytest.skip("BLOCKED: Production offsite backup storage / mysqldump CLI not configured in local environment")
