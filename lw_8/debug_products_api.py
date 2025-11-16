# debug_products_api.py
import json
import urllib.request
import urllib.error

class DebugApiClient:
    def __init__(self):
        self.base_url = "http://shop2.qatl.ru/api"
    
    def make_request(self, endpoint, method='GET', data=None):
        """Упрощенный метод для диагностики"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        print(f"\n🔍 ДИАГНОСТИКА: {method} {url}")
        
        try:
            if data:
                json_data = json.dumps(data).encode('utf-8')
                request = urllib.request.Request(url, data=json_data, headers=headers, method=method)
            else:
                request = urllib.request.Request(url, headers=headers, method=method)
            
            with urllib.request.urlopen(request, timeout=10) as response:
                result = response.read().decode('utf-8')
                print(f" УСПЕХ: Код {response.status}")
                print(f" Ответ: {result}")
                return json.loads(result) if result else {}
                
        except urllib.error.HTTPError as e:
            print(f" HTTP ОШИБКА: {e.code} {e.reason}")
            print(f" Тело ошибки: {e.read().decode('utf-8')}")
            return None
        except Exception as e:
            print(f" ОШИБКА: {type(e).__name__}: {e}")
            return None

# Запуск диагностики
def diagnose_api():
    client = DebugApiClient()
    
    print("=" * 50)
    print(" ДИАГНОСТИКА API МАГАЗИНА")
    print("=" * 50)
    
    # 1. Тестируем получение товаров
    print("\n1. 📋 Тест получения списка товаров:")
    products = client.make_request("products")
    
    # 2. Тестируем добавление товара
    print("\n2.  Тест добавления товара:")
    test_product = {
        "id": 0,
        "category_id": 1,
        "title": "Diagnostic Test Product",
        "content": "Test content",
        "price": 100,
        "old_price": 120,
        "status": 1,
        "keywords": "test",
        "description": "Test description",
        "hit": 1
    }
    add_result = client.make_request("addproduct", "POST", test_product)
    
    # 3. Если товар добавился, пробуем его удалить
    if add_result and 'id' in add_result:
        product_id = add_result['id']
        print(f"\n3.  Тест удаления товара ID: {product_id}:")
        client.make_request(f"deleteproduct?id={product_id}")
    
    # 4. Тестируем редактирование несуществующего товара
    print("\n4.  Тест редактирования несуществующего товара:")
    edit_data = test_product.copy()
    edit_data["id"] = 99999
    edit_data["title"] = "Non-existent Product"
    client.make_request("editproduct", "POST", edit_data)
    
    print("\n" + "=" * 50)
    print(" ДИАГНОСТИКА ЗАВЕРШЕНА")
    print("=" * 50)

if __name__ == "__main__":
    diagnose_api()


#     Работает ли вообще API

# Какие конкретно ошибки возвращаются

# В каком формате API возвращает ответы
# Возможные причины падения тестов:

# API возвращает ответ в неожиданном формате

# Требуется авторизация

# Неверный URL или API недоступно

# Валидация на стороне API строже, чем мы ожидали

# Поля обязательные/необязательные отличаются от документации