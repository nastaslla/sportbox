# SportBox

SportBox - веб-приложение для учета спортсменов, тренеров, секций, расписания и платежей спортивной школы.

Проект построен на Django и закрывает основные рабочие сценарии спортивной организации: регистрацию пользователей с ролями, ведение профилей спортсменов, учет достижений и льгот, управление секциями, расписанием занятий, платежными событиями и оплатами.

## Возможности

- регистрация и авторизация пользователей через Django Allauth;
- роли пользователей: спортсмен, тренер, меценат и менеджер;
- личный кабинет спортсмена с профилем, родителями, достижениями, льготами и платежами;
- модерация заявок, достижений и льгот;
- учет секций, тренеров и участников секций;
- расписание занятий и отмены тренировок;
- платежные события, платежи, статусы оплат и генерация QR-данных;
- импорт и экспорт данных через административную панель;
- адаптированные шаблоны, SCSS-стили и статические ресурсы.

## Стек

- Python 3.12;
- Django 4.2;
- PostgreSQL или SQLite через `dj-database-url`;
- Dynaconf для конфигурации через переменные окружения;
- Django Allauth для учетных записей;
- django-import-export для импорта и экспорта;
- django-simple-history для истории платежей;
- django-sass-processor, django-compressor и WhiteNoise для статики;
- Docker, Gunicorn и Traefik для контейнерного запуска.

## Быстрый старт

Установите зависимости:

```powershell
uv sync --all-extras
```

Создайте файл `.env` в корне проекта:

```env
SPORTBOX_SECRET_KEY=dev-secret-key
SPORTBOX_DEBUG=1
SPORTBOX_ALLOWED_HOSTS=localhost,127.0.0.1
SPORTBOX_CSRF_TRUSTED_ORIGINS=http://localhost,http://127.0.0.1
SPORTBOX_DATABASE_URL=sqlite:///db.sqlite3
SPORTBOX_EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
SPORTBOX_ACCOUNT_EMAIL_VERIFICATION=none
```

Примените миграции и создайте администратора:

```powershell
uv run python manage.py migrate
uv run python manage.py createsuperuser
```

Запустите сервер разработки:

```powershell
uv run python manage.py runserver
```

После запуска приложение будет доступно по адресу:

```text
http://127.0.0.1:8000/
```

## Docker

Для локального контейнерного окружения используются compose-файлы из каталога `deploy/compose/local`.

Сначала создайте внешнюю сеть:

```powershell
docker network create web
```

Затем запустите инфраструктуру и приложение:

```powershell
docker compose -f deploy/compose/local/docker-compose.service.yml up -d
docker compose -f deploy/compose/local/docker-compose.yml up -d --build
```

По умолчанию приложение публикуется через Traefik на домене:

```text
http://sportbox.localhost/
```

## Полезные команды

Форматирование, статическая проверка и синхронизация зависимостей вынесены в `Makefile`:

```powershell
make install
make lint
```

Отдельные команды Django:

```powershell
uv run python manage.py makemigrations
uv run python manage.py migrate
uv run python manage.py collectstatic --noinput
uv run python manage.py compilemessages
uv run python manage.py compilescss
```

## Структура проекта

```text
server/apps/users          пользователи, роли, профили, родители, достижения и льготы
server/apps/sections       спортивные секции и участники секций
server/apps/schedule       расписание занятий и отмены тренировок
server/apps/payments       платежные события, платежи и QR-данные
server/apps/organizations  реквизиты организаций для платежей
server/apps/news           новости
server/apps/proxy          вспомогательные прокси-представления для поиска адресов
server/templates           HTML-шаблоны приложения
server/static              исходные статические файлы
deploy/compose             Docker Compose конфигурации
```
