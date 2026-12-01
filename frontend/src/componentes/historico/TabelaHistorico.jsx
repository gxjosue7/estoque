function dataHora(valor) {
  return new Date(valor).toLocaleString("pt-BR");
}

export default function TabelaHistorico({ registros, revertendo, onReverter }) {
  return (
    <div className="tabela">
      <table>
        <thead>
          <tr>
            <th scope="col">Data</th>
            <th scope="col">Ação</th>
            <th scope="col">Usuário</th>
            <th scope="col">Reversão</th>
          </tr>
        </thead>
        <tbody>
          {registros.length === 0 && (
            <tr>
              <td colSpan="4" className="mut">
                Nenhuma ação registrada ainda.
              </td>
            </tr>
          )}
          {registros.map((registro) => (
            <tr key={registro.id}>
              <td>{dataHora(registro.criado_em)}</td>
              <td>{registro.descricao}</td>
              <td>{registro.usuario}</td>
              {registro.revertido_em ? (
                <td className="mut">
                  Revertida em {dataHora(registro.revertido_em)}
                </td>
              ) : (
                <td>
                  <button
                    className="link"
                    aria-label={`Reverter: ${registro.descricao}`}
                    disabled={revertendo}
                    onClick={() => onReverter(registro)}
                  >
                    Reverter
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
