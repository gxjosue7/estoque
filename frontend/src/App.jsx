import { useEffect, useState } from "react";
import { api, listarCategorias } from "./api.js";
import Cabecalho from "./componentes/Cabecalho.jsx";
import Categorias from "./componentes/categorias/Categorias.jsx";
import Historico from "./componentes/historico/Historico.jsx";
import Movimentacoes from "./componentes/movimentacoes/Movimentacoes.jsx";
import Produtos from "./componentes/produtos/Produtos.jsx";
import ModalLogin from "./componentes/sessao/ModalLogin.jsx";
import { apagarSessao, lerUsuario, salvarSessao } from "./sessao.js";

export default function App() {
  const [usuario, setUsuario] = useState(lerUsuario);
  const [aba, setAba] = useState("produtos");
  const [loginAberto, setLoginAberto] = useState(false);
  const [categorias, setCategorias] = useState(null);
  const [erroCategorias, setErroCategorias] = useState("");

  useEffect(() => {
    carregarCategorias();
  }, []);

  async function carregarCategorias() {
    try {
      setCategorias(await listarCategorias());
      setErroCategorias("");
    } catch (falha) {
      setErroCategorias(falha.message);
    }
  }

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
          <button
            className={aba === "categorias" ? "on" : ""}
            aria-current={aba === "categorias" ? "page" : undefined}
            onClick={() => setAba("categorias")}
          >
            Categorias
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
          {usuario && (
            <button
              className={aba === "historico" ? "on" : ""}
              aria-current={aba === "historico" ? "page" : undefined}
              onClick={() => setAba("historico")}
            >
              Histórico
            </button>
          )}
        </nav>
        <div hidden={aba !== "produtos"}>
          <Produtos
            logado={Boolean(usuario)}
            categorias={categorias}
            erroCategorias={erroCategorias}
            onCategoriasMudaram={carregarCategorias}
          />
        </div>
        {aba === "categorias" && (
          <Categorias
            categorias={categorias}
            erroCarga={erroCategorias}
            logado={Boolean(usuario)}
            onMudou={carregarCategorias}
          />
        )}
        {aba === "movimentacoes" && <Movimentacoes />}
        {aba === "historico" && <Historico onReverteu={carregarCategorias} />}
      </main>
      {loginAberto && (
        <ModalLogin onEntrar={entrar} onFechar={() => setLoginAberto(false)} />
      )}
    </>
  );
}
