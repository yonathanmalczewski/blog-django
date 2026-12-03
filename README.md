# Bitácora Data: blog con Django

Este es mi proyecto final del curso de Python de la Diplomatura en Data Science de Coderhouse. Es un blog donde cualquier visitante puede leer las publicaciones y buscar por palabra, y donde los usuarios registrados pueden escribir sus propios posts con imagen y tener un perfil con foto.

Durante el curso el blog fue cambiando de forma: empezó como datos en memoria con listas y diccionarios, después lo organicé en funciones, módulos y clases, guardé la información en JSON y en la última parte lo pasé a Django. Este repositorio tiene esa versión final.

## Tecnologías

- Python 3.12 o superior (lo desarrollé con Python 3.14)
- Django 6.1
- SQLite como base de datos
- Pillow, para las imágenes de los posts y de los perfiles
- python-decouple, para leer la configuración desde el archivo `.env`
- Bootstrap 5, con el template [Clean Blog](https://startbootstrap.com/theme/clean-blog) de Start Bootstrap (licencia MIT), que adapté a los templates de Django

## Funcionalidades

**Publicaciones**
- Listado de posts, del más nuevo al más viejo, de a 5 por página.
- Página de detalle para cada post, con una URL armada a partir del título (por ejemplo `/posts/mi-primer-post/`).
- Crear, editar y eliminar posts desde la web, sin necesidad de entrar al admin. Antes de eliminar, el sitio pide confirmación.
- Imagen opcional en cada post. Si un post no tiene imagen, la página se ve igual.
- Cada post puede estar publicado, en borrador o archivado. Los borradores y archivados solo los ve su autor.

**Usuarios**
- Registro, inicio de sesión y cierre de sesión.
- Perfil con imagen, nombre, biografía, sitio web y la lista de posts propios.
- Edición del perfil y cambio de contraseña.
- El menú cambia según quién esté navegando: sin sesión muestra *Ingresar* y *Registrarse*; con sesión, *Nuevo post*, *Mi perfil* y *Salir*.

**Búsqueda**
- Buscador por título o contenido. Muestra cuántos resultados encontró y avisa cuando no hay coincidencias.

## Rutas protegidas

Para crear, editar o eliminar posts, ver o editar el perfil y cambiar la contraseña hay que tener la sesión iniciada. La protección está en las vistas y no solo en los botones: en las vistas de posts, que son basadas en clases, usé `LoginRequiredMixin`, y en las de perfil usé el decorador `@login_required`. Si alguien sin sesión entra a una de esas direcciones escribiéndola a mano, lo redirige al login.

Además, un post solo lo puede editar o eliminar quien lo escribió. Si otro usuario intenta entrar a la URL de edición, recibe un error 403.

La clave secreta (`SECRET_KEY`) y el modo `DEBUG` no están en el código: se leen del archivo `.env`, que no se sube al repositorio. En su lugar está `.env.example` con las variables que hacen falta.

## Estructura del proyecto

```
blog-django/
├── blog_project/      configuración del proyecto (settings y urls principales)
├── posts/             app de publicaciones: modelo Post, CRUD, búsqueda y tests
├── accounts/          app de usuarios: registro, login, logout, perfil y tests
├── templates/         base.html, parciales y páginas de error 403 y 404
├── static/            CSS, JavaScript e imágenes del diseño
├── .env.example       variables de entorno necesarias, sin valores reales
├── requirements.txt
└── manage.py
```

Las imágenes que suben los usuarios se guardan en `media/`. Esa carpeta se crea sola la primera vez que se sube una imagen y no está en el repositorio.

## Instalación

Los comandos son para Git Bash en Windows, que es lo que usé. Donde cambian, dejo la alternativa para PowerShell y para macOS/Linux.

**1. Clonar el repositorio**

```bash
git clone https://github.com/yonathanmalczewski/blog-django.git
cd blog-django
```

**2. Crear y activar el entorno virtual**

```bash
python -m venv venv
source venv/Scripts/activate
```

En PowerShell se activa con `venv\Scripts\Activate.ps1`. En macOS/Linux: `python3 -m venv venv` y después `source venv/bin/activate`.

**3. Instalar las dependencias**

```bash
pip install -r requirements.txt
```

**4. Crear el archivo `.env`**

```bash
cp .env.example .env
```

(En PowerShell: `copy .env.example .env`)

Después hay que generar una clave secreta:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

y pegarla en `.env` en lugar de `colocar-una-clave-secreta`. El archivo queda así:

```
SECRET_KEY=la-clave-generada
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

**5. Aplicar las migraciones**

```bash
python manage.py migrate
```

**6. Crear un superusuario (opcional, para entrar al admin)**

```bash
python manage.py createsuperuser
```

El panel de administración queda en http://127.0.0.1:8000/admin/

**7. Iniciar el servidor**

```bash
python manage.py runserver
```

y abrir http://127.0.0.1:8000/ en el navegador.

## Cómo probarlo desde cero

No subí la base de datos (`db.sqlite3`) ni la carpeta `media/`, así que el blog arranca vacío. Este es el recorrido que hago yo para probar todo:

1. Sin iniciar sesión, entrar al inicio: aparece el aviso de que todavía no hay publicaciones, y en el menú solo están *Ingresar* y *Registrarse*.
2. Escribir a mano http://127.0.0.1:8000/posts/crear/ sin sesión: redirige al login.
3. Crear una cuenta desde *Registrarse*. Al terminar, la sesión queda iniciada.
4. Desde *Nuevo post*, crear un post con imagen y otro sin imagen.
5. Entrar a cada post, editarlo y probar eliminar uno (pide confirmación).
6. Usar el buscador con una palabra del título o del contenido, y después con una palabra que no esté en ningún post.
7. En *Mi perfil*, editar los datos y subir una imagen de perfil.
8. Cerrar sesión con *Salir*: los posts publicados se siguen viendo, pero desaparecen los botones para editar.
9. Para probar los permisos, registrar un segundo usuario e intentar abrir la URL de edición de un post del primero (`/posts/<slug>/editar/`): devuelve 403.

## Rutas principales

| URL | Para qué | ¿Requiere sesión? |
|---|---|---|
| `/` | Listado y búsqueda (`?q=palabra`) | No |
| `/posts/<slug>/` | Detalle de un post | No |
| `/posts/crear/` | Crear un post | Sí |
| `/posts/<slug>/editar/` | Editar (solo el autor) | Sí |
| `/posts/<slug>/eliminar/` | Eliminar (solo el autor) | Sí |
| `/accounts/registro/` | Crear una cuenta | No |
| `/accounts/login/` | Iniciar sesión | No |
| `/accounts/logout/` | Cerrar sesión (desde el botón *Salir*) | Sí |
| `/accounts/perfil/` | Ver mi perfil | Sí |
| `/accounts/perfil/editar/` | Editar perfil e imagen | Sí |
| `/accounts/perfil/password/` | Cambiar la contraseña | Sí |
| `/admin/` | Panel de administración | Superusuario |

## Tests

```bash
python manage.py test
```

Son 18 tests que revisan el CRUD de posts con y sin imagen, la búsqueda, los borradores, el registro, el login y el logout, la edición del perfil y que las rutas protegidas no se puedan usar sin sesión o sin ser el autor. Usan una base de datos temporal, así que no tocan los datos cargados.

## Algunas decisiones que tomé

- El slug de cada post se genera a partir del título. Si dos posts tienen el mismo título, el segundo queda con `-2` al final. Si después cambio el título, la URL se mantiene, para que no se rompan los links que ya existían.
- Cerrar sesión funciona por POST, porque desde Django 5 el logout ya no acepta GET. Por eso *Salir* es un botón dentro de un formulario y no un link.
- Las vistas de posts las hice basadas en clases y las de cuentas con funciones, así el proyecto usa las dos formas que vimos en el curso.

## Autor

**Yonathan Malczewski**
Diplomatura en Data Science, Coderhouse (2026)
GitHub: https://github.com/yonathanmalczewski
