from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from config.mixins import RespostasPtMixin

from .filters import ProdutoFilter
from .models import Produto
from .serializers import ProdutoSerializer


class ProdutoViewSet(RespostasPtMixin, viewsets.ModelViewSet):
    """CRUD de produtos. Filtros: ?disponivel=true, ?preco_min=5, ?search=cafe, ?ordering=-preco"""

    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ProdutoFilter
    search_fields = ["nome", "descricao"]
    ordering_fields = ["nome", "preco", "criado_em"]
    ordering = ["nome"]

    mensagem_nao_encontrado = "Produto não encontrado."
    mensagem_conflito = (
        "Não é possível apagar este produto: ele já foi usado em compras ou resgates. "
        "Marque-o como indisponível."
    )
