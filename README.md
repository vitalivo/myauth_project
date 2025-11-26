# Django Custom JWT + RBAC от А до Я

Собственная система аутентификации и авторизации с нуля.

Никаких simplejwt, django.contrib.auth, DRF Authentication — только чистый Django + PyJWT + bcrypt.

### Реализовано:
- Кастомная модель User с bcrypt
- JWT (access + refresh) вручную
- Кастомный middleware → request.user + request.is_staff
- RBAC: роли → элементы → права (свои/все)
- Декоратор @require_permission
- Полная админка с управлением ролями
- 401 / 403 как в ТЗ
- Мягкое удаление
- Всё через API

### Стек:
Django 5.2 + DRF (только для сериалайзеров) + PostgreSQL + PyJWT + bcrypt

