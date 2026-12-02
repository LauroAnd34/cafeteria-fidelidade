from django.contrib import admin

from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nome", "email", "pontos", "nivel", "criado_em")
    list_filter = ("nivel",)
    search_fields = ("nome", "email")
    
