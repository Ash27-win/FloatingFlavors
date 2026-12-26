import json
import os
import subprocess
from pathlib import Path
import pytest
import requests

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.conftest import (
    PHP_BACKEND_DIR,
    TEST_DB_HOST,
    TEST_DB_NAME,
    TEST_DB_PASSWORD,
    TEST_DB_PORT,
    TEST_DB_USER,
    TEST_JWT_SECRET,
    php_server,
    tokens,
    db_conn,
)  # noqa: F401


def _auth(tok):
    return {"Authorization": f"Bearer {tok['access_token']}"}


def test_missing_env_vars_in_production_fail_safely():
    env = os.environ.copy()
    env["APP_ENV"] = "production"
    for k in ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD", "JWT_SECRET"):
        env.pop(k, None)

    proc = subprocess.run(
        ["php", str(PHP_BACKEND_DIR / "config.php")],
        env=env,
        capture_output=True,
        text=True,
        timeout=5,
    )
    body = json.loads(proc.stdout)
    assert body["success"] is False
    assert "configuration error" in body["message"].lower()
    assert "3807c08757" not in proc.stdout and "floating_flavors_db" not in proc.stdout


def test_missing_jwt_secret_in_production_fails_safely():
    env = os.environ.copy()
    env["APP_ENV"] = "production"
    env["DB_HOST"] = TEST_DB_HOST
    env["DB_NAME"] = TEST_DB_NAME
    env["DB_USER"] = TEST_DB_USER
    env["DB_PASSWORD"] = TEST_DB_PASSWORD
    env.pop("JWT_SECRET", None)

    proc = subprocess.run(
        ["php", str(PHP_BACKEND_DIR / "config.php")],
        env=env,
        capture_output=True,
        text=True,
        timeout=5,
    )
    body = json.loads(proc.stdout)
    assert body["success"] is False
    assert "3807c08757" not in proc.stdout


def test_upload_delivery_document_rejects_php_polyglot_extension(php_server, tokens):
    # Even with valid PDF magic header, non-PDF/image must not save .php; and invalid MIME rejected
    r_bad = requests.post(
        f"{php_server}/upload_delivery_document.php",
        headers=_auth(tokens["delivery"]),
        data={"type": "VEHICLE_RC"},
        files={"file": ("shell.php", b"<?php echo 1; ?>", "application/x-php")},
        timeout=5,
    )
    assert r_bad.status_code == 400
    assert r_bad.json()["success"] is False

    # Valid PDF header with deceptive .php filename -> must still save as .pdf, NEVER .php
    r_poly = requests.post(
        f"{php_server}/api/delivery/upload_document.php",
        headers=_auth(tokens["delivery"]),
        data={"document_type": "VEHICLE_RC"},
        files={"document_file": ("exploit.php", b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n", "application/pdf")},
        timeout=5,
    )
    assert r_poly.status_code == 200
    assert r_poly.json()["success"] is True
    assert r_poly.json()["data"]["document_url"].endswith(".pdf")


def test_upload_vehicle_image_rejects_non_image(php_server, tokens):
    r = requests.post(
        f"{php_server}/upload_vehicle_image.php",
        headers=_auth(tokens["delivery"]),
        files={"vehicle_image": ("evil.php", b"<?php system('id'); ?>", "application/x-php")},
        timeout=5,
    )
    assert r.status_code == 400
    assert r.json()["success"] is False


def test_delivery_logout_pdo_no_fatal_error(php_server, tokens):
    r = requests.post(
        f"{php_server}/delivery_logout.php",
        headers=_auth(tokens["delivery"]),
        json={"delivery_partner_id": 4},
        timeout=5,
    )
    assert r.status_code == 200
    assert r.json()["success"] is True


def test_mark_booking_paid_ownership_and_duplicate_prevention(php_server, tokens, db_conn):
    cur = db_conn.cursor()
    cur.execute(
        "INSERT INTO event_bookings (user_id, booking_type, event_type, event_name, people_count, event_date, status) VALUES (2, 'EVENT', 'Birthday', 'Pay Gate QA', 20, '2026-12-30', 'CONFIRMED')"
    )
    db_conn.commit()
    bid = cur.lastrowid
    cur.close()

    # User2 cannot pay User1's booking
    r_idor = requests.post(
        f"{php_server}/mark_booking_paid.php",
        headers=_auth(tokens["user2"]),
        data={"booking_id": bid, "txn_id": f"TXN_IDOR_{bid}", "method": "UPI"},
        timeout=5,
    )
    assert r_idor.status_code == 403

    # User1 pays once -> 200
    r_ok = requests.post(
        f"{php_server}/mark_booking_paid.php",
        headers=_auth(tokens["user"]),
        data={"booking_id": bid, "txn_id": f"TXN_OK_{bid}", "method": "UPI"},
        timeout=5,
    )
    assert r_ok.status_code == 200 and r_ok.json()["success"] is True

    # Duplicate payment for same booking -> 409
    r_dup = requests.post(
        f"{php_server}/mark_booking_paid.php",
        headers=_auth(tokens["user"]),
        data={"booking_id": bid, "txn_id": f"TXN_OK_{bid}_2", "method": "UPI"},
        timeout=5,
    )
    assert r_dup.status_code == 409


def test_otp_expiration_and_replay_prevention(php_server, db_conn):
    cur = db_conn.cursor()
    # Expired OTP
    cur.execute(
        "INSERT INTO password_reset_otp (email, otp, expires_at, is_used) VALUES ('qa_user1@floatingflavors.test', '111222', DATE_SUB(NOW(), INTERVAL 5 MINUTE), 0)"
    )
    # Valid OTP
    cur.execute(
        "INSERT INTO password_reset_otp (email, otp, expires_at, is_used) VALUES ('qa_user1@floatingflavors.test', '333444', DATE_ADD(NOW(), INTERVAL 10 MINUTE), 0)"
    )
    db_conn.commit()
    cur.close()

    r_exp = requests.post(
        f"{php_server}/api/verify_otp.php",
        json={"email": "qa_user1@floatingflavors.test", "otp": "111222"},
        timeout=5,
    )
    assert r_exp.json()["success"] is False

    # Valid OTP succeeds once
    r_val = requests.post(
        f"{php_server}/api/verify_otp.php",
        json={"email": "qa_user1@floatingflavors.test", "otp": "333444"},
        timeout=5,
    )
    assert r_val.json()["success"] is True

    # Replay of same OTP fails
    r_rep = requests.post(
        f"{php_server}/api/verify_otp.php",
        json={"email": "qa_user1@floatingflavors.test", "otp": "333444"},
        timeout=5,
    )
    assert r_rep.json()["success"] is False


def test_newly_secured_booking_and_tracking_endpoints_require_auth(php_server, tokens):
    for ep in [
        "delivery_tracking.php?order_id=1",
        "get_route.php?start_lat=12.9&start_lng=77.5&end_lat=12.95&end_lng=77.6",
        "get_booking_menu_items.php?booking_id=1",
        "get_booking_menu_summary.php?booking_id=1",
    ]:
        assert requests.get(f"{php_server}/{ep}", timeout=5).status_code == 401
    assert requests.post(f"{php_server}/save_booking_menu.php", json={"booking_id": 1, "items": []}, timeout=5).status_code == 401
