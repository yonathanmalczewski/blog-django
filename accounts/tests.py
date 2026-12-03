import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Perfil

MEDIA_TEMPORAL = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_TEMPORAL)
class CuentasTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_TEMPORAL, ignore_errors=True)
        super().tearDownClass()

    def test_registro_crea_usuario_perfil_e_inicia_sesion(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "carla",
                "email": "carla@example.com",
                "password1": "UnaClaveLarga2026",
                "password2": "UnaClaveLarga2026",
            },
            follow=True,
        )
        usuario = User.objects.get(username="carla")
        self.assertTrue(Perfil.objects.filter(user=usuario).exists())
        self.assertTrue(respuesta.context["user"].is_authenticated)
        self.assertContains(respuesta, "Mi perfil (carla)")

    def test_login_y_logout(self):
        User.objects.create_user("dani", password="UnaClaveLarga2026")
        respuesta = self.client.post(
            reverse("login"), {"username": "dani", "password": "UnaClaveLarga2026"}, follow=True
        )
        self.assertTrue(respuesta.context["user"].is_authenticated)
        respuesta = self.client.post(reverse("logout"), follow=True)
        self.assertFalse(respuesta.context["user"].is_authenticated)
        self.assertContains(respuesta, "Cerraste sesión correctamente.")

    def test_anonimo_ve_ingresar_y_registrarse(self):
        respuesta = self.client.get(reverse("lista_posts"))
        self.assertContains(respuesta, "Ingresar")
        self.assertContains(respuesta, "Registrarse")
        self.assertNotContains(respuesta, "Nuevo post")

    def test_perfil_requiere_sesion(self):
        for nombre in ("perfil", "editar_perfil", "password_change"):
            ruta = reverse(nombre)
            self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_perfil_sin_avatar_no_se_rompe(self):
        usuario = User.objects.create_user("eli", password="UnaClaveLarga2026")
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("perfil"))
        self.assertContains(respuesta, "avatar-inicial")

    def test_editar_perfil_con_avatar(self):
        usuario = User.objects.create_user("fede", password="UnaClaveLarga2026")
        self.client.force_login(usuario)
        archivo = BytesIO()
        Image.new("RGB", (50, 50), "orange").save(archivo, "PNG")
        avatar = SimpleUploadedFile("avatar.png", archivo.getvalue(), content_type="image/png")
        respuesta = self.client.post(
            reverse("editar_perfil"),
            {
                "first_name": "Fede",
                "last_name": "Pérez",
                "email": "fede@example.com",
                "biografia": "Estudio Data Science.",
                "link_web": "https://example.com",
                "avatar": avatar,
            },
            follow=True,
        )
        usuario.refresh_from_db()
        self.assertEqual(usuario.first_name, "Fede")
        self.assertTrue(usuario.perfil.avatar.name.startswith("avatares/"))
        self.assertContains(respuesta, usuario.perfil.avatar.url)
        self.assertContains(respuesta, "Tu perfil fue actualizado correctamente.")
