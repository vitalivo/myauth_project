from django.urls import path
from .views import (
    RegisterView, LoginView,
    product_list, user_list, secret_admin
)

urlpatterns = [
    path('auth/register/', RegisterView.as_view()),
    path('auth/login/', LoginView.as_view()),
    
    path('products/', product_list),
    path('users/', user_list),
    path('secret/', secret_admin),
]