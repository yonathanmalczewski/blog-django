from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import PostForm
from .models import Post


def posts_visibles(usuario):
    """Publicados para todos; además, los borradores y archivados propios."""
    posts = Post.objects.select_related("autor")
    if usuario.is_authenticated:
        return posts.filter(Q(estado="publicado") | Q(autor=usuario))
    return posts.filter(estado="publicado")


class PostListView(ListView):
    model = Post
    template_name = "posts/lista_posts.html"
    context_object_name = "posts"
    paginate_by = 5

    def get_busqueda(self):
        return self.request.GET.get("q", "").strip()

    def get_queryset(self):
        posts = posts_visibles(self.request.user)
        busqueda = self.get_busqueda()
        if busqueda:
            posts = posts.filter(
                Q(titulo__icontains=busqueda) | Q(contenido__icontains=busqueda)
            )
        return posts

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["busqueda"] = self.get_busqueda()
        return contexto


class PostDetailView(DetailView):
    model = Post
    template_name = "posts/detalle_post.html"
    context_object_name = "post"

    def get_queryset(self):
        return posts_visibles(self.request.user)


class SoloAutorMixin(UserPassesTestMixin):
    """Permite editar o eliminar un post solo a su autor (los demás reciben 403)."""

    def test_func(self):
        return self.get_object().autor == self.request.user


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = "posts/post_form.html"
    extra_context = {"titulo_pagina": "Nuevo post", "texto_boton": "Publicar"}

    def form_valid(self, form):
        form.instance.autor = self.request.user
        messages.success(self.request, "El post fue creado correctamente.")
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, SoloAutorMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = "posts/post_form.html"
    extra_context = {"titulo_pagina": "Editar post", "texto_boton": "Guardar cambios"}

    def form_valid(self, form):
        messages.success(self.request, "El post fue actualizado correctamente.")
        return super().form_valid(form)


class PostDeleteView(LoginRequiredMixin, SoloAutorMixin, DeleteView):
    model = Post
    template_name = "posts/post_confirmar_eliminar.html"
    context_object_name = "post"
    success_url = reverse_lazy("lista_posts")

    def form_valid(self, form):
        messages.success(self.request, "El post fue eliminado correctamente.")
        return super().form_valid(form)
