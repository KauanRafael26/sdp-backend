import uuid

import pytest

from apps.users.models import CustomUser, NivelAcesso

pytestmark = pytest.mark.django_db


def test_create_user_normalize_email_gera_uuid_e_hash_da_senha():
  user = CustomUser.objects.create_user(
    email=' teste2@gmail.com ',
    nome=' Conta Teste 2 ',
    password='SenhaTeste@2027',
  )

  assert isinstance(user.id, uuid.UUID)
  assert user.email == 'teste2@gmail.com'
  assert user.nome == 'Conta Teste 2'
  assert user.nivel_acesso == NivelAcesso.RAPOSINHA
  assert user.is_ativo is True
  assert user.is_active is True
  assert user.is_staff is False
  assert user.password != 'SenhaTeste@2027'
  assert user.check_password('SenhaTeste@2027') is True


@pytest.mark.parametrize(
    ('email', 'nome', 'msg_esperada'),
    [
      ('', 'Nome Teste', 'O campo email é obrigatório.'),
      (' ', 'Nome Teste', 'O campo email é obrigatório.'),
      ('teste2@gmail.com', '', 'O campo nome é obrigatório.'),
      ('teste2@gmail.com', ' ', 'O campo nome é obrigatório.'),
    ]
)
def test_create_user_sem_email_ou_nome_lanca_value_error(
  email: str,
  nome: str,
  msg_esperada: str,
):
  with pytest.raises(ValueError, match=msg_esperada):
    CustomUser.objects.create_user(
      email=email,
      nome=nome,
      password='SenhaTeste@2027',
    )


def test_create_super_user_define_permissoes_e_nivel_admin():
  user = CustomUser.objects.create_superuser(
    email=' superuser@gmail.com ',
    nome=' Super User Teste ',
    password='SuperUserTeste123',
  )

  assert isinstance(user.id, uuid.UUID)
  assert user.email == 'superuser@gmail.com'
  assert user.nome == 'Super User Teste'
  assert user.nivel_acesso == NivelAcesso.ADMIN
  assert user.is_ativo is True
  assert user.is_active is True
  assert user.is_staff is True
  assert user.is_superuser is True
  assert user.password != 'SuperUserTeste123'
  assert user.check_password('SuperUserTeste123') is True


def test_soft_delete_desativa_usuario_e_sincroniza_is_active():
  user = CustomUser.objects.create_superuser(
    email='superuser@gmail.com',
    nome='Super User Teste',
    password='SuperUserTeste123',
  )

  user.soft_delete()
  user.refresh_from_db()

  assert user.is_ativo is False
  assert user.is_active is False
  assert CustomUser.objects.filter(pk=user.pk).exists() is True
  assert CustomUser.ativos.filter(pk=user.pk).exists() is False
