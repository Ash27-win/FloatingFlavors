from playwright.sync_api import Page

from website.config.playwright_config import WEB_BASE_URL


class WebBasePage:
    """Reusable Page Object helper for Playwright website tests."""

    def __init__(self, page: Page):
        self.page = page

    def open(self, route: str = "/") -> None:
        target = f"{WEB_BASE_URL}/{route.lstrip('/')}" if route != "/" else f"{WEB_BASE_URL}/"
        self.page.goto(target, wait_until="domcontentloaded")

    def login(self, email: str, password: str) -> None:
        self.open("/login")
        self.page.locator('input[type="email"]').fill(email)
        self.page.locator('input[type="password"]').fill(password)
        self.page.locator('button[type="submit"]').click()
        self.page.wait_for_timeout(1200)
