export default function Paginacao({ pagina, totalPaginas, onMudar }) {
  return (
    <div className="pag">
      <span>
        {totalPaginas
          ? `Página ${pagina} de ${totalPaginas}`
          : "Sem resultados"}
      </span>
      <span className="row">
        <button disabled={pagina <= 1} onClick={() => onMudar(pagina - 1)}>
          ‹ Anterior
        </button>
        <button
          disabled={pagina >= totalPaginas}
          onClick={() => onMudar(pagina + 1)}
        >
          Próxima ›
        </button>
      </span>
    </div>
  );
}
