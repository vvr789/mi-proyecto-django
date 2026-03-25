"""
=============================================================
  ARCHIVO: tomar_horas/urls.py  (NUEVO archivo, hay que crearlo)
  QUÉ HACE: Define todas las rutas URL de nuestra app "tomar_horas".
  Por ahora solo declaramos las rutas. Las views se programarán
  en la siguiente etapa del proyecto.
=============================================================
"""

from django.urls import path
from . import views  # Importamos las views de nuestra app

# El nombre de nuestra app para identificar estas URLs (buena práctica)
app_name = 'tomar_horas'

urlpatterns = [

    # ----------------------------------------------------------
    # PÁGINA PRINCIPAL (Landing Page)
    # URL: /
    # VIEW: views.index
    # HTML: index.html
    # Muestra el sitio principal con las secciones Home, Equipamiento y Reservar.
    # ----------------------------------------------------------
    path('', views.index, name='index'),

    # ----------------------------------------------------------
    # REGISTRO DE NUEVO USUARIO
    # URL: /registro/
    # VIEW: views.registro
    # HTML: registro.html
    # Formulario para que nuevas bandas creen su cuenta.
    # ----------------------------------------------------------
    path('registro/', views.registro, name='registro'),

    # ----------------------------------------------------------
    # LOGIN (Inicio de sesión)
    # URL: /login/
    # VIEW: views.custom_login
    # HTML: login.html
    # Formulario para ingresar al sistema con usuario y contraseña.
    # ----------------------------------------------------------
    path('login/', views.custom_login, name='login'),

    # ----------------------------------------------------------
    # LOGOUT (Cerrar sesión)
    # URL: /logout/
    # VIEW: views.custom_logout
    # No tiene HTML propio: redirige directamente tras cerrar sesión.
    # ----------------------------------------------------------
    path('logout/', views.custom_logout, name='logout'),

    # ----------------------------------------------------------
    # RESERVAR (Página propia con formulario)
    # URL: /reservar/
    # GET  → muestra la página de reserva con formulario o botones de acceso
    # POST → procesa la reserva (validación de traslape, horario, etc.)
    # Esta página es el destino del botón "Reserva Aquí" del navbar
    # ----------------------------------------------------------
    path('reservar/', views.reservar, name='reservar'),

    # ----------------------------------------------------------
    # MIS RESERVAS (Panel del cliente)
    # URL: /mis-reservas/
    # VIEW: views.mis_reservas
    # HTML: mis_reservas.html
    # Muestra al usuario logueado el listado de sus reservas.
    # ----------------------------------------------------------
    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),

    # ----------------------------------------------------------
    # PANEL DEL ADMINISTRADOR
    # URL: /admin-panel/
    # VIEW: views.admin_panel
    # HTML: admin_panel.html
    # Solo accesible para superusuarios. Muestra usuarios y reservas.
    # ----------------------------------------------------------
    path('admin-panel/', views.admin_panel, name='admin_panel'),

    # ----------------------------------------------------------
    # ACCIONES DEL ADMIN — Botones que ejecutan cambios
    # Estas URLs no tienen HTML propio: reciben la acción, la procesan
    # y redirigen de vuelta al panel de administración.
    # <int:reserva_id> captura el número ID de la reserva desde la URL.
    # Ejemplo: /confirmar-reserva/5/ → confirma la reserva con ID 5
    # ----------------------------------------------------------

    # Confirmar una reserva (cambiar estado de 'pendiente' a 'confirmada')
    path('confirmar-reserva/<int:reserva_id>/', views.confirmar_reserva, name='confirmar_reserva'),

    # Eliminar una reserva (solo el admin puede hacerlo)
    path('eliminar-reserva/<int:reserva_id>/', views.eliminar_reserva, name='eliminar_reserva'),

    # Cambiar estado de un usuario (habilitar/deshabilitar)
    path('cambiar-estado-usuario/<int:usuario_id>/', views.cambiar_estado_usuario, name='cambiar_estado_usuario'),
]
