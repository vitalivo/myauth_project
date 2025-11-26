# core/middleware.py
from django.http import JsonResponse
from users.models import User
from core.jwt_utils import decode_access_token


class JWTAuthenticationMiddleware:
    """
    Кастомный JWT middleware
    Делает:
    - request.user
    - request.user_roles (список строк)
    - request.is_staff (из токена!)
    - request.user.is_staff (переопределяем у объекта!)
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        print("\n=== MIDDLEWARE START ===")
        print("Path:", request.path)
        print("Authorization header:", request.META.get('HTTP_AUTHORIZATION', 'НЕТ!'))

        if request.path.startswith(('/admin/', '/api/auth/register/', '/api/auth/login/', '/api/auth/refresh/')):
            print("Пропускаем путь")
            return self.get_response(request)

        request.user = None
        request.user_roles = []
        request.is_staff = False

        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        print("Полный заголовок:", auth_header)

        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            print("Токен получен, длина:", len(token))
            payload = decode_access_token(token)
            print("Payload из токена:", payload)

            if payload:
                user_id = payload.get('sub')
                try:
                    user = User.objects.get(id=user_id, is_active=True)
                    print("НАШЛИ ПОЛЬЗОВАТЕЛЯ:", user.email, "is_staff в БД:", user.is_staff)
                    
                    request.user = user
                    request.user_roles = payload.get('roles', [])
                    request.is_staff = payload.get('is_staff', False)
                    print("УСПЕШНО: request.user =", request.user.email)
                    print("request.is_staff =", request.is_staff)
                except User.DoesNotExist:
                    print("Пользователь не найден или неактивен")
            else:
                print("Токен невалидный или просрочен")
        else:
            print("Нет Bearer в заголовке")

        response = self.get_response(request)
        print("=== MIDDLEWARE END ===\n")
        return response