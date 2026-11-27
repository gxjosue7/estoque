import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from loja.models import Categoria, Produto

TIPOS = [
    ("Notebook", "Informática", 3500, "tela Full HD e SSD rápido"),
    ("Mouse", "Periféricos", 80, "sensor óptico e conexão sem fio"),
    ("Teclado", "Periféricos", 150, "layout ABNT2 e teclas silenciosas"),
    ("Monitor", "Informática", 1200, "painel IPS com HDR"),
    ("Fone de ouvido", "Áudio", 220, "cancelamento de ruído"),
    ("Caixa de som", "Áudio", 300, "bluetooth e resistente à água"),
    ("Webcam", "Periféricos", 260, "resolução Full HD com microfone"),
    ("Roteador", "Redes", 280, "Wi-Fi 6 de banda dupla"),
    ("Switch", "Redes", 190, "8 portas gigabit"),
    ("Cabo HDMI", "Acessórios", 35, "suporta 4K a 60Hz"),
    ("Pen drive", "Acessórios", 45, "USB 3.0 de alta velocidade"),
    ("HD externo", "Informática", 420, "1 TB com conexão USB-C"),
]
MARCAS = ["Dell", "Logitech", "Samsung", "LG", "Sony"]


class Command(BaseCommand):
    help = "Cria usuário demo, categorias e 60 produtos (só se o banco estiver vazio)."

    def handle(self, *args, **options):
        if not User.objects.filter(username="demo").exists():
            User.objects.create_user("demo", password="demo123")
            self.stdout.write("Usuário demo criado (senha: demo123)")
        if Produto.objects.exists():
            self.stdout.write("Já existem produtos; nada a fazer.")
            return
        rnd = random.Random(42)
        categorias = {n: Categoria.objects.get_or_create(nome=n)[0] for n in {t[1] for t in TIPOS}}
        for tipo, cat, base, desc in TIPOS:
            for marca in MARCAS:
                Produto.objects.create(
                    nome=f"{tipo} {marca}",
                    marca=marca,
                    preco=round(base * rnd.uniform(0.8, 1.4), 2),
                    estoque=rnd.randint(0, 60),
                    descricao=f"{tipo} da {marca} com {desc}.",
                    categoria=categorias[cat],
                )
        self.stdout.write(self.style.SUCCESS("60 produtos criados."))
