from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .models import CustomUser
from .serializers import UserListSerializer


@extend_schema(tags=['users'], summary='Список користувачів')
class UserListView(generics.ListAPIView):
    queryset = CustomUser.objects.order_by('id')
    serializer_class = UserListSerializer
    permission_classes = [IsAuthenticated]


@extend_schema(tags=['auth'], summary='Отримати JWT-токени')
class LoginView(TokenObtainPairView):
    pass


@extend_schema(tags=['auth'], summary='Оновити access-токен')
class RefreshView(TokenRefreshView):
    pass
