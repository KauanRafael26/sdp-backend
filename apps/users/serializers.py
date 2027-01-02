from typing import Any

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.users.models import CustomUser


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
  def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
    data: dict[str, Any] = super().validate(attrs)
    user = self.user
    if not isinstance(user, CustomUser):
      raise ValueError("Usuário autenticado inválido.")

    data["user"] = {
      "id": str(user.id),
      "nome": user.nome,
      "email": user.email,
      "nivel_acesso": user.nivel_acesso,
    }
    return data
