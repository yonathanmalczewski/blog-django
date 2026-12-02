from django.db.models import Q
from django.views.generic import DetailView, ListView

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

    def get_queryset(self):
        return posts_visibles(self.request.user)


class PostDetailView(DetailView):
    model = Post
    template_name = "posts/detalle_post.html"
    context_object_name = "post"

    def get_queryset(self):
        return posts_visibles(self.request.user)
