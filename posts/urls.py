from django.urls import path

from .views import (
    PostCreateView,
    PostDeleteView,
    PostDetailView,
    PostListView,
    PostUpdateView,
)

urlpatterns = [
    path("", PostListView.as_view(), name="lista_posts"),
    # crear tiene que ir antes que <slug>, si no Django lo toma como un slug
    path("posts/crear/", PostCreateView.as_view(), name="crear_post"),
    path("posts/<slug:slug>/", PostDetailView.as_view(), name="detalle_post"),
    path("posts/<slug:slug>/editar/", PostUpdateView.as_view(), name="editar_post"),
    path("posts/<slug:slug>/eliminar/", PostDeleteView.as_view(), name="eliminar_post"),
]
