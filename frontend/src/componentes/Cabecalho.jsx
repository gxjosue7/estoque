export default function Cabecalho({ titulo }) {
  return (
    <header>
      <h1>{titulo}</h1>
      <span className="mut">Modo leitura</span>
    </header>
  );
}
