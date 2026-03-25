"""
=============================================================
  ARCHIVO: tomar_horas/admin.py
  QUÉ HACE: Registra nuestros modelos en el panel de administración
  nativo de Django (/admin/).
  
  Esto nos permite ver y editar los datos directamente desde
  una interfaz web sin escribir código adicional.
=============================================================
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Reserva, Historial


# -------------------------------------------------------
# Registrar el modelo USUARIO en el panel de admin
# -------------------------------------------------------
# Usamos UserAdmin como base porque nuestro modelo hereda de AbstractUser.
# Si usáramos solo admin.ModelAdmin perdería funcionalidades del usuario
# (como la sección de permisos y el formulario de cambio de contraseña).
# -------------------------------------------------------

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    """
    Configuración del modelo Usuario en el panel de admin de Django.
    """
    # Columnas que se muestran en el listado de usuarios
    list_display = ('username', 'email', 'whatsapp', 'estado', 'is_superuser')

    # Filtros del lado derecho del listado
    list_filter = ('estado', 'is_superuser')

    # Campos en los que Django puede buscar
    search_fields = ('username', 'email')

    # Agregar nuestros campos personalizados al formulario de edición del admin.
    # fieldsets define cómo se agrupan los campos en el formulario de edición.
    # Tomamos los fieldsets por defecto de UserAdmin y añadimos los nuestros al final.
    fieldsets = UserAdmin.fieldsets + (
        # Esta es una nueva sección llamada "Datos Sala de Ensayo"
        ('Datos Sala de Ensayo', {'fields': ('whatsapp', 'estado')}),
    )

    # Agregar nuestros campos también al formulario de creación de nuevo usuario
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Datos Sala de Ensayo', {'fields': ('whatsapp', 'estado')}),
    )


# -------------------------------------------------------
# Registrar el modelo RESERVA en el panel de admin
# -------------------------------------------------------

@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    """
    Configuración del modelo Reserva en el panel de admin.
    """
    # Columnas visibles en el listado de reservas
    list_display = ('usuario', 'fecha', 'hora', 'cantidad_de_horas', 'estado_reserva', 'creada_en')

    # Filtros disponibles
    list_filter = ('estado_reserva', 'fecha')

    # Búsqueda por nombre de usuario
    search_fields = ('usuario__username',)


# -------------------------------------------------------
# Registrar el modelo HISTORIAL en el panel de admin
# -------------------------------------------------------

@admin.register(Historial)
class HistorialAdmin(admin.ModelAdmin):
    """
    Configuración del modelo Historial en el panel de admin.
    Solo lectura, para auditar el sistema.
    """
    list_display = ('fecha_y_hora', 'usuario', 'accion', 'detalles')
    list_filter = ('accion',)
    search_fields = ('usuario__username', 'accion')

    # No permite crear ni editar entradas del historial manualmente
    # desde el admin (solo se crean automáticamente desde el código)
    def has_add_permission(self, request):
        return False  # Nadie puede agregar entradas de historial manualmente

    def has_change_permission(self, request, obj=None):
        return False  # Nadie puede editar el historial
