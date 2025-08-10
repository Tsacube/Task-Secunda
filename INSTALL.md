# Инструкции по установке и запуску

## Требования

- Python 3.8+
- Docker (опционально, для контейнеризации)
- Git

## Способ 1: Запуск с Docker (рекомендуется)

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd organizations-api
```

### 2. Запуск с Docker Compose
```bash
# Сборка и запуск
docker-compose up --build

# Или в фоновом режиме
docker-compose up -d --build
```

### 3. Проверка работы
- Приложение будет доступно по адресу: http://localhost:8000
- Документация Swagger UI: http://localhost:8000/docs
- Документация ReDoc: http://localhost:8000/redoc

### 4. Остановка
```bash
docker-compose down
```

## Способ 2: Локальная установка

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd organizations-api
```

### 2. Создание виртуального окружения
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка базы данных
```bash
# Применение миграций
alembic upgrade head

# Инициализация тестовыми данными
python -m app.init_db
```

### 5. Запуск приложения
```bash
# Способ 1: Через uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Способ 2: Через скрипт
python run.py
```

### 6. Проверка работы
- Приложение будет доступно по адресу: http://localhost:8000
- Документация Swagger UI: http://localhost:8000/docs
- Документация ReDoc: http://localhost:8000/redoc

## Использование API

### Аутентификация
Все запросы требуют API ключ в заголовке `X-API-Key`:
```
X-API-Key: test-api-key-12345
```

### Примеры запросов

#### Получение списка зданий
```bash
curl -H "X-API-Key: test-api-key-12345" \
     http://localhost:8000/buildings/
```

#### Создание нового здания
```bash
curl -X POST \
     -H "X-API-Key: test-api-key-12345" \
     -H "Content-Type: application/json" \
     -d '{
       "address": "г. Москва, ул. Новая 1",
       "latitude": 55.7558,
       "longitude": 37.6176
     }' \
     http://localhost:8000/buildings/
```

#### Поиск организаций по названию
```bash
curl -H "X-API-Key: test-api-key-12345" \
     "http://localhost:8000/organizations/search/?name=Рога"
```

#### Географический поиск организаций
```bash
curl -X POST \
     -H "X-API-Key: test-api-key-12345" \
     -H "Content-Type: application/json" \
     -d '{
       "latitude": 55.7558,
       "longitude": 37.6176,
       "radius_km": 5.0
     }' \
     http://localhost:8000/organizations/geo-search/
```

## Структура проекта

```
organizations-api/
├── app/                    # Основной код приложения
│   ├── __init__.py
│   ├── main.py            # FastAPI приложение
│   ├── database.py        # Конфигурация БД
│   ├── models.py          # SQLAlchemy модели
│   ├── schemas.py         # Pydantic схемы
│   ├── crud.py            # CRUD операции
│   └── init_db.py         # Инициализация данных
├── alembic/               # Миграции БД
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── tests/                 # Тесты
│   ├── __init__.py
│   └── test_api.py
├── requirements.txt       # Зависимости Python
├── Dockerfile            # Docker образ
├── docker-compose.yml    # Docker Compose
├── alembic.ini          # Конфигурация Alembic
├── run.py               # Скрипт запуска
├── README.md            # Документация
└── INSTALL.md           # Инструкции по установке
```

## Устранение неполадок

### Проблема с портом
Если порт 8000 занят, измените его в `docker-compose.yml` или при запуске:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Проблема с базой данных
Если возникают проблемы с БД, удалите файл `organizations.db` и пересоздайте:
```bash
rm organizations.db
alembic upgrade head
python -m app.init_db
```

### Проблема с зависимостями
Если возникают проблемы с установкой зависимостей:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## Разработка

### Добавление новых миграций
```bash
alembic revision --autogenerate -m "Описание изменений"
alembic upgrade head
```

### Запуск тестов
```bash
pip install pytest pytest-asyncio
pytest tests/
```

### Линтинг кода
```bash
pip install flake8 black
flake8 app/
black app/
```

## Поддержка

При возникновении проблем:
1. Проверьте логи приложения
2. Убедитесь, что все зависимости установлены
3. Проверьте, что база данных инициализирована
4. Обратитесь к документации API: http://localhost:8000/docs
