import { useState } from "react";
import { api } from "../../api.js";
import ModalFormulario from "../ModalFormulario.jsx";

export default function ModalCategoria({ categoria, onSalvo, onFechar }) {
  const [nome, setNome] = useState(categoria?.nome ?? "");

  async function salvar() {
    await api(categoria ? `/categorias/${categoria.id}/` : "/categorias/", {
      metodo: categoria ? "PUT" : "POST",
      corpo: { nome },
    });
    onSalvo(categoria ? "Categoria atualizada." : "Categoria criada.");
  }

  return (
    <ModalFormulario
      titulo={categoria ? "Editar categoria" : "Nova categoria"}
      textoBotao="Salvar"
      onEnviar={salvar}
      onFechar={onFechar}
    >
      <label>
        Nome
        <input
          value={nome}
          onChange={(evento) => setNome(evento.target.value)}
          required
        />
      </label>
    </ModalFormulario>
  );
}
