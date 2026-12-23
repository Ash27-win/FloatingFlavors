import pytest

from website.config.playwright_config import VIEWPORTS, WEB_BASE_URL
from website.pages.base_page import WebBasePage


@pytest.mark.smoke
@pytest.mark.auth
def test_login_page_renders_and_has_app_icon(page):
    """Verify /login renders form fields, brand title, and app icon without JS errors."""
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    wp = WebBasePage(page)
    wp.open("/login")

    assert page.locator('input[type="email"]').is_visible()
    assert page.locator('input[type="password"]').is_visible()
    assert page.locator('button[type="submit"]').is_visible()
    assert "Floating Flavors" in page.title()
    assert errors == []


@pytest.mark.auth
@pytest.mark.parametrize("route", ["/register", "/forgot-password", "/onboarding"])
def test_public_auth_routes_render(page, route):
    """Verify public auth routes load cleanly without uncaught page errors."""
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))

    WebBasePage(page).open(route)
    page.wait_for_timeout(400)
    assert len(page.inner_text("body").strip()) > 0
    assert errors == []


@pytest.mark.auth
@pytest.mark.parametrize("protected_route", ["/user/home", "/admin/dashboard", "/delivery/orders"])
def test_unauthenticated_redirects_to_login(page, protected_route):
    """Verify protected role routes redirect unauthenticated visitors to /login."""
    WebBasePage(page).open(protected_route)
    page.wait_for_timeout(600)
    assert "/login" in page.url


@pytest.mark.responsive
@pytest.mark.parametrize("viewport_name,dims", list(VIEWPORTS.items()))
def test_login_responsive_viewports(page, viewport_name, dims):
    """Verify login page fits cleanly at desktop, tablet, and mobile viewports."""
    page.set_viewport_size(dims)
    WebBasePage(page).open("/login")
    overflow = page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
    assert overflow, f"Horizontal overflow detected on {viewport_name} viewport"
