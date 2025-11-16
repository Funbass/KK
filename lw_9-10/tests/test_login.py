import pytest
from tests.test_base import BaseTest
from config.test_data import TestData
from pages.login_page import LoginPage

class TestLogin(BaseTest):
    def test_successful_login(self, driver):
        """Тест успешной авторизации"""
        login_page = LoginPage(driver)
        
        login_page.open()
        login_page.login(TestData.STANDARD_USER, TestData.PASSWORD)
        
        assert "Products" in login_page.get_success_message(), "Авторизация не удалась!"

    def test_failed_login(self, driver):
        """Тест неудачной авторизации"""
        login_page = LoginPage(driver)
        
        login_page.open()
        login_page.login("invalid_user", "wrong_password")
        
        error_text = login_page.get_error_message()
        assert "Username and password do not match" in error_text, "Неверное сообщение об ошибке!"