import pytest
from tests.test_base import BaseTest
from config.test_data import TestData
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage

class TestCheckout(BaseTest):
    def test_complete_checkout(self, driver):
        """Тест полного цикла оформления заказа"""
        # Логинимся, добавляем товар и переходим в корзину
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login(TestData.STANDARD_USER, TestData.PASSWORD)
        
        products_page = ProductsPage(driver)
        products_page.add_product_to_cart_by_name("Sauce Labs Backpack")
        products_page.go_to_cart()
        
        # Оформляем заказ
        cart_page = CartPage(driver)
        checkout_page = CheckoutPage(driver)
        
        cart_page.click_checkout()
        checkout_page.fill_checkout_info(
            TestData.FIRST_NAME, 
            TestData.LAST_NAME, 
            TestData.POSTAL_CODE
        )
        checkout_page.click_continue()
        checkout_page.click_finish()
        
        success_message = checkout_page.get_success_message()
        assert "Thank you for your order!" in success_message, "Заказ не был успешно оформлен!"