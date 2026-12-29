from types import SimpleNamespace

import pytest
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from apps.core.permissions import (
  IsDiretorOrAdmin,
  IsOwnerOnly,
  IsOwnerOrDiretorReadOnly,
  IsPastaOrHigher,
)

factory = APIRequestFactory()
dummy_view = APIView()

def make_user(
    user_id: int | None = None,
    nivel_acesso: str | None = None,
    authenticated: bool = True,
) -> SimpleNamespace:
  return SimpleNamespace(
    id=user_id,
    pk=user_id,
    nivel_acesso=nivel_acesso,
    is_authenticated=authenticated,
  )

def make_request(method, user):
  request = getattr(factory, method.lower())("/")
  request.user = user
  return request


@pytest.mark.parametrize(
  ("method", "nivel", "authenticated", "expected"),
  [
    ("GET", None, False, False),
    ("POST", None, False, False),
    ("GET", "RAPOSINHA", True, True),
    ("POST", "RAPOSINHA", True, False),
    ("PATCH", "RAPOSINHA", True, False),
    ("DELETE", "RAPOSINHA", True, False),
    ("GET", "PASTA_DEBATES", True, True),
    ("POST", "PASTA_DEBATES", True, True),
    ("PATCH", "PASTA_DEBATES", True, True),
    ("POST", "DIRETOR", True, True),
    ("POST", "ADMIN", True, True),
  ],
)
def test_is_pasta_or_higher(method, nivel, authenticated, expected):
  user = make_user(user_id=1, nivel_acesso=nivel, authenticated=authenticated)
  request = make_request(method, user)
  perm = IsPastaOrHigher()

  assert perm.has_permission(request, view=dummy_view) is expected


@pytest.mark.parametrize(
  ("method", "nivel", "authenticated", "expected"),
  [
    ("GET", None, False, False),
    ("GET", "RAPOSINHA", True, False),
    ("POST", "RAPOSINHA", True, False),
    ("GET", "PASTA_DEBATES", True, False),
    ("POST", "PASTA_DEBATES", True, False),
    ("GET", "DIRETOR", True, True),
    ("POST", "DIRETOR", True, True),
    ("GET", "ADMIN", True, True),
    ("DELETE", "ADMIN", True, True),
  ],
)
def test_is_diretor_or_admin(method, nivel, authenticated, expected):
  user = make_user(user_id=1, nivel_acesso=nivel, authenticated=authenticated)
  request = make_request(method, user)
  perm = IsDiretorOrAdmin()

  assert perm.has_permission(request, view=dummy_view) is expected


@pytest.mark.parametrize(
  ("method", "user_id", "nivel", "authenticated", "expected"),
    [
      ("GET", None, None, False, False),
      ("GET", 10, "RAPOSINHA", True, True),
      ("PATCH", 10, "RAPOSINHA", True, True),
      ("DELETE", 10, "RAPOSINHA", True, True),
      ("GET", 20, "RAPOSINHA", True, False),
      ("PATCH", 20, "DIRETOR", True, False),
      ("DELETE", 20, "ADMIN", True, False),
    ],
)
def test_is_owner_only(method, user_id, nivel, authenticated, expected):
  user = make_user(user_id=user_id, nivel_acesso=nivel, authenticated=authenticated)
  request = make_request(method, user)
  obj = SimpleNamespace(usuario_id=10)
  perm = IsOwnerOnly()

  assert perm.has_object_permission(request, view=dummy_view, obj=obj) is expected


@pytest.mark.parametrize(
  ("method", "user_id", "nivel", "authenticated", "expected"),
  [
    ("GET", None, None, False, False),
    ("GET", 10, "RAPOSINHA", True, True),
    ("PATCH", 10, "RAPOSINHA", True, True),
    ("DELETE", 10, "RAPOSINHA", True, True),
    ("GET", 20, "RAPOSINHA", True, False),
    ("GET", 20, "PASTA_DEBATES", True, False),
    ("GET", 20, "DIRETOR", True, True),
    ("PATCH", 20, "DIRETOR", True, False),
    ("DELETE", 20, "DIRETOR", True, False),
    ("GET", 20, "ADMIN", True, True),
    ("PATCH", 20, "ADMIN", True, False),
    ("DELETE", 20, "ADMIN", True, False),
  ],
)
def test_is_owner_or_diretor_read_only(method, user_id, nivel, authenticated, expected):
  user = make_user(user_id=user_id, nivel_acesso=nivel, authenticated=authenticated)
  request = make_request(method, user)
  obj = SimpleNamespace(usuario_id=10)
  perm = IsOwnerOrDiretorReadOnly()

  assert perm.has_object_permission(request, view=dummy_view, obj=obj) is expected

