import pytest
from tests.test_base import BaseTest
from config.test_data import TestData
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from pages.cart_page import CartPage

class TestAddToCart(BaseTest):
    def test_add_product_to_cart(self, driver):
        """Тест добавления товара в корзину"""
        # Логинимся и добавляем товар
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login(TestData.STANDARD_USER, TestData.PASSWORD)
        
        products_page = ProductsPage(driver)
        product_to_add = "Sauce Labs Backpack"
        
        products_page.add_product_to_cart_by_name(product_to_add)
        assert products_page.get_cart_count() == 1, "Счетчик корзины не обновился!"
        
        products_page.go_to_cart()
        cart_page = CartPage(driver)
        assert cart_page.is_item_in_cart(product_to_add), f"Товар {product_to_add} не найден в корзине!"