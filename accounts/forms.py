from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from posts.forms import EstiloBootstrapMixin


class RegistroForm(EstiloBootstrapMixin, UserCreationForm):
    email = forms.EmailField(label="Correo electrónico", required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class LoginForm(EstiloBootstrapMixin, AuthenticationForm):
    pass
