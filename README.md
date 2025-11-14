# HHTask

Необходимо реализовать backend-приложение – собственную систему аутентификации и авторизации. Приложение не должно быть полно-стью основано на соответствующих возможностях фреймворков, иду-щих «из коробки».

## Выбранные технологии

- Язык программирования: Python 3.10+
- Веб-фреймворк: FastAPI
- База данных: PostgreSQL (через asyncpg)
- ORM: Tortoise-ORM / Aerich (для миграций)
- Аутентификация: JWT (JSON Web Tokens), с access и refresh токенами
- Авторизация: RBAC (Role-Based Access Control)
- Способ: Header Bearer Token
- Хранение паролей: bcrypt
- Упаковка зависимостей: uv
- Упаковка приложения: Docker / Docker Compose
- Управление конфигурацией: dotenv
- Версионирование: Git

## Структура проекта

```
hhtask/
├── src/
│   ├── models.py       # Модели БД (User, Role, Resource, Permission)
│   ├── db.py          # Настройка подключения к БД
│   ├── config.py      # Конфигурация приложения
│   ├── auth.py        # Логика аутентификации
│   ├── security.py    # Хеширование паролей, работа с JWT
│   ├── schemas.py     # Pydantic схемы
│   └── views.py       # API endpoints
├── migrations/        # Миграции БД (Aerich)
├── main.py           # Точка входа приложения
├── Dockerfile        # Docker образ
├── docker-compose.yml # Docker Compose конфигурация
├── .env              # Переменные окружения (не коммитится)
├── .env.example      # Пример переменных окружения
└── pyproject.toml    # Зависимости проекта
```

## Модели данных

| Модель | Поля | Примечания |
|--------|------|------------|
| **User** | `id`, `username` (уник.), `email` (уник.), `hashed_password`, `is_active`, `role_id` (FK), `created_at`, `updated_at` | Пользователи |
| **Role** | `id`, `name` (уник.), `description`, `created_at`, `updated_at` | Связь с Permission (1 ко многим) |
| **Resource** | `id`, `name` (уник.), `description`, `created_at`, `updated_at` | Связь с Permission (1 ко многим) |
| **Permission** | `id`, `role_id` (FK), `resource_id` (FK), `actions` (JSON), `created_at`, `updated_at` | Уникальная пара `(role_id, resource_id)` |

## Быстрый старт с Docker

| Шаг | Команды |
|-----|---------|
| Клонирование и настройка | `cp .env.example .env` <br> `nano .env` |
| Запуск | `docker-compose up -d` <br> `docker-compose logs -f app` <br> `docker-compose down` <br> `docker-compose down -v` |
| Проверка | `curl http://localhost:8000/health` <br> `curl http://localhost:8000/` |

## Локальная разработка без Docker

| Шаг | Команды |
|-----|---------|
| Установка зависимостей | `pip install uv` <br> `uv pip install -r pyproject.toml` |
| Инициализация миграций | `aerich init-db` <br> `aerich migrate --name "описание_изменений"` <br> `aerich upgrade` |
| Запуск приложения | `python main.py` <br> `uvicorn main:app --reload --host 0.0.0.0 --port 8000` |

## Полезные команды

| Действие | Команда |
|-----------|---------|
| Логи PostgreSQL | `docker-compose logs -f postgres` |
| Подключение к БД | `docker exec -it hhtask_postgres psql -U hhtask_user -d hhtask_db` |
| Пересборка Docker | `docker-compose up -d --build` |
| Просмотр контейнеров | `docker-compose ps` |
