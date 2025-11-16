from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class ProductsPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    # Локаторы
    PRODUCTS_TITLE = (By.CLASS_NAME, "title")
    SEARCH_FIELD = (By.CLASS_NAME, "product_sort_container")  # На этом сайте нет поиска, есть сортировка
    ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    ADD_TO_CART_BUTTON = (By.CSS_SELECTOR, "button[class*='btn_inventory']")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    def get_title(self):
        """Возвращает заголовок страницы"""
        return self.driver.find_element(*self.PRODUCTS_TITLE).text

    def get_product_names(self):
        """Возвращает список названий всех товаров"""
        items = self.driver.find_elements(*self.ITEM_NAMES)
        return [item.text for item in items]

    def add_product_to_cart_by_name(self, product_name):
        """Добавляет товар в корзину по его названию"""
        # Находим все контейнеры с товарами
        items = self.driver.find_elements(*self.ITEM_NAMES)
        for index, item in enumerate(items):
            if item.text == product_name:
                # Находим кнопку "Add to cart" для этого товара
                add_buttons = self.driver.find_elements(*self.ADD_TO_CART_BUTTON)
                add_buttons[index].click()
                return True
        return False

    def get_cart_count(self):
        """Возвращает количество товаров в корзине (число на бейдже)"""
        try:
            return int(self.driver.find_element(*self.CART_BADGE).text)
        except:
            return 0

    def go_to_cart(self):
        """Переходит в корзину"""
        self.driver.find_element(*self.CART_LINK).click()