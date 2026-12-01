import { useState } from "react";

const FILTROS_VAZIOS = {
  search: "",
  marca: "",
  preco_minimo: "",
  preco_maximo: "",
  estoque_minimo: "",
  estoque_maximo: "",
  ordering: "",
  page_size: "10",
};

export default function FiltrosProdutos({ onFiltrar }) {
  const [campos, setCampos] = useState(FILTROS_VAZIOS);

  function alterar(evento) {
    const { name, value, tagName } = evento.target;
    const novosCampos = { ...campos, [name]: value };
    setCampos(novosCampos);
    if (tagName === "SELECT") onFiltrar(novosCampos);
  }

  function enviar(evento) {
    evento.preventDefault();
    onFiltrar(campos);
  }

  function limpar() {
    const novosCampos = { ...FILTROS_VAZIOS, page_size: campos.page_size };
    setCampos(novosCampos);
    onFiltrar(novosCampos);
  }

  function campo(nome) {
    return { name: nome, value: campos[nome], onChange: alterar };
  }

  return (
    <form className="filtros" onSubmit={enviar}>
      <div className="grid">
        <label>
          Busca (nome, marca, descrição)
          <input {...campo("search")} placeholder="ex.: mouse" />
        </label>
        <label>
          Marca
          <input {...campo("marca")} placeholder="ex.: Dell" />
        </label>
        <label>
          Preço mín.
          <input {...campo("preco_minimo")} type="number" min="0" step="0.01" />
        </label>
        <label>
          Preço máx.
          <input {...campo("preco_maximo")} type="number" min="0" step="0.01" />
        </label>
        <label>
          Estoque mín.
          <input {...campo("estoque_minimo")} type="number" min="0" />
        </label>
        <label>
          Estoque máx.
          <input {...campo("estoque_maximo")} type="number" min="0" />
        </label>
        <label>
          Ordenar por
          <select {...campo("ordering")}>
            <option value="">Padrão</option>
            <option value="nome">Nome (A→Z)</option>
            <option value="-nome">Nome (Z→A)</option>
            <option value="preco">Preço (menor)</option>
            <option value="-preco">Preço (maior)</option>
            <option value="marca">Marca (A→Z)</option>
            <option value="-marca">Marca (Z→A)</option>
            <option value="estoque">Estoque (menor)</option>
            <option value="-estoque">Estoque (maior)</option>
          </select>
        </label>
        <label>
          Por página
          <select {...campo("page_size")}>
            <option>5</option>
            <option>10</option>
            <option>20</option>
            <option>50</option>
          </select>
        </label>
      </div>
      <div className="row">
        <button type="submit" className="pri">
          Filtrar
        </button>
        <button type="button" onClick={limpar}>
          Limpar
        </button>
      </div>
    </form>
  );
}
