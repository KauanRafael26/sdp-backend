import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import CustomUser, NivelAcesso

pytestmark = pytest.mark.django_db

@pytest.fixture
def api_client() -> APIClient:
  return APIClient()


@pytest.fixture
def senha_provisoria() -> str:
  return 'Provisoria@2027!'


@pytest.fixture
def raposinha(senha_provisoria: str) -> CustomUser:
  return CustomUser.objects.create_user(
    email='teste2@gmail.com',
    nome='Conta Teste 2',
    telefone='84999999999',
    password=senha_provisoria,
    nivel_acesso=NivelAcesso.RAPOSINHA,
  )


@pytest.fixture
def tokens_raposinha(
  api_client: APIClient,
  raposinha: CustomUser,
  senha_provisoria: str,
) -> dict:
  response = api_client.post(
    reverse('auth-login'),
    data={'email': raposinha.email, 'password': senha_provisoria},
    format='json',
  )
  assert response.status_code == status.HTTP_200_OK
  return response.json()


@pytest.fixture
def auth_client(tokens_raposinha: dict) -> APIClient:
  client = APIClient()
  client.credentials(HTTP_AUTHORIZATION=f'Bearer {tokens_raposinha['access']}')
  return client


def test_login_valido_retorna_tokens_e_objeto_user(
  api_client: APIClient,
  raposinha: CustomUser,
  senha_provisoria: str,
):
  # Arrange
  url = reverse('auth-login')
  payload = {'email': raposinha.email, 'password': senha_provisoria}

  # Act
  response = api_client.post(url, data=payload, format='json')

  # Assert
  assert response.status_code == status.HTTP_200_OK
  assert 'access' in response.data
  assert 'refresh' in response.data
  assert response.data['user'] == {
    'id': str(raposinha.id),
    'nome': raposinha.nome,
    'email': raposinha.email,
    'nivel_acesso': NivelAcesso.RAPOSINHA,
  }


def test_login_com_senha_incorreta_retorna_401(
  api_client: APIClient,
  raposinha: CustomUser,
):
  url = reverse('auth-login')
  payload = {'email': raposinha.email, 'password': 'SenhaErrada@2027'}

  response = api_client.post(url, data=payload, format='json')

  assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_usuario_inativo_retorna_401(
  api_client: APIClient,
  raposinha: CustomUser,
  senha_provisoria: str,
):
  raposinha.soft_delete()

  url = reverse('auth-login')
  payload = {'email': raposinha.email, 'password': senha_provisoria}

  response = api_client.post(url, data=payload, format='json')

  assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_token_usuario_desativado_apos_login_retorna_401(
  auth_client: APIClient,
  raposinha: CustomUser,
):
  raposinha.soft_delete()

  response = auth_client.get(reverse('users-me'))

  assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_refresh_retorna_novo_access_token_valido(
  api_client: APIClient,
  tokens_raposinha: dict,
):
  response = api_client.post(
    reverse("auth-refresh"),
    data={"refresh": tokens_raposinha["refresh"]},
    format="json",
  )

  data = response.json()
  assert response.status_code == status.HTTP_200_OK
  assert "access" in data

  # Prova que o novo access token realmente autentica em rota protegida
  api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {data['access']}")
  me_response = api_client.get(reverse("users-me"))
  assert me_response.status_code == status.HTTP_200_OK


def test_users_me_sem_token_retorna_401(api_client: APIClient):
  response = api_client.get(reverse("users-me"))

  assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_users_me_get_retorna_perfil_completo(
  auth_client: APIClient,
  raposinha: CustomUser,
):
  response = auth_client.get(reverse("users-me"))

  data = response.json()
  assert response.status_code == status.HTTP_200_OK
  assert data == {
    "id": str(raposinha.id),
    "nome": raposinha.nome,
    "email": raposinha.email,
    "telefone": raposinha.telefone,
    "nivel_acesso": NivelAcesso.RAPOSINHA,
    "avatar": None,
    "data_ingresso": raposinha.data_ingresso.isoformat(),
  }


def test_users_me_patch_atualiza_dados_e_ignora_nivel_acesso(
  auth_client: APIClient,
  raposinha: CustomUser,
):
  response = auth_client.patch(
    reverse("users-me"),
    data={
      "nome": "Clara S. Raposa",
      "email": "  Clara.Nova@SDP.org.br  ",
      "telefone": "84988887777",
      "nivel_acesso": NivelAcesso.ADMIN,
    },
    format="json",
  )

  raposinha.refresh_from_db()
  assert response.status_code == status.HTTP_200_OK
  assert raposinha.nome == "Clara S. Raposa"
  assert raposinha.email == "clara.nova@sdp.org.br"
  assert raposinha.telefone == "84988887777"
  assert raposinha.nivel_acesso == NivelAcesso.RAPOSINHA


def test_users_me_patch_rejeita_email_duplicado(
  auth_client: APIClient,
  senha_provisoria: str,
):
  CustomUser.objects.create_user(
    email="outro@sdp.org.br",
    nome="Outro Membro",
    password=senha_provisoria,
  )

  response = auth_client.patch(
    reverse("users-me"),
    data={"email": "OUTRO@SDP.ORG.BR"},
    format="json",
  )

  assert response.status_code == status.HTTP_400_BAD_REQUEST
  assert "email" in response.json()


def test_users_me_put_nao_permitido_retorna_405(auth_client: APIClient):
  response = auth_client.put(
    reverse("users-me"),
    data={"nome": "Tentativa PUT", "email": "clara@sdp.org.br"},
    format="json",
  )

  assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED


def test_change_password_com_senha_atual_incorreta_retorna_400(
  auth_client: APIClient,
):
  response = auth_client.post(
    reverse("users-me-change-password"),
    data={
      "senha_atual": "SenhaErrada@2027",
      "nova_senha": "NovaSenhaForte@2027!",
    },
    format="json",
  )

  assert response.status_code == status.HTTP_400_BAD_REQUEST
  assert "senha_atual" in response.json()


def test_change_password_com_nova_senha_fraca_retorna_400(
  auth_client: APIClient,
  senha_provisoria: str,
):
  response = auth_client.post(
    reverse("users-me-change-password"),
    data={
      "senha_atual": senha_provisoria,
      "nova_senha": "123",
    },
    format="json",
  )

  assert response.status_code == status.HTTP_400_BAD_REQUEST
  assert "nova_senha" in response.json()


def test_change_password_troca_senha_provisoria_com_sucesso(
  auth_client: APIClient,
  api_client: APIClient,
  raposinha: CustomUser,
  senha_provisoria: str,
):
  nova_senha = "NovaSenhaForte@2027!"

  response = auth_client.post(
    reverse("users-me-change-password"),
    data={
      "senha_atual": senha_provisoria,
      "nova_senha": nova_senha,
    },
    format="json",
  )

  assert response.status_code == status.HTTP_200_OK
  assert response.json() == {"detail": "Senha alterada com sucesso."}

  # Senha provisória antiga não pode mais autenticar
  login_antigo = api_client.post(
    reverse("auth-login"),
    data={"email": raposinha.email, "password": senha_provisoria},
    format="json",
  )
  assert login_antigo.status_code == status.HTTP_401_UNAUTHORIZED

  # Nova senha autentica normalmente
  login_novo = api_client.post(
    reverse("auth-login"),
    data={"email": raposinha.email, "password": nova_senha},
    format="json",
  )
  assert login_novo.status_code == status.HTTP_200_OK
