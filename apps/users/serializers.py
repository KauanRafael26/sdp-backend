from typing import Any

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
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


class UserMeSerializer(serializers.ModelSerializer):
  avatar = serializers.SerializerMethodField()

  class Meta:
    model = CustomUser
    fields = ['id', 'nome', 'email', 'telefone', 'avatar', 'nivel_acesso', 'data_ingresso']
    read_only_fields = ['id', 'nivel_acesso', 'data_ingresso']

  def get_avatar(self, obj: CustomUser) -> None:
    return None

  def validate_email(self, value: str) -> str:
    email = value.strip().lower()
    qs = CustomUser.objects.filter(email__iexact=email)

    if self.instance is not None:
      qs = qs.exclude(pk=self.instance.pk)
    if qs.exists():
      raise serializers.ValidationError("Já existe um usuário cadastrado com esse e-mail.")
    return email


class ChangePasswordSerializer(serializers.Serializer):
  senha_atual = serializers.CharField(write_only=True, trim_whitespace=False)
  nova_senha = serializers.CharField(write_only=True, trim_whitespace=False)

  def _get_request_user(self) -> CustomUser:
    request = self.context.get('request')
    user = getattr(request, "user", None)
    if not isinstance(user, CustomUser):
      raise ValueError("Usuário autenticado inválido.")
    return user

  def validate_senha_atual(self, value: str) -> str:
    user = self._get_request_user()
    if not user.check_password(value):
      raise serializers.ValidationError("Senha atual incorreta.")
    return value

  def validate_nova_senha(self, value: str) -> str:
    user = self._get_request_user()
    try:
      validate_password(value, user=user)
    except DjangoValidationError as exc:
      raise serializers.ValidationError(list(exc.messages)) from exc
    return value
