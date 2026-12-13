// O gravador do timbre "Gravado por você": grava o microfone (ou abre um arquivo de áudio) e o som vira instrumento,
// tocável em qualquer instrumento de tela. O motor corta o silêncio, ajusta o volume e descobre a nota do som.
import { useRef, useState } from 'react';
import { motor } from './motor';

export function Gravador() {
  const [estado, setEstado] = useState<'parado' | 'gravando'>('parado');
  const [info, setInfo] = useState<string>(motor.temAmostra ? 'som pronto' : 'sem som ainda: toca um sino no lugar');
  const arquivo = useRef<HTMLInputElement>(null);
  const feito = (p: Promise<string>) => p.then((r) => setInfo(`pronto: ${r}`)).catch((x: Error) => setInfo(x.name === 'NotAllowedError' ? 'o navegador não liberou o microfone' : x.message || 'não consegui usar esse som')).finally(() => setEstado('parado'));
  return (
    <span className="gravador">
      <button className={estado === 'gravando' ? 'gravando' : ''} disabled={estado === 'gravando'} onClick={() => { setEstado('gravando'); setInfo('gravando 2 segundos… faz o som agora'); void feito(motor.gravar(2)); }} title="Grava 2 segundos do microfone: uma nota cantada, um assobio, uma batida na mesa">{estado === 'gravando' ? '● gravando' : '● Gravar'}</button>
      <button onClick={() => arquivo.current?.click()} title="Usa um arquivo de áudio (os 4 primeiros segundos)">Áudio…</button>
      <small>{info}</small>
      <input ref={arquivo} type="file" accept="audio/*" hidden onChange={(x) => { const f = x.target.files?.[0]; x.target.value = ''; if (f) void feito(motor.abrirAmostra(f)); }} />
    </span>
  );
}
