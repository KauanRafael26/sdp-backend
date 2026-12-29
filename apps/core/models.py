from django.db import models


class TimeStampedModel(models.Model):
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  class Meta:
    abstract = True


class AtivosManager(models.Manager):
  def get_queryset(self):
    return super().get_queryset().filter(is_ativo=True)


class SoftDeleteModel(TimeStampedModel):
  is_ativo = models.BooleanField(default=True, db_index=True)

  objects = models.Manager()
  ativos = AtivosManager()

  class Meta:
    abstract = True

  def soft_delete(self):
    self.is_ativo = False
    self.save(update_fields=["is_ativo", "updated_at"])
