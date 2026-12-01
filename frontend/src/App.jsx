import Cabecalho from "./componentes/Cabecalho.jsx";

export default function App() {
  return (
    <>
      <Cabecalho titulo="Controle de Estoque" />
      <main>
        <section className="card">
          <h2>Produtos</h2>
          <p className="mut">A lista de produtos ainda está em construção.</p>
        </section>
      </main>
    </>
  );
}
