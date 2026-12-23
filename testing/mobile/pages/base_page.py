class MobileBasePage:
    """Reusable Page Object helper for Appium Android Compose/View screens."""

    def __init__(self, driver):
        self.driver = driver

    def find_by_text(self, text: str):
        from appium.webdriver.common.appiumby import AppiumBy

        locator = f'new UiSelector().textContains("{text}")'
        return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, locator)

    def tap_text(self, text: str) -> None:
        self.find_by_text(text).click()

    def is_text_visible(self, text: str) -> bool:
        try:
            return self.find_by_text(text).is_displayed()
        except Exception:
            return False
