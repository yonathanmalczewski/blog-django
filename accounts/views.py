from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from .forms import CambiarPasswordForm, LoginForm, PerfilForm, RegistroForm, UsuarioForm
from .models import Perfil


def registro(request):
    if request.user.is_authenticated:
        return redirect("lista_posts")

    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            Perfil.objects.create(user=usuario)
            login(request, usuario)
            messages.success(request, f"¡Bienvenido/a, {usuario.username}! Tu cuenta fue creada.")
            return redirect("lista_posts")
    else:
        form = RegistroForm()

    return render(request, "accounts/registro.html", {"form": form})


class IngresarView(SuccessMessageMixin, LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True
    success_message = "Iniciaste sesión como %(username)s."


class SalirView(LogoutView):
    """Cierra la sesión (Django solo acepta logout por POST) y deja un aviso."""

    def post(self, request, *args, **kwargs):
        respuesta = super().post(request, *args, **kwargs)
        messages.info(request, "Cerraste sesión correctamente.")
        return respuesta


@login_required
def perfil(request):
    perfil_usuario, _ = Perfil.objects.get_or_create(user=request.user)
    mis_posts = request.user.posts.all()
    return render(
        request,
        "accounts/perfil.html",
        {"perfil": perfil_usuario, "mis_posts": mis_posts},
    )


@login_required
def editar_perfil(request):
    perfil_usuario, _ = Perfil.objects.get_or_create(user=request.user)

    if request.method == "POST":
        usuario_form = UsuarioForm(request.POST, instance=request.user)
        perfil_form = PerfilForm(request.POST, request.FILES, instance=perfil_usuario)
        if usuario_form.is_valid() and perfil_form.is_valid():
            usuario_form.save()
            perfil_form.save()
            messages.success(request, "Tu perfil fue actualizado correctamente.")
            return redirect("perfil")
    else:
        usuario_form = UsuarioForm(instance=request.user)
        perfil_form = PerfilForm(instance=perfil_usuario)

    return render(
        request,
        "accounts/editar_perfil.html",
        {"usuario_form": usuario_form, "perfil_form": perfil_form},
    )


class CambiarPasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = "accounts/cambiar_password.html"
    form_class = CambiarPasswordForm
    success_url = reverse_lazy("perfil")
    success_message = "Tu contraseña fue actualizada."
