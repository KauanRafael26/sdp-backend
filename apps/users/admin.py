from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from apps.users.models import CustomUser


class CustomUserCreationForm(UserCreationForm):
  class Meta:
    model = CustomUser
    fields = ('email', 'nome', 'telefone', 'nivel_acesso', 'data_ingresso')


class CustomUserChangeForm(UserChangeForm):
  class Meta:
    model = CustomUser
    fields = '__all__'


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
  add_form = CustomUserCreationForm
  form = CustomUserChangeForm
  model = CustomUser

  list_display = ('nome', 'email', 'nivel_acesso', 'telefone', 'is_ativo', 'is_staff')
  list_display_links = ('nome', 'email')
  list_filter = ('nivel_acesso', 'is_ativo', 'is_staff')
  search_fields = ('nome', 'telefone', 'email')
  ordering = ('nome',)
  readonly_fields = ('id', 'last_login', 'created_at', 'updated_at')

  fieldsets = (
    (None, {'fields': ('email', 'password')}),
    (
      'Dados do Usuário',
      {'fields': ('id', 'nome', 'telefone', 'nivel_acesso')}
    ),
    (
      'Status e Permissões',
      {'fields': ('is_ativo', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}
    ),
    (
      'Datas Importantes',
      {'fields': ('last_login', 'created_at', 'data_ingresso', 'updated_at')}
    ),
  )

  add_fieldsets = (
    (
      None,
      {
        'classes': ('wide',),
        'fields': (
          'nome',
          'email',
          'telefone',
          'nivel_acesso',
          'data_ingresso',
          'password1',
          'password2',
        ),
      },
    ),
  )
