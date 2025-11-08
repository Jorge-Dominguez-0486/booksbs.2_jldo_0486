#
# Archivo: tienda/views.py (¡CORREGIDO!)
# (Se corrigió el nombre del template en 'pagina_proximo_detalle')
#
from django.shortcuts import render, get_object_or_404, redirect
from .models import Libro, Genero, Autor, BibliotecaUsuario, ContenidoLibro, Pedido, DetallePedido
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction

#
# 1. Vistas Principales y Catálogo
#

def pagina_index(request):
    libros_nuevos = Libro.objects.filter(estado_publicacion='disponible').order_by('-id')[:4]
    contexto = {
        'libros': libros_nuevos,
    }
    return render(request, 'index.html', contexto)

def pagina_proximos(request):
    ebooks_proximos = Libro.objects.filter(estado_publicacion='proximamente', formato='ebook').order_by('fecha_lanzamiento')
    audiobooks_proximos = Libro.objects.filter(estado_publicacion='proximamente', formato='audiobook').order_by('fecha_lanzamiento')
    contexto = {
        'ebooks': ebooks_proximos,
        'audiobooks': audiobooks_proximos,
    }
    return render(request, 'proximos.html', contexto)

def pagina_bookstore(request):
    libros_disponibles = Libro.objects.filter(estado_publicacion='disponible').order_by('-id')
    generos = Genero.objects.all()
    libros_adquiridos_ids = []
    if request.user.is_authenticated:
        libros_adquiridos_ids = BibliotecaUsuario.objects.filter(usuario=request.user).values_list('libro__id', flat=True)
    contexto = {
        'libros': libros_disponibles,
        'generos': generos,
        'libros_adquiridos_ids': libros_adquiridos_ids,
    }
    return render(request, 'bookstore.html', contexto)

# --- ¡VISTAS SEPARADAS! ---

def pagina_proximo_detalle(request, id_libro):
    """
    VISTA #1: Para libros 'Próximamente'.
    Renderiza 'proximo_detalle.html' (la que no tiene botón de compra).
    """
    libro = get_object_or_404(Libro, id=id_libro, estado_publicacion='proximamente')
    contexto = {
        'libro': libro,
    }
    # --- ¡ESTA ES LA LÍNEA CORREGIDA! ---
    # Cambiamos 'proximo_detalle.html' por 'proximo-detalle.html'
    return render(request, 'proximo-detalle.html', contexto)

def pagina_libro_detalle(request, id_libro):
    """
    VISTA #2: Para libros de la 'Tienda'.
    Renderiza 'libro_detalle.html' y SÍ comprueba si ya fue adquirido.
    """
    libro = get_object_or_404(Libro, id=id_libro, estado_publicacion='disponible')
    
    ya_adquirido = False
    if request.user.is_authenticated:
        if BibliotecaUsuario.objects.filter(usuario=request.user, libro=libro).exists():
            ya_adquirido = True
            
    contexto = {
        'libro': libro,
        'ya_adquirido': ya_adquirido,
    }
    return render(request, 'libro_detalle.html', contexto)

#
# 2. Vistas de Autenticación (Sin cambios)
#

def pagina_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        contrasena = request.POST.get('password')
        usuario = authenticate(request, username=email, password=contrasena)
        if usuario is not None:
            login(request, usuario)
            return redirect('mis_libros')
        else:
            messages.error(request, 'Correo o contraseña incorrectos.')
            return render(request, 'login.html')
    return render(request, 'login.html')

def pagina_registro(request):
    if request.method == 'POST':
        nombre_completo = request.POST.get('nombre_completo')
        email = request.POST.get('email')
        contrasena = request.POST.get('password')
        confirm_contrasena = request.POST.get('confirm_password')
        if contrasena != confirm_contrasena:
            messages.error(request, 'Las contraseñas no coinciden.')
            return render(request, 'registro.html')
        if User.objects.filter(username=email).exists():
            messages.error(request, 'El correo electrónico ya está registrado.')
            return render(request, 'registro.html')
        usuario = User.objects.create_user(username=email, email=email, password=contrasena)
        usuario.first_name = nombre_completo 
        usuario.save()
        login(request, usuario)
        return redirect('index')
    return render(request, 'registro.html')

def pagina_logout(request):
    logout(request)
    return redirect('index')

#
# 3. Vistas del Usuario (Sin cambios)
#

@login_required
def pagina_cuenta(request):
    conteo_libros = BibliotecaUsuario.objects.filter(usuario=request.user).count()
    contexto = {
        'conteo_libros': conteo_libros,
    }
    return render(request, 'cuenta.html', contexto)

@login_required
def pagina_mis_libros(request):
    biblioteca = BibliotecaUsuario.objects.filter(usuario=request.user)
    ids_libros_usuario = biblioteca.values_list('libro__id', flat=True)
    ebooks = Libro.objects.filter(id__in=ids_libros_usuario, formato='ebook')
    audiobooks = Libro.objects.filter(id__in=ids_libros_usuario, formato='audiobook')
    contexto = {
        'ebooks': ebooks,
        'audiobooks': audiobooks,
    }
    return render(request, 'mis-libros.html', contexto)

@login_required
def pagina_leer_libro(request, id_libro, pagina):
    # Obtener libro
    libro = get_object_or_404(Libro, id=id_libro)
    
    # Obtener todo el contenido ordenado
    contenido = ContenidoLibro.objects.filter(libro=libro).order_by('orden')
    total_paginas = contenido.count()

    # Asegurarnos de que 'pagina' sea un entero
    try:
        pagina = int(pagina)
    except (ValueError, TypeError):
        pagina = 1

    # Ajustar número de página si está fuera de rango
    if pagina < 1:
        pagina = 1
    elif pagina > total_paginas and total_paginas > 0:
        pagina = total_paginas
    elif total_paginas == 0:
        pagina = 1 # Si no hay páginas, la página es 1

    # Página actual
    pagina_actual = None
    if total_paginas > 0:
        pagina_actual = contenido[pagina-1]

    contexto = {
        'libro': libro,
        'pagina': pagina_actual,
        'pagina_num': pagina,
        'total_paginas': total_paginas,
    }
    return render(request, 'leer-libro.html', contexto)


#
# 4. Vistas de Compra (Actualizadas)
#

@login_required
def pagina_compra(request, id_libro):
    libro = get_object_or_404(Libro, id=id_libro)
    if BibliotecaUsuario.objects.filter(usuario=request.user, libro=libro).exists():
        messages.info(request, '¡Ya posees este libro!')
        return redirect('libro_detalle', id_libro=id_libro) # Redirige al detalle de TIENDA
    contexto = {
        'libro': libro,
    }
    return render(request, 'compra.html', contexto)

@login_required
@transaction.atomic
def procesar_compra(request, id_libro):
    if request.method == 'POST':
        libro = get_object_or_404(Libro, id=id_libro)
        usuario = request.user
        if BibliotecaUsuario.objects.filter(usuario=usuario, libro=libro).exists():
            messages.error(request, 'Ya has comprado este libro.')
            return redirect('mis_libros')
        try:
            nuevo_pedido = Pedido.objects.create(usuario=usuario, total_pagado=libro.precio, estado_pago='completado')
            DetallePedido.objects.create(pedido=nuevo_pedido, libro=libro, precio_compra=libro.precio)
            BibliotecaUsuario.objects.create(usuario=usuario, libro=libro)
            messages.success(request, f"¡Compra exitosa! '{libro.titulo}' ha sido añadido a tu biblioteca.")
            return redirect('mis_libros')
        except Exception as e:
            messages.error(request, f'Hubo un error al procesar tu compra: {e}')
            return redirect('compra', id_libro=id_libro)
    return redirect('index')