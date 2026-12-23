from pathlib import Path
import os
import pytest
import requests

from mobile.config.appium_config import get_appium_config


REPO_ROOT = Path(__file__).resolve().parents[3]
ANDROID_ROOT = REPO_ROOT / "android-frontend"


def _appium_available(url: str) -> bool:
    try:
        resp = requests.get(f"{url.rstrip('/')}/status", timeout=2)
        return resp.ok
    except Exception:
        return False


@pytest.mark.smoke
def test_android_project_structure_exists():
    """Verify Android Gradle project, manifest, and existing Compose tests exist."""
    assert (ANDROID_ROOT / "settings.gradle.kts").is_file()
    assert (ANDROID_ROOT / "app" / "build.gradle.kts").is_file()
    assert (ANDROID_ROOT / "app" / "src" / "main" / "AndroidManifest.xml").is_file()
    assert (ANDROID_ROOT / "app" / "src" / "test").is_dir()
    assert (ANDROID_ROOT / "app" / "src" / "androidTest").is_dir()


@pytest.mark.smoke
def test_android_manifest_permissions_and_launcher():
    """Verify AndroidManifest declares required permissions and MainActivity launcher."""
    manifest = (ANDROID_ROOT / "app" / "src" / "main" / "AndroidManifest.xml").read_text(encoding="utf-8")
    assert "android.permission.INTERNET" in manifest
    assert "MainActivity" in manifest


@pytest.mark.mobile
def test_appium_launch_and_onboarding_or_login():
    """Launch Android app via Appium when an Appium server & emulator/device are available."""
    cfg = get_appium_config()
    if not _appium_available(cfg["server_url"]):
        pytest.skip(f"Appium server not reachable at {cfg['server_url']}")

    from appium import webdriver
    from appium.options.android import UiAutomator2Options

    options = UiAutomator2Options()
    options.platform_name = cfg["platformName"]
    options.automation_name = cfg["automationName"]
    options.udid = cfg["udid"]
    options.app_package = cfg["appPackage"]
    options.app_activity = cfg["appActivity"]
    if cfg["app"] and os.path.exists(cfg["app"]):
        options.app = cfg["app"]

    driver = webdriver.Remote(cfg["server_url"], options=options)
    try:
        assert driver.current_package == cfg["appPackage"]
    finally:
        driver.quit()
