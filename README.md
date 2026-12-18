# 📈 Trader's Notebook

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Fabric.js](https://img.shields.io/badge/Fabric.js-5.3-orange)
![Plotly.js](https://img.shields.io/badge/Plotly.js-2.32-3F4F75?logo=plotly&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-gpt--3.5--turbo-412991?logo=openai&logoColor=white)

**Trader's Notebook** — веб-приложение для трейдеров: заметки с интерактивными графиками криптовалют,
рисованием прямо поверх свечей, текстовыми описаниями и чатом с ChatGPT.

Пользователь регистрируется, настраивает BingX API-ключи и OpenAI, после чего может создавать
торговые заметки: каждая заметка состоит из холстов (iframe), на которых загружается
свечной график с биржи BingX и поверх него можно рисовать фигуры, линии, текст, браш и т. д.
(Fabric.js). К каждому холсту прилагается текстовое поле с описанием. Есть корзина
(мягкое удаление заметок и отдельных холстов), а также чат с GPT-3.5-turbo.

---

## ✨ Возможности

- 🔐 **Регистрация и вход** по логину/паролю, сессии в cookie.
- ⚙️ **Настройки**: смена пароля, хранение BingX API key / secret key для загрузки графиков.
- 📓 **Блокнот**: список заметок, создание, мягкое удаление и восстановление заметок и отдельных холстов, сортировка.
- 📊 **Графики BingX**: свечной график (Plotly) и холст заметки — загрузка по символу, таймфрейму,
  количеству свечей или диапазону дат.
- 🎨 **Редактор на Fabric.js**: прямоугольник, круг, эллипс, треугольник, линия, текст, кисть;
  цвет обводки/заливки, прозрачность, толщина кисти, слои (To Front / To Back), копирование/вставка,
  удаление, отражение по X/Y, группировка/разгруппировка, зум и панорамирование.
- 💬 **Чат с ChatGPT** (`gpt-3.5-turbo`) через OpenAI API, поддержка HTTP-прокси.
- 📖 **Страницы About и Tutorial** с инструкцией по интерфейсу.

---

## 🖼️ Скриншоты

| Блокнот | Заметка с графиком |
| --- | --- |
| ![Notebook](site/static/img/notebook.png) | ![Note](site/static/img/note.png) |

| Чат | Настройки |
| --- | --- |
| ![Chat](site/static/img/chat.png) | ![Settings](site/static/img/settings.png) |

---

## 🛠️ Стек

- **Backend:** Python, Flask, OpenAI Python SDK, requests, pandas, sqlite3, python-dotenv
- **Frontend:** HTML (Jinja2), CSS, чистый JavaScript, Fabric.js, Plotly.js
- **Биржа:** BingX Open API (подпись HMAC-SHA256)

---

## 🚀 Запуск (dev)

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # Linux / macOS
pip install -r requirements.txt
python main.py
```

Сервер поднимется на `http://127.0.0.1:5000`.

### Переменные окружения

Скопируйте `.env.example` в `.env` и заполните:

| Переменная | Назначение |
| --- | --- |
| `OPENAI_API_KEY` | Ключ OpenAI для чата |
| `OPENAI_PROXY` | Необязательный HTTP-прокси для запросов к OpenAI (например, `http://user:pass@host:port`) |
| `API_KEY`, `SECRET_KEY` | BingX-ключи, используются только в `python db.py` для создания тестового пользователя |

> `.env` и `db.db` добавлены в `.gitignore` и не должны попадать в репозиторий.

---

## 📁 Структура проекта

```text
Trader's Notebook/
├── main.py                # Flask-приложение: маршруты, авторизация по сессии, API-эндпоинты
├── db.py                  # Слой SQLite: пользователи, сессии, секреты, заметки, холсты
├── bingx_api.py           # Клиент BingX Open API: подпись запросов, свечи, список символов
├── chatgpt.py             # Обёртка над OpenAI API (gpt-3.5-turbo, опциональный прокси)
├── requirements.txt       # Зависимости Python
├── .env.example           # Шаблон переменных окружения
├── .gitignore             # Игнор .env, БД, кэшей и т. п.
├── canvas_test.json       # Тестовый JSON холста
└── site/
    ├── templates/         # HTML-шаблоны Jinja2
    │   ├── index.html     # Страница входа
    │   ├── register.html  # Страница регистрации
    │   ├── settings.html  # Настройки: пароль и ключи BingX
    │   ├── notebook.html  # Список заметок пользователя
    │   ├── note.html      # Заметка: title, список холстов, описания, корзина
    │   ├── paint.html     # Холст Fabric.js + загрузка свечей + панель инструментов
    │   ├── chat.html      # Чат с ChatGPT
    │   ├── charts.html    # Отдельная страница со свечным графиком Plotly
    │   ├── about.html     # О проекте
    │   ├── tutorial.html  # Обучение со скриншотами
    │   └── notebook_nav.html # Общая навигационная шапка
    └── static/
        ├── css/           # Стили страниц
        │   ├── base.css
        │   ├── about.css
        │   ├── charts.css
        │   ├── chat.css
        │   ├── indexStyle.css
        │   ├── note.css
        │   ├── notebook.css
        │   ├── notebook_nav.css
        │   ├── paint.css
        │   ├── register.css
        │   ├── settings.css
        │   └── tutorial.css
        ├── js/            # Клиентские скрипты
        │   ├── indexScript.js    # Логин: SHA-256 пароля и запрос /check_user_credentials
        │   ├── register.js       # Регистрация: SHA-256 пароля и запрос /add_user
        │   ├── settings.js       # Смена пароля и сохранение ключей BingX
        │   ├── chat.js           # Отправка сообщений в /ask и рендер диалога
        │   ├── notebook_nav.js   # Кнопка выхода
        │   ├── paint.js          # Черновой набросок рисования на canvas (не подключён к страницам)
        │   ├── charts.js         # Пустая заготовка
        │   ├── note.js           # Пустая заготовка
        │   ├── fabric.js         # Библиотека Fabric.js (vendored)
        │   └── plotly.js         # Библиотека Plotly.js (vendored)
        ├── fonts/
        │   └── Poetsen_One.ttf   # Шрифт интерфейса
        └── img/                  # Иконки, скриншоты для туториала и картинки инструментов
```

### Маршруты `main.py`

| Метод | Путь | Описание |
| --- | --- | --- |
| GET | `/` | Вход (или редирект в `/notebook`) |
| GET | `/register` | Регистрация |
| POST | `/add_user` | Создание пользователя |
| POST | `/check_user_credentials` | Проверка логина/пароля, выдача cookie `userid` и `sessionid` |
| GET | `/log_out` | Выход, удаление сессии |
| GET | `/notebook` | Список заметок; `?note=<id>` открывает заметку (`-1` — создать) |
| GET | `/39408340340484083404380348043.0487047434074043/` | Холст заметки (iframe) |
| GET | `/settings`, POST `/change_password`, `/change_secrets` | Настройки |
| POST | `/load_chart`, `/get_candles` | Загрузка свечей с BingX |
| POST | `/save_canvas`, `/save_content`, `/save_note` | Сохранение холста, описания и заметки |
| GET | `/chatbot`, POST `/ask` | Чат с ChatGPT |
| GET | `/charts`, `/about`, `/tutorial` | Графики и информационные страницы |

### Таблицы SQLite

- `Users` — `id`, `login`, `password_hash`
- `Sessions` — `user_id`, `session_id`
- `NotebooksUserSecrets` — `id`, `user_id`, `api_key`, `secret_key`
- `Notes` — `user_id`, `id`, `title`, `canvases_order`, `is_deleted`
- `_{user_id}_canvases` — `note_id`, `canvas_id`, `description`, `canvas`, `is_deleted`
- `ChatbotSecrets` — `user_id`, `api_key`

---

## ⚠️ Известные ограничения и безопасность

Это учебный/ранний проект, и в нём намеренно оставлены честные пометки о слабых местах:

- Пароль хэшируется **на клиенте** (SHA-256 без соли) — по сети передаётся хэш, и хранится он в БД как есть.
  Для продакшена нужно хэшировать на сервере (например, `werkzeug.security` / bcrypt / Argon2).
- BingX API-ключи и секреты хранятся в SQLite **в открытом виде**; нет шифрования.
- Нет защиты от CSRF, cookie сессии без `HttpOnly`/`Secure`/срока жизни.
- `app.run(debug=True)` — только для локальной разработки.
- Модель `gpt-3.5-turbo` устарела, ключ OpenAI берётся из `.env`.

---

## 👤 Автор

**Галковский Артём** — [ArtemGalkovsky](https://github.com/ArtemGalkovsky)
