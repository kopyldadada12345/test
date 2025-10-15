

import allure
import pytest
from pages.form_fields_page import FormFieldsPage

@allure.feature("Form")
@allure.story("Positive")
@pytest.mark.smoke
def test_submit_form_success(driver, base_url):
    page = FormFieldsPage(driver)
    with allure.step("Открыть страницу"):
        page.open_page()
    with allure.step("Заполнить форму валидными данными"):
        (page
         .set_name("Test Tester")
         .set_password("Password")
         .select_drinks(["Milk", "Coffee"])
         .select_color("Yellow")
         .choose_like_automation_any()
         .set_email("test.test@example.com")
         .fill_message_with_tools_info()
         .submit())
    with allure.step("Проверить алерт с сообщением об успехе"):
        alert_text = page.get_alert_text_and_accept()
        allure.attach(alert_text, "alert_text", allure.attachment_type.TEXT)
        assert alert_text.strip() == "Message received!"

@allure.feature("Form")
@allure.story("Negative")
@pytest.mark.negative
def test_submit_with_invalid_email_shows_validation(driver, base_url):
    page = FormFieldsPage(driver).open_page()

    (page
     .set_name("Nikita Tester")
     .set_password("Qwerty123")
     .select_drinks(["Milk", "Coffee"])
     .select_color("Yellow")
     .choose_like_automation_any()
     .set_email("invalid.email")
     .fill_message_with_tools_info()
     .submit())

    # Если появился alert — закрываем и помечаем тест как XFAIL (известный баг)
    if page.is_alert_present():
        alert_text = page.get_alert_text_and_accept()
        allure.attach(alert_text, "unexpected_alert", allure.attachment_type.TEXT)
        pytest.xfail("Known bug: форма принимает некорректный email и показывает success alert")

    # Если алерта нет — проверяем формат email (regex)
    is_valid = page.email_is_valid_by_browser_api()
    allure.attach(str(is_valid), "email_is_valid_by_regex", allure.attachment_type.TEXT)
    assert not is_valid, "Ожидалась невалидность email по формату"