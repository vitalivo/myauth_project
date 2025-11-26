# core/permissions.py
from functools import wraps
from django.http import JsonResponse
from permissions.models import RolePermission


def require_permission(element_code: str, action: str):
    """
    action: 'read', 'read_all', 'create', 'update', 'update_all', 'delete', 'delete_all'
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            print(f"Проверка прав: {element_code} → {action}")

            # 401 — нет пользователя
            if not getattr(request, 'user', None):
                print("Нет request.user → 401")
                return JsonResponse({"detail": "Authentication required"}, status=401)

            # АДМИН ПРОХОДИТ ВЕЗДЕ
            if getattr(request, 'is_staff', False):
                print("Админ (is_staff=True) — пропускаем!")
                return view_func(request, *args, **kwargs)

            # Проверка по ролям
            user_roles = getattr(request, 'user_roles', [])
            print("Роли пользователя:", user_roles)

            for role_name in user_roles:
                try:
                    perm = RolePermission.objects.get(
                        role__name=role_name,
                        element__code=element_code
                    )
                    # Простая проверка — можно расширить
                    if getattr(perm, f"can_{action}", False) or getattr(perm, f"can_{action}_all", False):
                        print(f"Разрешение дано: {role_name} → {element_code}")
                        return view_func(request, *args, **kwargs)
                except RolePermission.DoesNotExist:
                    continue

            print("Доступ запрещён → 403")
            return JsonResponse({"detail": "Forbidden"}, status=403)

        return wrapper
    return decorator   # ЭТА СТРОКА ДОЛЖНА БЫТЬ!