# permissions/models.py
from django.db import models
from users.models import User


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class BusinessElement(models.Model):
    code = models.CharField(max_length=50, unique=True)   # users, products, orders, permissions
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.code} — {self.name}"


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE)

    can_read = models.BooleanField(default=False)          # свои
    can_read_all = models.BooleanField(default=False)      # все
    can_create = models.BooleanField(default=False)
    can_update = models.BooleanField(default=False)        # свои
    can_update_all = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)        # свои
    can_delete_all = models.BooleanField(default=False)

    class Meta:
        unique_together = ('role', 'element')
        verbose_name = 'Правило доступа'
        verbose_name_plural = 'Правила доступа'

    def __str__(self):
        return f"{self.role.name} → {self.element.code}"


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'role')