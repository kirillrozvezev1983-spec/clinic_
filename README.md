# Клиника — курсовая работа (Django REST + HTML/JS)

API для записи пациентов в клинику + клиент на чистом HTML/JavaScript.

## Запуск (в двух отдельных терминалах)
В архиве уже лежит готовая база db.sqlite3 с демо-данными, поэтому migrate и seed можно пропустить.

```bash
pip install -r requirements.txt
# настройки БД и секретный адрес админки — в файле .env (пустой DATABASE_NAME = SQLite)
python manage.py migrate
python manage.py seed            # демо-данные и пользователи
python manage.py runserver 8000  # API:  http://127.0.0.1:8000/api/v1/
cd client && python -m http.server 5500   # клиент: http://127.0.0.1:5500
python manage.py test            # автотесты API
```

## Демо-аккаунты (создаёт `seed`)
| Логин | Пароль | Роль |
|---|---|---|
| patient | patient12345 | пациент |
| admin | admin12345 | суперадмин (все права) |
| content | content12345 | админ: только объявления и альбом (в /admin/) |
| registrar | registrar12345 | админ: только врачи и записи (в /admin/) |

Django-админка: http://127.0.0.1:8000/admin/ (разные права через группы).

## API
| Метод | URL | Кто | Что делает |
|---|---|---|---|
| POST | /api/v1/register/ | все | регистрация |
| POST | /api/v1/token/ | все | JWT (access + refresh) |
| POST | /api/v1/token/refresh/ | все | обновить токен |
| GET/PUT/PATCH | /api/v1/me/ | пользователь | личный кабинет |
| GET | /api/v1/doctors/ | все | список врачей (пагинация) |
| POST/PUT/PATCH/DELETE | /api/v1/doctors/{id}/ | админ | редактирование врачей |
| GET | /api/v1/appointments/?doctor={id} или ?patient={id} | админ | история приёма врача (с оценками) / история посещений пациента |
| GET/POST | /api/v1/appointments/ | пациент | свои записи / записаться |
| PATCH | /api/v1/appointments/{id}/ | пациент | выставить оценку (после приёма) |
| DELETE | /api/v1/appointments/{id}/ | пациент/админ | отменить / удалить запись |
| GET | /api/v1/patients/ | админ | список пациентов |
| GET / POST,PUT,PATCH,DELETE | /api/v1/announcements/?kind=event\|promo | все / админ | события и акции |
| GET / POST,PUT,PATCH,DELETE | /api/v1/gallery/ | все / админ | альбом клиники |

## Структура
- `clinic_project/` — настройки проекта (.env, JWT, CORS, axes, пагинация)
- `clinic/models.py` — Doctor, Appointment, Announcement, GalleryImage
- `clinic/serializers.py` — валидация (время в будущем, рабочие часы, занятость, оценка 1–5)
- `clinic/permissions.py`, `clinic/views.py`, `clinic/urls.py` (router), `clinic/admin.py`
- `client/` — `*.html` (страницы), `js/api.js` (запросы + JWT), `js/ui.js` (общие функции), `js/<страница>.js`, `css/style.css`
