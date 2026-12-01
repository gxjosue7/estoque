import { useEffect, useState } from "react";
import { api } from "../../api.js";
import Paginacao from "../Paginacao.jsx";
import FiltrosProdutos from "./FiltrosProdutos.jsx";
import TabelaProdutos from "./TabelaProdutos.jsx";

export default function Produtos() {
  const [filtros, setFiltros] = useState({});
  const [pagina, setPagina] = useState(1);
  const [dados, setDados] = useState(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    let consultaAtual = true;
    const parametros = new URLSearchParams({ page: pagina });
    for (const [nome, valor] of Object.entries(filtros)) {
      if (valor.trim()) parametros.set(nome, valor.trim());
    }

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
  }, [filtros, pagina]);

  function filtrar(novosFiltros) {
    setFiltros({ ...novosFiltros });
    setPagina(1);
  }

  return (
    <section className="card">
      <h2>Produtos</h2>
      {erro && (
        <div className="msg erro" role="alert">
          {erro}
        </div>
      )}
      <FiltrosProdutos onFiltrar={filtrar} />
      {!dados && !erro && <p className="mut">Carregando...</p>}
      {dados && (
        <>
          <TabelaProdutos produtos={dados.results} />
          <Paginacao
            pagina={pagina}
            totalPaginas={dados.total_pages}
            onMudar={setPagina}
          />
        </>
      )}
    </section>
  );
}
