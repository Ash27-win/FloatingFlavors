import pytest
import requests

from website.config.playwright_config import AI_CHATBOT_BASE_URL, PHP_API_BASE_URL


def _is_up(url: str) -> bool:
    try:
        r = requests.get(url, timeout=2)
        return r.status_code < 500
    except Exception:
        return False


@pytest.mark.smoke
@pytest.mark.user
def test_public_menu_api_returns_items():
    """Verify PHP get_menu.php returns menu items with expected fields."""
    url = f"{PHP_API_BASE_URL}/get_menu.php"
    if not _is_up(url):
        pytest.skip(f"PHP backend not reachable at {PHP_API_BASE_URL}")

    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200
    payload = resp.json()
    assert payload.get("success") is True
    assert isinstance(payload.get("data"), list)


@pytest.mark.smoke
@pytest.mark.user
def test_booking_menu_api_returns_items():
    """Verify PHP get_menu_for_booking.php returns catering menu items."""
    url = f"{PHP_API_BASE_URL}/get_menu_for_booking.php"
    if not _is_up(url):
        pytest.skip(f"PHP backend not reachable at {PHP_API_BASE_URL}")

    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200
    payload = resp.json()
    assert payload.get("success") is True
    assert isinstance(payload.get("data"), list)


@pytest.mark.smoke
def test_ai_chatbot_endpoint_responds():
    """Verify FastAPI RAG chatbot responds to a basic greeting."""
    url = f"{AI_CHATBOT_BASE_URL}/chat"
    try:
        resp = requests.post(url, json={"message": "hi", "role": "User", "user_id": 1}, timeout=5)
    except Exception:
        pytest.skip(f"AI chatbot not reachable at {AI_CHATBOT_BASE_URL}")

    assert resp.status_code == 200
    data = resp.json()
    assert "reply" in data and len(data["reply"]) > 0
