// O som em tempo real (WebAudio): dois kits (trance e retro), bateria sintetizada e um relógio que agenda o loop.
// O render com qualidade final continua sendo o motor em Python; aqui o que importa é a nota soar na hora.
import { COMPASSOS, type Kit, type Peca, type Projeto } from './projeto';
import { freq, notaDoGrau, baseDoTom, triade } from './teoria';

type Papel = 'melodia' | 'acordes' | 'baixo';
/** os valores contínuos que um instrumento de tela manda: bend em semitons; filtro e volume de 0 a 1 */
export type Continuo = 'bend' | 'filtro' | 'volume';
/** os afinadores de uma voz viva (pro bend): o parâmetro e o valor dele sem bend, em cents */
type Afina = { p: AudioParam; base: number };

/** os timbres que dá pra tocar em qualquer instrumento de tela. Timbre novo entra aqui e em vozDe()/sinte().
 *  Os sintetizados seguem as receitas do motor em Python (motor/sinte.py e motor/pista.py), em versão de tempo real. */
export type InstId = 'piano' | 'rhodes' | 'orgao' | 'sino' | 'supersaw' | 'pad' | 'chip' | 'pluck' | 'acid' | 'teremim'
  | 'arco' | 'metais' | 'coro' | 'guitarra' | 'solo' | 'baixo' | 'reese' | 'sub' | 'b808' | 'timpano' | 'bateria'
  | 'cravo' | 'marimba' | 'xilofone' | 'vibrafone' | 'kalimba' | 'harpa' | 'caixinha' | 'handpan' | 'aco' | 'violino' | 'flauta' | 'amostra' | 'tubos' | 'sanfona';
export type Familia = 'Teclas' | 'Baquetas e beliscados' | 'Sintetizadores' | 'Orquestra e voz' | 'Guitarras' | 'Baixos' | 'Percussão' | 'Seu';
export const FAMILIAS: Familia[] = ['Teclas', 'Baquetas e beliscados', 'Sintetizadores', 'Orquestra e voz', 'Guitarras', 'Baixos', 'Percussão', 'Seu'];
export const INSTRUMENTOS: { id: InstId; nome: string; sobre: string; familia: Familia }[] = [
  { id: 'piano', nome: 'Piano de cauda', sobre: 'gravado tecla por tecla', familia: 'Teclas' },
  { id: 'rhodes', nome: 'Rhodes', sobre: 'piano elétrico macio', familia: 'Teclas' },
  { id: 'orgao', nome: 'Órgão', sobre: 'o de puxadores: cada registro soma um harmônico', familia: 'Teclas' },
  { id: 'tubos', nome: 'Órgão de tubos', sobre: 'o de igreja: cheio e lento', familia: 'Teclas' },
  { id: 'sanfona', nome: 'Sanfona', sobre: 'duas palhetas desafinadas entre si', familia: 'Teclas' },
  { id: 'sino', nome: 'Sino', sobre: 'um som modulando o outro (FM)', familia: 'Teclas' },
  { id: 'cravo', nome: 'Cravo', sobre: 'corda beliscada por pena', familia: 'Teclas' },
  { id: 'marimba', nome: 'Marimba', sobre: 'madeira grave e redonda', familia: 'Baquetas e beliscados' },
  { id: 'xilofone', nome: 'Xilofone', sobre: 'madeira aguda e seca', familia: 'Baquetas e beliscados' },
  { id: 'vibrafone', nome: 'Vibrafone', sobre: 'metal que pulsa', familia: 'Baquetas e beliscados' },
  { id: 'kalimba', nome: 'Kalimba', sobre: 'lâminas de dedo', familia: 'Baquetas e beliscados' },
  { id: 'harpa', nome: 'Harpa', sobre: 'corda beliscada que ressoa', familia: 'Baquetas e beliscados' },
  { id: 'caixinha', nome: 'Caixinha de música', sobre: 'pente de metal, uma oitava acima', familia: 'Baquetas e beliscados' },
  { id: 'handpan', nome: 'Handpan', sobre: 'disco de aço tocado com a mão', familia: 'Baquetas e beliscados' },
  { id: 'aco', nome: 'Tambor de aço', sobre: 'o steelpan do Caribe', familia: 'Baquetas e beliscados' },
  { id: 'supersaw', nome: 'Supersaw', sobre: 'o lead do trance', familia: 'Sintetizadores' },
  { id: 'pad', nome: 'Pad', sobre: 'acordes que bombeiam', familia: 'Sintetizadores' },
  { id: 'chip', nome: 'Chip 8 bits', sobre: 'onda de console', familia: 'Sintetizadores' },
  { id: 'pluck', nome: 'Pluck', sobre: 'nota curta e brilhante', familia: 'Sintetizadores' },
  { id: 'acid', nome: 'Acid', sobre: 'o filtro que fala', familia: 'Sintetizadores' },
  { id: 'teremim', nome: 'Teremim', sobre: 'onda pura que escorrega', familia: 'Sintetizadores' },
  { id: 'arco', nome: 'Cordas com arco', sobre: 'entram devagar e tremem', familia: 'Orquestra e voz' },
  { id: 'metais', nome: 'Metais', sobre: 'fanfarra', familia: 'Orquestra e voz' },
  { id: 'coro', nome: 'Coro', sobre: 'vozes em "aah"', familia: 'Orquestra e voz' },
  { id: 'violino', nome: 'Violino', sobre: 'um arco só, na frente', familia: 'Orquestra e voz' },
  { id: 'flauta', nome: 'Flauta', sobre: 'sopro limpo', familia: 'Orquestra e voz' },
  { id: 'guitarra', nome: 'Guitarra', sobre: 'com distorção', familia: 'Guitarras' },
  { id: 'solo', nome: 'Guitarra solo', sobre: 'canta e sustenta', familia: 'Guitarras' },
  { id: 'baixo', nome: 'Baixo', sobre: 'grave e curto', familia: 'Baixos' },
  { id: 'reese', nome: 'Reese', sobre: 'o grave que treme do drum and bass', familia: 'Baixos' },
  { id: 'sub', nome: 'Sub', sobre: 'só o fundo', familia: 'Baixos' },
  { id: 'b808', nome: '808', sobre: 'bumbo afinado que vira baixo', familia: 'Baixos' },
  { id: 'timpano', nome: 'Tímpano', sobre: 'tambor de orquestra, afinado', familia: 'Percussão' },
  { id: 'bateria', nome: 'Bateria', sobre: 'cada nota é uma peça', familia: 'Percussão' },
  { id: 'amostra', nome: 'Gravado por você', sobre: 'um som do microfone ou de um arquivo, tocado em qualquer nota', familia: 'Seu' },
];
/** as peças da bateria, nos números do General MIDI (uma trilha de bateria de um arquivo MIDI cai direto nelas) */
export const BATERIA: { midi: number; nome: string }[] = [
  { midi: 36, nome: 'Bumbo' }, { midi: 38, nome: 'Caixa' }, { midi: 39, nome: 'Palma' }, { midi: 37, nome: 'Aro' },
  { midi: 42, nome: 'Chimbal' }, { midi: 46, nome: 'Chimbal aberto' }, { midi: 44, nome: 'Chimbal de pé' }, { midi: 56, nome: 'Cowbell' },
  { midi: 41, nome: 'Tom grave' }, { midi: 45, nome: 'Tom médio' }, { midi: 48, nome: 'Tom agudo' }, { midi: 54, nome: 'Pandeirola' },
  { midi: 49, nome: 'Prato' }, { midi: 51, nome: 'Condução' }, { midi: 35, nome: 'Bumbo 808' }, { midi: 63, nome: 'Conga' },
];
/** a peça que uma nota qualquer vira na bateria: a própria, se for uma das peças; senão, pela nota dentro da oitava */
export const pecaDe = (midi: number) => (BATERIA.some((b) => b.midi === midi) ? midi : BATERIA[((midi % 12) + 12) % 12].midi);
const AMOSTRAS = ['C2', 'Ds2', 'Fs2', 'A2', 'C3', 'Ds3', 'Fs3', 'A3', 'C4', 'Ds4', 'Fs4', 'A4', 'C5', 'Ds5', 'Fs5', 'A5', 'C6', 'Ds6', 'Fs6', 'A6', 'C7'];
const midiDaAmostra = (i: number) => 36 + 3 * i;

export class Motor {
  private ctx: AudioContext | null = null;
  private saida!: GainNode;      // tudo passa por aqui
  private bomba!: GainNode;      // o que "bombeia" com o bumbo (sidechain do trance)
  private eco!: GainNode;        // entrada do eco
  private atraso!: DelayNode;
  private ruido!: AudioBuffer;
  private pulsos = new Map<number, PeriodicWave>();
  private relogio: number | undefined;
  private passo = 0;
  private proximo = 0;
  private fila: { p: number; t: number }[] = [];
  private fonte: () => Projeto = () => { throw new Error('sem projeto'); };
  private piano: AudioBuffer[] = [];
  private carga: Promise<void> | null = null;
  private pedalBaixo = false;
  private presas: (() => void)[] = [];
  /** os 9 puxadores (registros) do órgão, de 0 a 8: 16', 5⅓', 8', 4', 2⅔', 2', 1⅗', 1⅓', 1'. Vale pras notas tocadas depois da mudança. */
  registros = [5, 0, 8, 5, 4, 3, 0, 0, 0];
  private vivo!: GainNode;       // por onde passa o que a pessoa toca agora: volume e filtro contínuos
  private vivoFiltro!: BiquadFilterNode;
  private vivas = new Set<Afina[]>();
  private bend = 0;
  tocando = false;

  /** baixa e decodifica as amostras do piano de cauda (Salamander Grand Piano, de Alexander Holm, CC BY 3.0) */
  carregarPiano(): Promise<void> {
    const c = this.ligar();
    return (this.carga ??= Promise.all(AMOSTRAS.map(async (n) => c.decodeAudioData(await (await fetch(`/piano/${n}.mp3`)).arrayBuffer()))).then((b) => { this.piano = b; }));
  }
  get pianoPronto() { return this.piano.length > 0; }
  agora() { return this.ligar().currentTime; }

  /** uma nota de piano: a amostra mais próxima, afinada pela velocidade de leitura; tocar fraco soa mais escuro */
  private vozPiano(midi: number, t: number, vel: number, dest?: AudioNode, afina?: Afina[]): (fim: number) => void {
    const c = this.ctx!, i = Math.max(0, Math.min(AMOSTRAS.length - 1, Math.round((midi - 36) / 3)));
    const s = c.createBufferSource(); s.buffer = this.piano[i]; s.playbackRate.value = 2 ** ((midi - midiDaAmostra(i)) / 12);
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 1400 + 11000 * vel * vel;
    const g = c.createGain(); g.gain.value = 0.25 + 0.75 * vel; s.connect(lp); lp.connect(g); g.connect(dest ?? this.saida); s.start(t); afina?.push({ p: s.detune, base: 0 });
    s.onended = () => g.disconnect();
    return (fim: number) => { const z = Math.max(fim, t + 0.03); g.gain.setTargetAtTime(0, z, 0.11); s.stop(z + 0.9); };
  }

  private vozDe(inst: InstId, midi: number, t: number, vel: number, dest?: AudioNode, afina?: Afina[]): (fim: number) => void {
    if (inst === 'piano') return this.piano.length ? this.vozPiano(midi, t, vel, dest, afina) : this.voz(midi, t, 'retro', 'baixo', vel, dest, afina);
    if (inst === 'supersaw') return this.voz(midi, t, 'trance', 'melodia', vel, dest, afina);
    if (inst === 'pad') return this.voz(midi, t, 'trance', 'acordes', vel * 2, dest, afina);
    if (inst === 'chip') return this.voz(midi, t, 'retro', 'melodia', vel, dest, afina);
    if (inst === 'baixo') return this.voz(midi, t, 'trance', 'baixo', vel, dest, afina);
    if (inst === 'bateria') { this.percussao(midi, t, vel, dest); return () => {}; }
    if (inst === 'amostra') return this.amostra ? this.vozAmostra(midi, t, vel, dest, afina) : this.sinte('sino', midi, t, vel, dest, afina);
    return this.sinte(inst, midi, t, vel, dest, afina);
  }

  // ------------------------------------------------------------ o som gravado pela pessoa
  private amostra: AudioBuffer | null = null;
  private raizDaAmostra = 60;
  get temAmostra() { return !!this.amostra; }
  /** grava o microfone por alguns segundos e faz disso um instrumento */
  async gravar(seg = 2): Promise<string> {
    const c = this.ligar(), mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
    try {
      const pedacos: Blob[] = [], gravador = new MediaRecorder(mic);
      gravador.ondataavailable = (x) => pedacos.push(x.data);
      const fim = new Promise<void>((r) => { gravador.onstop = () => r(); });
      gravador.start(); await new Promise((r) => window.setTimeout(r, seg * 1000)); gravador.stop(); await fim;
      return this.usarAmostra(await c.decodeAudioData(await new Blob(pedacos, { type: gravador.mimeType }).arrayBuffer()));
    } finally { for (const tr of mic.getTracks()) tr.stop(); }
  }
  /** um arquivo de áudio qualquer como instrumento */
  async abrirAmostra(arquivo: Blob): Promise<string> { return this.usarAmostra(await this.ligar().decodeAudioData(await arquivo.arrayBuffer())); }
  /** corta o silêncio do começo, põe o volume no máximo sem estourar e descobre a nota do som (pra tocar afinado nas outras) */
  private usarAmostra(b: AudioBuffer): string {
    const c = this.ctx!, sr = b.sampleRate, x = b.getChannelData(0); let pico = 0; for (let i = 0; i < x.length; i++) pico = Math.max(pico, Math.abs(x[i]));
    if (pico < 0.01) throw new Error('Não ouvi nada: o microfone está mudo ou muito baixo.');
    let ini = 0; while (ini < x.length && Math.abs(x[ini]) < pico * 0.08) ini++; ini = Math.max(0, ini - Math.round(sr * 0.005));
    const n = Math.min(x.length - ini, Math.round(sr * 4)), limpo = c.createBuffer(1, n, sr), y = limpo.getChannelData(0);
    for (let i = 0; i < n; i++) y[i] = (x[ini + i] / pico) * 0.9 * Math.min(1, i / (sr * 0.003), (n - i) / (sr * 0.02));
    // a nota: autocorrelação num trecho logo depois do ataque; o atraso em que o som mais se parece com ele mesmo é o período
    const jan = Math.min(4096, n - 1), de = Math.min(Math.round(sr * 0.08), Math.max(0, n - jan - 1)), minL = Math.floor(sr / 1000), maxL = Math.min(Math.floor(sr / 60), jan >> 1);
    let melhor = 0, atraso = 0, zero = 0; for (let i = 0; i < jan - maxL; i++) zero += y[de + i] * y[de + i];
    for (let L = minL; L <= maxL; L++) { let soma = 0; for (let i = 0; i < jan - maxL; i++) soma += y[de + i] * y[de + i + L]; if (soma > melhor * 1.02) { melhor = soma; atraso = L; } }
    const afinado = atraso > 0 && melhor > zero * 0.5, midi = afinado ? Math.round(69 + 12 * Math.log2(sr / atraso / 440)) : 60;
    this.amostra = limpo; this.raizDaAmostra = Math.max(24, Math.min(96, midi));
    return afinado ? `${(n / sr).toFixed(1)} s, nota ${['Dó', 'Dó♯', 'Ré', 'Ré♯', 'Mi', 'Fá', 'Fá♯', 'Sol', 'Sol♯', 'Lá', 'Lá♯', 'Si'][this.raizDaAmostra % 12]}` : `${(n / sr).toFixed(1)} s, sem nota definida (fica no Dó central)`;
  }
  private vozAmostra(midi: number, t: number, vel: number, dest?: AudioNode, afina?: Afina[]): (fim: number) => void {
    const c = this.ctx!, s = c.createBufferSource(), g = c.createGain(); s.buffer = this.amostra; s.playbackRate.value = 2 ** ((midi - this.raizDaAmostra) / 12); afina?.push({ p: s.detune, base: 0 });
    g.gain.value = 0.2 + 0.7 * vel; s.connect(g); g.connect(dest ?? this.saida); s.start(t); s.onended = () => g.disconnect();
    return (fim: number) => { const z = Math.max(fim, t + 0.03); g.gain.setTargetAtTime(0, z, 0.05); s.stop(z + 0.35); };
  }

  /** a saída geral, pra quem traz som de fora do motor (os toca-discos) */
  entradaExterna(): AudioNode { this.ligar(); return this.saida; }

  /** Liga o microfone só pra OUVIR (nada é gravado nem sai nas caixas). Devolve o volume de agora (0 a ~1), a altura
   *  cantada agora (em número MIDI com fração, ou null se não há nota clara) e como desligar. */
  async microfone(): Promise<{ nivel(): number; altura(): number | null; parar(): void }> {
    const c = this.ligar(), mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
    const fonte = c.createMediaStreamSource(mic), an = c.createAnalyser(); an.fftSize = 2048; fonte.connect(an);
    const x = new Float32Array(an.fftSize), sr = c.sampleRate, minL = Math.floor(sr / 1100), maxL = Math.floor(sr / 75), n = x.length - maxL;
    const nivel = () => { an.getFloatTimeDomainData(x); let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i]; return Math.sqrt(s / x.length); };
    // autocorrelação: o atraso em que a onda mais se parece com ela mesma é o período. Só vale depois que a semelhança
    // caiu uma vez (senão um atraso minúsculo ganharia sempre), e o primeiro pico alto vence (pra não cair uma oitava).
    const altura = () => {
      an.getFloatTimeDomainData(x); let zero = 0; for (let i = 0; i < n; i++) zero += x[i] * x[i];
      if (zero / n < 2e-4) return null;
      let melhor = 0, atraso = 0, desceu = false;
      for (let L = minL; L <= maxL; L++) { let soma = 0; for (let i = 0; i < n; i++) soma += x[i] * x[i + L]; if (!desceu) { if (soma < zero * 0.3) desceu = true; continue; } if (soma > melhor * 1.03) { melhor = soma; atraso = L; } }
      return atraso > 0 && melhor > zero * 0.55 ? 69 + 12 * Math.log2(sr / atraso / 440) : null;
    };
    return { nivel, altura, parar: () => { fonte.disconnect(); for (const t of mic.getTracks()) t.stop(); } };
  }

  private curvaSuja: Float32Array<ArrayBuffer> | null = null;
  /** a curva da distorção: quanto mais forte entra, mais achatado sai */
  private curva() { if (!this.curvaSuja) { const n = 1024; this.curvaSuja = new Float32Array(n); for (let i = 0; i < n; i++) this.curvaSuja[i] = Math.tanh(3 * ((2 * i) / (n - 1) - 1)); } return this.curvaSuja; }

  /** os timbres sintetizados na hora. A cadeia se monta de trás pra frente: primeiro o que fica perto da saída, por último os osciladores. */
  private sinte(inst: InstId, midi: number, t: number, vel: number, dest?: AudioNode, afina?: Afina[]): (fim: number) => void {
    const c = this.ctx!, f = freq(midi), g = c.createGain(), fontes: OscillatorNode[] = [];
    let entrada: AudioNode = g, A = 0.005, D = 0, S = 1, R = 0.12, pico = 0.2, eco = 0;
    const vib: { no: GainNode | null } = { no: null };
    const osc = (tipo: OscillatorType, det = 0, oit = 0, ganho = 1) => {
      const o = c.createOscillator(); o.type = tipo; o.frequency.value = f * 2 ** oit; o.detune.value = det; afina?.push({ p: o.detune, base: det }); vib.no?.connect(o.detune);
      if (ganho === 1) o.connect(entrada); else { const x = c.createGain(); x.gain.value = ganho; o.connect(x); x.connect(entrada); }
      o.start(t); fontes.push(o); return o;
    };
    const filtro = (tipo: BiquadFilterType, hz: number, q = 0.8) => { const b = c.createBiquadFilter(); b.type = tipo; b.frequency.value = hz; b.Q.value = q; b.connect(entrada); entrada = b; return b; };
    const varre = (b: BiquadFilterNode, de: number, para: number, seg: number) => { b.frequency.setValueAtTime(de, t); b.frequency.exponentialRampToValueAtTime(para, t + seg); };
    const suja = (ganho: number) => { const w = c.createWaveShaper(); w.curve = this.curva(); w.oversample = '2x'; const pre = c.createGain(); pre.gain.value = ganho; pre.connect(w); w.connect(entrada); entrada = pre; };
    /** vibrato: a nota treme depois de um instante, como a mão no braço do violino */
    const treme = (hz: number, cents: number, atraso: number) => { const l = c.createOscillator(); l.frequency.value = hz; const x = c.createGain(); x.gain.setValueAtTime(0, t); x.gain.setTargetAtTime(cents, t + atraso, 0.15); l.connect(x); l.start(t); fontes.push(l); vib.no = x; };
    /** FM: um oscilador que não se ouve balança a frequência do que se ouve; o brilho some junto com o índice */
    const fm = (portadora: OscillatorNode, razao: number, indice: number, decai: number) => { const m = c.createOscillator(); m.frequency.value = f * razao; afina?.push({ p: m.detune, base: 0 }); const x = c.createGain(); x.gain.setValueAtTime(indice * f, t); x.gain.setTargetAtTime(indice * f * 0.04, t, decai / 3); m.connect(x); x.connect(portadora.frequency); m.start(t); fontes.push(m); };
    /** tremolo: o volume pulsa (o motor do vibrafone) */
    const pulsa = (hz: number, fundo: number) => { const x = c.createGain(); x.gain.value = 1 - fundo / 2; const l = c.createOscillator(); l.frequency.value = hz; const p = c.createGain(); p.gain.value = fundo / 2; l.connect(p); p.connect(x.gain); l.start(t); fontes.push(l); x.connect(entrada); entrada = x; };
    const cai = (o: OscillatorNode, vezes: number, seg: number) => { o.frequency.setValueAtTime(f * vezes, t); o.frequency.exponentialRampToValueAtTime(f, t + seg); };
    switch (inst) {
      case 'rhodes': A = 0.003; D = 2.4; S = 0.1; R = 0.25; pico = 0.3; filtro('lowpass', 3400); fm(osc('sine'), 1, 0.4 + 1.3 * vel, 0.6); break;
      case 'orgao': {                                       // cada puxador é uma onda pura num harmônico: [cents, oitavas] acima da nota
        A = 0.008; R = 0.07; pico = 0.085; const H = [[0, -1], [702, 0], [0, 0], [0, 1], [702, 1], [0, 2], [386, 2], [702, 2], [0, 3]];
        this.registros.forEach((r, i) => { if (r > 0) osc('sine', H[i][0], H[i][1], (r / 8) * 0.75); }); if (!fontes.length) osc('sine', 0, 0, 0.001); break;
      }
      case 'tubos': A = 0.035; R = 0.3; pico = 0.06; eco = 0.25; osc('sine', 0, -1, 0.55); osc('sine'); osc('triangle', 0, 0, 0.3); osc('sine', 0, 1, 0.7); osc('sine', 702, 1, 0.3); osc('sine', 0, 2, 0.5); osc('sine', 0, 3, 0.22); break;
      case 'sanfona': A = 0.03; R = 0.08; pico = 0.075; filtro('lowpass', 3200, 1); osc('square', -9, 0, 0.5); osc('square', 9, 0, 0.5); osc('sawtooth', 0, 1, 0.25); break;
      case 'sino': A = 0.002; D = 3; S = 0; R = 0.8; pico = 0.22; eco = 0.25; fm(osc('sine'), 3.5, 3, 1.4); break;
      case 'pluck': A = 0.002; D = 0.5; S = 0; R = 0.15; pico = 0.24; eco = 0.3; varre(filtro('lowpass', 5000, 1.5), 5200, 600, 0.2); osc('sawtooth', -7); osc('sawtooth', 7); break;
      case 'acid': A = 0.003; R = 0.07; pico = 0.2; eco = 0.15; varre(filtro('lowpass', 400, 14), 500 + 3200 * vel, 280, 0.25); osc('sawtooth'); break;
      case 'teremim': A = 0.07; R = 0.22; pico = 0.3; treme(5.6, 16, 0.2); filtro('lowpass', 3000); osc('sine'); osc('triangle', 0, 0, 0.25); break;
      case 'arco': A = 0.16; R = 0.35; pico = 0.085; treme(5.2, 14, 0.3); filtro('lowpass', 2600); osc('sawtooth', -8); osc('sawtooth', 8); osc('sawtooth'); break;
      case 'metais': { A = 0.045; R = 0.14; pico = 0.12; const b = filtro('lowpass', 500, 1.2); b.frequency.setValueAtTime(500, t); b.frequency.exponentialRampToValueAtTime(2800, t + 0.07); b.frequency.setTargetAtTime(1700, t + 0.07, 0.2); osc('sawtooth'); osc('sawtooth', 6); break; }
      case 'coro': {                                        // três filtros estreitos nas ressonâncias da boca dizendo "aah"
        A = 0.14; R = 0.4; pico = 0.55; treme(5, 10, 0.4); const mix = c.createGain();
        for (const [hz, q] of [[800, 6], [1150, 7], [2900, 8]]) { const b = c.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = hz; b.Q.value = q; mix.connect(b); b.connect(g); }
        entrada = mix; osc('sawtooth', -10); osc('sawtooth'); osc('sawtooth', 10); break;
      }
      case 'guitarra': A = 0.003; D = 2.4; S = 0.3; R = 0.12; pico = 0.1; filtro('lowpass', 3600); suja(3); osc('sawtooth', 0, 0, 0.6); osc('square', 0, -1, 0.35); break;
      case 'solo': A = 0.01; R = 0.18; pico = 0.1; eco = 0.3; treme(5.5, 18, 0.25); filtro('lowpass', 4200, 1.5); suja(2.2); osc('sawtooth'); osc('square', 0, 0, 0.4); break;
      case 'reese': R = 0.08; pico = 0.3; filtro('lowpass', 650, 2); osc('sawtooth', -20); osc('sawtooth', 20); break;
      case 'sub': R = 0.06; pico = 0.5; osc('sine'); osc('triangle', 0, 0, 0.15); break;
      case 'b808': A = 0.002; D = 1.6; S = 0; R = 0.1; pico = 0.7; suja(0.6); cai(osc('sine'), 3, 0.045); break;
      case 'timpano': A = 0.002; D = 1.1; S = 0; R = 0.2; pico = 0.7; filtro('lowpass', 900); cai(osc('sine'), 1.35, 0.06); osc('triangle', 0, 0, 0.2); break;
      // baquetas e beliscados: o ataque é um estalo de FM que some em centésimos de segundo; o que fica é quase onda pura
      case 'marimba': A = 0.002; D = 0.9; S = 0; R = 0.15; pico = 0.5; fm(osc('sine'), 4, 1.2, 0.06); osc('sine', 0, 2, 0.12); break;
      case 'xilofone': A = 0.001; D = 0.35; S = 0; R = 0.1; pico = 0.42; fm(osc('sine'), 3, 2.2, 0.05); osc('sine', 1902, 0, 0.3); break;
      case 'vibrafone': A = 0.002; D = 3.5; S = 0; R = 0.5; pico = 0.34; pulsa(5, 0.5); fm(osc('sine'), 4, 0.6, 0.15); osc('sine', 0, 2, 0.15); break;
      case 'kalimba': A = 0.001; D = 0.8; S = 0; R = 0.15; pico = 0.42; fm(osc('sine'), 5.4, 1.5, 0.04); osc('sine', 0, 1, 0.1); break;
      case 'harpa': A = 0.002; D = 1.6; S = 0; R = 0.25; pico = 0.32; eco = 0.15; varre(filtro('lowpass', 4000, 0.8), 4200, 900, 0.5); osc('triangle'); osc('sawtooth', 0, 0, 0.25); break;
      case 'caixinha': A = 0.001; D = 1.4; S = 0; R = 0.3; pico = 0.24; eco = 0.25; fm(osc('sine', 0, 1), 3, 1.2, 0.2); osc('sine', 0, 2, 0.2); break;
      case 'cravo': A = 0.001; D = 1.2; S = 0; R = 0.06; pico = 0.15; filtro('highpass', 300); osc('sawtooth'); osc('square', 0, 1, 0.3); break;
      case 'handpan': A = 0.003; D = 2.2; S = 0; R = 0.5; pico = 0.42; filtro('lowpass', 2600); fm(osc('sine'), 1, 0.5, 0.1); osc('sine', 0, 1, 0.45); osc('sine', 1902, 0, 0.3); break;      // fundamental, oitava e a quinta acima dela: a afinação de um handpan de verdade
      case 'aco': A = 0.002; D = 1.1; S = 0; R = 0.3; pico = 0.32; fm(osc('sine'), 2, 0.6 + 2 * vel, 0.25); osc('sine', 0, 1, 0.3); break;
      case 'violino': A = 0.05; R = 0.12; pico = 0.13; treme(5.8, 14, 0.25); filtro('lowpass', 5200); filtro('highpass', 180); osc('sawtooth'); osc('sawtooth', 4, 0, 0.3); break;
      case 'flauta': A = 0.06; R = 0.12; pico = 0.32; treme(5, 8, 0.3); filtro('lowpass', 2400); osc('sine'); osc('triangle', 0, 0, 0.3); osc('sine', 0, 1, 0.12); break;
      default: throw new Error(`timbre sem receita: ${inst}`);
    }
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(pico * vel, t + A);
    if (S < 1) g.gain.setTargetAtTime(pico * vel * S, t + A, D / 3);       // som que decai sozinho (corda beliscada, sino, tambor)
    g.connect(dest ?? this.saida);
    if (eco) { const manda = c.createGain(); manda.gain.value = eco; g.connect(manda); manda.connect(this.eco); }
    return (fim: number) => {
      const z = Math.max(fim, t + A + 0.01);
      g.gain.setTargetAtTime(0, z, R / 3);
      for (const o of fontes) o.stop(z + R * 2 + 0.05);
      fontes[0].onended = () => g.disconnect();
    };
  }

  private curvaMole: Float32Array<ArrayBuffer> | null = null;
  /** o limitador da bateria: deixa bater forte e arredonda o pico em vez de estourar */
  private macia() { if (!this.curvaMole) { const n = 1024, k = 1.5; this.curvaMole = new Float32Array(n); for (let i = 0; i < n; i++) this.curvaMole[i] = Math.tanh(k * ((2 * i) / (n - 1) - 1)) / Math.tanh(k); } return this.curvaMole; }

  /** A bateria tocável, peça por peça, com as receitas das baterias eletrônicas clássicas: tambor = oscilador que cai de
   *  altura + estalo de ataque; caixa = corpo + esteira (chiado); pratos = seis ondas quadradas desafinadas (o "metal")
   *  filtradas; palma = três estalos seguidos + cauda. Tudo passa por um ganho alto e um limitador: bate forte sem estourar. */
  private percussao(midi: number, t: number, vel: number, dest?: AudioNode) {
    const c = this.ctx!, sai = c.createGain(), corta = c.createWaveShaper(); let fim = 0.1;
    const teto = c.createGain(); teto.gain.value = 0.8;                // depois do limitador nada passa de 0,8: sobra folga na saída
    corta.curve = this.macia(); sai.gain.value = 2.1 * (0.3 + 0.7 * vel); sai.connect(corta); corta.connect(teto); teto.connect(!dest || dest === this.vivo ? this.saida : dest);      // a bateria não passa pelo filtro do que é tocado ao vivo
    const env = (vol: number, dura: number, quando = 0) => {
      const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.setValueAtTime(vol, t + quando); g.gain.exponentialRampToValueAtTime(0.0001, t + quando + dura); g.connect(sai); fim = Math.max(fim, quando + dura); return g;
    };
    const chia = (tipo: BiquadFilterType, hz: number, dura: number, vol: number, q = 0.8, quando = 0) => {
      const s = c.createBufferSource(); s.buffer = this.ruido; s.loop = true;
      const fl = c.createBiquadFilter(); fl.type = tipo; fl.frequency.value = hz; fl.Q.value = q;
      s.connect(fl); fl.connect(env(vol, dura, quando)); s.start(t + quando, Math.random() * 0.5); s.stop(t + quando + dura + 0.02);
    };
    const bate = (tipo: OscillatorType, de: number, para: number, queda: number, dura: number, vol: number) => {
      const o = c.createOscillator(); o.type = tipo; o.frequency.setValueAtTime(de, t); o.frequency.exponentialRampToValueAtTime(para, t + queda);
      o.connect(env(vol, dura)); o.start(t); o.stop(t + dura + 0.02);
    };
    const metal = (dura: number, vol: number, passa = 7000, banda = 10000) => {
      const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = banda; bp.Q.value = 0.6;
      const hp = c.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = passa; bp.connect(hp); hp.connect(env(vol, dura));
      for (const hz of [205.3, 304.4, 369.6, 522.7, 540, 800]) { const o = c.createOscillator(); o.type = 'square'; o.frequency.value = hz * 1.48; o.connect(bp); o.start(t); o.stop(t + dura + 0.02); }
    };
    const tambor = (hz: number) => { bate('sine', hz * 1.9, hz, 0.07, 0.42, 0.95); bate('triangle', hz * 2.6, hz * 1.5, 0.03, 0.1, 0.25); chia('bandpass', 900, 0.02, 0.25); };
    switch (pecaDe(midi)) {
      case 36: bate('sine', 270, 52, 0.07, 0.42, 1); bate('sine', 70, 46, 0.12, 0.3, 0.55); chia('highpass', 2200, 0.008, 0.5); break;
      case 35: bate('sine', 135, 45, 0.06, 1.15, 1); chia('highpass', 2500, 0.006, 0.25); break;
      case 38: bate('triangle', 250, 180, 0.05, 0.14, 0.65); bate('sine', 340, 250, 0.04, 0.09, 0.3); chia('highpass', 1800, 0.21, 0.7, 0.7); chia('bandpass', 5200, 0.09, 0.35, 1); break;
      case 37: bate('triangle', 1750, 1700, 0.01, 0.035, 0.65); bate('square', 480, 470, 0.01, 0.025, 0.25); chia('highpass', 3000, 0.012, 0.4); break;
      case 39: for (const k of [0, 0.011, 0.022]) chia('bandpass', 1100, 0.012, 1.3, 1.4, k); chia('bandpass', 1100, 0.2, 1.1, 1.2, 0.033); break;
      case 42: metal(0.055, 0.32); break;
      case 44: metal(0.03, 0.25); break;
      case 46: metal(0.42, 0.3); break;
      case 41: tambor(82); break;
      case 45: tambor(123); break;
      case 48: tambor(175); break;
      case 54: for (const k of [0, 0.03, 0.06]) chia('highpass', 8000, 0.05, 0.4, 0.8, k); metal(0.12, 0.2, 9000, 12000); break;
      case 49: metal(1.6, 0.32, 4000, 8000); chia('highpass', 6000, 1.2, 0.2); break;
      case 51: metal(0.9, 0.28, 6000, 9000); bate('triangle', 3100, 3100, 0.01, 0.35, 0.12); break;
      case 63: bate('sine', 390, 330, 0.02, 0.22, 0.85); chia('bandpass', 1500, 0.015, 0.3); break;
      default: { const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 2640; bp.Q.value = 1; bp.connect(env(0.9, 0.3)); for (const hz of [540, 800]) { const o = c.createOscillator(); o.type = 'square'; o.frequency.value = hz; o.connect(bp); o.start(t); o.stop(t + 0.32); } }      // cowbell
    }
    window.setTimeout(() => teto.disconnect(), (Math.max(0, t - c.currentTime) + fim + 0.3) * 1000);
  }

  /** uma nota de um instrumento, com hora marcada (as trilhas de uma música usam isto) */
  notaDe(inst: InstId, midi: number, t: number, dur: number, vel = 0.8) { this.ligar(); this.vozDe(inst, midi, t, vel)(t + dur); }

  /** apertar uma tecla agora; devolve a função de soltar. Com o pedal pisado, a nota só morre quando o pedal sobe. */
  apertar(inst: InstId, midi: number, vel = 0.8): () => void {
    const c = this.ligar(), afina: Afina[] = [], solta = this.vozDe(inst, midi, c.currentTime, vel, this.vivo, afina);
    for (const a of afina) a.p.value = a.base + this.bend * 100;
    this.vivas.add(afina);
    return () => { this.vivas.delete(afina); if (this.pedalBaixo) this.presas.push(() => solta(c.currentTime)); else solta(c.currentTime); };
  }
  /** um valor contínuo sobre o que está sendo tocado agora: entortar a nota (bend, em semitons), abrir o filtro, mexer no volume */
  continuo(qual: Continuo, valor: number) {
    const c = this.ligar(), t = c.currentTime;
    if (qual === 'bend') { this.bend = valor; for (const v of this.vivas) for (const a of v) a.p.setTargetAtTime(a.base + valor * 100, t, 0.012); }
    else if (qual === 'filtro') this.vivoFiltro.frequency.setTargetAtTime(160 * 2 ** (Math.min(1, Math.max(0, valor)) * 6.8), t, 0.02);     // 160 Hz a ~18 kHz
    else this.vivo.gain.setTargetAtTime(Math.min(1, Math.max(0, valor)), t, 0.02);
  }
  pedal(baixo: boolean) { this.pedalBaixo = baixo; if (!baixo) { for (const s of this.presas) s(); this.presas = []; } }

  /** tem que ser chamado num clique ou tecla: o navegador só libera áudio depois de um gesto */
  ligar(): AudioContext {
    if (this.ctx) { void this.ctx.resume(); return this.ctx; }
    const c = (this.ctx = new AudioContext());
    const comp = c.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4; comp.connect(c.destination);
    this.saida = c.createGain(); this.saida.gain.value = 0.9; this.saida.connect(comp);
    this.bomba = c.createGain(); this.bomba.connect(this.saida);
    this.vivo = c.createGain(); this.vivoFiltro = c.createBiquadFilter(); this.vivoFiltro.type = 'lowpass'; this.vivoFiltro.frequency.value = 18000; this.vivoFiltro.Q.value = 3;
    this.vivo.connect(this.vivoFiltro); this.vivoFiltro.connect(this.saida);
    this.eco = c.createGain(); this.atraso = c.createDelay(1.5); this.atraso.delayTime.value = 0.33;
    const volta = c.createGain(); volta.gain.value = 0.35; const molhado = c.createGain(); molhado.gain.value = 0.3;
    this.eco.connect(this.atraso); this.atraso.connect(volta); volta.connect(this.atraso); this.atraso.connect(molhado); molhado.connect(this.saida);
    this.ruido = c.createBuffer(1, c.sampleRate, c.sampleRate);
    const d = this.ruido.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    return c;
  }

  /** onda de pulso (quadrada com largura): o som de console 8 bits */
  private pulso(largura: number): PeriodicWave {
    let w = this.pulsos.get(largura);
    if (!w) {
      const n = 48, re = new Float32Array(n), im = new Float32Array(n);
      for (let k = 1; k < n; k++) re[k] = (2 / (k * Math.PI)) * Math.sin(k * Math.PI * largura);
      w = this.ctx!.createPeriodicWave(re, im); this.pulsos.set(largura, w);
    }
    return w;
  }

  /** uma nota; devolve a função que solta a nota no instante dado */
  private voz(midi: number, t: number, kit: Kit, papel: Papel, vel = 1, dest?: AudioNode, afina?: Afina[]): (fim: number) => void {
    if (kit === 'piano') return this.piano.length ? this.vozPiano(midi, t, (papel === 'acordes' ? 0.5 : papel === 'baixo' ? 0.75 : 0.9) * Math.min(1, vel), dest, afina) : this.voz(midi, t, 'retro', papel, vel, dest, afina);
    const c = this.ctx!, g = c.createGain(), f = freq(midi), oscs: OscillatorNode[] = [];
    let entrada: AudioNode = g, pico = 0.2, ataque = 0.005, solta = 0.12;
    const osc = (tipo: OscillatorType | PeriodicWave, desafina = 0, oitava = 0) => {
      const o = c.createOscillator();
      if (tipo instanceof PeriodicWave) o.setPeriodicWave(tipo); else o.type = tipo;
      o.frequency.value = f * 2 ** oitava; o.detune.value = desafina; o.connect(entrada); o.start(t); oscs.push(o); afina?.push({ p: o.detune, base: desafina });
    };
    if (kit === 'trance') {
      const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = 1.2; lp.connect(g); entrada = lp;
      if (papel === 'melodia') {
        pico = 0.16; lp.frequency.setValueAtTime(900, t); lp.frequency.exponentialRampToValueAtTime(4200, t + 0.02); lp.frequency.exponentialRampToValueAtTime(2000, t + 0.3);
        osc('sawtooth', -11); osc('sawtooth', 0); osc('sawtooth', 11); osc('sawtooth', 4, 1);
        const manda = c.createGain(); manda.gain.value = 0.3; g.connect(manda); manda.connect(this.eco);
      } else if (papel === 'acordes') {
        pico = 0.055; ataque = 0.04; solta = 0.25; lp.frequency.value = 1900; osc('sawtooth', -9); osc('sawtooth', 9); osc('sawtooth', 0, 1);
      } else {
        pico = 0.3; solta = 0.05; lp.frequency.setValueAtTime(1100, t); lp.frequency.exponentialRampToValueAtTime(380, t + 0.12); osc('sawtooth'); osc('square', 0, -1);
      }
      g.connect(dest ?? this.bomba);
    } else {
      if (papel === 'melodia') { pico = 0.13; osc(this.pulso(0.25)); const manda = c.createGain(); manda.gain.value = 0.15; g.connect(manda); manda.connect(this.eco); }
      else if (papel === 'acordes') { pico = 0.06; solta = 0.02; osc(this.pulso(0.125)); }
      else { pico = 0.32; solta = 0.03; osc('triangle'); }
      g.connect(dest ?? this.saida);
    }
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(pico * vel, t + ataque);
    return (fim: number) => {
      const z = Math.max(fim, t + ataque + 0.01);
      g.gain.setTargetAtTime(0, z, solta / 3);
      for (const o of oscs) o.stop(z + solta * 2 + 0.05);
      oscs[0].onended = () => g.disconnect();
    };
  }

  private nota(midi: number, t: number, dur: number, kit: Kit, papel: Papel, vel = 1) { this.voz(midi, t, kit, papel, vel)(t + dur); }

  /** um toque curto (clicar numa nota, ouvir um acorde) */
  toque(midis: number[], kit: Kit, dur = 0.35, papel: Papel = 'melodia') {
    const c = this.ligar(); for (const m of midis) this.nota(m, c.currentTime + 0.01, dur, kit, papel, midis.length > 1 ? 0.7 : 1);
  }

  bateria(peca: Peca, kit: Kit, t = this.ligar().currentTime + 0.01, batida = 0.43) {
    const c = this.ligar(), g = c.createGain(); g.connect(this.saida);
    const chiado = (tipo: BiquadFilterType, hz: number, dura: number, vol: number, q = 0.8) => {
      const s = c.createBufferSource(); s.buffer = this.ruido; s.playbackRate.value = kit === 'retro' ? 0.5 : 1;
      const fl = c.createBiquadFilter(); fl.type = tipo; fl.frequency.value = hz; fl.Q.value = q; s.connect(fl); fl.connect(g);
      g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dura); s.start(t, Math.random() * 0.5); s.stop(t + dura + 0.02);
      s.onended = () => g.disconnect();
    };
    if (peca === 'bumbo') {
      const o = c.createOscillator(); o.type = kit === 'retro' ? 'triangle' : 'sine';
      o.frequency.setValueAtTime(kit === 'retro' ? 220 : 160, t); o.frequency.exponentialRampToValueAtTime(42, t + (kit === 'retro' ? 0.09 : 0.13));
      const dura = kit === 'retro' ? 0.16 : 0.34; g.gain.setValueAtTime(kit === 'retro' ? 0.7 : 0.95, t); g.gain.exponentialRampToValueAtTime(0.001, t + dura);
      o.connect(g); o.start(t); o.stop(t + dura + 0.02); o.onended = () => g.disconnect();
      if (kit === 'trance') {                               // o bumbo "empurra" os sintetizadores: o balanço do trance
        this.bomba.gain.cancelScheduledValues(t); this.bomba.gain.setValueAtTime(0.18, t); this.bomba.gain.linearRampToValueAtTime(1, t + batida * 0.75);
      }
    } else if (peca === 'caixa') chiado('bandpass', 1900, kit === 'retro' ? 0.11 : 0.19, 0.5);
    else if (peca === 'palma') chiado('bandpass', 1250, kit === 'retro' ? 0.07 : 0.16, 0.45, 1.6);
    else chiado('highpass', kit === 'retro' ? 5000 : 7500, kit === 'retro' ? 0.03 : 0.05, 0.22);
  }

  // ------------------------------------------------------------ o loop
  tocar(fonte: () => Projeto) {
    const c = this.ligar(); this.fonte = fonte; this.parar();
    this.tocando = true; this.passo = 0; this.proximo = c.currentTime + 0.08; this.fila = [];
    this.bomba.gain.cancelScheduledValues(c.currentTime); this.bomba.gain.setValueAtTime(1, c.currentTime);
    const tique = () => {
      const p = this.fonte(), semi = 60 / p.bpm / 4;
      this.atraso.delayTime.value = Math.min(1.4, semi * 3);
      while (this.proximo < c.currentTime + 0.12) {
        this.agendar(p, this.passo, this.proximo, semi);
        this.fila.push({ p: this.passo, t: this.proximo });
        this.proximo += semi; this.passo = (this.passo + 1) % (COMPASSOS * 16);
      }
    };
    tique(); this.relogio = window.setInterval(tique, 25);
  }

  parar() { if (this.relogio !== undefined) window.clearInterval(this.relogio); this.relogio = undefined; this.tocando = false; this.fila = []; }

  /** em que semicolcheia do loop o som está AGORA (−1 = parado) */
  posicao(): number {
    if (!this.ctx || !this.tocando) return -1;
    const agora = this.ctx.currentTime; let p = -1;
    while (this.fila.length > 1 && this.fila[1].t <= agora) this.fila.shift();
    if (this.fila.length && this.fila[0].t <= agora) p = this.fila[0].p;
    return p;
  }

  private agendar(p: Projeto, passo: number, t: number, semi: number) {
    const compasso = Math.floor(passo / 16), s = passo % 16, grau = p.acordes[compasso] ?? 0, kit = p.kit;
    if (!p.mudo.bateria) for (const peca of ['bumbo', 'caixa', 'palma', 'chimbal'] as Peca[]) if (p.bateria[peca][s]) this.bateria(peca, kit, t, semi * 4);
    const acorde = triade(p.tom, p.modo, grau, 48);
    if (!p.mudo.acordes) {
      if (kit !== 'retro') { if (s === 0 || (kit === 'piano' && s === 8)) for (const m of [...acorde, acorde[0] + 12]) this.nota(m, t, semi * (kit === 'piano' ? 8 : 16) * 0.97, kit, 'acordes'); }
      else for (const i of [0, 1]) this.nota(acorde[(s * 2 + i) % 3] + 12, t + (i * semi) / 2, semi / 2, kit, 'acordes');   // arpejo rápido de chip
    }
    if (!p.mudo.baixo) {
      const raiz = acorde[0] - 12;
      if (kit === 'trance') { if (s % 4 !== 0) this.nota(raiz, t, semi * 0.8, kit, 'baixo', s % 4 === 2 ? 1 : 0.75); }
      else if (kit === 'piano') { if (s % 8 === 0) this.nota(raiz, t, semi * 7, kit, 'baixo'); }
      else if (s % 2 === 0) this.nota(raiz + (s % 8 === 4 ? 12 : 0), t, semi * 1.6, kit, 'baixo');
    }
    if (!p.mudo.melodia && s % 2 === 0) {
      const base = baseDoTom(p.tom);
      for (const n of p.melodia) if (n.p === passo / 2) this.nota(notaDoGrau(p.tom, p.modo, n.g, base), t, n.d * semi * 2 * 0.92, kit, 'melodia');
    }
  }
}

export const motor = new Motor();
if (import.meta.env.DEV) (window as unknown as { __motor: Motor }).__motor = motor;   // pra depurar pelo console
