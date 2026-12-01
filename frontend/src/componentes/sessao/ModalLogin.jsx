import { useState } from "react";
import { api } from "../../api.js";
import ModalFormulario from "../ModalFormulario.jsx";
import CampoSenha from "./CampoSenha.jsx";

export default function ModalLogin({ onEntrar, onFechar }) {
  const [cadastro, setCadastro] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [confirmacao, setConfirmacao] = useState("");
  const [verSenha, setVerSenha] = useState(false);

  function alternar() {
    setCadastro(!cadastro);
    setConfirmacao("");
    setVerSenha(false);
  }

  async function enviar() {
    if (cadastro && password !== confirmacao) {
      throw new Error("As senhas não são iguais.");
    }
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
          onClick={alternar}
        >
          {cadastro ? "Já tenho conta" : "Criar conta"}
        </button>
      }
    >
      <label>
        {cadastro ? "Usuário (3 a 150 caracteres)" : "Usuário"}
        <input
          value={username}
          onChange={(evento) => setUsername(evento.target.value)}
          autoComplete="username"
          autoCapitalize="none"
          minLength={cadastro ? 3 : undefined}
          maxLength="150"
          required
        />
      </label>
      <CampoSenha
        rotulo={cadastro ? "Senha (6 a 128 caracteres)" : "Senha"}
        ver={verSenha}
        onAlternar={() => setVerSenha(!verSenha)}
        value={password}
        onChange={(evento) => setPassword(evento.target.value)}
        autoComplete={cadastro ? "new-password" : "current-password"}
        minLength={cadastro ? 6 : undefined}
        maxLength={cadastro ? 128 : undefined}
      />
      {cadastro && (
        <CampoSenha
          rotulo="Confirmar senha"
          ver={verSenha}
          onAlternar={() => setVerSenha(!verSenha)}
          value={confirmacao}
          onChange={(evento) => setConfirmacao(evento.target.value)}
          autoComplete="new-password"
        />
      )}
    </ModalFormulario>
  );
}
