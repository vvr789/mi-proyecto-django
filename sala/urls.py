"""
=============================================================
  ARCHIVO: sala/urls.py
  QUÉ HACE: Es el "mapa de rutas" principal del proyecto.
  Aquí conectamos cada URL con su vista correspondiente.
  
  Piénsalo como un directorio telefónico:
    URL (dirección) → View (función que atiende esa llamada)
=============================================================
"""

from django.contrib import admin
from django.urls import path, include  # include nos permite delegar rutas a la app

urlpatterns = [
    # Ruta del panel de administración nativo de Django
    # Ejemplo: http://127.0.0.1:8000/admin/
    path('admin/', admin.site.urls),

    # Delegamos todas las URLs de nuestra app "tomar_horas"
    # al archivo tomar_horas/urls.py.
    # El '' vacío significa que no hay prefijo: las rutas quedan
    # directamente en la raíz del sitio (ej: /login/, /reservar/, etc.)
    path('', include('tomar_horas.urls')),
]
