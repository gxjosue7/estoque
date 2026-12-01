import { useEffect, useState } from "react";
import { api } from "../../api.js";
import Mensagem from "../Mensagem.jsx";
import ModalFormulario from "../ModalFormulario.jsx";

export default function ModalProduto({ produto, onSalvo, onFechar }) {
  const [campos, setCampos] = useState({
    nome: produto?.nome ?? "",
    marca: produto?.marca ?? "",
    preco: produto?.preco ?? "",
    estoque: produto?.estoque ?? "",
    categoria: produto?.categoria ?? "",
    descricao: produto?.descricao ?? "",
  });
  const [categorias, setCategorias] = useState([]);
  const [erroCategoria, setErroCategoria] = useState("");

  useEffect(() => {
    carregarCategorias();
  }, []);

  async function carregarCategorias() {
    try {
      const resposta = await api("/categorias/?page_size=100");
      setCategorias(resposta.results);
    } catch (falha) {
      setErroCategoria(falha.message);
    }
  }

  function alterar(evento) {
    const { name, value } = evento.target;
    setCampos((atuais) => ({ ...atuais, [name]: value }));
  }

  function campo(nome) {
    return { name: nome, value: campos[nome], onChange: alterar };
  }

  async function criarCategoria() {
    const nome = window.prompt("Nome da nova categoria:");
    if (!nome) return;
    setErroCategoria("");
    try {
      const nova = await api("/categorias/", {
        metodo: "POST",
        corpo: { nome },
      });
      await carregarCategorias();
      setCampos((atuais) => ({ ...atuais, categoria: nova.id }));
    } catch (falha) {
      setErroCategoria(falha.message);
    }
  }

  async function salvar() {
    await api(produto ? `/produtos/${produto.id}/` : "/produtos/", {
      metodo: produto ? "PUT" : "POST",
      corpo: {
        ...campos,
        preco: Number(campos.preco),
        estoque: Number(campos.estoque),
        categoria: campos.categoria ? Number(campos.categoria) : null,
      },
    });
    onSalvo(produto ? "Produto atualizado." : "Produto criado.");
  }

  return (
    <ModalFormulario
      titulo={produto ? "Editar produto" : "Novo produto"}
      textoBotao="Salvar"
      onEnviar={salvar}
      onFechar={onFechar}
    >
      <label>
        Nome
        <input {...campo("nome")} required />
      </label>
      <div className="grid">
        <label>
          Marca
          <input {...campo("marca")} required />
        </label>
        <label>
          Preço (R$)
          <input {...campo("preco")} type="number" step="0.01" required />
        </label>
        <label>
          Estoque
          <input {...campo("estoque")} type="number" step="1" required />
        </label>
      </div>
      <Mensagem texto={erroCategoria} />
      <div className="row campo-categoria">
        <label>
          Categoria
          <select {...campo("categoria")}>
            <option value="">— sem categoria —</option>
            {categorias.map((categoria) => (
              <option key={categoria.id} value={categoria.id}>
                {categoria.nome}
              </option>
            ))}
          </select>
        </label>
        <button
          type="button"
          onClick={criarCategoria}
          aria-label="Nova categoria"
        >
          +
        </button>
      </div>
      <label>
        Descrição (opcional, até 500)
        <textarea {...campo("descricao")} rows="3" />
      </label>
    </ModalFormulario>
  );
}
