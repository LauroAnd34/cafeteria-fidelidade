from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("clientes.urls")),
    path("api/", include("produtos.urls")),
    path("api/", include("compras.urls")),
    path("api/", include("resgates.urls")),
]
