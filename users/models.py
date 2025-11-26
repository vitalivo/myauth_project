# users/models.py — ПОЛНАЯ ВЕРСИЯ (всё остальное оставляем как было)

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
import bcrypt


def hash_password(raw_password: str) -> str:
    return bcrypt.hashpw(raw_password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('utf-8')


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)   # ← важно!
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):   # ← добавили PermissionsMixin
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    patronymic = models.CharField(max_length=150, blank=True, null=True)

    password_hash = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email

    def set_password(self, raw_password: str):
        self.password_hash = hash_password(raw_password)
        # Важно: также обновляем password для Django PermissionsMixin
        self.password = f"bcrypt${self.password_hash}"

    def check_password(self, raw_password: str) -> bool:
        return bcrypt.checkpw(raw_password.encode('utf-8'), self.password_hash.encode('utf-8'))

    def deactivate(self):
        self.is_active = False
        self.save(update_fields=['is_active'])

    # Эти два свойства нужны для админки и PermissionsMixin
    @property
    def is_superuser(self):
        return self.is_staff  # у нас is_staff = суперпользователь

    @is_superuser.setter
    def is_superuser(self, value):
        self.is_staff = value