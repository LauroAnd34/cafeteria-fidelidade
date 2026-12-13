from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower


class Cliente(models.Model):
    class Nivel(models.TextChoices):
        BRONZE = "bronze", "Bronze"
        PRATA = "prata", "Prata"
        OURO = "ouro", "Ouro"

    # Regra do nível: prata a partir de 100 pontos e ouro a partir de 300
    PONTOS_PRATA = 100
    PONTOS_OURO = 300

    nome = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telefone = models.CharField(help_text="somente numeros, com DDD.", max_length=20, blank=True)
    pontos = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    nivel = models.CharField(
        max_length=10,
        choices=Nivel.choices,
        default=Nivel.BRONZE,
        editable=False,
    )
    data_cadastro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        constraints = [
            # e-mail único mesmo mudando maiúsculas (vale para a API e para o /admin)
            models.UniqueConstraint(
                Lower("email"),
                name="email_unico_sem_maiusculas",
                violation_error_message="Já existe um cliente com este e-mail.",
            ),
        ]

    def __str__(self):
        return f"{self.nome} ({self.nivel})"

    @classmethod
    def calcular_nivel(cls, pontos):
        if pontos >= cls.PONTOS_OURO:
            return cls.Nivel.OURO
        if pontos >= cls.PONTOS_PRATA:
            return cls.Nivel.PRATA
        return cls.Nivel.BRONZE

    def save(self, *args, **kwargs):
        # o nível sempre acompanha os pontos
        self.nivel = self.calcular_nivel(self.pontos)
        super().save(*args, **kwargs)


 # --- saldo de pontos (usado por compras e resgates) -------------------
    # Chame dentro de transaction.atomic com o cliente bloqueado
    # (select_for_update) para duas requisições não alterarem o saldo juntas.

    def creditar_pontos(self, pontos):
        self.pontos += pontos
        self.save()

    def debitar_pontos(self, pontos):
        if pontos > self.pontos:
            raise ValueError("Saldo de pontos insuficiente.")
        self.pontos -= pontos
        self.save()

    def estornar_pontos(self, pontos):
        """Desfaz pontos ganhos; o saldo nunca fica negativo."""
        self.debitar_pontos(min(pontos, self.pontos))
