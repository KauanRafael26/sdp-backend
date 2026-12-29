from rest_framework import permissions

PASTA_OR_HIGHER_ROLES = frozenset({"PASTA_DEBATES", "DIRETOR", "ADMIN"})
DIRETOR_OR_ADMIN_ROLES = frozenset({"DIRETOR", "ADMIN"})

class IsPastaOrHigher(permissions.BasePermission):
  """Permite leitura para autenticados e escrita para Pasta de Debates, Diretor e Admin."""

  def has_permission(self, request, view):
    if not request.user or not request.user.is_authenticated:
      return False
    if request.method in permissions.SAFE_METHODS:
      return True
    return getattr(request.user, "nivel_acesso", None) in PASTA_OR_HIGHER_ROLES


class IsDiretorOrAdmin(permissions.BasePermission):
  """Restringe acesso exclusivamente a Diretores e Administradores."""

  def has_permission(self, request, view):
    return bool(
      request.user
      and request.user.is_authenticated
      and getattr(request.user, "nivel_acesso", None) in DIRETOR_OR_ADMIN_ROLES
    )


class IsOwnerOnly(permissions.BasePermission):
  """Garante que apenas o autor possa visualizar, editar ou excluir seu próprio recurso."""
  def has_permission(self, request, view):
    return bool(request.user and request.user.is_authenticated)

  def has_object_permission(self, request, view, obj):
    if not request.user or not request.user.is_authenticated:
      return False
    return obj.usuario_id == request.user.pk


class IsOwnerOrDiretorReadOnly(permissions.BasePermission):
  """Autor tem acesso total; Diretor e Admin têm apenas leitura (SAFE_METHODS)."""

  def has_permission(self, request, view):
    return bool(request.user and request.user.is_authenticated)

  def has_object_permission(self, request, view, obj):
    if not request.user or not request.user.is_authenticated:
      return False
    if obj.usuario_id == request.user.pk:
      return True
    if request.method in permissions.SAFE_METHODS:
      return getattr(request.user, "nivel_acesso", None) in DIRETOR_OR_ADMIN_ROLES
    return False
