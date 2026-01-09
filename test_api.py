import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_api():
    print("=== Тестирование Books API ===\n")
    
    try:
        print("1. Тестирование корневого эндпоинта...")
        response = requests.get(f"{BASE_URL}/")
        print(f"Статус: {response.status_code}")
        print(f"Ответ: {response.json()}\n")
        
        print("2. Получение списка всех книг...")
        response = requests.get(f"{BASE_URL}/api/books")
        print(f"Статус: {response.status_code}")
        books = response.json()
        print(f"Книги: {json.dumps(books, indent=2, ensure_ascii=False)}\n")
        
        print("3. Получение книги по ID (1)...")
        response = requests.get(f"{BASE_URL}/api/books/1")
        print(f"Статус: {response.status_code}")
        print(f"Книга: {response.json()}\n")
        
        print("4. Создание новой книги (требуется API ключ)...")
        new_book = {
            "title": "Мастер и Маргарита",
            "author": "Михаил Булгаков",
            "year": 1967,
            "isbn": "9785170123456"
        }
        headers = {"X-API-Key": "secret-api-key-12345"}
        response = requests.post(f"{BASE_URL}/api/books", json=new_book, headers=headers)
        print(f"Статус: {response.status_code}")
        if response.status_code == 201:
            created_book = response.json()
            print(f"Созданная книга: {json.dumps(created_book, indent=2, ensure_ascii=False)}")
            book_id = created_book['id']
        else:
            print(f"Ошибка: {response.text}")
            book_id = None
        print()
        
        print("5. Тестирование фильтрации по автору...")
        response = requests.get(f"{BASE_URL}/api/books?author=толстой")
        print(f"Статус: {response.status_code}")
        print(f"Отфильтрованные книги: {json.dumps(response.json(), indent=2, ensure_ascii=False)}\n")
        
        print("6. Тестирование пагинации...")
        response = requests.get(f"{BASE_URL}/api/books?skip=0&limit=2")
        print(f"Статус: {response.status_code}")
        print(f"Первая страница: {json.dumps(response.json(), indent=2, ensure_ascii=False)}\n")
        
        print("7. Получение статистики...")
        response = requests.get(f"{BASE_URL}/api/books/stats")
        print(f"Статус: {response.status_code}")
        print(f"Статистика: {json.dumps(response.json(), indent=2, ensure_ascii=False)}\n")
        
        if book_id:
            print("8. Частичное обновление книги...")
            update_data = {"year": 1966}
            response = requests.patch(f"{BASE_URL}/api/books/{book_id}", json=update_data, headers=headers)
            print(f"Статус: {response.status_code}")
            print(f"Обновленная книга: {json.dumps(response.json(), indent=2, ensure_ascii=False)}\n")
            
            print("9. Удаление книги...")
            response = requests.delete(f"{BASE_URL}/api/books/{book_id}", headers=headers)
            print(f"Статус: {response.status_code}")
            print("Книга удалена\n")
        
        print("10. Тестирование валидации (некорректные данные)...")
        invalid_book = {
            "title": "",
            "author": "Тестовый Автор",
            "year": 3000,
            "isbn": "123"
        }
        response = requests.post(f"{BASE_URL}/api/books", json=invalid_book, headers=headers)
        print(f"Статус: {response.status_code}")
        print(f"Ошибка валидации: {response.text}\n")
        
        print("=== Все тесты завершены ===")
        
    except requests.exceptions.ConnectionError:
        print("Ошибка: Не удалось подключиться к серверу. Убедитесь, что сервер запущен на http://127.0.0.1:8000")
    except Exception as e:
        print(f"Произошла ошибка: {e}")

if __name__ == "__main__":
    test_api()