function moeda(valor) {
  return Number(valor).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}

export default function TabelaProdutos({ produtos }) {
  return (
    <div className="tabela">
      <table>
        <thead>
          <tr>
            <th>Nome</th>
            <th>Marca</th>
            <th>Categoria</th>
            <th className="num">Preço</th>
            <th className="num">Estoque</th>
          </tr>
        </thead>
        <tbody>
          {produtos.length === 0 && (
            <tr>
              <td colSpan="5" className="mut">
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
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
