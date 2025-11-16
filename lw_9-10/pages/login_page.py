from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class LoginPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    # Локаторы элементов на странице логина
    USERNAME_FIELD = (By.ID, "user-name")
    PASSWORD_FIELD = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    SUCCESS_MESSAGE = (By.CLASS_NAME, "title")  # "Products" заголовок после успешного входа
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def open(self):
        """Открывает страницу логина"""
        self.driver.get("https://www.saucedemo.com/")

    def enter_username(self, username):
        """Вводит логин"""
        username_field = self.wait.until(EC.element_to_be_clickable(self.USERNAME_FIELD))
        username_field.clear()
        username_field.send_keys(username)

    def enter_password(self, password):
        """Вводит пароль"""
        password_field = self.driver.find_element(*self.PASSWORD_FIELD)
        password_field.clear()
        password_field.send_keys(password)

    def click_login(self):
        """Нажимает кнопку Login"""
        self.driver.find_element(*self.LOGIN_BUTTON).click()

    def get_success_message(self):
        """Возвращает текст успешного входа (заголовок страницы продуктов)"""
        success_element = self.wait.until(EC.visibility_of_element_located(self.SUCCESS_MESSAGE))
        return success_element.text

    def get_error_message(self):
        """Возвращает текст сообщения об ошибке"""
        error_element = self.wait.until(EC.visibility_of_element_located(self.ERROR_MESSAGE))
        return error_element.text

    def login(self, username, password):
        """Полный цикл авторизации"""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()