from apps.users.models import CustomUser


class UserService:
  @staticmethod
  def alterar_senha(*, user: CustomUser, nova_senha: str) -> None:
    user.set_password(nova_senha)
    user.save(update_fields=['password', 'updated_at'])
