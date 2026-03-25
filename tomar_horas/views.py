"""
=============================================================
  ARCHIVO: tomar_horas/views.py
  QUÉ HACE: Contiene toda la lógica del servidor del proyecto.
  
  Cada función aquí es una "vista" que:
    1. Recibe una petición HTTP del navegador (request)
    2. Procesa los datos (si es POST) o simplemente prepara la info (si es GET)
    3. Devuelve una respuesta (HTML renderizado o redirección)
  
  GET = el usuario "pide ver" una página (abrir un formulario)
  POST = el usuario "envía datos" desde un formulario
=============================================================
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import timedelta, datetime, time
import re  # Módulo de Python para usar expresiones regulares (REGEX)
from .models import Usuario, Reserva, Historial


# =============================================================
# EXPLICACIÓN DE REGEX — Expresiones Regulares
# =============================================================
#
# Un REGEX (Regular Expression) es un patrón de texto que sirve para
# validar si una cadena de caracteres cumple una regla específica.
#
# Ejemplo: nuestras contraseñas deben tener EXACTAMENTE 6 dígitos.
#
# El patrón  ^\d{6}$  funciona así:
#   ^      → "empieza aquí"
#   \d     → "un dígito del 0 al 9"
#   {6}    → "exactamente 6 veces"
#   $      → "termina aquí"
#
# Entonces ^\d{6}$ significa: "empieza, pon 6 dígitos exactos, termina"
#   "123456"  → ✅ VÁLIDO (exactamente 6 dígitos)
#   "12345"   → ❌ INVÁLIDO (solo 5 dígitos)
#   "1234567" → ❌ INVÁLIDO (7 dígitos)
#   "12345A"  → ❌ INVÁLIDO (tiene letra)
#
# Lo usamos con: re.match(patron, cadena)
# Si hay coincidencia → devuelve un objeto (truthy/verdadero)
# Si NO hay coincidencia → devuelve None (falsy/falso)
# =============================================================

PATRON_PASSWORD = r'^\d{6}$'       # Exactamente 6 dígitos
PATRON_WHATSAPP = r'^\d{8}$'       # Exactamente 8 dígitos
PATRON_USERNAME = r'^[a-zA-Z0-9]{5,10}$'  # Letras o números, 5 a 10 caracteres


# ----------------------------------------------------------
# VIEW: index
# URL: /
# ----------------------------------------------------------
def index(request):
    """
    Muestra la página principal.
    Si el usuario está logueado, la plantilla ya tiene acceso
    a "user" automáticamente gracias a Django.
    """
    return render(request, 'tomar_horas/index.html')


# ----------------------------------------------------------
# VIEW: registro
# URL: /registro/
# GET → muestra el formulario de registro
# POST → valida los datos y crea la cuenta
# ----------------------------------------------------------
def registro(request):
    """
    Maneja el registro de nuevos usuarios.
    Valida con REGEX el username, password y whatsapp
    antes de crear la cuenta.
    """

    if request.method == 'POST':
        # Extraemos los datos enviados por el formulario HTML
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        email = request.POST.get('email', '').strip()
        whatsapp = request.POST.get('whatsapp', '').strip()

        # ── Validación 1: Username ──
        # Usamos re.match para comprobar el patrón de username
        if not re.match(PATRON_USERNAME, username):
            messages.error(request, 'El usuario debe tener entre 5 y 10 caracteres alfanuméricos.')
            return redirect('tomar_horas:registro')

        # ── Validación 2: Contraseña con REGEX ──
        # Verificamos que la contraseña sea EXACTAMENTE 6 dígitos numéricos
        if not re.match(PATRON_PASSWORD, password):
            messages.error(request, 'La contraseña debe ser exactamente 6 dígitos numéricos.')
            return redirect('tomar_horas:registro')

        # ── Validación 3: WhatsApp con REGEX ──
        if not re.match(PATRON_WHATSAPP, whatsapp):
            messages.error(request, 'El WhatsApp debe tener exactamente 8 dígitos (sin el +569).')
            return redirect('tomar_horas:registro')

        # ── Validación 4: ¿El username ya existe? ──
        if Usuario.objects.filter(username=username).exists():
            messages.error(request, f'El nombre de usuario "{username}" ya está en uso.')
            return redirect('tomar_horas:registro')

        # ── Crear el usuario ──
        # create_user es el método seguro de Django para crear usuarios.
        # Encripta la contraseña automáticamente (aunque sean 6 dígitos).
        usuario = Usuario.objects.create_user(
            username=username,
            password=password,
            email=email,
            whatsapp=whatsapp,
            estado=True  # Habilitado por defecto
        )

        # Guardamos en el historial que se registró un usuario nuevo
        Historial.objects.create(
            usuario=usuario,
            accion='Registro de usuario',
            detalles=f'El usuario "{username}" se registró con email {email}.'
        )

        messages.success(request, f'¡Cuenta creada exitosamente! Bienvenido/a, {username}.')
        return redirect('tomar_horas:login')

    # Si la petición es GET, simplemente mostramos el formulario de registro
    return render(request, 'tomar_horas/registro.html')


# ----------------------------------------------------------
# VIEW: custom_login
# URL: /login/
# GET → muestra el formulario
# POST → valida credenciales e inicia sesión
# ----------------------------------------------------------
def custom_login(request):
    """
    Maneja el inicio de sesión.
    Django tiene 'authenticate' que verifica usuario+contraseña
    y 'login' que guarda la sesión en el servidor.
    """

    # Si ya está logueado, lo mandamos directo al inicio
    if request.user.is_authenticated:
        return redirect('tomar_horas:index')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        # authenticate: busca en la BD si el usuario y contraseña coinciden
        # Si coinciden → devuelve el objeto Usuario
        # Si no → devuelve None
        usuario = authenticate(request, username=username, password=password)

        if usuario is not None:
            # login: crea la sesión del usuario en el servidor
            login(request, usuario)
            messages.success(request, f'Bienvenido/a, {username}!')
            # Redirigir según tipo de usuario:
            # - Superusuario → Panel de Administración
            # - Usuario normal → Página de Reserva
            if usuario.is_superuser:
                return redirect('tomar_horas:admin_panel')
            return redirect('tomar_horas:reservar')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
            return redirect('tomar_horas:login')

    return render(request, 'tomar_horas/login.html')


# ----------------------------------------------------------
# VIEW: custom_logout
# URL: /logout/
# Cierra la sesión y redirige al login.
# ----------------------------------------------------------
def custom_logout(request):
    """
    Cierra la sesión del usuario actual y redirige al login.
    """
    logout(request)
    messages.success(request, '¡Hasta pronto! Sesión cerrada correctamente.')
    return redirect('tomar_horas:login')


# ----------------------------------------------------------
# VIEW: reservar
# URL: /reservar/
# GET  → muestra la página de reserva (reservar.html)
#        Si no está logueado: botones de login/registro
#        Si está logueado y habilitado: formulario de reserva
# POST → procesa el formulario de reserva
# ----------------------------------------------------------
def reservar(request):
    """
    Página principal de reservas. Maneja tanto GET como POST.
    """

    if request.method == 'GET':
        # Simplemente mostramos la página de reserva.
        # El HTML (reservar.html) ya maneja las condiciones de si está
        # logueado o no, si está habilitado o no.
        return render(request, 'tomar_horas/reservar.html')

    # A partir de aquí es POST: el usuario envió el formulario de reserva
    # ── Verificar que el usuario esté autenticado ──
    if not request.user.is_authenticated:
        messages.error(request, 'Debes iniciar sesión para reservar.')
        return redirect('tomar_horas:login')

    # ── Verificar que el usuario esté habilitado ──
    if not request.user.estado:
        messages.error(request, 'Tu cuenta está deshabilitada. Contacta al administrador.')
        return redirect('tomar_horas:reservar')

    # ── Extraer datos del formulario ──
    fecha_str = request.POST.get('fecha', '')
    hora_str = request.POST.get('hora', '')
    cantidad_str = request.POST.get('cantidad_de_horas', '')

    # ── Validar que los campos no estén vacíos ──
    if not fecha_str or not hora_str or not cantidad_str:
        messages.error(request, 'Todos los campos son obligatorios.')
        return redirect('tomar_horas:reservar')

    # ── Convertir los datos ──
    try:
        # strptime convierte un texto a un objeto fecha de Python
        from datetime import date
        fecha = date.fromisoformat(fecha_str)       # "2025-04-01" → objeto date
        hora = time.fromisoformat(hora_str)          # "14:00"     → objeto time
        cantidad = int(cantidad_str)                 # "2"         → entero 2
    except ValueError:
        messages.error(request, 'Formato de fecha u hora inválido.')
        return redirect('tomar_horas:reservar')

    # ── Validar cantidad de horas ──
    if cantidad < 1:
        messages.error(request, 'La cantidad mínima de horas es 1.')
        return redirect('tomar_horas:reservar')

    # ── Validar rango horario (08:00 a 00:00) ──
    # La sala funciona desde las 08:00 hasta medianoche.
    hora_apertura = time(8, 0)   # 08:00
    hora_cierre = time(0, 0)     # 00:00 (medianoche)

    # time(0,0) es medianoche y es "menor" que todas las demás horas en Python.
    # Entonces necesitamos tratarla especialmente.
    if hora < hora_apertura and hora != hora_cierre:
        messages.error(request, 'La sala no está disponible antes de las 08:00 hrs.')
        return redirect('tomar_horas:reservar')

    # ── Calcular la hora de término ──
    # Combinamos la fecha y hora de inicio para poder sumar horas fácilmente
    inicio_dt = datetime.combine(fecha, hora)
    termino_dt = inicio_dt + timedelta(hours=cantidad)
    hora_fin = termino_dt.time()

    # ── Verificar que no exceda las 00:00 del día siguiente ──
    if termino_dt.date() > fecha:
        messages.error(request, 'La reserva no puede terminar después de medianoche (00:00).')
        return redirect('tomar_horas:reservar')

    # ── Validar traslape (Overlapping) ──
    # Buscar todas las reservas existentes para esa misma fecha
    reservas_del_dia = Reserva.objects.filter(fecha=fecha)

    # Para cada reserva existente, calculamos su bloque de tiempo
    # y verificamos si nuestro bloque nuevo se superpone con alguna
    for reserva_existente in reservas_del_dia:

        # Calculamos inicio y fin de la reserva existente
        inicio_existente = datetime.combine(fecha, reserva_existente.hora)
        fin_existente = inicio_existente + timedelta(hours=reserva_existente.cantidad_de_horas)

        # ¿Hay superposición?
        # Dos bloques de tiempo se superponen cuando:
        #   el nuevo empieza ANTES de que el existente termine
        #   Y el nuevo termina DESPUÉS de que el existente empiece
        # Expresado como:
        #   inicio_nuevo < fin_existente AND termino_nuevo > inicio_existente
        if inicio_dt < fin_existente and termino_dt > inicio_existente:
            messages.error(
                request,
                f'La hora solicitada ({hora_str}) ya está ocupada. '
                f'Esa franja va de {reserva_existente.hora} '
                f'a {reserva_existente.hora_termino}.'
            )
            return redirect('tomar_horas:reservar')

    # ── Si llegamos aquí, todo está bien → Guardar la reserva ──
    nueva_reserva = Reserva.objects.create(
        usuario=request.user,
        fecha=fecha,
        hora=hora,
        cantidad_de_horas=cantidad,
        estado_reserva='pendiente'  # Siempre entra como pendiente
    )

    # Guardar en el historial
    Historial.objects.create(
        usuario=request.user,
        accion='Reserva creada',
        detalles=f'Reserva el {fecha} a las {hora} por {cantidad} hora(s). Estado: Pendiente.'
    )

    # ── TODO FUTURO: Enviar correo al administrador ──
    # Aquí irá el código para notificar al admin que hay una nueva reserva pendiente.
    # Ejemplo usando Django's send_mail:
    # from django.core.mail import send_mail
    # send_mail(
    #     subject='Nueva reserva pendiente',
    #     message=f'El usuario {request.user.username} reservó el {fecha} a las {hora}.',
    #     from_email='sala@ejemplo.com',
    #     recipient_list=['admin@ejemplo.com'],
    # )

    messages.success(request, f'✅ ¡Reserva creada! Tu hora del {fecha} a las {hora} está Pendiente de confirmación.')
    return redirect('tomar_horas:reservar')


# ----------------------------------------------------------
# VIEW: mis_reservas
# URL: /mis-reservas/
# ----------------------------------------------------------
@login_required
def mis_reservas(request):
    """
    Muestra al usuario logueado sus propias reservas.
    Filtra de la BD solo las reservas de request.user.
    """

    # Filtramos las reservas por el usuario actual
    # request.user → es el usuario que está logueado ahora mismo
    reservas = Reserva.objects.filter(usuario=request.user).order_by('fecha', 'hora')

    # Enviamos la lista de reservas al HTML usando "context"
    # El diccionario context es la forma de pasar variables de Python al HTML
    context = {'reservas': reservas}
    return render(request, 'tomar_horas/mis_reservas.html', context)


# ----------------------------------------------------------
# VIEW: admin_panel
# URL: /admin-panel/
# ----------------------------------------------------------
@login_required
def admin_panel(request):
    """
    Panel de administración personalizado.
    Solo accesible para superusuarios.
    Muestra todos los usuarios y todas las reservas del sistema.
    """

    # Verificar que el usuario que intenta entrar ES superusuario
    if not request.user.is_superuser:
        messages.error(request, 'No tienes permisos para acceder al panel de administración.')
        return redirect('tomar_horas:index')

    # Obtener todos los usuarios registrados (excluyendo superusuarios del listado)
    usuarios = Usuario.objects.filter(is_superuser=False).order_by('username')

    # Obtener todas las reservas del sistema
    reservas = Reserva.objects.all().order_by('fecha', 'hora')

    context = {
        'usuarios': usuarios,
        'reservas': reservas
    }
    return render(request, 'tomar_horas/admin_panel.html', context)


# ----------------------------------------------------------
# VIEW: confirmar_reserva
# URL: /confirmar-reserva/<reserva_id>/
# Solo superusuarios pueden confirmar reservas.
# ----------------------------------------------------------
@login_required
def confirmar_reserva(request, reserva_id):
    """
    Cambia el estado de una reserva de 'pendiente' a 'confirmada'.
    Solo acepta POST (botón en admin_panel.html).
    """

    if not request.user.is_superuser:
        messages.error(request, 'Acceso denegado.')
        return redirect('tomar_horas:index')

    if request.method != 'POST':
        return redirect('tomar_horas:admin_panel')

    # get_object_or_404: intenta buscar la reserva por su id.
    # Si no existe, devuelve automáticamente un error 404 (no encontrado)
    # en lugar de hacer crash el programa.
    reserva = get_object_or_404(Reserva, id=reserva_id)

    # Cambiamos el estado de la reserva
    reserva.estado_reserva = 'confirmada'
    reserva.save()  # Guardamos el cambio en la base de datos

    # Registramos la acción en el historial
    Historial.objects.create(
        usuario=request.user,
        accion='Reserva confirmada',
        detalles=f'Admin confirmó la reserva #{reserva_id} de {reserva.usuario.username} el {reserva.fecha} a las {reserva.hora}.'
    )

    # ── TODO FUTURO: Enviar correo de confirmación al usuario ──
    # Aquí se enviará un correo al usuario diciéndole que su reserva fue confirmada.
    # from django.core.mail import send_mail
    # send_mail(
    #     subject='Tu reserva fue confirmada',
    #     message=f'Hola {reserva.usuario.username}, tu reserva el {reserva.fecha} a las {reserva.hora} fue confirmada.',
    #     from_email='sala@ejemplo.com',
    #     recipient_list=[reserva.usuario.email],
    # )

    messages.success(request, f'Reserva de {reserva.usuario.username} confirmada correctamente.')
    return redirect('tomar_horas:admin_panel')


# ----------------------------------------------------------
# VIEW: eliminar_reserva
# URL: /eliminar-reserva/<reserva_id>/
# Solo superusuarios pueden eliminar reservas.
# ----------------------------------------------------------
@login_required
def eliminar_reserva(request, reserva_id):
    """
    Elimina una reserva del sistema.
    Solo el admin puede hacerlo.
    Solo acepta POST (botón en admin_panel.html con confirmación JS).
    """

    if not request.user.is_superuser:
        messages.error(request, 'Acceso denegado.')
        return redirect('tomar_horas:index')

    if request.method != 'POST':
        return redirect('tomar_horas:admin_panel')

    reserva = get_object_or_404(Reserva, id=reserva_id)

    # Guardamos la info antes de borrar (para el historial)
    info_reserva = f'Reserva #{reserva_id} de {reserva.usuario.username} el {reserva.fecha} a las {reserva.hora}.'

    # Eliminamos la reserva de la base de datos
    reserva.delete()

    # Registramos la eliminación en el historial
    Historial.objects.create(
        usuario=request.user,
        accion='Reserva eliminada',
        detalles=f'Admin eliminó la {info_reserva}'
    )

    messages.success(request, f'Reserva eliminada exitosamente.')
    return redirect('tomar_horas:admin_panel')


# ----------------------------------------------------------
# VIEW: cambiar_estado_usuario
# URL: /cambiar-estado-usuario/<usuario_id>/
# Habilita o deshabilita un usuario. Solo admin.
# ----------------------------------------------------------
@login_required
def cambiar_estado_usuario(request, usuario_id):
    """
    Cambia el campo 'estado' de un usuario.
    Si estaba en True (habilitado) → lo pasa a False (deshabilitado)
    Si estaba en False → lo pasa a True
    """

    if not request.user.is_superuser:
        messages.error(request, 'Acceso denegado.')
        return redirect('tomar_horas:index')

    if request.method != 'POST':
        return redirect('tomar_horas:admin_panel')

    usuario = get_object_or_404(Usuario, id=usuario_id)

    # Invertimos el estado: si era True pasa a False, y viceversa
    usuario.estado = not usuario.estado
    usuario.save()

    # Texto descriptivo para el historial
    nuevo_estado = 'habilitado' if usuario.estado else 'deshabilitado'

    Historial.objects.create(
        usuario=request.user,
        accion=f'Usuario {nuevo_estado}',
        detalles=f'Admin cambió el estado de "{usuario.username}" a {nuevo_estado}.'
    )

    messages.success(request, f'Usuario "{usuario.username}" ahora está {nuevo_estado}.')
    return redirect('tomar_horas:admin_panel')
