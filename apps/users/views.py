from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.users.models import CustomUser
from apps.users.serializers import (
  ChangePasswordSerializer,
  CustomTokenObtainPairSerializer,
  UserMeSerializer,
)
from apps.users.services import UserService


class CustomTokenObtainPairView(TokenObtainPairView):
  serializer_class = CustomTokenObtainPairSerializer
  permission_classes = [AllowAny]


class UserMeView(generics.RetrieveUpdateAPIView):
  serializer_class = UserMeSerializer
  permission_classes = [IsAuthenticated]
  http_method_names = ['get', 'patch', 'head', 'options']

  def get_object(self) -> CustomUser:
    user = self.request.user
    if not isinstance(user, CustomUser):
      raise ValueError("Usuário autenticado inválido.")
    return user


class ChangePasswordView(APIView):
  permission_classes = [IsAuthenticated]

  def post(self, request: Request) -> Response:
    user = request.user
    if not isinstance(user, CustomUser):
      raise ValueError("Usuário autenticado inválido.")

    serializer = ChangePasswordSerializer(
      data=request.data,
      context={"request": request},
    )
    serializer.is_valid(raise_exception=True)
    UserService.alterar_senha(
      user=user,
      nova_senha=serializer.validated_data["nova_senha"],
    )
    return Response(
      {'detail': 'Senha alterada com sucesso.'},
      status=status.HTTP_200_OK,
    )
