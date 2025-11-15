import requests
import json

# Базовый URL
BASE_URL = "http://127.0.0.1:8000"

def test_api():
    # 1. Получение токена
    auth_data = {
        "username": "123",
        "password": "123"
    }
    
    response = requests.post(f"{BASE_URL}/api/token/", json=auth_data)
    if response.status_code == 200:
        tokens = response.json()
        access_token = tokens["access"]
        print("✅ Токен получен успешно")
    else:
        print("❌ Ошибка аутентификации")
        return
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # 2. Получение списка сотрудников
    response = requests.get(f"{BASE_URL}/api/employees/", headers=headers)
    if response.status_code == 200:
        employees = response.json()
        print(f"✅ Получено сотрудников: {employees['count']}")
    else:
        print("❌ Ошибка получения списка сотрудников")
    
    # 3. Тестирование фильтрации
    response = requests.get(
        f"{BASE_URL}/api/employees/?position=developer", 
        headers=headers
    )
    if response.status_code == 200:
        developers = response.json()
        print(f"✅ Разработчиков найдено: {developers['count']}")
    
    # 4. Получение текущего пользователя
    response = requests.get(f"{BASE_URL}/api/user/current/", headers=headers)
    if response.status_code == 200:
        current_user = response.json()
        print(f"✅ Текущий пользователь: {current_user['first_name']} {current_user['last_name']}")

if __name__ == "__main__":
    test_api()
