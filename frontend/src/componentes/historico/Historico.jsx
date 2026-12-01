import { useEffect, useState } from "react";
import { api } from "../../api.js";
import Mensagem from "../Mensagem.jsx";
import Paginacao from "../Paginacao.jsx";
import TabelaHistorico from "./TabelaHistorico.jsx";

export default function Historico({ onReverteu }) {
  const [pagina, setPagina] = useState(1);
  const [dados, setDados] = useState(null);
  const [erro, setErro] = useState("");
  const [erroAcao, setErroAcao] = useState("");
  const [aviso, setAviso] = useState("");
  const [revertendo, setRevertendo] = useState(false);
  const [recarga, setRecarga] = useState(0);

  useEffect(() => {
    let consultaAtual = true;
    api(`/historico/?page=${pagina}`)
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
  }, [pagina, recarga]);

  function mudarPagina(novaPagina) {
    setAviso("");
    setErroAcao("");
    setPagina(novaPagina);
  }

  async function reverter(registro) {
    if (!window.confirm(`Reverter a ação: ${registro.descricao}?`)) return;
    setAviso("");
    setErroAcao("");
    setRevertendo(true);
    try {
      await api(`/historico/${registro.id}/reverter/`, { metodo: "POST" });
      setAviso("Ação revertida.");
      onReverteu();
    } catch (falha) {
      setErroAcao(falha.message);
    } finally {
      setRevertendo(false);
      setRecarga((atual) => atual + 1);
    }
  }

  return (
    <section className="card">
      <h2>Histórico</h2>
      <Mensagem texto={erroAcao || erro} />
      <Mensagem texto={aviso} tipo="ok" />
      {!dados && !erro && <p className="mut">Carregando...</p>}
      {dados && (
        <>
          <TabelaHistorico
            registros={dados.results}
            revertendo={revertendo}
            onReverter={reverter}
          />
          <Paginacao
            pagina={pagina}
            totalPaginas={dados.total_pages}
            onMudar={mudarPagina}
          />
        </>
      )}
    </section>
  );
}
