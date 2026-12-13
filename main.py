import os
import requests

# Ссылка на твой локальный сервер + название эндпоинта
url = "http://127.0.0.1:8000/predict"

data = {
    "brand": "mercedes",
    "model": "E350",
    "engine_volume": 3.0,
    "fuel": "diesel",
    "awd": 0,
    "leather": 1,
    "sunroof": 1,
    "air_suspension": 0,
    "climate": 1,
    "navigation": 1,
    "rear_camera": 0,
    "adaptive_cruise": 1,
    "keyless": 0,
    "service_book": 0,
    "tow_bar": 1,
    "alloy_wheels": 0,
    "xenon": 0,
    "led": 1,
    "year": 2012,
    "mileage": 260000,
    "transmission": "automatic",
    "body_type": "universal",
    "age": 14,
    "gears": 7,
    "access_code": os.environ["ML_ACCESS_CODE"]
}

# Отправляем POST-запрос на локальный порт
response = requests.post(url, json=data)

print("Статус ответа:", response.status_code)
print("Результат от модели:", response.json())