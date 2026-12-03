from django import forms

from .models import Post


class EstiloBootstrapMixin:
    """Agrega las clases de Bootstrap a todos los campos del formulario."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            if isinstance(campo.widget, forms.Select):
                clase = "form-select"
            else:
                clase = "form-control"
            campo.widget.attrs.setdefault("class", clase)


class PostForm(EstiloBootstrapMixin, forms.ModelForm):
    class Meta:
        model = Post
        fields = ["titulo", "contenido", "imagen", "estado"]
        labels = {
            "titulo": "Título",
            "contenido": "Contenido",
            "imagen": "Imagen (opcional)",
            "estado": "Estado",
        }
        help_texts = {
            "estado": "Los borradores y archivados solo los ves vos.",
        }
        widgets = {
            "titulo": forms.TextInput(attrs={"placeholder": "Escribí el título del post"}),
            "contenido": forms.Textarea(
                attrs={"placeholder": "Escribí el contenido del post", "rows": 10}
            ),
        }
