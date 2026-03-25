"""
=============================================================
  ARCHIVO: sala/settings.py
  QUÉ HACE: Es el archivo de configuración global del proyecto Django.
  Aquí definimos: base de datos, apps instaladas, idioma, rutas de templates,
  y el modelo de usuario personalizado, entre otras cosas.
=============================================================
"""

from pathlib import Path

# BASE_DIR es la carpeta raíz del proyecto (donde está manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent

# -------------------------------------------------------
# SEGURIDAD
# -------------------------------------------------------
SECRET_KEY = 'django-insecure-sala-ensayo-clave-provisional-cambiar-en-produccion'
DEBUG = True
ALLOWED_HOSTS = ['*']


# -------------------------------------------------------
# APLICACIONES INSTALADAS
# -------------------------------------------------------
# Le decimos a Django qué partes (apps) queremos que estén activas.
INSTALLED_APPS = [
    'django.contrib.admin',         # Panel de administración nativo de Django
    'django.contrib.auth',          # Sistema de autenticación (login, permisos)
    'django.contrib.contenttypes',  # Necesario internamente por Django
    'django.contrib.sessions',      # Sesiones de usuario en el servidor
    'django.contrib.messages',      # Sistema de mensajes flash (ej: "Reserva creada")
    'django.contrib.staticfiles',   # Para servir archivos CSS e imágenes
    'tomar_horas',                  # ← NUESTRA app personalizada
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',        # Protege los formularios de ataques externos
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'sala.urls'  # El archivo principal de rutas URL está en sala/urls.py

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,   # Django buscará carpetas "templates" dentro de cada app automáticamente
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages', # Necesario para los mensajes flash
            ],
        },
    },
]

WSGI_APPLICATION = 'sala.wsgi.application'


# -------------------------------------------------------
# BASE DE DATOS
# -------------------------------------------------------
# Usamos SQLite: guarda todo en un solo archivo "db.sqlite3".
# Ideal para desarrollo. No necesita instalación adicional.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# -------------------------------------------------------
# VALIDADORES DE CONTRASEÑA - ¡MUY IMPORTANTE!
# -------------------------------------------------------
# Django por defecto exige contraseñas largas y complejas.
# Como nosotros usamos contraseñas de EXACTAMENTE 6 dígitos numéricos,
# dejamos esta lista VACÍA para desactivar las restricciones de Django.
# La validación real de "6 dígitos" la haremos en forms.py con REGEX.
AUTH_PASSWORD_VALIDATORS = []


# -------------------------------------------------------
# MODELO DE USUARIO PERSONALIZADO
# -------------------------------------------------------
#
# ═══════════════════════════════════════════════════════
# ¿QUÉ ES AUTH_USER_MODEL Y POR QUÉ LO USAMOS?
# ═══════════════════════════════════════════════════════
#
# Django trae un modelo de "User" (usuario) por defecto.
# Ese modelo básico tiene: usuario, contraseña, email, nombre, apellido.
# Pero a NOSOTROS nos faltan campos como: whatsapp y estado.
#
# La solución es decirle a Django:
#   "No uses tu modelo de usuario por defecto.
#    En cambio, usa el modelo 'Usuario' que creamos nosotros
#    dentro de la app 'tomar_horas'."
#
# Esto sirve para que todo el sistema de login, permisos y
# administración de Django funcione con NUESTRO modelo.
#
AUTH_USER_MODEL = 'tomar_horas.Usuario'

# Idioma y zona horaria (Chile)
LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# -------------------------------------------------------
# CONFIGURACIÓN DE LOGIN Y LOGOUT
# -------------------------------------------------------
# Tras iniciar sesión correctamente, Django redirige aquí:
LOGIN_REDIRECT_URL = '/'
# Tras cerrar sesión, Django redirige aquí:
LOGOUT_REDIRECT_URL = '/login/'
# Si alguien intenta entrar a una página protegida sin estar logueado,
# Django lo lleva a esta URL:
LOGIN_URL = '/login/'
