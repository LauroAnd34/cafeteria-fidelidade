from django.db.models import ProtectedError
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response


class RespostasPtMixin:
    """Respostas de erro em português para os ViewSets.

    - 404 com mensagem própria quando o id não existe.
    - 409 quando o registro não pode ser apagado porque está em uso
      (o Django levanta ProtectedError por causa do on_delete=PROTECT).
    """

    mensagem_nao_encontrado = "Registro não encontrado."
    mensagem_conflito = "Não é possível apagar: o registro está em uso."

    def get_object(self):
        try:
            return super().get_object()
        except Http404:
            raise NotFound(self.mensagem_nao_encontrado)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": self.mensagem_conflito},
                status=status.HTTP_409_CONFLICT,
            )
