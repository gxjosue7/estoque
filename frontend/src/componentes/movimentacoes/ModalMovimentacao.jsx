import { useState } from "react";
import { api } from "../../api.js";
import ModalFormulario from "../ModalFormulario.jsx";

export default function ModalMovimentacao({ produto, onSalvo, onFechar }) {
  const [tipo, setTipo] = useState("ENTRADA");
  const [quantidade, setQuantidade] = useState("1");

  async function registrar() {
    await api("/movimentacoes/", {
      metodo: "POST",
      corpo: { produto: produto.id, tipo, quantidade: Number(quantidade) },
    });
    onSalvo("Movimentação registrada.");
  }

  return (
    <ModalFormulario
      titulo={`Movimentar: ${produto.nome} (estoque ${produto.estoque})`}
      textoBotao="Registrar"
      onEnviar={registrar}
      onFechar={onFechar}
    >
      <label>
        Tipo
        <select value={tipo} onChange={(evento) => setTipo(evento.target.value)}>
          <option value="ENTRADA">Entrada</option>
          <option value="SAIDA">Saída</option>
        </select>
      </label>
      <label>
        Quantidade
        <input
          type="number"
          min="1"
          step="1"
          value={quantidade}
          onChange={(evento) => setQuantidade(evento.target.value)}
          required
        />
      </label>
    </ModalFormulario>
  );
}
