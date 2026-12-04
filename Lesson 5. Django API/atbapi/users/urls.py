from django.urls import path

from .views import LoginView, RefreshView, UserListView

urlpatterns = [
    path('users/', UserListView.as_view(), name='user-list'),
    path('token/', LoginView.as_view(), name='token-obtain'),
    path('token/refresh/', RefreshView.as_view(), name='token-refresh'),
]
