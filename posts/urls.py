from django.urls import path

from .views import PostDetailView, PostListView

urlpatterns = [
    path("", PostListView.as_view(), name="lista_posts"),
    path("posts/<slug:slug>/", PostDetailView.as_view(), name="detalle_post"),
]
