import { useEffect, useState } from "react";
import { api } from "../../api.js";
import Mensagem from "../Mensagem.jsx";
import TabelaMovimentacoes from "./TabelaMovimentacoes.jsx";

export default function Movimentacoes() {
  const [movimentacoes, setMovimentacoes] = useState(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    api("/movimentacoes/?page_size=50")
      .then((resposta) => setMovimentacoes(resposta.results))
      .catch((falha) => setErro(falha.message));
  }, []);

  return (
    <section className="card">
      <h2>Movimentações</h2>
      <Mensagem texto={erro} />
      {!movimentacoes && !erro && <p className="mut">Carregando...</p>}
      {movimentacoes && <TabelaMovimentacoes movimentacoes={movimentacoes} />}
    </section>
  );
}
