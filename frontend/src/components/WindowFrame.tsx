type WindowFrameProps = {
  title: string;
  children: React.ReactNode;
  className?: string;
};

export function WindowFrame({ title, children, className = "" }: WindowFrameProps) {
  return (
    <div className={`msn-window ${className}`}>
      <div className="titlebar">
        <div className="title-left">
          <span className="status-orb" />
          <span>{title}</span>
        </div>
        <div className="window-buttons">
          <button>–</button>
          <button>□</button>
          <button>×</button>
        </div>
      </div>

      <div className="menu-bar">
        <span>Fotos</span>
        <span>Arquivos</span>
        <span>Vídeo</span>
        <span>Chamada</span>
        <span>Atividades</span>
        <span>Histórico</span>
      </div>

      {children}
    </div>
  );
}
