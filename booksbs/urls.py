#
# Archivo: booksbs/urls.py (¡CORREGIDO!)
#
from django.contrib import admin
from django.urls import path, include

# 1. Importaciones (las mismas de antes)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Esto ya lo tenías, está perfecto
    path('', include('tienda.urls')), 
]

# --- 2. ¡EL CÓDIGO CORREGIDO! ---
#
# Solo necesitamos añadir la ruta para 'MEDIA_URL' (tus portadas y páginas).
# La ruta para 'STATIC_URL' (el CSS) se maneja automáticamente
# cuando DEBUG = True.
#
if settings.DEBUG:
    # Añadimos la ruta para los archivos 'media'
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)