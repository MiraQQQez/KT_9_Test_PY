# 🚀 БЫСТРЫЙ СТАРТ

## Установка и запуск за 3 шага

### 1️⃣ Установите зависимости
```bash
pip install -r requirements.txt
```

### 2️⃣ Запустите сервер
```bash
python run_server.py
```
Сервер запустится на http://localhost:8000

### 3️⃣ Запустите тесты
```bash
python run_tests.py
```
или просто:
```bash
pytest
```

---

## 📚 Полезные ссылки

- **API документация (Swagger):** http://localhost:8000/docs
- **Альтернативная документация (ReDoc):** http://localhost:8000/redoc
- **Health check:** http://localhost:8000/health

---

## 🧪 Примеры использования API

### Регистрация
```bash
curl -X POST "http://localhost:8000/api/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123",
    "email": "test@example.com",
    "name": "Test User"
  }'
```

### Вход
```bash
curl -X POST "http://localhost:8000/api/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

### Получение профиля
```bash
curl -X GET "http://localhost:8000/api/profile" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Обновление профиля
```bash
curl -X PUT "http://localhost:8000/api/profile" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newemail@example.com",
    "name": "New Name"
  }'
```

---

## 📊 Структура проекта

```
KT_9_Test_PY/
├── app/                    # Основное приложение
│   ├── models/            # Модели данных
│   ├── services/          # Бизнес-логика
│   ├── routers/           # API эндпоинты
│   └── main.py            # Точка входа
├── tests/                 # Тесты
│   ├── test_auth.py       # Тесты аутентификации
│   ├── test_profile.py    # Тесты профиля
│   └── test_integration.py # Интеграционные тесты
├── run_server.py          # Скрипт запуска сервера
├── run_tests.py           # Скрипт запуска тестов
├── requirements.txt       # Зависимости
├── README.md              # Полная документация
├── TEST_REPORT.md         # Тестовый отчет
└── QUICKSTART.md          # Этот файл
```

---

## 🎯 Основные команды

```bash
# Запуск сервера
python run_server.py

# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск конкретного файла тестов
pytest tests/test_auth.py

# Запуск конкретного теста
pytest tests/test_auth.py::test_register_success

# Запуск с отображением print
pytest -s

# Запуск с покрытием кода
pytest --cov=app
```

---

## ✅ Проверка работоспособности

После запуска сервера откройте в браузере:
- http://localhost:8000 - должны увидеть приветственное сообщение
- http://localhost:8000/docs - интерактивная документация API

Запустите тесты:
```bash
pytest
```
Должны пройти все 26 тестов ✅

---

## 💡 Советы

1. **Используйте виртуальное окружение:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

2. **Проверьте версию Python:**
   ```bash
   python --version  # Должна быть 3.9 или выше
   ```

3. **Если возникают проблемы с установкой:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt --no-cache-dir
   ```

---

## 📞 Поддержка

Если возникли вопросы, смотрите:
- **README.md** - полная документация
- **TEST_REPORT.md** - детальный отчет о тестировании
- **app/main.py** - исходный код приложения

Удачи! 🎉
