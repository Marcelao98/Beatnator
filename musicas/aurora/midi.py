"""Leitor mínimo de MIDI (formato 0/1), sem biblioteca: devolve as notas de cada trilha em semínimas.
ler(caminho) -> {'tpb', 'trilhas': [{'nome', 'notas': [(inicio, dur, midi, vel)]}], 'compassos': [(inicio, num, den)]}
'compassos' lista os inícios de compasso (em semínimas) com a fórmula vigente."""
import struct


def _vlq(b, i):
    v = 0
    while True:
        c = b[i]; i += 1
        v = (v << 7) | (c & 0x7F)
        if not c & 0x80:
            return v, i


def ler(caminho):
    b = open(caminho, 'rb').read()
    assert b[:4] == b'MThd'
    _, ntr, tpb = struct.unpack('>HHH', b[8:14])
    i = 8 + struct.unpack('>I', b[4:8])[0]
    trilhas, formulas, fim = [], [], 0
    for _ in range(ntr):
        assert b[i:i + 4] == b'MTrk'
        n = struct.unpack('>I', b[i + 4:i + 8])[0]; j, k = i + 8, i + 8 + n; i = k
        t, st, nome, abertas, notas = 0, 0, '', {}, []
        while j < k:
            d, j = _vlq(b, j); t += d
            c = b[j]
            if c == 0xFF:
                tipo = b[j + 1]; ln, j = _vlq(b, j + 2); dado = b[j:j + ln]; j += ln
                if tipo == 0x03: nome = dado.decode('latin-1')
                elif tipo == 0x58: formulas.append((t, dado[0], 2 ** dado[1]))
                continue
            if c in (0xF0, 0xF7):
                ln, j = _vlq(b, j + 1); j += ln; continue
            if c & 0x80: st = c; j += 1
            ev = st & 0xF0
            if ev in (0xC0, 0xD0): j += 1; continue
            a1, a2 = b[j], b[j + 1]; j += 2
            if ev == 0x90 and a2 > 0:
                abertas.setdefault(a1, []).append((t, a2))
            elif ev in (0x80, 0x90) and abertas.get(a1):
                t0, v = abertas[a1].pop(0); notas.append((t0 / tpb, (t - t0) / tpb, a1, v))
        fim = max(fim, t)
        notas.sort()
        trilhas.append({'nome': nome, 'notas': notas})
    formulas = sorted(set(formulas)) or [(0, 4, 4)]
    compassos, t, f = [], 0, 0
    while t < fim:
        while f + 1 < len(formulas) and formulas[f + 1][0] <= t: f += 1
        _, num, den = formulas[f]
        compassos.append((t / tpb, num, den)); t += tpb * 4 * num // den
    return {'tpb': tpb, 'trilhas': [tr for tr in trilhas if tr['notas']], 'compassos': compassos}
