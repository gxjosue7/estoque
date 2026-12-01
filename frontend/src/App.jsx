import Cabecalho from "./componentes/Cabecalho.jsx";
import Produtos from "./componentes/produtos/Produtos.jsx";

export default function App() {
  return (
    <>
      <Cabecalho titulo="Controle de Estoque" />
      <main>
        <Produtos />
      </main>
    </>
  );
}
