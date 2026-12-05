interface LogoProps {
  size?: number;
  title?: string;
  className?: string;
}

export function LogoMark({ size = 40, title, className }: LogoProps) {
  const altura = size * 0.52;
  return (
    <svg
      className={className}
      width={(altura * 64) / 68}
      height={altura}
      viewBox="18 16 64 68"
      overflow="visible"
      role={title ? "img" : undefined}
      aria-hidden={title ? undefined : true}
      aria-label={title}
    >
      <path d="M18 16H37.035L64 77.634V16H82V84H62.965L36 22.366V84H18Z" fill="currentColor" />
    </svg>
  );
}

export function Brand({ subtitle = "Respostas com fonte", inverted = false }: { subtitle?: string; inverted?: boolean }) {
  return (
    <span className={`brand${inverted ? " brand--inverted" : ""}`}>
      <span className="brand__mark">
        <LogoMark size={34} />
      </span>
      <span className="brand__text">
        <span className="brand__name">Nexo</span>
        {subtitle && <span className="brand__sub">{subtitle}</span>}
      </span>
    </span>
  );
}
