from django_filters import rest_framework as filters

from .models import Produto


class ProdutoFilter(filters.FilterSet):
    """?disponivel=true, ?preco_min=5, ?preco_max=20"""

    disponivel = filters.BooleanFilter()
    preco_min = filters.NumberFilter(field_name="preco", lookup_expr="gte")
    preco_max = filters.NumberFilter(field_name="preco", lookup_expr="lte")

    class Meta:
        model = Produto
        fields = ["disponivel"]
