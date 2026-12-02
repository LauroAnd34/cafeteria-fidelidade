from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
    # quando o app clientes tiver o arquivo urls.py, descomente a linha abaixo
    # (e acrescente ", include" no import de django.urls):
    # path('api/', include('clientes.urls')),
]
