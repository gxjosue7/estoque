export function lerToken() {
  return localStorage.getItem("token");
}

export function lerUsuario() {
  return lerToken() && localStorage.getItem("usuario");
}

export function salvarSessao({ token, username }) {
  localStorage.setItem("token", token);
  localStorage.setItem("usuario", username);
}

export function apagarSessao() {
  localStorage.removeItem("token");
  localStorage.removeItem("usuario");
}
