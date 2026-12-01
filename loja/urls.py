from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CategoriaViewSet,
    HistoricoViewSet,
    LoginView,
    LogoutView,
    MovimentacaoViewSet,
    ProdutoViewSet,
    RegistroView,
)

router = DefaultRouter()
router.register("produtos", ProdutoViewSet, basename="produto")
router.register("categorias", CategoriaViewSet, basename="categoria")
router.register("movimentacoes", MovimentacaoViewSet, basename="movimentacao")
router.register("historico", HistoricoViewSet, basename="historico")

urlpatterns = [
    path("registro/", RegistroView.as_view()),
    path("login/", LoginView.as_view()),
    path("logout/", LogoutView.as_view()),
] + router.urls
