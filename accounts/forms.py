from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User

from posts.forms import EstiloBootstrapMixin

from .models import Perfil


class RegistroForm(EstiloBootstrapMixin, UserCreationForm):
    email = forms.EmailField(label="Correo electrónico", required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class LoginForm(EstiloBootstrapMixin, AuthenticationForm):
    pass


class CambiarPasswordForm(EstiloBootstrapMixin, PasswordChangeForm):
    pass


class UsuarioForm(EstiloBootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {
            "first_name": "Nombre",
            "last_name": "Apellido",
            "email": "Correo electrónico",
        }


class PerfilForm(EstiloBootstrapMixin, forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ("avatar", "biografia", "link_web")
        labels = {
            "avatar": "Imagen de perfil (opcional)",
            "biografia": "Biografía",
            "link_web": "Sitio web",
        }
        widgets = {
            "biografia": forms.Textarea(attrs={"rows": 4}),
            "link_web": forms.URLInput(attrs={"placeholder": "https://..."}),
        }
