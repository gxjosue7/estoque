export default function TabelaMovimentacoes({ movimentacoes }) {
  return (
    <div className="tabela">
      <table>
        <thead>
          <tr>
            <th scope="col">Data</th>
            <th scope="col">Produto</th>
            <th scope="col">Tipo</th>
            <th scope="col" className="num">Qtd.</th>
            <th scope="col">Usuário</th>
          </tr>
        </thead>
        <tbody>
          {movimentacoes.length === 0 && (
            <tr>
              <td colSpan="5" className="mut">
                Nenhuma movimentação ainda.
              </td>
            </tr>
          )}
          {movimentacoes.map((movimentacao) => (
            <tr key={movimentacao.id}>
              <td>
                {new Date(movimentacao.criado_em).toLocaleString("pt-BR")}
              </td>
              <td>{movimentacao.produto_nome}</td>
              <td>{movimentacao.tipo === "ENTRADA" ? "Entrada" : "Saída"}</td>
              <td className="num">{movimentacao.quantidade}</td>
              <td>{movimentacao.usuario}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
