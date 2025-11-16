# test_products_api.py
import pytest
import json
import urllib.request
import urllib.error
import os
from typing import Dict, List, Any

# ===== КОНФИГУРАЦИЯ =====
class Config:
    BASE_URL = "http://shop2.qatl.ru"
    API_URL = f"{BASE_URL}/api"
    PRODUCTS_ENDPOINT = f"{API_URL}/products"
    ADD_PRODUCT_ENDPOINT = f"{API_URL}/addproduct"
    EDIT_PRODUCT_ENDPOINT = f"{API_URL}/editproduct"
    DELETE_PRODUCT_ENDPOINT = f"{API_URL}/deleteproduct"
    
    # Тестовые данные прямо в коде (не нужно отдельного файла)
    TEST_DATA = {
        "valid_products": [
            {
                "id": 0,
                "category_id": 1,
                "title": "Test Product One",
                "content": "This is test product one content",
                "price": 100,
                "old_price": 120,
                "status": 1,
                "keywords": "test, product, one",
                "description": "Test product one description",
                "hit": 1
            },
            {
                "id": 0,
                "category_id": 5,
                "title": "Test Product Two",
                "content": "This is test product two content",
                "price": 200,
                "old_price": 250,
                "status": 0,
                "keywords": "test, product, two",
                "description": "Test product two description",
                "hit": 0
            }
        ],
        "invalid_products": [
            {
                "id": 0,
                "category_id": 0,
                "title": "",
                "content": "Invalid product - wrong category",
                "price": -100,
                "old_price": -50,
                "status": 2,
                "keywords": "invalid",
                "description": "Invalid product description",
                "hit": 2
            }
        ],
        "update_products": [
            {
                "category_id": 3,
                "title": "Updated Test Product",
                "content": "This is updated test product content",
                "price": 150,
                "old_price": 180,
                "status": 1,
                "keywords": "updated, test, product",
                "description": "Updated test product description",
                "hit": 0
            }
        ]
    }

# ===== ВАЛИДАТОР =====
class ProductValidator:
    @staticmethod
    def validate_product_fields(actual_product: Dict[str, Any], expected_product: Dict[str, Any]) -> List[str]:
        """Проверяет все поля товара и возвращает список ошибок"""
        errors = []
        
        # Проверка обязательных полей
        required_fields = ['title', 'content', 'price', 'old_price', 'status', 'keywords', 'description', 'hit']
        
        for field in required_fields:
            if field not in actual_product:
                errors.append(f"Отсутствует обязательное поле: {field}")
            elif actual_product[field] != expected_product.get(field):
                errors.append(f"Поле {field}: ожидалось '{expected_product.get(field)}', получено '{actual_product[field]}'")
        
        # Дополнительные проверки
        category_id = actual_product.get('category_id')
        if category_id and not (1 <= category_id <= 15):
            errors.append(f"Некорректный category_id: {category_id}. Должен быть от 1 до 15")
        
        status = actual_product.get('status')
        if status is not None and status not in [0, 1]:
            errors.append(f"Некорректный status: {status}. Должен быть 0 или 1")
        
        hit = actual_product.get('hit')
        if hit is not None and hit not in [0, 1]:
            errors.append(f"Некорректный hit: {hit}. Должен быть 0 или 1")
        
        price = actual_product.get('price')
        old_price = actual_product.get('old_price')
        if price is not None and price < 0:
            errors.append(f"Некорректный price: {price}. Должен быть положительным")
        if old_price is not None and old_price < 0:
            errors.append(f"Некорректный old_price: {old_price}. Должен быть положительным")
        
        return errors

# ===== API КЛИЕНТ =====
class ApiClient:
    def __init__(self):
        self.created_products = []
    
    def _make_request(self, url: str, method: str = 'GET', data: Dict = None) -> Dict:
        """Универсальный метод для выполнения HTTP запросов"""
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        try:
            if data:
                json_data = json.dumps(data).encode('utf-8')
                request = urllib.request.Request(
                    url, 
                    data=json_data, 
                    headers=headers,
                    method=method
                )
            else:
                request = urllib.request.Request(url, headers=headers, method=method)
            
            with urllib.request.urlopen(request, timeout=10) as response:
                response_data = response.read().decode('utf-8')
                return json.loads(response_data) if response_data else {}
                
        except urllib.error.HTTPError as e:
            error_msg = f"HTTP Error {e.code}: {e.reason}"
            print(f" Ошибка запроса: {error_msg}")
            raise Exception(error_msg)
        except urllib.error.URLError as e:
            error_msg = f"URL Error: {e.reason}"
            print(f" Ошибка подключения: {error_msg}")
            raise Exception(error_msg)
        except json.JSONDecodeError as e:
            error_msg = f"JSON Decode Error: {e}"
            print(f" Ошибка парсинга JSON: {error_msg}")
            raise Exception(error_msg)
        except Exception as e:
            print(f" Неожиданная ошибка: {e}")
            raise
    
    def get_all_products(self) -> List[Dict]:
        """Получить все товары"""
        return self._make_request(Config.PRODUCTS_ENDPOINT)
    
    def add_product(self, product_data: Dict) -> Dict:
        """Добавить товар"""
        result = self._make_request(Config.ADD_PRODUCT_ENDPOINT, 'POST', product_data)
        
        # Сохраняем ID созданного товара для последующей очистки
        if 'id' in result and result['id']:
            self.created_products.append(result['id'])
            print(f" Запомнен ID для очистки: {result['id']}")
        
        return result
    
    def edit_product(self, product_data: Dict) -> Dict:
        """Редактировать товар"""
        return self._make_request(Config.EDIT_PRODUCT_ENDPOINT, 'POST', product_data)
    
    def delete_product(self, product_id: int) -> Dict:
        """Удалить товар"""
        url = f"{Config.DELETE_PRODUCT_ENDPOINT}?id={product_id}"
        return self._make_request(url)
    
    def cleanup(self):
        """Очистка созданных тестовых товаров"""
        print(f"🧹 Начинаю очистку {len(self.created_products)} тестовых товаров...")
        for product_id in self.created_products[:]:  # Используем копию списка
            try:
                print(f"  Пытаюсь удалить товар ID: {product_id}")
                self.delete_product(product_id)
                self.created_products.remove(product_id)
                print(f"  Успешно удален тестовый товар ID: {product_id}")
            except Exception as e:
                print(f"  Ошибка при удалении товара {product_id}: {e}")
        
        print("  Очистка завершена")

# ===== ФИКСТУРЫ =====
@pytest.fixture(scope="function")
def api_client():
    """Фикстура для API клиента (создается для каждого теста)"""
    client = ApiClient()
    yield client
    # Автоматическая очистка после каждого теста
    client.cleanup()

@pytest.fixture
def test_data():
    """Фикстура для тестовых данных"""
    return Config.TEST_DATA

@pytest.fixture
def validator():
    """Фикстура для валидатора"""
    return ProductValidator()

# ===== ТЕСТЫ =====
class TestProductsAPI:
    
    def test_get_all_products(self, api_client):
        """Тест получения списка всех товаров"""
        print("\n=== Тест получения всех товаров ===")
        
        # Act
        products = api_client.get_all_products()
        
        # Assert
        assert isinstance(products, list), " Ответ должен быть списком"
        print(f"  Получено товаров: {len(products)}")
        
        # Выводим первые 3 товара для информации
        for i, product in enumerate(products[:3]):
            print(f"  Товар {i+1}: ID={product.get('id')}, Название='{product.get('title')}'")
    
    def test_add_valid_product(self, api_client, test_data, validator):
        """Тест добавления валидного товара"""
        print("\n=== Тест добавления валидного товара ===")
        
        # Arrange
        product_data = test_data["valid_products"][0].copy()
        print(f" Данные товара: {product_data['title']}")
        
        # Act
        response = api_client.add_product(product_data)
        print(f" Ответ API: {response}")
        
        # Assert
        assert "id" in response, " Ответ должен содержать ID созданного товара"
        assert response["id"] > 0, f" ID товара должен быть положительным числом, получено: {response['id']}"
        print(f"  Товар создан с ID: {response['id']}")
        
        # Проверяем, что товар действительно добавлен
        all_products = api_client.get_all_products()
        added_product = next((p for p in all_products if p["id"] == response["id"]), None)
        
        assert added_product is not None, f" Товар с ID {response['id']} не найден в списке после добавления"
        print(f"  Товар найден в общем списке")
        
        # Проверяем все поля товара
        errors = validator.validate_product_fields(added_product, product_data)
        
        if errors:
            print(" Ошибки валидации полей:")
            for error in errors:
                print(f"   - {error}")
            assert len(errors) == 0, f"Ошибки валидации: {', '.join(errors)}"
        else:
            print("  Все поля товара корректны")
    
    def test_add_another_valid_product(self, api_client, test_data, validator):
        """Тест добавления второго валидного товара"""
        print("\n=== Тест добавления второго товара ===")
        
        # Arrange
        product_data = test_data["valid_products"][1].copy()
        print(f" Данные товара: {product_data['title']}")
        
        # Act
        response = api_client.add_product(product_data)
        print(f" Ответ API: {response}")
        
        # Assert
        assert "id" in response, " Ответ должен содержать ID созданного товара"
        product_id = response["id"]
        print(f"  Товар создан с ID: {product_id}")
        
        # Проверяем наличие товара в списке
        all_products = api_client.get_all_products()
        added_product = next((p for p in all_products if p["id"] == product_id), None)
        
        assert added_product is not None, f" Товар с ID {product_id} не найден в списке"
        print("  Товар найден в общем списке")
        
        # Проверяем поля
        errors = validator.validate_product_fields(added_product, product_data)
        assert len(errors) == 0, f" Ошибки валидации: {', '.join(errors)}"
        print("  Все поля второго товара корректны")
    
    def test_add_invalid_product(self, api_client, test_data):
        """Тест добавления невалидного товара"""
        print("\n=== Тест добавления невалидного товара ===")
        
        # Arrange
        invalid_product = test_data["invalid_products"][0].copy()
        print(f" Невалидные данные: category_id={invalid_product['category_id']}, price={invalid_product['price']}")
        
        # Act & Assert
        try:
            api_client.add_product(invalid_product)
            assert False, " Ожидалась ошибка при добавлении невалидного товара"
        except Exception as e:
            print(f"  Правильно получена ошибка: {e}")
            assert "Error" in str(e), f" Ожидалась ошибка API, получено: {e}"
    
    def test_edit_existing_product(self, api_client, test_data, validator):
        """Тест редактирования существующего товара"""
        print("\n=== Тест редактирования товара ===")
        
        # Arrange - сначала создаем товар
        original_product = test_data["valid_products"][0].copy()
        add_response = api_client.add_product(original_product)
        product_id = add_response["id"]
        print(f" Создан товар для редактирования ID: {product_id}")
        
        update_data = test_data["update_products"][0].copy()
        update_data["id"] = product_id
        print(f" Данные для обновления: {update_data['title']}")
        
        # Act - редактируем товар
        edit_response = api_client.edit_product(update_data)
        print(f" Ответ редактирования: {edit_response}")
        
        # Assert
        assert "status" in edit_response, " Ответ должен содержать статус операции"
        print("  Получен статус операции редактирования")
        
        # Проверяем, что товар обновился
        all_products = api_client.get_all_products()
        updated_product = next((p for p in all_products if p["id"] == product_id), None)
        
        assert updated_product is not None, f" Товар с ID {product_id} не найден после редактирования"
        print("  Товар найден после редактирования")
        
        # Проверяем обновленные поля
        errors = validator.validate_product_fields(updated_product, update_data)
        
        if errors:
            print(" Ошибки после редактирования:")
            for error in errors:
                print(f"   - {error}")
            assert len(errors) == 0, f"Ошибки после редактирования: {', '.join(errors)}"
        else:
            print("  Все поля обновлены корректно")
    
    def test_delete_existing_product(self, api_client, test_data):
        """Тест удаления существующего товара"""
        print("\n=== Тест удаления товара ===")
        
        # Arrange - создаем товар для удаления
        product_data = test_data["valid_products"][0].copy()
        add_response = api_client.add_product(product_data)
        product_id = add_response["id"]
        print(f" Создан товар для удаления ID: {product_id}")
        
        # Убираем из отслеживания, так как будем удалять вручную
        if product_id in api_client.created_products:
            api_client.created_products.remove(product_id)
            print(f" Исключен из автоочистки: {product_id}")
        
        # Act - удаляем товар
        delete_response = api_client.delete_product(product_id)
        print(f" Ответ удаления: {delete_response}")
        
        # Assert
        assert "status" in delete_response, " Ответ должен содержать статус операции"
        print("  Получен статус операции удаления")
        
        # Проверяем, что товара больше нет в списке
        all_products = api_client.get_all_products()
        deleted_product = next((p for p in all_products if p["id"] == product_id), None)
        
        assert deleted_product is None, f" Товар с ID {product_id} все еще присутствует в списке после удаления"
        print("  Товар успешно удален из системы")
    
    def test_product_alias_generation(self, api_client, test_data):
        """Тест автоматической генерации alias из title"""
        print("\n=== Тест генерации alias ===")
        
        # Arrange
        product_data = test_data["valid_products"][0].copy()
        product_data["title"] = "Тестовый Товар Русский"
        print(f" Русское название: '{product_data['title']}'")
        
        # Act
        response = api_client.add_product(product_data)
        product_id = response["id"]
        print(f"  Товар создан с ID: {product_id}")
        
        # Assert
        all_products = api_client.get_all_products()
        added_product = next((p for p in all_products if p["id"] == product_id), None)
        
        assert added_product is not None, " Товар не найден после добавления"
        assert "alias" in added_product, " Поле alias должно быть сгенерировано"
        assert added_product["alias"] != "", " Alias не должен быть пустым"
        
        print(f"  Сгенерирован alias: '{added_product['alias']}'")

if __name__ == "__main__":
    print(" Запуск API тестов для магазина")
    pytest.main(["-v", __file__])