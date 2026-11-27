from rest_framework import mixins, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import aplicar_filtros
from .models import Categoria, Movimentacao, Produto
from .serializers import (
    CategoriaSerializer,
    MovimentacaoSerializer,
    ProdutoSerializer,
    RegistroSerializer,
)


class ProdutoViewSet(viewsets.ModelViewSet):
    """CRUD completo. PUT = atualização completa (PATCH desabilitado, como no curso)."""

    queryset = Produto.objects.select_related("categoria")
    serializer_class = ProdutoSerializer
    http_method_names = ["get", "post", "put", "delete", "head", "options"]

    def filter_queryset(self, queryset):
        if self.action == "list":
            return aplicar_filtros(queryset, self.request.query_params)
        return queryset


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    http_method_names = ["get", "post", "put", "delete", "head", "options"]


class MovimentacaoViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    """Entradas e saídas de estoque (não podem ser editadas nem apagadas)."""

    queryset = Movimentacao.objects.select_related("produto", "usuario")
    serializer_class = MovimentacaoSerializer
    permission_classes = [IsAuthenticated]


class RegistroView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "username": user.username}, status=status.HTTP_201_CREATED)


class LoginView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "username": user.username})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
