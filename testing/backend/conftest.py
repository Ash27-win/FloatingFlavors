import os
import subprocess
import sys
import time
import socket
from pathlib import Path
import bcrypt
import mysql.connector
import pytest
import requests

REPO_ROOT = Path(__file__).resolve().parents[2]
PHP_BACKEND_DIR = REPO_ROOT / "php-backend"
AI_BACKEND_DIR = REPO_ROOT / "ai-backend"

TEST_DB_HOST = os.getenv("TEST_DB_HOST", "127.0.0.1")
TEST_DB_PORT = int(os.getenv("TEST_DB_PORT", "3306"))
TEST_DB_USER = os.getenv("TEST_DB_USER", "root")
TEST_DB_PASSWORD = os.getenv("TEST_DB_PASSWORD", "")
SOURCE_DB_NAME = os.getenv("SOURCE_DB_NAME", "floating_flavors_db")
TEST_DB_NAME = os.getenv("TEST_DB_NAME", "floating_flavors_test")
TEST_JWT_SECRET = os.getenv(
    "TEST_JWT_SECRET",
    "test_jwt_secret_for_qa_only_32_bytes_minimum_key_123456",
)
PHP_TEST_PORT = int(os.getenv("PHP_TEST_PORT", "8085"))
PHP_TEST_BASE_URL = f"http://127.0.0.1:{PHP_TEST_PORT}"


def _wait_for_port(host: str, port: int, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def _setup_test_database():
    conn = mysql.connector.connect(
        host=TEST_DB_HOST,
        port=TEST_DB_PORT,
        user=TEST_DB_USER,
        password=TEST_DB_PASSWORD,
    )
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{TEST_DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")

    # Clone table schemas from source DB if empty
    cur.execute(f"SHOW TABLES FROM `{TEST_DB_NAME}`")
    existing_tables = {r[0] for r in cur.fetchall()}

    cur.execute(f"SHOW TABLES FROM `{SOURCE_DB_NAME}`")
    source_tables = [r[0] for r in cur.fetchall()]

    cur.execute(f"USE `{TEST_DB_NAME}`")
    cur.execute("SET FOREIGN_KEY_CHECKS=0")

    for tbl in source_tables:
        if tbl not in existing_tables:
            cur.execute(f"CREATE TABLE `{TEST_DB_NAME}`.`{tbl}` LIKE `{SOURCE_DB_NAME}`.`{tbl}`")
        else:
            cur.execute(f"TRUNCATE TABLE `{TEST_DB_NAME}`.`{tbl}`")

    cur.execute("SET FOREIGN_KEY_CHECKS=1")

    # Seed deterministic test accounts (Admin, User1, User2, Delivery1, Delivery2)
    pw_hash = bcrypt.hashpw(b"TestPass@123", bcrypt.gensalt()).decode("utf-8")
    users = [
        (1, "QA Admin", "qa_admin@floatingflavors.test", pw_hash, "Admin", 0),
        (2, "QA User One", "qa_user1@floatingflavors.test", pw_hash, "User", 100),
        (3, "QA User Two", "qa_user2@floatingflavors.test", pw_hash, "User", 50),
        (4, "QA Delivery One", "qa_delivery1@floatingflavors.test", pw_hash, "Delivery", 0),
        (5, "QA Delivery Two", "qa_delivery2@floatingflavors.test", pw_hash, "Delivery", 0),
    ]
    cur.executemany(
        "INSERT INTO users (id, name, email, password_hash, role, loyalty_points) VALUES (%s, %s, %s, %s, %s, %s)",
        users,
    )

    cur.execute(
        "INSERT INTO admins (id, full_name, email, phone, business_name, address, role, password_hash) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (1, "QA Admin", "qa_admin@floatingflavors.test", "9999999999", "Floating Flavors QA", "123 QA Street", "admin", pw_hash),
    )
    cur.execute(
        "INSERT INTO admin_notification_prefs (admin_id, new_order_alerts, low_stock_alerts, ai_insights, customer_feedback) VALUES (1, 1, 1, 1, 1)"
    )

    cur.executemany(
        "INSERT INTO delivery_profiles (user_id, tier, rating, vehicle_type, vehicle_number, is_verified, total_deliveries, phone) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        [
            (4, "Gold", 4.80, "Bike", "KA01AB1234", 1, 15, "9888888881"),
            (5, "Silver", 4.50, "Scooter", "KA01CD5678", 1, 5, "9888888882"),
        ],
    )

    # Seed menu_items
    cur.executemany(
        "INSERT INTO menu_items (id, name, description, price, category, image_url, is_available, stock, rating, review_count) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [
            (1, "Chicken Biryani", "Aromatic basmati rice with spiced chicken", 240.00, "Main Course", "uploads/menu/biryani.jpg", 1, 20, 4.7, 10),
            (2, "Paneer Butter Masala", "Creamy tomato gravy with cottage cheese", 210.00, "Main Course", "uploads/menu/paneer.jpg", 1, 15, 4.6, 8),
            (3, "Garlic Naan", "Soft flatbread with garlic butter", 50.00, "Breads", "uploads/menu/naan.jpg", 1, 50, 4.5, 5),
        ],
    )

    # Seed membership_plans
    cur.executemany(
        "INSERT INTO membership_plans (id, name, duration_months, price, discount_percent, priority_support, free_delivery, dedicated_manager, is_active, membership_code, discount_percentage) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [
            (1, "Silver", 1, 199.00, 5, 0, 1, 0, 1, "SILVER", 5),
            (2, "Gold", 3, 499.00, 10, 1, 1, 0, 1, "GOLD", 10),
        ],
    )

    # Seed user_addresses
    cur.executemany(
        "INSERT INTO user_addresses (id, user_id, pincode, city, house, area, landmark, is_default, label) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [
            (1, 2, "560001", "Bengaluru", "101", "MG Road", "Near Metro", 1, "Home"),
            (2, 3, "560002", "Bengaluru", "202", "Indiranagar", "Near Park", 1, "Home"),
        ],
    )

    cur.close()
    conn.close()


@pytest.fixture(scope="session")
def php_server():
    _setup_test_database()
    env = os.environ.copy()
    env["DB_HOST"] = TEST_DB_HOST
    env["DB_NAME"] = TEST_DB_NAME
    env["DB_USER"] = TEST_DB_USER
    env["DB_PASSWORD"] = TEST_DB_PASSWORD
    env["JWT_SECRET"] = TEST_JWT_SECRET

    proc = subprocess.Popen(
        ["php", "-S", f"127.0.0.1:{PHP_TEST_PORT}", "-t", str(PHP_BACKEND_DIR)],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if not _wait_for_port("127.0.0.1", PHP_TEST_PORT, timeout=10.0):
        proc.terminate()
        raise RuntimeError("Failed to start PHP test server on port " + str(PHP_TEST_PORT))

    yield PHP_TEST_BASE_URL

    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


@pytest.fixture(scope="session")
def tokens(php_server):
    creds = {
        "admin": ("qa_admin@floatingflavors.test", "TestPass@123", "Admin"),
        "user": ("qa_user1@floatingflavors.test", "TestPass@123", "User"),
        "user2": ("qa_user2@floatingflavors.test", "TestPass@123", "User"),
        "delivery": ("qa_delivery1@floatingflavors.test", "TestPass@123", "Delivery"),
        "delivery2": ("qa_delivery2@floatingflavors.test", "TestPass@123", "Delivery"),
    }
    result = {}
    for key, (email, pw, role) in creds.items():
        r = requests.post(
            f"{php_server}/login.php",
            json={"email": email, "password": pw, "role": role},
            timeout=5,
        )
        data = r.json()
        assert data.get("success") is True, f"Login failed for {key}: {data}"
        result[key] = data["data"]
    return result


@pytest.fixture()
def db_conn():
    conn = mysql.connector.connect(
        host=TEST_DB_HOST,
        port=TEST_DB_PORT,
        user=TEST_DB_USER,
        password=TEST_DB_PASSWORD,
        database=TEST_DB_NAME,
    )
    yield conn
    conn.close()


@pytest.fixture(scope="session")
def ai_client():
    sys.path.insert(0, str(AI_BACKEND_DIR))
    os.environ["DB_HOST"] = TEST_DB_HOST
    os.environ["DB_PORT"] = str(TEST_DB_PORT)
    os.environ["DB_USER"] = TEST_DB_USER
    os.environ["DB_PASSWORD"] = TEST_DB_PASSWORD
    os.environ["DB_NAME"] = TEST_DB_NAME
    from fastapi.testclient import TestClient
    from app.main import app

    return TestClient(app)
