# spec.md — Технічна специфікація: Django REST API (atbapi)

Документ описує поточний стан проєкту: структуру, технології, залежності та ключові архітектурні рішення. Джерело правди — код у `atbapi/`, `requirements.txt` та встановлені пакети в `.venv/`.

## 1. Огляд

Навчальний проєкт «Simple REST API» на Django + Django REST Framework. Наразі реалізовано:

- кастомну модель користувача з полями зображень;
- JWT-автентифікацію;
- автоматичну документацію API (OpenAPI / Swagger / ReDoc);
- адмін-панель Django.

Бізнес-ендпоінти (реєстрація, логін, CRUD користувачів) ще не написані: `users/views.py` і `users/tests.py` порожні, `users/urls.py` відсутній.

## 2. Структура проєкту

```
Lesson 5. Django API/          ← корінь під-проєкту (git-репозиторій — батьківська папка «Projects»)
├── .gitignore                 ← ігнорує .venv, .idea, .env, __pycache__, .kilo
├── .idea/                     ← конфігурація PyCharm (не в git)
├── .venv/                     ← віртуальне середовище Python (не в git)
├── README.md                  ← короткі інструкції з налаштування та запуску (українською/англійською, команди для Windows)
├── requirements.txt           ← залежності (неповний, див. розділ 4)
├── CLAUDE.md                  ← інструкції для Claude Code
├── spec.md                    ← цей документ
└── atbapi/                    ← Django-проєкт
    ├── manage.py
    ├── db.sqlite3             ← невикористовуваний залишок (БД — PostgreSQL)
    ├── atbapi/                ← пакет конфігурації проєкту
    │   ├── settings.py        ← усі налаштування (INSTALLED_APPS, DB, JWT, CORS, DRF, spectacular, зображення)
    │   ├── urls.py            ← кореневі маршрути
    │   ├── asgi.py / wsgi.py  ← точки входу для серверів
    │   └── __init__.py
    └── users/                 ← єдиний застосунок
        ├── models.py          ← CustomUser
        ├── admin.py           ← порожній (моделі не зареєстровані)
        ├── views.py           ← порожній
        ├── tests.py           ← порожній
        ├── apps.py
        └── migrations/
            └── 0001_initial.py  ← створення CustomUser
```

## 3. Технологічний стек

| Шар | Технологія | Версія (з `.venv`) |
|---|---|---|
| Мова | Python | 3.x (через launcher `py`) |
| Web-фреймворк | Django | 6.1.3 |
| REST API | Django REST Framework | 3.18.3 |
| Автентифікація | djangorestframework-simplejwt (PyJWT 2.15.1) | 5.5.1 |
| Схема API / Swagger / ReDoc | drf-spectacular (+ inflection, jsonschema, pyyaml, uritemplate) | 0.30.0 |
| CORS | django-cors-headers | 4.9.0 |
| База даних | PostgreSQL (хмарний Neon) через psycopg2-binary | 2.9.13 |
| Зображення | Pillow | 13.0.0 |
| Залежності Django | asgiref, sqlparse, tzdata | 3.13.0, 0.6.1, 2026.6 |

## 4. Залежності

### 4.1. Фактичні (встановлені в `.venv`)

Прямі: Django, djangorestframework, djangorestframework-simplejwt, drf-spectacular, django-cors-headers, psycopg2-binary, Pillow.
Транзитивні: asgiref, sqlparse, tzdata, attrs, inflection, jsonschema (+ jsonschema-specifications, referencing), pyjwt, pyyaml, uritemplate.

### 4.2. Фіксація в `requirements.txt`

Файл містить лише 4 рядки: `asgiref==3.13.0`, `Django==6.1.3`, `sqlparse==0.6.1`, `tzdata==2026.6`.

**Відсутні** прямі залежності: djangorestframework, djangorestframework-simplejwt, drf-spectacular, django-cors-headers, psycopg2-binary, Pillow та їхні транзитивні пакети. Отже, `pip install -r requirements.txt` на чистому середовищі не дасть працюючого проєкту. Рекомендація: виконати `pip freeze > requirements.txt` після встановлення всіх пакетів (або вести явний список прямих залежностей).

### 4.3. Залежності в налаштуваннях без пакета

`DJANGORESIZED_*` налаштування відповідають пакету `django-resized`, але він не встановлений і не використовується в коді.

## 5. Конфігурація (`settings.py`)

- **Застосунки**: admin, auth, contenttypes, sessions, messages, staticfiles, `rest_framework`, `drf_spectacular`, `corsheaders`, `users`.
- **Користувач**: `AUTH_USER_MODEL = 'users.CustomUser'` — задано до першої міграції, тому його не можна змінити без перебудови БД.
- **DRF**: схема — `drf_spectacular.openapi.AutoSchema`; автентифікація — лише `JWTAuthentication`. Дозволи (permission classes) не задані, тобто за замовчуванням `AllowAny`.
- **JWT**: access-токен — 1 година, refresh — 30 днів.
- **БД**: PostgreSQL на Neon (`neondb`, порт 5432), параметри жорстко задані в коді.
- **Мідлвари**: CORS → Security → Session → Common → CSRF → Auth → Messages → Clickjacking.
- **CORS**: `CORS_ALLOW_ALL_ORIGINS = True`.
- **Локалізація**: `en-us`, `TIME_ZONE = 'UTC'`, `USE_TZ = True`.
- **Зображення**: `IMAGES_URL = '/images/'`, `IMAGES_ROOT = BASE_DIR / 'images'`; параметри ресайзу: 1920×1080, масштаб 0.5, якість 85, формат WEBP, зберігання EXIF, нормалізація повороту.
- **Пошта**: `MAILERS` задано, але не використовується (вихід у консоль, `console.EmailBackend`).
- **Документація**: заголовок «DjangoApi», версія 1.0.0, `SERVE_INCLUDE_SCHEMA = False`, `COMPONENT_SPLIT_REQUEST = True`.

## 6. Модель даних

### CustomUser (`users/models.py`)

Наслідує `AbstractUser` (стандартні поля: username, first/last name, password, is_staff, is_active, date_joined тощо).

| Поле | Тип | Примітка |
|---|---|---|
| `email` | EmailField | **unique**; перевизначено, щоб зробити унікальним |
| `image_small` | ImageField | `upload_to='images/'`, null/blank |
| `image_medium` | ImageField | `upload_to='images/'`, null/blank |
| `image_large` | ImageField | `upload_to='images/'`, null/blank |

`__str__` повертає email. Міграція `0001_initial` відповідає цій моделі.

Зауваги:
- `username` залишається обов'язковим `USERNAME_FIELD` (за замовчуванням), email лише унікальний, але не є логіном.
- Три поля зображень однакові за типом; логіка їх заповнення (ресайз до small/medium/large) ще не реалізована.

## 7. API та маршрутизація

Зареєстровані маршрути (`atbapi/urls.py`):

| Шлях | Призначення |
|---|---|
| `/admin/` | Django admin |
| `/api/schema/` | OpenAPI-схема (SpectacularAPIView) |
| `/swagger/` | Swagger UI (читає `/api/schema/`) |
| `/redoc/` | ReDoc (читає `/api/schema/`) |
| `/api/users/` | Список користувачів (GET, потрібен JWT) — `users/urls.py` |
| `/api/token/` | Отримання пари access/refresh (POST, simplejwt) |
| `/api/token/refresh/` | Оновлення access-токена (POST, simplejwt) |

Маршрути застосунку `users` підключено через `include('users.urls')` під префіксом `api/`. Ендпоінт списку має `permission_classes = [IsAuthenticated]` і виводить поля без пароля та зображень.

Демо-дані: команда `py manage.py seed_users` створює трьох користувачів (ключ — email, повторний запуск не дублює).

## 8. Архітектурні рішення

1. **Один застосунок `users`** — увесь функціонал розміщено в одному застосунку; подальше розширення має йти через нові застосунки або `users/urls.py` + `views.py`.
2. **Кастомна модель користувача з першого дня** — стандартна рекомендація Django для нових проєктів, дозволяє додавати поля (зображення) без обхідних шляхів.
3. **Stateless автентифікація через JWT** — сесії Django існують у мідлварах, але DRF використовує лише JWT; ідентифікація клієнта не прив'язана до cookie.
4. **Схема API генерується з коду** (drf-spectacular) — документація оновлюється автоматично; `COMPONENT_SPLIT_REQUEST` розділяє схеми запиту та відповіді.
5. **Хмарна PostgreSQL** замість локальної SQLite — `db.sqlite3` залишився від раннього етапу.
6. **Обробка зображень** заплановано через налаштування `DJANGORESIZED_*` (ресайз + WEBP) — поки лише конфігурація.
7. **Відкритий CORS** — зручно для розробки фронтенду, але не підходить для продакшену.
8. **Режим розробки за замовчуванням** — `DEBUG = True`, `ALLOWED_HOSTS = ['*']`, `SECRET_KEY` у коді.

## 9. Безпека та ризики

| Ризик | Рівень | Опис |
|---|---|---|
| Секрети в коді | Високий | `SECRET_KEY` і пароль до БД Neon у `settings.py` (потрапляють у git). Пароль слід вважати скомпрометованим і замінити. |
| `DEBUG = True` у продакшені | Високий | Розкриває трейсбеки та налаштування. |
| `ALLOWED_HOSTS = ['*']` | Середній | Вимкнено захист від Host header injection. |
| `CORS_ALLOW_ALL_ORIGINS = True` | Середній | Будь-який домен може робити запити з браузера. |
| Немає DRF permission classes | Середній | Після появи ендпоінтів потрібно явно задати `IsAuthenticated` або аналог. |
| Невідомий статус `db.sqlite3` | Низький | Файл зайвий; його можна видалити або додати до `.gitignore`. |

## 10. Нереалізовано / наступні кроки

- Зареєструвати `CustomUser` в `users/admin.py`.
- Написати тести в `users/tests.py`.
- Реалізувати обробку зображень (small/medium/large) або прибрати `DJANGORESIZED_*`.
- Винести секрети та налаштування середовища (`DEBUG`, `ALLOWED_HOSTS`, DB) у змінні оточення; додати `.env` до використання (вже є в `.gitignore`).
- Виправити `requirements.txt`.
- Видалити `db.sqlite3` і `MAILERS`, якщо не потрібні.
