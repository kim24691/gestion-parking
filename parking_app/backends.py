"""
Backends d'authentification personnalisés pour la Régie des Parkings de Bujumbura.
Permet aux administrateurs et aux agents de s'authentifier indifféremment
avec leur nom d'utilisateur (username) ou leur matricule professionnel (badge_id).
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q

UserModel = get_user_model()


class MatriculeOrUsernameBackend(ModelBackend):
    """
    Authentifie un utilisateur via son nom d'utilisateur ou son matricule (badge_id).
    Vérifie le hachage du mot de passe et l'état d'activation du compte (is_active).
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        if not username or password is None:
            return None

        identifier = username.strip()
        if not identifier:
            return None

        try:
            user = UserModel._default_manager.get(
                Q(username__iexact=identifier) | Q(badge_id__iexact=identifier)
            )
        except UserModel.DoesNotExist:
            # Exécution d'un hachage factice pour atténuer les attaques temporelles
            UserModel().set_password(password)
            return None
        except UserModel.MultipleObjectsReturned:
            user = UserModel._default_manager.filter(
                Q(username=identifier) | Q(badge_id__iexact=identifier)
            ).first()
            if user is None:
                return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
