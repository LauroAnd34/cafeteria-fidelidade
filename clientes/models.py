from django.db import models

class Cliente(models.Model):
    class Nivel(models.TextChoices):
        BRONZE = "bronze", "Bronze"
        PRATA = "prata", "Prata"
        OURO = "ouro", "Ouro"

    nome = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    pontos = models.IntegerField(default=0)
    nivel = models.CharField(
        max_length=10,
        choices=Nivel.choices,
        default=Nivel.BRONZE,
        )   
    criado_em = models.DateTimeField(auto_now_add=True)
        
    def __str__(self):
         return f"{self.nome} ({self.nivel})"
    