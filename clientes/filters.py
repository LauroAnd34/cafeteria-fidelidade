import django_filters

from .models import Cliente


class ClienteFilter(django_filters.FilterSet):
    """Filtra clientes por nível: ?nivel=bronze, prata ou ouro."""
    
    nivel = django_filters.ChoiceFilter(choices=Cliente.Nivel.choices)

    class Meta:
        model = Cliente
        fields = ['nivel']
