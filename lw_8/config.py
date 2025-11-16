# config.py
import os

class Config:
    BASE_URL = "http://shop2.qatl.ru"
    API_URL = f"{BASE_URL}/api"
    
    # API endpoints
    PRODUCTS_ENDPOINT = f"{API_URL}/products"
    ADD_PRODUCT_ENDPOINT = f"{API_URL}/addproduct"
    EDIT_PRODUCT_ENDPOINT = f"{API_URL}/editproduct"
    DELETE_PRODUCT_ENDPOINT = f"{API_URL}/deleteproduct"
    
    # Test data file
    TEST_DATA_FILE = os.path.join(os.path.dirname(__file__), "test_data", "products.json")