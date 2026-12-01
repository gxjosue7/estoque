import { useState } from "react";
import { api } from "../../api.js";
import ModalFormulario from "../ModalFormulario.jsx";

export default function ModalLogin({ onEntrar, onFechar }) {
  const [cadastro, setCadastro] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  async function enviar() {
    const sessao = await api(cadastro ? "/registro/" : "/login/", {
      metodo: "POST",
      corpo: { username: username.trim(), password },
    });
    onEntrar(sessao);
  }

  return (
    <ModalFormulario
      key={cadastro ? "cadastro" : "login"}
      titulo={cadastro ? "Criar conta" : "Entrar"}
      textoBotao={cadastro ? "Cadastrar" : "Entrar"}
      onEnviar={enviar}
      onFechar={onFechar}
      acaoExtra={
        <button
          type="button"
          className="link direita"
          onClick={() => setCadastro(!cadastro)}
        >
          {cadastro ? "Já tenho conta" : "Criar conta"}
        </button>
      }
    >
      <label>
        Usuário
        <input
          value={username}
          onChange={(evento) => setUsername(evento.target.value)}
          autoComplete="username"
          required
        />
      </label>
      <label>
        Senha
        <input
          type="password"
          value={password}
          onChange={(evento) => setPassword(evento.target.value)}
          autoComplete={cadastro ? "new-password" : "current-password"}
          required
        />
      </label>
    </ModalFormulario>
  );
}
