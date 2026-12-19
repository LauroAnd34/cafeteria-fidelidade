from django.db.models import Count, Sum, Q
from django.db import transaction

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets

from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .filters import ClienteFilter
from .models import Cliente
from .serializers import AdicionarPontosSerializer, ClienteSerializer

from config.mixins import RespostasPtMixin

class ClienteViewSet(RespostasPtMixin, viewsets.ModelViewSet):
    """CRUD de clientes. Filtros: ?nivel=prata, ?search=ana, ?ordering=-pontos"""

    mensagem_nao_encontrado = "Cliente não encontrado."
    mensagem_conflito = (
        "Não é possível apagar este cliente: ele possui compras ou resgates registrados."
    )

    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ClienteFilter
    search_fields = ["nome", "email"]
    ordering_fields = ["nome", "pontos", "data_cadastro"]
    ordering = ["nome"]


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
            cliente.creditar_pontos(ganhos)
        dados = ClienteSerializer(cliente).data
        dados["pontos_ganhos"] = ganhos
        return Response(dados, status=status.HTTP_200_OK)

@api_view(["GET"])
def resumo(request):
    """Retorna o resumo dos clientes cadastrados."""
    dados = Cliente.objects.aggregate(
        total_clientes=Count("id"),
        bronze=Count("id", filter=Q(nivel=Cliente.Nivel.BRONZE)),
        prata=Count("id", filter=Q(nivel=Cliente.Nivel.PRATA)),
        ouro=Count("id", filter=Q(nivel=Cliente.Nivel.OURO)),
        total_pontos=Sum("pontos", default=0),
    )

    return Response({
        "total_clientes": dados["total_clientes"],
        "por_nivel": {
            "bronze": dados["bronze"],
            "prata": dados["prata"],
            "ouro": dados["ouro"],
        },
        "total_pontos": dados["total_pontos"],
    })
