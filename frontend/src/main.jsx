import { createRoot } from "react-dom/client";
import App from "./App.jsx";

import "./css/base/variaveis.css";
import "./css/base/base.css";
import "./css/layout/layout.css";
import "./css/componentes/botoes.css";
import "./css/componentes/formularios.css";
import "./css/componentes/abas.css";
import "./css/componentes/tabela.css";
import "./css/componentes/mensagens.css";
import "./css/componentes/modal.css";
import "./css/utilitarios.css";

createRoot(document.getElementById("root")).render(<App />);
