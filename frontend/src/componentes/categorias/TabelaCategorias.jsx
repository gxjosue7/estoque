export default function TabelaCategorias({
  categorias,
  logado,
  onEditar,
  onExcluir,
}) {
  return (
    <div className="tabela">
      <table>
        <thead>
          <tr>
            <th scope="col">Nome</th>
            {logado && <th scope="col">Ações</th>}
          </tr>
        </thead>
        <tbody>
          {categorias.length === 0 && (
            <tr>
              <td colSpan={logado ? 2 : 1} className="mut">
                Nenhuma categoria cadastrada.
              </td>
            </tr>
          )}
          {categorias.map((categoria) => (
            <tr key={categoria.id}>
              <td>{categoria.nome}</td>
              {logado && (
                <td>
                  <button
                    className="link"
                    aria-label={`Editar ${categoria.nome}`}
                    onClick={() => onEditar(categoria)}
                  >
                    Editar
                  </button>
                  <button
                    className="link perigo"
                    aria-label={`Excluir ${categoria.nome}`}
                    onClick={() => onExcluir(categoria)}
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
