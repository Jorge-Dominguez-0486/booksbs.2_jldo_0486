from django.contrib import admin
# 1. Importamos todos los modelos que creamos en models.py
from .models import (
    Genero, 
    Autor, 
    Libro, 
    BibliotecaUsuario, 
    ContenidoLibro, 
    Pedido, 
    DetallePedido
)

# 2. Registramos los modelos para que aparezcan en el panel /admin

# Queremos ver Géneros y Autores
admin.site.register(Genero)
admin.site.register(Autor)

# Queremos ver los Libros
admin.site.register(Libro)

# Queremos ver qué usuarios tienen qué libros
admin.site.register(BibliotecaUsuario)

# Queremos ver el contenido de cada libro (las páginas y audios)
admin.site.register(ContenidoLibro)

# Queremos ver los pedidos
admin.site.register(Pedido)
admin.site.register(DetallePedido)