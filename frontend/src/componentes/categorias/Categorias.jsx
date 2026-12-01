import { useEffect, useState } from "react";
import { api } from "../../api.js";
import Mensagem from "../Mensagem.jsx";
import Paginacao from "../Paginacao.jsx";
import ModalCategoria from "./ModalCategoria.jsx";
import TabelaCategorias from "./TabelaCategorias.jsx";

const POR_PAGINA = 10;

export default function Categorias({
  categorias,
  erroCarga,
  logado,
  onMudou,
}) {
  const [pagina, setPagina] = useState(1);
  const [erro, setErro] = useState("");
  const [aviso, setAviso] = useState("");
  const [janela, setJanela] = useState(null);

  useEffect(() => {
    onMudou();
  }, []);

  const totalPaginas = Math.ceil((categorias?.length ?? 0) / POR_PAGINA);
  const paginaAtual = Math.min(pagina, totalPaginas || 1);

  function mudarPagina(novaPagina) {
    setAviso("");
    setPagina(novaPagina);
  }

  function concluir(mensagem) {
    setJanela(null);
    setErro("");
    setAviso(mensagem);
    onMudou();
  }

  async function excluir(categoria) {
    const pergunta = `Excluir a categoria "${categoria.nome}"? Os produtos dela ficam sem categoria.`;
    if (!window.confirm(pergunta)) return;
    setErro("");
    setAviso("");
    try {
      await api(`/categorias/${categoria.id}/`, { metodo: "DELETE" });
      concluir("Categoria excluída.");
    } catch (falha) {
      setErro(falha.message);
      onMudou();
    }
  }

  return (
    <section className="card">
      <div className="titulo">
        <h2>Categorias</h2>
        {logado && (
          <button className="pri" onClick={() => setJanela({ categoria: null })}>
            + Nova categoria
          </button>
        )}
      </div>
      <Mensagem texto={erro || erroCarga} />
      <Mensagem texto={aviso} tipo="ok" />
      {!categorias && !erroCarga && <p className="mut">Carregando...</p>}
      {categorias && (
        <>
          <TabelaCategorias
            categorias={categorias.slice(
              (paginaAtual - 1) * POR_PAGINA,
              paginaAtual * POR_PAGINA,
            )}
            logado={logado}
            onEditar={(categoria) => setJanela({ categoria })}
            onExcluir={excluir}
          />
          <Paginacao
            pagina={paginaAtual}
            totalPaginas={totalPaginas}
            onMudar={mudarPagina}
          />
        </>
      )}
      {janela && (
        <ModalCategoria
          categoria={janela.categoria}
          onSalvo={concluir}
          onFechar={() => setJanela(null)}
        />
      )}
    </section>
  );
}
