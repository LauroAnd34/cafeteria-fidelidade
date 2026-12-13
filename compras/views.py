from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from clientes.models import Cliente
from config.mixins import RespostasPtMixin

from .filters import CompraFilter
from .models import Compra
from .serializers import CompraAtualizarSerializer, CompraSerializer


class CompraViewSet(RespostasPtMixin, viewsets.ModelViewSet):
    """Compras. Filtros: ?cliente=1, ?produto=3, ?search=ana, ?ordering=-valor_total

    POST cria a compra com os itens, calcula valor_total e pontos_gerados e
    credita os pontos no cliente. DELETE devolve (estorna) esses pontos.
    """

    queryset = Compra.objects.select_related("cliente").prefetch_related("itens__produto")
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = CompraFilter
    search_fields = ["cliente__nome", "observacao"]
    ordering_fields = ["data_compra", "valor_total", "pontos_gerados"]
    ordering = ["-data_compra"]

    mensagem_nao_encontrado = "Compra não encontrada."

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return CompraAtualizarSerializer
        return CompraSerializer

    @transaction.atomic
    def perform_destroy(self, instance):
        cliente = Cliente.objects.select_for_update().get(pk=instance.cliente_id)
        cliente.estornar_pontos(instance.pontos_gerados)
        instance.delete()  # os itens são apagados junto (CASCADE)
