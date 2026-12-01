const COLUNAS = [
  { titulo: "Código", campo: "id", largura: 11, lado: "center" },
  { titulo: "Nome", campo: "nome", largura: 32 },
  { titulo: "Marca", campo: "marca", largura: 18 },
  { titulo: "Categoria", campo: "categoria_nome", largura: 20 },
  {
    titulo: "Preço",
    campo: "preco",
    largura: 18,
    lado: "right",
    formato: '"R$" #,##0.00',
  },
  {
    titulo: "Estoque",
    campo: "estoque",
    largura: 13,
    lado: "center",
    formato: "0",
  },
  { titulo: "Descrição", campo: "descricao", largura: 60 },
];

export async function gerarPlanilha(produtos) {
  const { default: ExcelJS } = await import("exceljs");
  const livro = new ExcelJS.Workbook();
  const folha = livro.addWorksheet("Estoque", {
    views: [{ state: "frozen", ySplit: 1 }],
  });

  folha.addTable({
    name: "Estoque",
    ref: "A1",
    style: { theme: "TableStyleMedium2", showRowStripes: true },
    columns: COLUNAS.map(({ titulo }) => ({
      name: titulo,
      filterButton: true,
    })),
    rows: produtos.map((produto) =>
      COLUNAS.map(({ campo }) => produto[campo] ?? ""),
    ),
  });

  COLUNAS.forEach(({ largura, lado, formato }, indice) => {
    const coluna = folha.getColumn(indice + 1);
    coluna.width = largura;
    coluna.alignment = {
      vertical: "middle",
      horizontal: lado,
      wrapText: true,
    };
    if (formato) coluna.numFmt = formato;
  });

  folha.getRow(1).height = 24;

  const colunaEstoque = COLUNAS.findIndex((c) => c.campo === "estoque") + 1;
  produtos.forEach(({ estoque }, indice) => {
    if (estoque > 5) return;
    const celula = folha.getCell(indice + 2, colunaEstoque);
    celula.style = {
      ...celula.style,
      font: { bold: true, color: { argb: "FFB91C1C" } },
    };
  });

  return livro.xlsx.writeBuffer();
}

export async function baixarRelatorio(produtos) {
  const arquivo = new Blob([await gerarPlanilha(produtos)], {
    type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(arquivo);
  link.download = `estoque-${new Date().toLocaleDateString("sv")}.xlsx`;
  link.click();
  URL.revokeObjectURL(link.href);
}
