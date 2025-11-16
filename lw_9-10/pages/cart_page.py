from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class CartPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    # Локаторы
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    ITEM_NAMES_IN_CART = (By.CLASS_NAME, "inventory_item_name")

    def get_items_in_cart(self):
        """Возвращает список названий товаров в корзине"""
        items = self.driver.find_elements(*self.ITEM_NAMES_IN_CART)
        return [item.text for item in items]

    def is_item_in_cart(self, product_name):
        """Проверяет, есть ли товар в корзине"""
        return product_name in self.get_items_in_cart()

    def click_checkout(self):
        """Нажимает кнопку Checkout"""
        self.driver.find_element(*self.CHECKOUT_BUTTON).click()