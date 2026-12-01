import { useState } from "react";
import { api } from "./api.js";
import Cabecalho from "./componentes/Cabecalho.jsx";
import Movimentacoes from "./componentes/movimentacoes/Movimentacoes.jsx";
import Produtos from "./componentes/produtos/Produtos.jsx";
import ModalLogin from "./componentes/sessao/ModalLogin.jsx";
import { apagarSessao, lerUsuario, salvarSessao } from "./sessao.js";

export default function App() {
  const [usuario, setUsuario] = useState(lerUsuario);
  const [aba, setAba] = useState("produtos");
  const [loginAberto, setLoginAberto] = useState(false);

  function entrar(sessao) {
    salvarSessao(sessao);
    setUsuario(sessao.username);
    setLoginAberto(false);
  }

  async function sair() {
    await api("/logout/", { metodo: "POST" }).catch(() => {});
    apagarSessao();
    setUsuario(null);
    setAba("produtos");
  }

  return (
    <>
      <Cabecalho
        titulo="Controle de Estoque"
        usuario={usuario}
        onEntrar={() => setLoginAberto(true)}
        onSair={sair}
      />
      <main>
        <nav className="tabs row">
          <button
            className={aba === "produtos" ? "on" : ""}
            aria-current={aba === "produtos" ? "page" : undefined}
            onClick={() => setAba("produtos")}
          >
            Produtos
          </button>
          {usuario && (
            <button
              className={aba === "movimentacoes" ? "on" : ""}
              aria-current={aba === "movimentacoes" ? "page" : undefined}
              onClick={() => setAba("movimentacoes")}
            >
              Movimentações
            </button>
          )}
        </nav>
        <div hidden={aba !== "produtos"}>
          <Produtos logado={Boolean(usuario)} />
        </div>
        {aba === "movimentacoes" && <Movimentacoes />}
      </main>
      {loginAberto && (
        <ModalLogin onEntrar={entrar} onFechar={() => setLoginAberto(false)} />
      )}
    </>
  );
}
