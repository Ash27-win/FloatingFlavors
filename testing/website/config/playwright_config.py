import os


WEB_BASE_URL = os.getenv("WEB_BASE_URL", "http://localhost:5173").rstrip("/")
PHP_API_BASE_URL = os.getenv("PHP_API_BASE_URL", "http://127.0.0.1/floating_flavors_api").rstrip("/")
AI_CHATBOT_BASE_URL = os.getenv("AI_CHATBOT_BASE_URL", "http://127.0.0.1:8000").rstrip("/")

VIEWPORTS = {
    "desktop": {"width": 1366, "height": 768},
    "tablet": {"width": 768, "height": 1024},
    "mobile": {"width": 390, "height": 844},
}


def get_role_credentials(role: str) -> tuple[str, str]:
    prefix = f"TEST_{role.upper()}"
    return os.getenv(f"{prefix}_EMAIL", ""), os.getenv(f"{prefix}_PASSWORD", "")
