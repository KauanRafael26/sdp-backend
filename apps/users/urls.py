from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import CustomTokenObtainPairView

urlpatterns = [
  path('auth/login/', CustomTokenObtainPairView.as_view(), name='auth-login'),
  path('auth/refresh/', TokenRefreshView.as_view(), name='auth-refresh'),
]
