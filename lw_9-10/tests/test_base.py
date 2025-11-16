import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

class BaseTest:
    @pytest.fixture(params=['chrome', 'firefox'])
    def driver(self, request):
        """Фикстура создает драйвер для Chrome и Firefox"""
        browser = request.param
        driver = None
        
        if browser == 'chrome':
            # Chrome с автоматическим драйвером через Selenium Manager
            chrome_options = ChromeOptions()
            driver = webdriver.Chrome(options=chrome_options)
        elif browser == 'firefox':
            # Firefox с автоматическим драйвером через Selenium Manager  
            firefox_options = FirefoxOptions()
            driver = webdriver.Firefox(options=firefox_options)
        
        driver.maximize_window()
        print(f"\nЗапуск теста в браузере: {browser}")
        yield driver
        driver.quit()