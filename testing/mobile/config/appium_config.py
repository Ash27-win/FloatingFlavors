import os


def get_appium_config() -> dict:
    """Return Appium UiAutomator2 desired capabilities from environment variables."""
    return {
        "server_url": os.getenv("APPIUM_SERVER_URL", "http://127.0.0.1:4723"),
        "platformName": "Android",
        "automationName": "UiAutomator2",
        "udid": os.getenv("ANDROID_UDID", "emulator-5554"),
        "appPackage": os.getenv("ANDROID_APP_PACKAGE", "com.example.floatingflavors"),
        "appActivity": os.getenv("ANDROID_APP_ACTIVITY", "com.example.floatingflavors.MainActivity"),
        "app": os.getenv("ANDROID_APK_PATH", ""),
        "noReset": True,
        "newCommandTimeout": 120,
    }
