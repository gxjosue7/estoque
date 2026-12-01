# Controle de Estoque — Projeto Final de Desenvolvimento Web II

API REST em **Django** e **Django REST Framework**, com front-end em **React** 
Alunos: Matheus Bernardes e Josué Xavier

## Modelos (3 tabelas)

| Modelo | Campos | Observação |
|---|---|---|
| `Categoria` | `nome` (único) | Agrupa produtos |
| `Produto` | `nome`, `preco`, `marca`, `estoque`, `descricao`, `categoria` (FK, opcional) | 
| `Movimentacao` | `produto` (FK), `tipo` (ENTRADA/SAIDA), `quantidade`, `usuario` (FK), `criado_em` | Atualiza o estoque; saída maior que o estoque é rejeitada |

Autenticação usa o `User` nativo do Django + `Token` do DRF (não conta como tabela do projeto).

## Executar localmente

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # cria usuário demo/demo123 e 60 produtos
npm install --prefix frontend
npm run build --prefix frontend
python manage.py runserver
```

O React precisa do Node.js 22.12 ou mais novo.

- Front-end: http://localhost:8000/
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/ (crie um admin com `python manage.py createsuperuser`)
- Testes: `python manage.py test` (39 testes)

### Desenvolvendo o front-end

Com o Django rodando, em outro terminal:

```bash
cd frontend
npm run dev
```

Abre em http://localhost:5173/ e atualiza a cada alteração. Em http://localhost:8000/ a tela só muda depois de um novo `npm run build`.

## Contrato da API

| Operação | Método | Endpoint | Sucesso | Erro |
|---|---|---|---|---|
| Listar | GET | `/api/produtos/` | 200 (paginado) | 400 |
| Buscar por ID | GET | `/api/produtos/{id}/` | 200 | 404 |
| Criar | POST | `/api/produtos/` | 201 | 400, 401 |
| Atualizar (completo) | PUT | `/api/produtos/{id}/` | 200 | 400, 401, 404 |
| Excluir | DELETE | `/api/produtos/{id}/` | 204 | 401, 404 |
| Categorias | GET/POST/PUT/DELETE | `/api/categorias/` | idem | idem |
| Movimentações | GET/POST | `/api/movimentacoes/` | 200 / 201 | 400, 401 |
| Cadastro | POST | `/api/registro/` | 201 `{token, username}` | 400 |
| Login | POST | `/api/login/` | 200 `{token, username}` | 400 |
| Logout | POST | `/api/logout/` | 204 | 401 |

Leitura de produtos e categorias é pública; escrita e movimentações exigem o header `Authorization: Token <token>`.
Todo erro segue o formato `{"detail": ...}` (string ou objeto por campo).

### Validação (400)
- `nome`: string obrigatória, 2–100 caracteres (com trim)
- `preco`: número obrigatório, > 0, no máximo 2 casas decimais
- `marca`: string obrigatória, 2–50 caracteres
- `estoque`: inteiro obrigatório, ≥ 0
- `descricao`: opcional (pode ser omitida, `null` ou `""`), até 500 caracteres

### Filtros, busca, ordenação e paginação (`GET /api/produtos/`)

| Parâmetro | Exemplo | Efeito |
|---|---|---|
| `marca` | `?marca=dell` | igualdade exata, sem diferenciar maiúsculas |
| `preco_minimo` / `preco_maximo` | `?preco_minimo=100&preco_maximo=1000` | faixa de preço |
| `estoque_minimo` / `estoque_maximo` | `?estoque_maximo=5` | faixa de estoque |
| `categoria` | `?categoria=2` | por id da categoria |
| `search` | `?search=oled` | parcial, em `nome`, `marca` ou `descricao` (estoque não participa) |
| `ordering` | `?ordering=-preco` | `nome`, `preco`, `marca`, `estoque`, `descricao`; prefixo `-` = decrescente |
| `page` / `page_size` | `?page=2&page_size=20` | padrão 1 e 10; máximo 100 |

Valores inválidos devolvem `400`. Ordem de aplicação: **filtro → busca → ordenação → paginação**. Resposta:

```json
{ "page": 1, "page_size": 10, "total_pages": 6, "results": [ ... ] }
```

Exemplo completo: `/api/produtos/?marca=Dell&preco_minimo=1000&search=notebook&ordering=-preco&page=1&page_size=5`

## Checklist dos requisitos

| Requisito (desweb2) | Onde está |
|---|---|
| GET coleção / GET por ID / 404 | `ProdutoViewSet`, `loja/exceptions.py` |
| POST 201 / PUT 200 / DELETE 204 | `ProdutoViewSet` |
| Validação com 400 + `detail` por campo | `loja/serializers/`, `loja/exceptions.py` |
| Filtros (django-filter), busca e ordenação | `loja/filters.py` |
| Persistência | Banco de dados (SQLite local, PostgreSQL em produção) |
| Paginação `page/page_size/total_pages/results` | `loja/pagination.py` |
| Campos `marca`, `estoque`, `descricao` (aulas 14–16) | `Produto` |
| Autenticação | Token (`/api/registro/`, `/api/login/`, `/api/logout/`) |
| Publicação | `render.yaml`, `build.sh`, `gunicorn`, `whitenoise` |
| Front-end | `frontend/` (React) |
| Testes | `loja/tests.py` |

## Estrutura

```
config/       settings, urls, wsgi
loja/         models, filters, pagination, exceptions, tests, seed
  serializers/  conversão e validação, um arquivo por assunto
  views/        endpoints, um arquivo por assunto
frontend/     front-end em React: src/componentes/ e src/css/
render.yaml · build.sh · requirements.txt · .env.example
```
