from django.urls import path

from . import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("login/", views.IngresarView.as_view(), name="login"),
    path("logout/", views.SalirView.as_view(), name="logout"),
]
