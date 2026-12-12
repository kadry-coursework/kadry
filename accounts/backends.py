from django.contrib.auth.backends import ModelBackend

from .models import User


class NicknameBackend(ModelBackend):
    def authenticate(self, request, nickname=None, password=None):
        if nickname is None or password is None:
            return None

        try:
            user = User.objects.get(nickname=nickname)
        except User.DoesNotExist:
            User().set_password(password)
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
