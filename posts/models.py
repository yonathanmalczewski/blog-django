from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Post(models.Model):
    ESTADOS = [
        ("borrador", "Borrador"),
        ("publicado", "Publicado"),
        ("archivado", "Archivado"),
    ]

    # Slugs que chocarían con otras rutas de la app (por ejemplo /posts/crear/)
    SLUGS_RESERVADOS = {"crear"}

    titulo = models.CharField("título", max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    contenido = models.TextField()
    imagen = models.ImageField(upload_to="posts/", null=True, blank=True)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    estado = models.CharField(max_length=20, choices=ESTADOS, default="publicado")
    fecha_creacion = models.DateTimeField("fecha de creación", auto_now_add=True)
    fecha_actualizacion = models.DateTimeField("última actualización", auto_now=True)

    class Meta:
        ordering = ["-fecha_creacion"]
        verbose_name = "post"
        verbose_name_plural = "posts"

    def __str__(self):
        return self.titulo

    def get_absolute_url(self):
        return reverse("detalle_post", kwargs={"slug": self.slug})

    def generar_slug_unico(self):
        """Arma el slug a partir del título y le agrega -2, -3... si ya existe."""
        base = slugify(self.titulo)[:200] or "post"
        slug = base
        numero = 2
        while (
            slug in self.SLUGS_RESERVADOS
            or Post.objects.filter(slug=slug).exclude(pk=self.pk).exists()
        ):
            slug = f"{base}-{numero}"
            numero += 1
        return slug

    def save(self, *args, **kwargs):
        # El slug se genera una sola vez: si después se edita el título, la URL no cambia
        if not self.slug:
            self.slug = self.generar_slug_unico()
        super().save(*args, **kwargs)
