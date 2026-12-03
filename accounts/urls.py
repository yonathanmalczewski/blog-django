from django.urls import path

from . import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("login/", views.IngresarView.as_view(), name="login"),
    path("logout/", views.SalirView.as_view(), name="logout"),
    path("perfil/", views.perfil, name="perfil"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("perfil/password/", views.CambiarPasswordView.as_view(), name="password_change"),
]
