from django.db import transaction
from django.http import Http404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.exceptions import NotFound
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import ClienteFilter
from .models import Cliente
from .serializers import AdicionarPontosSerializer, ClienteSerializer


class ClienteViewSet(viewsets.ModelViewSet):
    """CRUD de clientes. Filtros: ?nivel=prata, ?search=ana, ?ordering=-pontos"""

    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ClienteFilter
    search_fields = ["nome", "email"]
    ordering_fields = ["nome", "pontos", "data_cadastro"]
    ordering = ["nome"]

    def get_object(self):
        try:
            return super().get_object()
        except Http404:
            raise NotFound("Cliente não encontrado.")

    @action(detail=True, methods=["post"], url_path="adicionar_pontos")
    def adicionar_pontos(self, request, pk=None):
        """POST /api/clientes/{id}/adicionar_pontos/  corpo: {"valor_compra": 57.90}
        Dá 1 ponto a cada R$ 10,00 (arredonda para baixo); o nível é atualizado pelo modelo."""
        entrada = AdicionarPontosSerializer(data=request.data)
        with transaction.atomic():
            cliente = self.get_object()
            cliente = Cliente.objects.select_for_update().get(pk=cliente.pk)
            entrada.is_valid(raise_exception=True)
            ganhos = int(entrada.validated_data["valor_compra"] // 10)
            cliente.pontos += ganhos
            cliente.save()
        dados = ClienteSerializer(cliente).data
        dados["pontos_ganhos"] = ganhos
        return Response(dados, status=status.HTTP_200_OK)
