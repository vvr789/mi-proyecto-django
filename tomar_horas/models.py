"""
=============================================================
  ARCHIVO: tomar_horas/models.py
  QUÉ HACE: Define los "moldes" de los datos que guardaremos en la base de datos.
  Cada clase aquí es una tabla en la base de datos.
=============================================================
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import timedelta


# =============================================================
# ¿QUÉ ES AbstractUser?  — EXPLICACIÓN DIDÁCTICA
# =============================================================
#
# Imagina que Django tiene una "plantilla base de usuario" que ya
# incluye todo lo necesario para hacer login, manejar contraseñas
# de forma segura, permisos, etc.
#
# Esa plantilla se llama AbstractUser.
#
# Al escribir:
#    class Usuario(AbstractUser):
#
# Le decimos a Python y Django:
#   "Crea un nuevo modelo llamado Usuario que HEREDA todo lo que
#    ya tiene AbstractUser (username, password, email, etc.)
#    y ADEMÁS agrega los campos extra que yo defina."
#
# Es como si dijeras: "Quiero una bicicleta con todo lo que ya trae
# una bicicleta normal, pero también quiero agregarle una canasta y
# un faro LED."
#
# Campos que ya vienen GRATIS de AbstractUser:
#   - username (nombre de usuario)
#   - password (contraseña, ya encriptada automáticamente)
#   - email
#   - first_name, last_name
#   - is_active, is_staff, is_superuser
#   - date_joined, last_login
#
# Nosotros SOLO agregamos los campos que nos faltan: whatsapp y estado.
# =============================================================

class Usuario(AbstractUser):
    """
    Modelo de Usuario personalizado.
    Extiende AbstractUser de Django para agregar:
    - whatsapp: 8 dígitos (el +569 va en el HTML, no en la BD)
    - estado: si el usuario puede reservar o no
    """

    # Campo whatsapp: acepta hasta 8 caracteres numéricos
    # blank=True, null=True → cuando se registra por primera vez puede dejarlo sin llenar
    # (la validación estricta de 8 dígitos la haremos en forms.py con REGEX)
    whatsapp = models.CharField(
        max_length=8,
        blank=True,
        null=True,
        verbose_name='WhatsApp (sin +569)'  # Nombre que aparecerá en el panel de admin
    )

    # Estado del usuario: True = Habilitado, False = Deshabilitado
    # Por defecto lo dejamos en True (habilitado) para que pueda reservar apenas se registre
    # El admin puede cambiarlo desde su panel
    estado = models.BooleanField(
        default=True,
        verbose_name='Habilitado'  # En el panel admin aparecerá como "Habilitado"
    )

    # Cuando mostremos un objeto Usuario en pantalla o en el admin,
    # Django usará este método para saber "cómo se llama" el usuario.
    def __str__(self):
        return self.username  # Muestra el nombre de usuario como representación del objeto

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'


# =============================================================
# MODELO DE RESERVA
# =============================================================

class Reserva(models.Model):
    """
    Modelo de Reserva.
    Guarda la información de cada hora de ensayo reservada.
    """

    # ForeignKey: "llave foránea" que vincula la reserva con un usuario.
    # on_delete=CASCADE → si se borra el usuario, se borran sus reservas también.
    # related_name='reservas' → permite acceder a las reservas de un usuario
    #   desde el objeto usuario: usuario.reservas.all()
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='reservas',
        verbose_name='Usuario'
    )

    # Día de la reserva (solo fecha, sin hora)
    fecha = models.DateField(verbose_name='Fecha del ensayo')

    # Hora de inicio del ensayo (solo la hora, sin la fecha)
    hora = models.TimeField(verbose_name='Hora de inicio')

    # Cantidad de horas a reservar (número entero, mínimo 1)
    cantidad_de_horas = models.IntegerField(verbose_name='Cantidad de horas')

    # Opciones de estado de la reserva.
    # Usamos CHOICES para limitar los valores posibles en la base de datos.
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),      # Recién creada, esperando revisión del admin
        ('confirmada', 'Confirmada'),    # El admin la aprobó
    ]

    # Estado de la reserva. Por defecto entra como 'pendiente'.
    estado_reserva = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='pendiente',
        verbose_name='Estado de la reserva'
    )

    # Fecha y hora en que se creó la reserva (se llena automáticamente)
    creada_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de creación')


    # =============================================================
    # PROPIEDAD CALCULADA: hora_termino
    # =============================================================
    #
    # @property es un "decorador" de Python. Le dice a Python que
    # este método NO es una función normal que se llame con paréntesis,
    # sino una PROPIEDAD que se accede como si fuera un campo normal.
    #
    # Ejemplo de uso:
    #   reserva.hora_termino   → devuelve la hora de fin calculada
    #
    # MUY IMPORTANTE: este dato NO se guarda en la base de datos.
    # Se calcula "al vuelo" cada vez que lo pedimos.
    # Esto evita inconsistencias y ahorra espacio.
    #
    # Cálculo: Se crea un objeto "datetime" combinando una fecha ficticia
    # con la hora de inicio, se le suma la cantidad de horas como un
    # "timedelta" (diferencia de tiempo), y se extrae solo la hora resultante.
    # =============================================================

    @property
    def hora_termino(self):
        """
        Calcula la hora de término del ensayo sin guardarla en la BD.
        Ej: hora=14:00, cantidad_de_horas=2 → devuelve 16:00
        """
        from datetime import datetime
        # Combinamos la hora de inicio con una fecha ficticia para poder sumarle horas
        inicio_datetime = datetime.combine(self.fecha, self.hora)
        # Le sumamos la cantidad de horas usando timedelta (diferencia de tiempo)
        termino_datetime = inicio_datetime + timedelta(hours=self.cantidad_de_horas)
        # Devolvemos solo la parte de la hora (sin la fecha)
        return termino_datetime.time()

    def __str__(self):
        # Representación textual de la reserva: "Banda X - 2025-04-01 14:00"
        return f"{self.usuario.username} - {self.fecha} {self.hora}"

    class Meta:
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'
        # Ordenar las reservas por fecha y hora (las más próximas primero)
        ordering = ['fecha', 'hora']


# =============================================================
# MODELO DE HISTORIAL (AUDITORÍA)
# =============================================================

class Historial(models.Model):
    """
    Modelo de Historial.
    Registra cada acción importante del sistema para auditoría.
    Quién hizo qué y cuándo.
    """

    # El usuario que realizó la acción.
    # null=True → si el usuario es borrado, la entrada del historial se mantiene (con usuario=None)
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Usuario que realizó la acción'
    )

    # Descripción de la acción realizada
    # Ej: "Reserva creada", "Usuario deshabilitado", "Reserva eliminada"
    accion = models.CharField(max_length=255, verbose_name='Acción realizada')

    # Detalles adicionales de la acción (qué fecha, qué hora, qué usuario fue afectado, etc.)
    detalles = models.TextField(blank=True, verbose_name='Detalles')

    # Fecha y hora exacta en que ocurrió la acción (se llena automáticamente)
    fecha_y_hora = models.DateTimeField(auto_now_add=True, verbose_name='Fecha y hora')

    def __str__(self):
        return f"[{self.fecha_y_hora}] {self.usuario} - {self.accion}"

    class Meta:
        verbose_name = 'Historial'
        verbose_name_plural = 'Historial de acciones'
        ordering = ['-fecha_y_hora']  # El más reciente primero
