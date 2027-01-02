from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import ChangePasswordView, CustomTokenObtainPairView, UserMeView

urlpatterns = [
  path('auth/login/', CustomTokenObtainPairView.as_view(), name='auth-login'),
  path('auth/refresh/', TokenRefreshView.as_view(), name='auth-refresh'),
  path('users/me/', UserMeView.as_view(), name='users-me'),
  path('users/me/change-password/', ChangePasswordView.as_view(), name='users-me-change-password'),
]
