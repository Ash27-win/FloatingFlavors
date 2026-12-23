import pytest

from website.config.playwright_config import get_role_credentials
from website.pages.base_page import WebBasePage


@pytest.mark.user
def test_user_portal_login_and_orders_screen(page):
    """Log in as User (when TEST_USER_* env vars are set) and verify home & orders routes."""
    email, password = get_role_credentials("user")
    if not email or not password:
        pytest.skip("TEST_USER_EMAIL / TEST_USER_PASSWORD not configured")

    wp = WebBasePage(page)
    wp.login(email, password)
    assert "/user/" in page.url

    wp.open("/user/orders")
    page.wait_for_timeout(800)
    assert "My Orders" in page.inner_text("body")


@pytest.mark.admin
def test_admin_portal_login_and_dashboard(page):
    """Log in as Admin (when TEST_ADMIN_* env vars are set) and verify dashboard."""
    email, password = get_role_credentials("admin")
    if not email or not password:
        pytest.skip("TEST_ADMIN_EMAIL / TEST_ADMIN_PASSWORD not configured")

    wp = WebBasePage(page)
    wp.login(email, password)
    assert "/admin/" in page.url


@pytest.mark.delivery
def test_delivery_portal_login_and_orders(page):
    """Log in as Delivery Partner (when TEST_DELIVERY_* env vars are set) and verify queue."""
    email, password = get_role_credentials("delivery")
    if not email or not password:
        pytest.skip("TEST_DELIVERY_EMAIL / TEST_DELIVERY_PASSWORD not configured")

    wp = WebBasePage(page)
    wp.login(email, password)
    assert "/delivery/" in page.url
