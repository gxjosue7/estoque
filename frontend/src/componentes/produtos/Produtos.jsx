import { useEffect, useState } from "react";
import { api, listarTodos } from "../../api.js";
import { baixarRelatorio } from "../../relatorio.js";
import Mensagem from "../Mensagem.jsx";
import Paginacao from "../Paginacao.jsx";
import ModalMovimentacao from "../movimentacoes/ModalMovimentacao.jsx";
import FiltrosProdutos from "./FiltrosProdutos.jsx";
import ModalProduto from "./ModalProduto.jsx";
import TabelaProdutos from "./TabelaProdutos.jsx";

function parametrosDe(filtros) {
  const parametros = new URLSearchParams();
  for (const [nome, valor] of Object.entries(filtros)) {
    if (valor.trim()) parametros.set(nome, valor.trim());
  }
  return parametros;
}

export default function Produtos({
  logado,
  categorias,
  erroCategorias,
  onCategoriasMudaram,
}) {
  const [filtros, setFiltros] = useState({});
  const [pagina, setPagina] = useState(1);
  const [dados, setDados] = useState(null);
  const [erro, setErro] = useState("");
  const [aviso, setAviso] = useState("");
  const [recarga, setRecarga] = useState(0);
  const [janela, setJanela] = useState(null);
  const [exportando, setExportando] = useState(false);

  useEffect(() => {
    let consultaAtual = true;
    const parametros = parametrosDe(filtros);
    parametros.set("page", pagina);

    api(`/produtos/?${parametros}`)
      .then((resposta) => {
        if (!consultaAtual) return;
        setDados(resposta);
        setErro("");
      })
      .catch((falha) => {
        if (consultaAtual) setErro(falha.message);
      });

    return () => {
      consultaAtual = false;
    };
  }, [filtros, pagina, recarga, categorias]);

  function filtrar(novosFiltros) {
    setAviso("");
    setFiltros({ ...novosFiltros });
    setPagina(1);
  }

  function mudarPagina(novaPagina) {
    setAviso("");
    setPagina(novaPagina);
  }

  function concluir(mensagem) {
    setJanela(null);
    setAviso(mensagem);
    setRecarga(recarga + 1);
  }

  async function excluir(produto) {
    if (!window.confirm(`Excluir "${produto.nome}"?`)) return;
    setAviso("");
    try {
      await api(`/produtos/${produto.id}/`, { metodo: "DELETE" });
      if (dados.results.length === 1 && pagina > 1) setPagina(pagina - 1);
      concluir("Produto excluído.");
    } catch (falha) {
      setErro(falha.message);
    }
  }

  async function exportar() {
    setErro("");
    setAviso("");
    setExportando(true);
    try {
      const produtos = await listarTodos("/produtos/", parametrosDe(filtros));
      if (!produtos.length) {
        throw new Error("Nenhum produto para exportar com esses filtros.");
      }
      await baixarRelatorio(produtos);
      setAviso(`Relatório gerado com ${produtos.length} produto(s).`);
    } catch (falha) {
      setErro(falha.message);
    } finally {
      setExportando(false);
    }
  }

  return (
    <section className="card">
      <div className="titulo">
        <h2>Produtos</h2>
        <div className="row">
          <button onClick={exportar} disabled={exportando}>
            Exportar para Excel
          </button>
          {logado && (
            <button
              className="pri"
              onClick={() => setJanela({ tipo: "produto", produto: null })}
            >
              + Novo produto
            </button>
          )}
        </div>
      </div>
      <Mensagem texto={erro} />
      <Mensagem texto={aviso} tipo="ok" />
      <FiltrosProdutos categorias={categorias} onFiltrar={filtrar} />
      {!dados && !erro && <p className="mut">Carregando...</p>}
      {dados && (
        <>
          <TabelaProdutos
            produtos={dados.results}
            logado={logado}
            onMovimentar={(produto) =>
              setJanela({ tipo: "movimentacao", produto })
            }
            onEditar={(produto) => setJanela({ tipo: "produto", produto })}
            onExcluir={excluir}
          />
          <Paginacao
            pagina={pagina}
            totalPaginas={dados.total_pages}
            onMudar={mudarPagina}
          />
        </>
      )}
      {janela?.tipo === "produto" && (
        <ModalProduto
          produto={janela.produto}
          categorias={categorias}
          erroCategorias={erroCategorias}
          onCategoriasMudaram={onCategoriasMudaram}
          onSalvo={concluir}
          onFechar={() => setJanela(null)}
        />
      )}
      {janela?.tipo === "movimentacao" && (
        <ModalMovimentacao
          produto={janela.produto}
          onSalvo={concluir}
          onFechar={() => setJanela(null)}
        />
      )}
    </section>
  );
}
