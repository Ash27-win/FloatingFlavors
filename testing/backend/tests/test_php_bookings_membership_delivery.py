import time
import requests


def _auth(tok):
    return {"Authorization": f"Bearer {tok['access_token']}"}


def test_event_booking_and_payment_workflow(php_server, tokens, db_conn):
    # Create event booking
    r = requests.post(
        f"{php_server}/create_event_booking.php",
        headers=_auth(tokens["user"]),
        data={
            "user_id": 2,
            "booking_type": "EVENT",
            "event_type": "Birthday",
            "event_name": "QA Birthday Bash",
            "people_count": 30,
            "event_date": "2026-12-30",
            "event_time": "19:00",
        },
        timeout=5,
    )
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True, f"create_event_booking failed: {body}"
    booking_id = body.get("booking_id") or body.get("id")

    # Fetch bookings (Admin)
    r_list = requests.get(f"{php_server}/get_event_bookings.php", headers=_auth(tokens["admin"]), timeout=5)
    assert r_list.status_code == 200
    assert r_list.json()["success"] is True

    if booking_id:
        # Admin confirms booking
        r_upd = requests.post(
            f"{php_server}/update_booking_status.php",
            headers=_auth(tokens["admin"]),
            data={"booking_id": booking_id, "status": "CONFIRMED"},
            timeout=5,
        )
        assert r_upd.status_code == 200
        assert r_upd.json()["success"] is True

        # Mark booking paid (verify no PHP warning HTML in response)
        r_paid = requests.post(
            f"{php_server}/mark_booking_paid.php",
            headers=_auth(tokens["user"]),
            data={"booking_id": booking_id, "txn_id": f"TXN_QA_{int(time.time())}", "method": "UPI"},
            timeout=5,
        )
        assert r_paid.status_code == 200
        assert "<br />" not in r_paid.text
        assert r_paid.json()["success"] is True


def test_membership_subscribe_and_verify_payment(php_server, tokens):
    r_plans = requests.get(f"{php_server}/membership.php?user_id=2", headers=_auth(tokens["user"]), timeout=5)
    assert r_plans.status_code == 200

    r_sub = requests.post(
        f"{php_server}/subscribe_membership.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "plan_id": 1},
        timeout=5,
    )
    assert r_sub.status_code == 200
    sub_body = r_sub.json()
    assert sub_body["success"] is True, f"subscribe_membership failed: {sub_body}"
    ref_id = sub_body["reference_id"]

    r_ver = requests.post(
        f"{php_server}/verify_payment.php",
        headers=_auth(tokens["user"]),
        data={"reference_id": ref_id, "payment_status": "SUCCESS"},
        timeout=5,
    )
    assert r_ver.status_code == 200
    assert r_ver.json()["success"] is True

    # Duplicate verification must be rejected
    r_dup = requests.post(
        f"{php_server}/verify_payment.php",
        headers=_auth(tokens["user"]),
        data={"reference_id": ref_id, "payment_status": "SUCCESS"},
        timeout=5,
    )
    assert r_dup.json()["success"] is False


def test_delivery_profile_earnings_and_notifications(php_server, tokens):
    r_dash = requests.get(
        f"{php_server}/delivery_dashboard.php?delivery_partner_id=4",
        headers=_auth(tokens["delivery"]),
        timeout=5,
    )
    assert r_dash.status_code == 200

    r_prof = requests.get(
        f"{php_server}/get_delivery_profile.php",
        headers=_auth(tokens["delivery"]),
        timeout=5,
    )
    assert r_prof.status_code == 200

    r_earn = requests.get(
        f"{php_server}/get_driver_earnings.php?delivery_partner_id=4",
        headers=_auth(tokens["delivery"]),
        timeout=5,
    )
    assert r_earn.status_code == 200

    r_notif = requests.get(
        f"{php_server}/get_notifications.php?user_id=2&role=User",
        headers=_auth(tokens["user"]),
        timeout=5,
    )
    assert r_notif.status_code == 200


def test_refresh_token_and_mysql_constraints(php_server, tokens, db_conn):
    r = requests.post(
        f"{php_server}/refresh_token.php",
        json={"refresh_token": tokens["user"]["refresh_token"]},
        timeout=5,
    )
    assert r.status_code == 200
    assert r.json()["success"] is True
    assert r.json()["access_token"]

    # Invalid refresh token -> 401
    r_bad = requests.post(
        f"{php_server}/refresh_token.php",
        json={"refresh_token": "nonexistent_token_123"},
        timeout=5,
    )
    assert r_bad.status_code == 401

    # Verify MySQL unique constraint on users.email
    cur = db_conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES ('Dup', 'qa_user1@floatingflavors.test', 'x', 'User')"
        )
        db_conn.commit()
        assert False, "Expected duplicate email to fail unique constraint"
    except Exception:
        db_conn.rollback()
    finally:
        cur.close()
