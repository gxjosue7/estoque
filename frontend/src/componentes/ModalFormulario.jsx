import { useEffect, useRef, useState } from "react";
import Mensagem from "./Mensagem.jsx";

export default function ModalFormulario({
  titulo,
  textoBotao,
  onEnviar,
  onFechar,
  acaoExtra,
  children,
}) {
  const janela = useRef(null);
  const [erro, setErro] = useState("");
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    janela.current.showModal();
  }, []);

  async function enviar(evento) {
    evento.preventDefault();
    setErro("");
    setEnviando(true);
    try {
      await onEnviar();
    } catch (falha) {
      setErro(falha.message);
      setEnviando(false);
    }
  }

  return (
    <dialog ref={janela} onClose={onFechar} aria-label={titulo}>
      <form onSubmit={enviar}>
        <h3>{titulo}</h3>
        <Mensagem texto={erro} />
        {children}
        <div className="row">
          <button type="submit" className="pri" disabled={enviando}>
            {textoBotao}
          </button>
          <button type="button" onClick={onFechar}>
            Cancelar
          </button>
          {acaoExtra}
        </div>
      </form>
    </dialog>
  );
}
