export default function Mensagem({ texto, tipo = "erro" }) {
  if (!texto) return null;
  return (
    <div className={`msg ${tipo}`} role={tipo === "erro" ? "alert" : "status"}>
      {texto}
    </div>
  );
}
