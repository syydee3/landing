# Landing Developer API

Backend для контактной формы лендинга: приём заявок, анализ тональности комментария через Google Gemini, сохранение в SQLite, email-уведомления и rate limiting по IP.

---

## 1. Как запустить проект

### Требования

- Python 3.10+ 
- Аккаунт Google AI (API-ключ Gemini)
- SMTP-доступ для отправки писем

### Установка зависимостей

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn sqlalchemy pydantic pydantic-settings email-validator google-generativeai python-dotenv
```

Рекомендуемые версии:

```text
fastapi==0.139.2
uvicorn==0.51.0
sqlalchemy==2.0.51
pydantic==2.13.4
pydantic-settings==2.14.2
email-validator==2.3.0
google-generativeai==0.8.6
python-dotenv==1.2.2
```

### Настройка переменных окружения

Создайте файл `.env` в каталоге `backend/`:

```env
AI_API_KEY=your_gemini_api_key

SMTP_HOST=smtp.example.com
SMTP_PORT=465
SMTP_USER=your@email.com
SMTP_PASSWORD=your_smtp_password

DATABASE_URL=sqlite:///./land.db
```

| Переменная | Описание |
|------------|----------|
| `AI_API_KEY` | Ключ Google Generative AI (Gemini) |
| `SMTP_HOST` | Хост SMTP-сервера |
| `SMTP_PORT` | Порт SMTP. Для `SMTP_SSL` обычно **465** (в коде дефолт `587`, но отправка идёт через `SMTP_SSL`) |
| `SMTP_USER` | Логин SMTP и адрес получателя уведомлений (владелец) |
| `SMTP_PASSWORD` | Пароль SMTP |
| `DATABASE_URL` | URL БД SQLAlchemy, например `sqlite:///./land.db` |

### Запуск

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

После запуска:

- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

Проверка:

```powershell
curl http://localhost:8000/api/health
```

---

## 2. Стек технологий

### Backend

| Компонент | Технология |
|-----------|------------|
| Язык | Python |
| Фреймворк | FastAPI |
| ASGI-сервер | Uvicorn |
| Валидация / настройки | Pydantic, pydantic-settings |
| ORM / БД | SQLAlchemy + SQLite |
| Почта | стандартная библиотека (`smtplib`, `email.mime`) |
| Валидация email | email-validator |
| Конфиг | `.env` через pydantic-settings / python-dotenv |

### AI

| Инструмент | Назначение |
|------------|------------|
| Google Gemini (`google-generativeai`) | Анализ тональности комментария заявки |
| Модель | `gemini-3.5-flash` |

---

## 3. Архитектура

### Структура проекта

```text
backend/
├── .env                      # секреты и настройки (не коммитить)
├── land.db                   # SQLite-база
├── logs/
│   ├── app.log               # логи приложения
│   └── rate_limit.txt        # хранилище rate limit по IP
├── app/
│   ├── main.py               # точка входа FastAPI, CORS, health, глобальный 500
│   ├── api/
│   │   └── contact.py        # POST /api/contact
│   ├── core/
│   │   ├── config.py         # Settings из .env
│   │   ├── database.py       # engine, Session, get_db
│   │   └── logger.py         # файловый + консольный логгер
│   ├── models/
│   │   └── contact.py        # ORM-модель ContactRequest
│   ├── schemas/
│   │   └── contact.py        # Pydantic-схемы запроса/ответа
│   ├── services/
│   │   ├── ai.py             # Gemini sentiment
│   │   ├── email.py          # SMTP-уведомления
│   │   └── rate_limit.py     # ограничение частоты запросов
│   └── repositories/         # зарезервировано (пока пусто)
└── README.md
```

### Паттерны проектирования

- **Слоистая архитектура:** `api` → `schemas` / `services` / `models` / `core`
- **Dependency Injection:** сессия БД через `Depends(get_db)`
- **Service layer:** AI, email и rate limiting вынесены из роутеров
- **Settings singleton:** единый объект `settings = Settings()`
- **Repository layer:** каталог есть, но пока не используется — роутер работает с ORM напрямую

### Почему такой стек

- **FastAPI** — удобный JSON API, автодокументация OpenAPI, нативная интеграция с Pydantic.
- **SQLite** — достаточно для pet/landing-проекта без отдельного сервера БД.
- **Gemini** — готовый sentiment-анализ без локальной NLP-модели.
- **Файловый rate limit** — простой cooldown по IP без Redis.
- **SMTP SSL** — уведомление владельцу и копия пользователю при каждой заявке.
- **CORS `*`** — фронтенд на другом origin/порту в локальной разработке.

---

## 4. Реализация API

Приложение: **Landing Developer API** `v1.0.0`.

### `GET /api/health`

Проверка живости сервиса.

**Ответ:**

```json
{ "status": "ok" }
```

### `POST /api/contact`

Приём заявки с формы: rate limit → AI-тональность → сохранение в БД → email → ответ.

#### Тело запроса

| Поле | Тип | Ограничения |
|------|-----|-------------|
| `name` | string | 2–50 символов |
| `phone` | string | 10–20 символов |
| `email` | email | валидный email (`EmailStr`) |
| `comment` | string | минимум 5 символов |

**Пример запроса:**

```http
POST /api/contact
Content-Type: application/json

{
  "name": "Jane Doe",
  "phone": "+1234567890",
  "email": "jane@example.com",
  "comment": "Interested in a website redesign."
}
```

**Пример успешного ответа:**

```json
{
  "id": 1,
  "name": "Jane Doe",
  "email": "jane@example.com",
  "ai_sentiment": "Positive"
}
```

Если Gemini недоступен, заявка всё равно сохраняется:

```json
{
  "id": 3,
  "name": "Jane Doe",
  "email": "jane@example.com",
  "ai_sentiment": "AI analysis unavailable"
}
```

В ответе **нет** полей `phone`, `comment`, `created_at`.

#### Порядок обработки

1. Проверка rate limit (возможен `429`)
2. Анализ тональности (ошибка AI не роняет запрос)
3. Запись в SQLite
4. Отправка писем (ошибка email логируется, HTTP-ответ всё равно успешный)
5. Возврат сохранённой записи

### Валидация и обработка ошибок

| Ситуация | Код | Поведение |
|----------|-----|-----------|
| Невалидное тело (Pydantic) | `422` | стандартный ответ FastAPI с `detail` |
| Слишком частые запросы с одного IP | `429` | `{"detail":"Too many requests. Please wait"}` |
| Необработанное исключение | `500` | `{"detail":"Error. Try later"}` (глобальный handler) |
| Ошибка Gemini | `200` | `ai_sentiment = "AI analysis unavailable"` |
| Ошибка SMTP | `200` | письмо не ушло, запись в БД уже есть, ошибка в логе |

---

## 5. AI-интеграция

### Инструменты и назначение

Файл: `app/services/ai.py`.

- Библиотека: `google.generativeai`
- Модель: `gemini-3.5-flash`
- Задача: классификация тональности поля `comment` → `Positive` / `Negative` / `Neutral`
- Результат пишется в колонку `ai_sentiment` таблицы `contact_requests`

### Fallback

При любой ошибке вызова Gemini (сеть, модель, регион, квота):

1. ошибка пишется в `logs/app.log`;
2. функция возвращает строку `"AI analysis unavailable"`;
3. заявка сохраняется и API отвечает успехом.

Вторичной модели и локального эвристического анализа нет — только строковый fallback.

### Промпт

```text
Ты анализатор тональности. Прочитай следующий комментарий и ответь
только одним словом (Positive, Negative или Neutral):

Комментарий: {comment_text}
```

---

## 6. Что сделано с помощью AI

Муторные моменты в написании кода и отправка email. Промты были вида: "Можно ли улучшить/что лучше поправить". 

---

## 7. Хранение данных

### Логи приложения

- Файл: `logs/app.log`
- Настройка: `app/core/logger.py`
- Уровень: `INFO`
- Формат: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`
- Handlers: файл + консоль
- Имя логгера: `land`

Пишутся health-check’и, ошибки Gemini/SMTP, успешные заявки.

### Rate limiting

- Реализация: `app/services/rate_limit.py`
- Хранилище: файл `logs/rate_limit.txt`
- Формат строки: `ip,unix_timestamp`
- Правило: **не чаще 1 запроса с IP за 60 секунд**
- При перезаписи удаляются записи старше **3600 секунд**

### Статистика и бизнес-данные

- БД: SQLite-файл `land.db` (`DATABASE_URL`)
- Таблица: `contact_requests`

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER PK | идентификатор заявки |
| `name` | VARCHAR | имя |
| `phone` | VARCHAR | телефон |
| `email` | VARCHAR | email |
| `comment` | TEXT | комментарий |
| `ai_sentiment` | VARCHAR / NULL | результат AI или fallback-строка |
| `created_at` | DATETIME | время создания (`utcnow`) |
