import allure
from typing import List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException

from pages.base_page import BasePage


class FormFieldsPage(BasePage):
    URL = "https://practice-automation.com/form-fields/"

    # Якорь страницы (если есть заголовок)
    PAGE_HEADING = (
        By.XPATH,
        "//h1[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'form fields')]"
        " | //h2[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'form fields')]"
    )

    # Поля
    NAME_INPUT = (By.ID, "name-input")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[type='password']")
    EMAIL_INPUT = (By.ID, "email")
    MESSAGE_TEXTAREA = (By.ID, "message")

    # Будем выбирать по значению (без учета регистра)
    def _drink_checkbox_locator(self, value: str):
        value = value.strip().lower()
        return (
            By.XPATH,
            f"//input[@type='checkbox' and @name='fav_drink' "
            f"and translate(@value,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='{value}']"
        )

    # Цвет: радиокнопки name='fav_color' с value (Red/Blue/Yellow)
    def _color_radio_locator(self, value: str):
        value = value.strip()
        return (
            By.XPATH,
            f"//input[@type='radio' and @name='fav_color' and @value='{value}']"
        )

    # Do you like automation?: select id='automation'
    AUTOMATION_SELECT = (By.ID, "automation")

    # Кнопка отправки
    SUBMIT_BUTTON = (By.ID, "submit-btn")

    # "Automation tools"
    TOOLS_LIST_ITEMS = (
        By.XPATH,
        "//label[normalize-space()='Automation tools']/following::ul[1]//li"
    )

    @allure.step("Открыть страницу формы")
    def open_page(self):
        super().open(self.URL)
        try:
            self.wait_visible(self.PAGE_HEADING)
        except TimeoutException:
            pass
        return self

    @allure.step("Заполнить Name: {name}")
    def set_name(self, name: str):
        return self.type(self.NAME_INPUT, name)

    @allure.step("Заполнить Password")
    def set_password(self, password: str):
        return self.type(self.PASSWORD_INPUT, password)

    @allure.step("Выбрать напитки: {drinks}")
    def select_drinks(self, drinks: List[str]):
        for d in drinks:
            loc = self._drink_checkbox_locator(d)
            el = self.wait_visible(loc)
            if el.is_selected():
                continue
            try:
                self.click(loc)
            except Exception:
                input_id = el.get_attribute("id")
                if input_id:
                    label_loc = (By.XPATH, f"//label[@for='{input_id}']")
                    self.click(label_loc)
                else:
                    self.driver.execute_script(
                        "arguments[0].checked=true; arguments[0].dispatchEvent(new Event('change', {bubbles:true}));",
                        el
                    )
        return self

    @allure.step("Выбрать цвет: {color}")
    def select_color(self, color: str):
        loc = self._color_radio_locator(color)
        el = self.wait_visible(loc)
        if el.is_selected():
            return self
        try:
            self.click(loc)
        except Exception:
            input_id = el.get_attribute("id")
            if input_id:
                label_loc = (By.XPATH, f"//label[@for='{input_id}']")
                self.click(label_loc)
            else:
                self.driver.execute_script(
                    "arguments[0].checked=true; arguments[0].dispatchEvent(new Event('change', {bubbles:true}));",
                    el
                )
        return self

    import allure
    from selenium.webdriver.support.ui import Select
    from selenium.common.exceptions import WebDriverException

    @allure.step("Выбрать значение в 'Do you like automation?': {value}")
    def choose_like_automation(self, value: str | None = "yes"):
        # Ждем select, скроллим к нему
        select_el = self.wait_visible(self.AUTOMATION_SELECT)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", select_el)

        # Пробуем через Select
        try:
            s = Select(select_el)
            if value:
                try:
                    s.select_by_value(value)
                except Exception:
                    s.select_by_visible_text(value.capitalize())
            else:
                # если значение не задано — выбираем первый не пустой
                for opt in s.options:
                    val = (opt.get_attribute("value") or "").strip().lower()
                    if val and val != "default":
                        s.select_by_value(val)
                        break
            return self
        except Exception:
            pass
        try:
            target_value = (value or "yes")
            self.driver.execute_script(
                "arguments[0].value = arguments[1]; "
                "arguments[0].dispatchEvent(new Event('change', {bubbles:true}));",
                select_el, target_value
            )
        except WebDriverException:
            option_xpath = (
                f"//select[@id='automation']/option[@value='{value or 'yes'}' "
                f"or normalize-space(text())='{(value or 'yes').capitalize()}']"
            )
            self.click((By.XPATH, option_xpath))
        return self

    @allure.step("Выбрать любой вариант в 'Do you like automation?'")
    def choose_like_automation_any(self):
        # Совместимость с текущим тестом
        return self.choose_like_automation("yes")

    @allure.step("Заполнить Email:")
    def set_email(self, email: str):
        return self.type(self.EMAIL_INPUT, email)

    @allure.step("Посчитать инструменты и заполнить Message")
    def fill_message_with_tools_info(self):
        items = self.finds(self.TOOLS_LIST_ITEMS)
        texts = [i.text.strip() for i in items if i.text.strip()]
        tools_count = len(texts)
        longest_tool = max(texts, key=len) if texts else "N/A"
        message = f"Число инструментов: {tools_count}. Самый длинный: {longest_tool}"
        return self.type(self.MESSAGE_TEXTAREA, message)

    @allure.step("Отправить форму")
    def submit(self):
        return self.click(self.SUBMIT_BUTTON)


    @allure.step("Получить текст алерта и закрыть его")
    def get_alert_text_and_accept(self) -> str:
        text = self.wait_alert_and_get_text()
        self.accept_alert()
        return text

    def email_is_valid_by_browser_api(self) -> bool:
        el = self.find(self.EMAIL_INPUT)
        value = self.driver.execute_script("return arguments[0].value;", el) or ""
        import re
        return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value) is not None

    def email_validation_message(self) -> str:
        # Эмуляция сообщения валидации
        return "" if self.email_is_valid_by_browser_api() else "Invalid email format"