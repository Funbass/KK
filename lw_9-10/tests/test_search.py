import pytest
from tests.test_base import BaseTest
from config.test_data import TestData
from pages.login_page import LoginPage
from pages.products_page import ProductsPage

class TestSearch(BaseTest):
    def test_product_list_displayed(self, driver):
        """Тест отображения списка товаров"""
        # Сначала логинимся
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login(TestData.STANDARD_USER, TestData.PASSWORD)
        
        # Затем проверяем товары
        products_page = ProductsPage(driver)
        assert "Products" in products_page.get_title(), "Не удалось загрузить страницу товаров!"
        
        product_names = products_page.get_product_names()
        assert len(product_names) > 0, "Список товаров пустой!"