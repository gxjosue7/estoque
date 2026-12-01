export default function Cabecalho({ titulo, usuario, onEntrar, onSair }) {
  return (
    <header>
      <h1>{titulo}</h1>
      <div className="row">
        <span className="mut">
          {usuario
            ? `Olá, ${usuario}`
            : "Modo leitura (faça login para editar)"}
        </span>
        {usuario ? (
          <button onClick={onSair}>Sair</button>
        ) : (
          <button className="pri" onClick={onEntrar}>
            Entrar
          </button>
        )}
      </div>
    </header>
  );
}
