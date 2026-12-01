const COLUNAS = [
  ["Código", "id"],
  ["Nome", "nome"],
  ["Marca", "marca"],
  ["Categoria", "categoria_nome"],
  ["Preço", "preco"],
  ["Estoque", "estoque"],
  ["Descrição", "descricao"],
];

function celula(valor) {
  if (typeof valor === "number") return String(valor).replace(".", ",");
  let texto = valor ?? "";
  if (/^[=+\-@\t\r]/.test(texto)) texto = `'${texto}`;
  return `"${texto.replaceAll('"', '""')}"`;
}

export function gerarCsv(produtos) {
  const linhas = [
    COLUNAS.map(([titulo]) => celula(titulo)),
    ...produtos.map((produto) =>
      COLUNAS.map(([, campo]) => celula(produto[campo])),
    ),
  ];
  return "﻿" + linhas.map((linha) => linha.join(";")).join("\r\n");
}

export function baixarRelatorio(produtos) {
  const arquivo = new Blob([gerarCsv(produtos)], {
    type: "text/csv;charset=utf-8",
  });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(arquivo);
  link.download = `estoque-${new Date().toLocaleDateString("sv")}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
}
