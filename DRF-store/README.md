# Store API

REST API магазина продуктов на Django REST Framework.

## Стек

- Python 3.14
- Django 6.0
- Django REST Framework 3.17
- drf-spectacular (Swagger/OpenAPI)
- SQLite
- Pillow

## Установка и запуск

```bash
cd products
pip install djangorestframework drf-spectacular pillow (или из файла requirements.txt)

python manage.py migrate
python manage.py loaddata categories
python manage.py loaddata products
python manage.py runserver 127.0.0.1:8000
```

## Swagger

- Swagger UI: http://127.0.0.1:8000/api/docs/
- OpenAPI схема: http://127.0.0.1:8000/api/schema/

## Админка

- http://127.0.0.1:8000/admin/
- Логин: `admin`
- Пароль: `admin12345`

## Аутентификация

Получение токена:

```
POST /api/token/
{"username": "admin", "password": "admin12345"}
```

Ответ содержит `token`. Далее передавайте заголовок:

```
Authorization: Token <token>
```

## Эндпоинты

Вся бизнес-логика (сериализаторы, вьюхи, маршрутизация) вынесена в отдельное
приложение `api` с версией `v1` (`api/v1/`), доменные приложения
(`categories`, `catalog`, `cart`) содержат только модели.

| Метод  | URL                                  | Доступ          | Описание                              |
|--------|--------------------------------------|-----------------|---------------------------------------|
| GET    | /api/v1/categories/                  | любой           | Все категории с подкатегориями (пагинация) |
| GET    | /api/v1/products/                    | любой           | Продукты с пагинацией                 |
| GET    | /api/v1/cart/                        | авторизованный  | Состав корзины с количеством и суммой |
| DELETE | /api/v1/cart/                        | авторизованный  | Полная очистка корзины                |
| POST   | /api/v1/cart/items/                  | авторизованный  | Добавить продукт в корзину            |
| PUT/PATCH | /api/v1/cart/items/{product_id}/  | авторизованный  | Изменить количество продукта          |
| DELETE | /api/v1/cart/items/{product_id}/     | авторизованный  | Удалить продукт из корзины            |
| POST   | /api/token/                          | любой           | Получить токен                        |

## Тесты

```bash
python manage.py test
```
