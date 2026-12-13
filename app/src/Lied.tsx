import type { ReactNode } from 'react';

/** a Lied falando: o rosto dela e um balão */
export function Lied({ children, humor = 'calma' }: { children: ReactNode; humor?: 'calma' | 'feliz' | 'dica' }) {
  return (
    <div className={`lied lied-${humor}`}>
      <img src="/lied-rosto.webp" alt="Lied, a maestra" />
      <div className="balao"><b>Lied</b>{children}</div>
    </div>
  );
}
