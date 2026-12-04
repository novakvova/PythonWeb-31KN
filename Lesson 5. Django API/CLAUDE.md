# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.
Використовуй короткі відповіді, без зайвого коду, лише важлива інформація!

Перед рефакторингом і роботою з кодом завжди читай файл @spec.md

## Commands

The Django project lives in `atbapi/` (the folder containing `manage.py`). Run all `manage.py` commands from there, using the project venv at `.venv/` (Windows; `py` launcher as in README).

```
.venv\Scripts\activate.bat
cd atbapi
py manage.py runserver 4099          # API + admin on http://127.0.0.1:4099
py manage.py makemigrations users    # after changing users/models.py
py manage.py migrate
py manage.py test users              # all tests in the users app
py manage.py test users.tests.SomeTestCase.test_name   # single test
```

No linter or formatter is configured.

## Architecture

- **Project**: `atbapi/atbapi/` holds `settings.py`, `urls.py` (admin, `api/schema/`, `swagger/`, `redoc/` from drf-spectacular). The only app is `users/`.
- **Auth**: `AUTH_USER_MODEL = 'users.CustomUser'` (extends `AbstractUser`, adds `email` as unique and three optional `ImageField`s: `image_small/medium/large`). Changing the user model after the initial migration is painful, so keep it in mind before altering it.
- **REST layer**: DRF with `JWTAuthentication` as the only default authentication class (`rest_framework_simplejwt`; access token 1h, refresh 30d). `users/views.py` and `users/tests.py` are still empty stubs; the API surface so far is only the auto-generated schema docs. New endpoints will need views and URL routes added (there is no `users/urls.py` yet).
- **Images**: `IMAGES_URL` / `IMAGES_ROOT` and `DJANGORESIZED_DEFAULT_*` settings exist for resizing uploads to WEBP, but nothing in the code uses them yet. The `django-resized` package is not installed.
- **Database**: PostgreSQL hosted on Neon, configured directly in `DATABASES` in `settings.py`. Commands that touch the DB (`migrate`, `runserver`, `test`) need network access. `atbapi/db.sqlite3` is a leftover and is not used.
- **CORS**: `CORS_ALLOW_ALL_ORIGINS = True`; `corsheaders` middleware is at the top of `MIDDLEWARE`.

## Things to be careful about

- `settings.py` hardcodes `SECRET_KEY` and the Neon database password, and sets `DEBUG = True` and `ALLOWED_HOSTS = ['*']`. Don't copy these values into other files or commits; prefer moving them to environment variables when touching this file.
- `requirements.txt` only lists Django's own dependencies (Django, asgiref, sqlparse, tzdata). The packages the code actually needs (djangorestframework, drf-spectacular, django-cors-headers, djangorestframework-simplejwt, psycopg2-binary, Pillow) are installed in `.venv` but are not in the file. Add them when you change dependencies, so `pip install -r requirements.txt` works on a fresh clone.

## Правила кодування

- Мова коду — англійська (імена, коментарі); повідомлення для користувача — українською.
- Нові налаштування читай через `os.environ` / `django-environ`, а не додавай нові літерали в `settings.py`.
- Не змінюй `AUTH_USER_MODEL`, `0001_initial.py` або існуючі міграції; зміни моделей — лише новою міграцією.
- Нові залежності додавай у `requirements.txt` одразу разом із встановленням.
- Не використовуй `DEBUG`/`ALLOWED_HOSTS`/CORS-значення з `settings.py` як приклад для нового коду.

## Правила архітектури

- Логіку API розділяй за шарами: `models.py` → `serializers.py` (валідація, перетворення) → `views.py` (HTTP) → `urls.py` (маршрути). Бізнес-логіку виноси в `services.py`, а не в views.
- Кожен новий застосунок реєструй в `INSTALLED_APPS`, а його маршрути підключай через `include()` у `atbapi/urls.py`.
- Схема API: для кожного нового view задавай `serializer_class` або `extend_schema`, щоб drf-spectacular генерував коректну документацію.
- Автентифікація — лише JWT (`Authorization: Bearer`). Для захищених ендпоінтів явно став `permission_classes = [IsAuthenticated]`, бо глобального дозволу немає.
- Завантаження зображень обробляй в одному місці (сервіс), а не в кожному view; поля `image_small/medium/large` заповнюй разом.

## Правила тестування

- Тести пишемо в `users/tests.py` (або `users/tests/` при зростанні), використовуємо `django.test.TestCase`; для API — `rest_framework.test.APITestCase` / `APIClient`.
- Тести працюють проти Neon (тестова БД створюється з префіксом `test_`), тож запускай їх з мережею; не чисти основну БД у тестах.
- Кожен новий ендпоінт покривай тестами: успішний сценарій, відмова без токена (401), невалідні дані (400).
- Для тестів зображень використовуй тимчасові файли (`SimpleUploadedFile`), а не файли з `IMAGES_ROOT`.
- Перед завершенням змін запускай `py manage.py test users` і повідомляй результат як є, без припущень про успіх.
