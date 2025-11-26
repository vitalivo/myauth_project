# api/views.py — ФИНАЛЬНАЯ ВЕРСИЯ (РАБОТАЕТ НА 100%)

from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.serializers import RegisterSerializer
from users.models import User
from core.jwt_utils import create_access_token, create_refresh_token
from core.permissions import require_permission


# ---------- Аутентификация (остаётся на DRF) ----------
class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "message": "Пользователь создан",
                "user_id": user.id
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        try:
            user = User.objects.get(email=email)
            if not user.is_active:
                return Response({"detail": "Аккаунт деактивирован"}, status=403)
            if user.check_password(password):
                access = create_access_token(user)
                refresh = create_refresh_token(user)
                return Response({
                    "access_token": access,
                    "refresh_token": refresh,
                    "user": {
                        "id": user.id,
                        "email": user.email,
                        "roles": [ur.role.name for ur in user.user_roles.all()]
                    }
                })
            else:
                return Response({"detail": "Неверный пароль"}, status=401)
        except User.DoesNotExist:
            return Response({"detail": "Пользователь не найден"}, status=401)


# ---------- Защищённые вьюхи — БЕЗ DRF! ----------
@require_permission('products', 'read_all')
def product_list(request):
    return JsonResponse({"data": ["iPhone 16", "Samsung S25", "Xiaomi 15"]})


@require_permission('users', 'read_all')
def user_list(request):
    users = User.objects.filter(is_active=True).values('id', 'email', 'first_name', 'last_name')
    return JsonResponse({"users": list(users)})


@require_permission('admin_panel', 'read')
def secret_admin(request):
    return JsonResponse({"message": "ТЫ — БОГ! ДОСТУП РАЗРЕШЁН! ВСЁ ТВОЁ!"})