export default function TabelaMovimentacoes({ movimentacoes }) {
  return (
    <div className="tabela">
      <table>
        <thead>
          <tr>
            <th>Data</th>
            <th>Produto</th>
            <th>Tipo</th>
            <th className="num">Qtd.</th>
            <th>Usuário</th>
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
