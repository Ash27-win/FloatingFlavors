from datetime import datetime
import json
from pathlib import Path
import time
import pytest
import requests

from website.config.playwright_config import WEB_BASE_URL


REPORTS_DIR = Path(__file__).resolve().parents[1] / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"


def _server_reachable(url: str) -> bool:
    try:
        resp = requests.get(url, timeout=2)
        return resp.status_code < 500
    except Exception:
        return False


@pytest.fixture(scope="session")
def web_available():
    if not _server_reachable(WEB_BASE_URL):
        pytest.skip(f"Web app not reachable at {WEB_BASE_URL}")
    return True


@pytest.fixture
def page(web_available, request):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1366, "height": 768})
        pg = context.new_page()
        yield pg
        if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
            SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = request.node.name.replace("/", "_").replace(":", "_")
            pg.screenshot(path=str(SCREENSHOTS_DIR / f"{safe_name}.png"), full_page=True)
        context.close()
        browser.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


def pytest_sessionfinish(session, exitstatus):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "collected": session.testscollected,
        "failed": session.testsfailed,
        "exitstatus": int(exitstatus),
        "web_base_url": WEB_BASE_URL,
    }
    (REPORTS_DIR / "latest_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
