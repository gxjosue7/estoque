import { apagarSessao, lerToken } from "./sessao.js";

const NOMES_CAMPOS = { username: "Usuário", password: "Senha" };

function textoErro(detalhe) {
  if (!detalhe) return "Não foi possível completar a operação.";
  if (typeof detalhe === "string") return detalhe;
  return Object.entries(detalhe)
    .map(([campo, mensagem]) => `${NOMES_CAMPOS[campo] ?? campo}: ${mensagem}`)
    .join(" · ");
}

export async function api(caminho, { metodo = "GET", corpo } = {}) {
  const token = lerToken();
  const headers = {};
  if (corpo) headers["Content-Type"] = "application/json";
  if (token) headers.Authorization = `Token ${token}`;

  const resposta = await fetch(`/api${caminho}`, {
    method: metodo,
    headers,
    body: corpo && JSON.stringify(corpo),
  }).catch(() => null);
  const dados = await resposta?.json().catch(() => null);

  if (resposta?.status === 401 && token) {
    apagarSessao();
    window.location.reload();
  }
  if (!resposta?.ok) throw new Error(textoErro(dados?.detail));
  return dados;
}

export async function listarTodos(caminho, filtros) {
  const parametros = new URLSearchParams(filtros);
  const itens = [];
  let pagina = 1;
  let resposta;
  parametros.set("page_size", 100);
  do {
    parametros.set("page", pagina);
    resposta = await api(`${caminho}?${parametros}`);
    itens.push(...resposta.results);
  } while (pagina++ < resposta.total_pages);
  return itens;
}

export function listarCategorias() {
  return listarTodos("/categorias/");
}
