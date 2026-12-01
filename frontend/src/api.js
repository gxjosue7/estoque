function textoErro(detalhe) {
  if (!detalhe) return "Não foi possível completar a operação.";
  if (typeof detalhe === "string") return detalhe;
  return Object.entries(detalhe)
    .map(([campo, mensagem]) => `${campo}: ${mensagem}`)
    .join(" · ");
}

export async function api(caminho) {
  const resposta = await fetch(`/api${caminho}`).catch(() => null);
  const dados = await resposta?.json().catch(() => null);
  if (!resposta?.ok) throw new Error(textoErro(dados?.detail));
  return dados;
}
