function moeda(valor) {
  return Number(valor).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}

export default function TabelaProdutos({
  produtos,
  logado,
  onMovimentar,
  onEditar,
  onExcluir,
}) {
  return (
    <div className="tabela">
      <table>
        <thead>
          <tr>
            <th scope="col">Nome</th>
            <th scope="col">Marca</th>
            <th scope="col">Categoria</th>
            <th scope="col" className="num">Preço</th>
            <th scope="col" className="num">Estoque</th>
            {logado && <th scope="col">Ações</th>}
          </tr>
        </thead>
        <tbody>
          {produtos.length === 0 && (
            <tr>
              <td colSpan={logado ? 6 : 5} className="mut">
                Nenhum produto encontrado.
              </td>
            </tr>
          )}
          {produtos.map((produto) => (
            <tr key={produto.id} title={produto.descricao}>
              <td>{produto.nome}</td>
              <td>{produto.marca}</td>
              <td>{produto.categoria_nome || "—"}</td>
              <td className="num">{moeda(produto.preco)}</td>
              <td className={produto.estoque <= 5 ? "num baixo" : "num"}>
                {produto.estoque}
              </td>
              {logado && (
                <td>
                  <button
                    className="link"
                    aria-label={`Movimentar ${produto.nome}`}
                    onClick={() => onMovimentar(produto)}
                  >
                    Movimentar
                  </button>
                  <button
                    className="link"
                    aria-label={`Editar ${produto.nome}`}
                    onClick={() => onEditar(produto)}
                  >
                    Editar
                  </button>
                  <button
                    className="link perigo"
                    aria-label={`Excluir ${produto.nome}`}
                    onClick={() => onExcluir(produto)}
                  >
                    Excluir
                  </button>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
