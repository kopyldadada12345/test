from selenium.common.exceptions import ElementClickInterceptedException, WebDriverException
from selenium.webdriver import ActionChains
from typing import List, Tuple, Callable
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

Locator = Tuple[str, str]

class BasePage:
    def __init__(self, driver: WebDriver, timeout: int = 20):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    # Открытие + ожидание готовности документа + попытка закрыть cookie-баннер
    def open(self, url: str):
        self.driver.get(url)
        self.wait_for_page_ready()
        return self

    # Универсальные find
    def find(self, locator: Locator):
        return self.driver.find_element(*locator)

    def finds(self, locator: Locator):
        return self.driver.find_elements(*locator)

    # Ожидания
    def wait_visible(self, locator: Locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_clickable(self, locator: Locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def wait_for_page_ready(self, timeout: int = 30):
        WebDriverWait(self.driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        return self

    # Действия
    def click(self, locator):
        el = self.wait_clickable(locator)
        try:
            # Прокрутка к элементу + обычный клик
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
            el.click()
        except ElementClickInterceptedException:
            # Чуть поднимем экран и попробуем JS-клик
            try:
                self.driver.execute_script("window.scrollBy(0, -200);")
                self.driver.execute_script("arguments[0].click();", el)
            except WebDriverException:
                # Фоллбек через ActionChains
                try:
                    ActionChains(self.driver).move_to_element(el).click().perform()
                except Exception:
                    # Последний фоллбек — еще раз JS
                    self.driver.execute_script("arguments[0].click();", el)
        return self

    def type(self, locator: Locator, text: str, clear: bool = True):
        el = self.wait_visible(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
        if clear:
            el.clear()
        el.send_keys(text)
        return self

    def select_by_text(self, locator: Locator, text: str):
        el = self.wait_visible(locator)
        Select(el).select_by_visible_text(text)
        return self

    def select_multiple_by_texts(self, locator: Locator, texts: List[str]):
        el = self.wait_visible(locator)
        select = Select(el)
        try:
            select.deselect_all()
        except Exception:
            pass
        for t in texts:
            select.select_by_visible_text(t)
        return self

    # Alert helpers
    def wait_alert_and_get_text(self, timeout: int = 5) -> str:
        alert = WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
        return alert.text

    def accept_alert(self, timeout: int = 5):
        alert = WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
        alert.accept()

    def is_alert_present(self, timeout: int = 2) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
            return True
        except Exception:
            return False

    # Helpers
    def try_click_any(self, locators: List[Locator]) -> bool:
        for loc in locators:
            try:
                el = WebDriverWait(self.driver, 3).until(EC.element_to_be_clickable(loc))
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
                el.click()
                return True
            except Exception:
                continue
        return False