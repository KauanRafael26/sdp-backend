import pytest
from django.db import connection, models

from apps.core.models import AtivosManager, SoftDeleteModel, TimeStampedModel


class DummySoftDeleteModel(SoftDeleteModel):
  nome = models.CharField(max_length=100)

  class Meta:
    app_label = "core"
    managed = False


@pytest.fixture
def dummy_model(transactional_db):
  with connection.schema_editor() as schema_editor:
    schema_editor.create_model(DummySoftDeleteModel)
  try:
    yield DummySoftDeleteModel
  finally:
    with connection.schema_editor() as schema_editor:
      schema_editor.delete_model(DummySoftDeleteModel)

def test_modelos_base_sao_abstratos():
  assert TimeStampedModel._meta.abstract is True
  assert SoftDeleteModel._meta.abstract is True

def test_default_manager_preserva_objects_para_django_admin():
  assert DummySoftDeleteModel._default_manager is DummySoftDeleteModel.objects
  assert isinstance(DummySoftDeleteModel.ativos, AtivosManager)

def test_criacao_preenche_timestamps_e_is_ativo_true(dummy_model):
  registro = dummy_model.objects.create(nome="Registro Ativo")

  assert registro.is_ativo is True
  assert registro.created_at is not None
  assert registro.updated_at is not None
  assert dummy_model.objects.filter(pk=registro.pk).exists()
  assert dummy_model.ativos.filter(pk=registro.pk).exists()

def test_soft_delete_preserva_em_objects_e_omite_em_ativos(dummy_model):
  ativo = dummy_model.objects.create(nome="Permanece Ativo")
  inativo = dummy_model.objects.create(nome="Sera Desativado")
  updated_antes = inativo.updated_at

  inativo.soft_delete()
  inativo.refresh_from_db()

  assert inativo.is_ativo is False
  assert inativo.updated_at >= updated_antes

  # objects mantém ambos (Django Admin e integridade referencial preservados)
  assert dummy_model.objects.count() == 2
  assert dummy_model.objects.filter(pk=inativo.pk).exists()

  # ativos retorna apenas o registro ativo
  assert dummy_model.ativos.count() == 1
  assert dummy_model.ativos.filter(pk=ativo.pk).exists()
  assert not dummy_model.ativos.filter(pk=inativo.pk).exists()
