import time, pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

@pytest.fixture
def driver(request):
    d = webdriver.Remote("http://selenium:4444", options=webdriver.ChromeOptions())
    for _ in range(30):
        d.get("http://frontend:5000")
        if "Mini Store" in d.page_source: break
        time.sleep(2)
    request.node.driver = d
    yield d
    d.quit()

def test_products_listed(driver):
    assert "Keyboard" in driver.page_source and "Mouse" in driver.page_source

def test_place_order(driver):
    driver.find_element(By.ID, "buy-2").click()
    WebDriverWait(driver, 10).until(lambda d: "Mouse" in d.find_element(By.ID, "orders").text)
