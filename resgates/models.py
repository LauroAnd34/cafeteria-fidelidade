from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from clientes.models import Cliente
from produtos.models import Produto


class Resgate(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="resgates",
    )
    produto = models.ForeignKey(
        Produto,
        on_delete=models.PROTECT,
        related_name="resgates",
        null=True,
        blank=True,
    )
    pontos_utilizados = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    descricao = models.CharField(max_length=150, blank=True)
    data_resgate = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_resgate"]
        verbose_name = "Resgate"
        verbose_name_plural = "Resgates"

    def __str__(self):
        return f"Resgate #{self.pk or 'novo'} - {self.cliente.nome} ({self.pontos_utilizados} pts)"

    def clean(self):
        super().clean()
        if (
            self._state.adding
            and self.cliente_id
            and self.pontos_utilizados is not None
            and self.pontos_utilizados > self.cliente.pontos
        ):
            raise ValidationError(
                {"pontos_utilizados": "Saldo de pontos insuficiente para este resgate."}
            )
