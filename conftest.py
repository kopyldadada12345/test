import os
import pytest
import allure

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", default=False, help="Run headless Chrome")


@pytest.fixture(scope="session")
def base_url():
    return "https://practice-automation.com/form-fields/"


@pytest.fixture(scope="session")
def driver(request):
    headless = request.config.getoption("--headless")

    chrome_options = Options()
    if headless or os.getenv("HEADLESS", "0") == "1":
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-extensions")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(0)

    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        driver = item.funcargs.get("driver")
        if driver:
            status = "failed" if report.failed else "passed"
            try:
                png = driver.get_screenshot_as_png()
                allure.attach(png, name=f"screenshot_{status}", attachment_type=allure.attachment_type.PNG)
            except Exception:
                pass
