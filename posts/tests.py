import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Post

MEDIA_TEMPORAL = tempfile.mkdtemp()


def imagen_de_prueba(nombre="prueba.png"):
    archivo = BytesIO()
    Image.new("RGB", (40, 30), "teal").save(archivo, "PNG")
    return SimpleUploadedFile(nombre, archivo.getvalue(), content_type="image/png")


@override_settings(MEDIA_ROOT=MEDIA_TEMPORAL)
class PostTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_TEMPORAL, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.ana = User.objects.create_user("ana", password="clave-segura-123")
        self.beto = User.objects.create_user("beto", password="clave-segura-123")
        self.post = Post.objects.create(titulo="Hola Django", contenido="Primer post", autor=self.ana)

    # --- Modelo ---
    def test_slug_unico_y_reservado(self):
        repetido = Post.objects.create(titulo="Hola Django", contenido="x", autor=self.ana)
        reservado = Post.objects.create(titulo="Crear", contenido="x", autor=self.ana)
        self.assertEqual(self.post.slug, "hola-django")
        self.assertEqual(repetido.slug, "hola-django-2")
        self.assertEqual(reservado.slug, "crear-2")

    # --- Lectura (visitante anónimo) ---
    def test_anonimo_ve_listado_y_detalle(self):
        self.assertContains(self.client.get(reverse("lista_posts")), "Hola Django")
        self.assertContains(self.client.get(self.post.get_absolute_url()), "Primer post")

    def test_detalle_sin_imagen_no_se_rompe(self):
        respuesta = self.client.get(self.post.get_absolute_url())
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, "imagen-post")

    def test_borrador_solo_lo_ve_su_autor(self):
        borrador = Post.objects.create(titulo="Secreto", contenido="x", autor=self.ana, estado="borrador")
        self.assertNotContains(self.client.get(reverse("lista_posts")), "Secreto")
        self.assertEqual(self.client.get(borrador.get_absolute_url()).status_code, 404)
        self.client.force_login(self.ana)
        self.assertContains(self.client.get(reverse("lista_posts")), "Secreto")

    # --- Rutas protegidas ---
    def test_anonimo_es_redirigido_al_login(self):
        rutas = [
            reverse("crear_post"),
            reverse("editar_post", args=[self.post.slug]),
            reverse("eliminar_post", args=[self.post.slug]),
        ]
        for ruta in rutas:
            respuesta = self.client.get(ruta)
            self.assertRedirects(respuesta, f"{reverse('login')}?next={ruta}")

    def test_anonimo_no_puede_crear_por_post(self):
        self.client.post(reverse("crear_post"), {"titulo": "X", "contenido": "Y", "estado": "publicado"})
        self.assertEqual(Post.objects.count(), 1)

    def test_otro_usuario_no_puede_editar_ni_eliminar(self):
        self.client.force_login(self.beto)
        self.assertEqual(self.client.get(reverse("editar_post", args=[self.post.slug])).status_code, 403)
        self.assertEqual(self.client.post(reverse("eliminar_post", args=[self.post.slug])).status_code, 403)
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    # --- CRUD desde la interfaz ---
    def test_crear_post_con_imagen(self):
        self.client.force_login(self.ana)
        respuesta = self.client.post(
            reverse("crear_post"),
            {"titulo": "Con imagen", "contenido": "Texto", "estado": "publicado", "imagen": imagen_de_prueba()},
            follow=True,
        )
        nuevo = Post.objects.get(titulo="Con imagen")
        self.assertEqual(nuevo.autor, self.ana)
        self.assertTrue(nuevo.imagen.name.startswith("posts/"))
        self.assertContains(respuesta, nuevo.imagen.url)
        self.assertContains(respuesta, "El post fue creado correctamente.")

    def test_editar_post(self):
        self.client.force_login(self.ana)
        self.client.post(
            reverse("editar_post", args=[self.post.slug]),
            {"titulo": "Hola Django editado", "contenido": "Nuevo texto", "estado": "publicado"},
        )
        self.post.refresh_from_db()
        self.assertEqual(self.post.titulo, "Hola Django editado")
        self.assertEqual(self.post.slug, "hola-django")

    def test_eliminar_post(self):
        self.client.force_login(self.ana)
        respuesta = self.client.post(reverse("eliminar_post", args=[self.post.slug]))
        self.assertRedirects(respuesta, reverse("lista_posts"))
        self.assertFalse(Post.objects.exists())

    # --- Búsqueda ---
    def test_busqueda_por_titulo_y_contenido(self):
        Post.objects.create(titulo="Pandas", contenido="DataFrames y series", autor=self.ana)
        self.assertContains(self.client.get(reverse("lista_posts"), {"q": "pandas"}), "Pandas")
        self.assertContains(self.client.get(reverse("lista_posts"), {"q": "dataframes"}), "Pandas")

    def test_busqueda_sin_resultados_avisa(self):
        respuesta = self.client.get(reverse("lista_posts"), {"q": "inexistente"})
        self.assertContains(respuesta, "No se encontraron posts")
