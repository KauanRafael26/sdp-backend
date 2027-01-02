import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel


class NivelAcesso(models.TextChoices):
  RAPOSINHA = 'RAPOSINHA', 'Raposinha'
  PASTA_DEBATES = 'PASTA_DEBATES', 'Pasta de Debates'
  DIRETOR = 'DIRETOR', 'Diretor'
  ADMIN = 'ADMIN', 'Administrador'


class CustomUserManager(BaseUserManager):
  def create_user(
      self,
      email: str,
      nome: str,
      password: str | None = None,
      **extra_fields,
  ):
    if not email or not email.strip():
      raise ValueError('O campo email é obrigatório.')
    if not nome or not nome.strip():
      raise ValueError('O campo nome é obrigatório.')

    email = self.normalize_email(email).strip().lower()
    user = self.model(email=email, nome=nome.strip(), **extra_fields)
    user.set_password(password)
    user.save(using=self._db)
    return user

  def create_superuser(
      self,
      email: str,
      nome: str,
      password: str | None = None,
      **extra_fields,
  ):
    extra_fields.setdefault('is_staff', True)
    extra_fields.setdefault('is_superuser', True)
    extra_fields.setdefault('is_ativo', True)
    extra_fields.setdefault('nivel_acesso', NivelAcesso.ADMIN)

    if extra_fields.get('is_staff') is not True:
      raise ValueError('Superusuário precisa ter is_staff=True.')
    if extra_fields.get('is_superuser') is not True:
      raise ValueError('Superusuário precisa ter is_superuser=True.')
    if extra_fields.get('is_ativo') is not True:
      raise ValueError('Superusuário precisa ter is_ativo=True.')

    return self.create_user(email=email, nome=nome, password=password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin, SoftDeleteModel):
  id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
  nome = models.CharField(max_length=150)
  email = models.EmailField(unique=True)
  telefone = models.CharField(max_length=20, blank=True, default='')
  nivel_acesso = models.CharField(
    max_length=20,
    choices=NivelAcesso.choices,
    default=NivelAcesso.RAPOSINHA,
    db_index=True
  )
  data_ingresso = models.DateField(default=timezone.localdate)
  is_staff = models.BooleanField(default=False)

  objects = CustomUserManager()

  USERNAME_FIELD = 'email'
  REQUIRED_FIELDS = ['nome']

  class Meta:
    verbose_name = 'Usuário'
    verbose_name_plural = 'Usuários'
    ordering = ['nome']

  @property
  def is_active(self) -> bool:
    return self.is_ativo

  @is_active.setter
  def is_active(self, value: bool) -> None:
    self.is_ativo = value

  def __str__(self) -> str:
    return f'{self.nome} ({self.email})'
