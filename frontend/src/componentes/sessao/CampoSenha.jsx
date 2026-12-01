export default function CampoSenha({ rotulo, ver, onAlternar, ...input }) {
  return (
    <div className="senha">
      <label>
        {rotulo}
        <input {...input} type={ver ? "text" : "password"} required />
      </label>
      <button
        type="button"
        className="link"
        onClick={onAlternar}
        aria-label={ver ? "Ocultar senha" : "Ver senha"}
      >
        <svg
          viewBox="0 0 24 24"
          width="20"
          height="20"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          aria-hidden="true"
        >
          <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7Z" />
          <circle cx="12" cy="12" r="3" />
          {ver && <path d="M4 4l16 16" />}
        </svg>
      </button>
    </div>
  );
}
