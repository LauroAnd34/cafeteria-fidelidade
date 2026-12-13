from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from clientes.models import Cliente
from config.mixins import RespostasPtMixin

from .filters import ResgateFilter
from .models import Resgate
from .serializers import ResgateAtualizarSerializer, ResgateSerializer


class ResgateViewSet(RespostasPtMixin, viewsets.ModelViewSet):
    """Resgates. Filtros: ?cliente=1, ?produto=3, ?search=ana, ?ordering=-pontos_utilizados

    POST desconta os pontos do cliente (400 se o saldo não for suficiente).
    DELETE cancela o resgate e devolve os pontos.
    """

    queryset = Resgate.objects.select_related("cliente", "produto")
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ResgateFilter
    search_fields = ["cliente__nome", "descricao"]
    ordering_fields = ["data_resgate", "pontos_utilizados"]
    ordering = ["-data_resgate"]

    mensagem_nao_encontrado = "Resgate não encontrado."

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return ResgateAtualizarSerializer
        return ResgateSerializer

    @transaction.atomic
    def perform_destroy(self, instance):
        cliente = Cliente.objects.select_for_update().get(pk=instance.cliente_id)
        cliente.creditar_pontos(instance.pontos_utilizados)
        instance.delete()
