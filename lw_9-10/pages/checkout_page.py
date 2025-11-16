from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class CheckoutPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    # Локаторы
    FIRST_NAME_FIELD = (By.ID, "first-name")
    LAST_NAME_FIELD = (By.ID, "last-name")
    POSTAL_CODE_FIELD = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    FINISH_BUTTON = (By.ID, "finish")
    SUCCESS_MESSAGE = (By.CLASS_NAME, "complete-header")

    def fill_checkout_info(self, first_name, last_name, postal_code):
        """Заполняет информацию для оформления заказа"""
        self.driver.find_element(*self.FIRST_NAME_FIELD).send_keys(first_name)
        self.driver.find_element(*self.LAST_NAME_FIELD).send_keys(last_name)
        self.driver.find_element(*self.POSTAL_CODE_FIELD).send_keys(postal_code)

    def click_continue(self):
        """Нажимает кнопку Continue"""
        self.driver.find_element(*self.CONTINUE_BUTTON).click()

    def click_finish(self):
        """Нажимает кнопку Finish"""
        self.driver.find_element(*self.FINISH_BUTTON).click()

    def get_success_message(self):
        """Возвращает сообщение об успешном оформлении заказа"""
        success_element = self.wait.until(EC.visibility_of_element_located(self.SUCCESS_MESSAGE))
        return success_element.text