from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import ClienteViewSet, resumo

router = DefaultRouter()
router.register('clientes', ClienteViewSet, basename='cliente')

urlpatterns = [
    path("clientes/resumo/", resumo, name="clientes-resumo"),
] + router.urls